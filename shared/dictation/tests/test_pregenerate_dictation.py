import importlib.util
import base64
import json
import os
import tempfile
import unittest
from unittest import mock


SCRIPT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "scripts", "pregenerate_dictation.py"
)
SPEC = importlib.util.spec_from_file_location("pregenerate_dictation", SCRIPT_PATH)
dictation = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(dictation)


class ContextualSegmentTests(unittest.TestCase):
    def test_default_mode_generates_the_full_supported_batch_as_one_segment(self):
        self.assertEqual(dictation.ENGLISH_CONFIG["generation_mode"], "fragments")
        self.assertEqual(dictation.CHINESE_CONFIG["generation_mode"], "fragments")
        self.assertEqual(dictation.ENGLISH_CONFIG["resource_id"], "seed-tts-1.0")
        self.assertEqual(dictation.CHINESE_CONFIG["resource_id"], "seed-tts-1.0")
        self.assertEqual(dictation.ENGLISH_CONFIG["words_per_segment"], dictation.MAX_INTROS)
        self.assertEqual(dictation.CHINESE_CONFIG["words_per_segment"], dictation.MAX_INTROS)

    def test_target_pair_is_one_slow_tts_utterance(self):
        self.assertEqual(dictation._paired_word_text("乌黑", "chinese"), "乌黑。乌黑。")
        self.assertEqual(dictation._paired_word_text("go away", "english"), "go away. go away.")

    def test_chinese_segment_contains_complete_classroom_context(self):
        text = dictation._contextual_segment_text(
            ["乌黑", "活泼"], "chinese", 1, is_first_segment=True
        )
        self.assertEqual(
            text,
            "现在开始词语听写，请仔细听。\n\n"
            "第一个词。乌黑。乌黑。……\n\n"
            "第二个词。活泼。活泼。……\n\n"
            "本段听写结束。",
        )

    def test_english_segment_preserves_phrase_pronunciation_context(self):
        text = dictation._contextual_segment_text(
            ["apple", "go away"], "english", 1, is_first_segment=True
        )
        self.assertEqual(
            text,
            "Let's begin the spelling dictation. Listen carefully.\n\n"
            "Number one. apple. apple...\n\nNumber two. go away. go away...\n\n"
            "This part is complete.",
        )

    @mock.patch.dict(
        os.environ,
        {"VOLCENGINE_TTS_API_KEY": "test-key"},
        clear=False,
    )
    def test_volcengine_sends_context_instruction_outside_spoken_text(self):
        class FakeResponse:
            def raise_for_status(self):
                return None

            def iter_lines(self):
                audio = base64.b64encode(b"audio").decode("ascii")
                yield json.dumps({"code": 0, "data": audio}).encode("utf-8")
                yield json.dumps({"code": 20000000, "data": None}).encode("utf-8")

        with tempfile.TemporaryDirectory() as tmpdir, mock.patch(
            "requests.post", return_value=FakeResponse()
        ) as post:
            output_path = os.path.join(tmpdir, "sample.mp3")
            dictation._tts_volcengine(
                "第一个词。乌黑。乌黑。",
                output_path,
                "test-voice",
                speech_rate=0,
                context_texts=[dictation.CHINESE_CONTEXT_INSTRUCTION],
                resource_id="seed-tts-2.0",
                model=dictation.VOLCENGINE_TTS_MODEL,
            )

        req_params = post.call_args.kwargs["json"]["req_params"]
        headers = post.call_args.kwargs["headers"]
        additions = json.loads(req_params["additions"])
        self.assertEqual(headers["X-Api-Resource-Id"], "seed-tts-2.0")
        self.assertEqual(headers["X-Api-App-Key"], "aGjiRDfUWi")
        self.assertEqual(req_params["audio_params"]["speech_rate"], 0)
        self.assertEqual(
            additions["context_texts"], [dictation.CHINESE_CONTEXT_INSTRUCTION]
        )
        self.assertNotIn(dictation.CHINESE_CONTEXT_INSTRUCTION, req_params["text"])

    def test_contextual_mode_makes_one_tts_request_per_segment(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            dirs = {
                "root": tmpdir,
                "intros": os.path.join(tmpdir, "intros"),
                "words": os.path.join(tmpdir, "words"),
                "silence": os.path.join(tmpdir, "silence"),
                "segments": os.path.join(tmpdir, "segments"),
            }
            for path in dirs.values():
                os.makedirs(path, exist_ok=True)

            config = dict(dictation.CHINESE_CONFIG)
            config["generation_mode"] = "contextual-segment"
            config["words_per_segment"] = 2

            def fake_tts(
                text,
                output_path,
                active,
                voices,
                speech_rate=None,
                context_texts=None,
                resource_id=None,
                model=None,
            ):
                with open(output_path, "wb") as output:
                    output.write(b"audio")
                return active

            with mock.patch.object(dictation, "_cache_dirs", return_value=dirs), mock.patch.object(
                dictation, "_tts_generate", side_effect=fake_tts
            ) as generate:
                paths = dictation.generate_dictation_audio(
                    ["乌黑", "活泼", "春日"],
                    config,
                    "test",
                    "chinese",
                    "20260705",
                )

            self.assertEqual(len(paths), 2)
            self.assertEqual(generate.call_count, 2)
            self.assertIn("第一个词。乌黑。乌黑。", generate.call_args_list[0].args[0])
            self.assertIn("第三个词。春日。春日。", generate.call_args_list[1].args[0])
            self.assertEqual(generate.call_args_list[0].kwargs["speech_rate"], 0)
            self.assertEqual(
                generate.call_args_list[0].kwargs["context_texts"],
                [dictation.CHINESE_CONTEXT_INSTRUCTION],
            )
            self.assertTrue(all(os.path.getsize(path) > 0 for path in paths))

    def test_prompt_version_changes_contextual_cache_path(self):
        dirs = {"segments": "/tmp"}
        config = dict(dictation.ENGLISH_CONFIG)
        first = dictation._contextual_segment_path(
            dirs, "eng", "20260705", 1, "Number one. apple.", config
        )
        config["context_prompt_version"] = "classroom-dictation-v-next"
        second = dictation._contextual_segment_path(
            dirs, "eng", "20260705", 1, "Number one. apple.", config
        )
        self.assertNotEqual(first, second)


if __name__ == "__main__":
    unittest.main()
