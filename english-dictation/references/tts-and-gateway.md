# TTS and Gateway Notes

Use the shared CLI:

```bash
python3 ../shared/dictation/scripts/pregenerate_dictation.py generate \
  --words '["apple","go away"]' \
  --language english
```

The command prints audio file paths on stdout. Progress logs go to stderr.

The default `fragments` mode uses TTS 1.0 and produces one final audio file. It synthesizes the opening, item numbers, and closing at normal speed. It synthesizes each target word or phrase slowly as one paired utterance, for example `apple. apple.`, then inserts fixed silence and concatenates the fragments.

Trim only the leading and trailing silence from each generated fragment, preserving the natural pause inside the paired target. Then insert exactly 1.75 seconds of silence after each target pair. Item prompts use normal speed (`0`); paired targets use slow speed (`-30`).

Use `--generation-mode contextual-segment` to fall back to TTS 2.0 whole-segment generation. Its `context_texts` timing is a soft instruction and does not guarantee the requested pause duration.

Gateway sessions may not show approval UI for dynamic code execution, so use the CLI instead of `execute_code` for audio generation.

English multi-word phrases remain intact inside the full spelling-dictation context, which discourages letter-by-letter reading.

Avoid sending too many audio messages in a burst. If users report missing audio, regenerate with more words per segment to reduce the number of messages.

Use `MEDIA:/absolute/path/to/audio.mp3` and verify the file exists before sending.
