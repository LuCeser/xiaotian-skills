---
name: chinese-dictation
description: Chinese textbook word dictation workflow using the shared dictation FSRS database and TTS audio generator. Use when the user asks for Chinese dictation, textbook word entry, full lesson word dictation, cross-lesson sampling, grading handwritten Chinese words, or checking Chinese vocabulary progress.
---

# Chinese Dictation

Use the shared dictation tools from the sibling `shared/dictation/scripts/` directory.

```bash
python3 ../shared/dictation/scripts/vocab_manager.py stats --category chinese
```

Runtime data and credentials must come from environment variables or a local `.env`; never hard-code them in this skill.

## Decision Flow

1. Read the configured Chinese profile file if `DICTATION_CHINESE_PROFILE` is set.
2. Determine whether the user wants due review, a full lesson, or cross-lesson sampling.
3. For full lessons, validate the word count before generating audio.
4. Generate TTS 1.0 split-and-concatenated audio with `pregenerate_dictation.py generate`.
5. Grade handwriting conservatively, then ask the caregiver to confirm uncertain or suspicious items before submitting review.
6. Submit one `review` covering the full session.

## Review Modes

| Mode | User wording | Command |
|---|---|---|
| Due review | "默写一下", "听写", "复习" | `due --limit N --category chinese` |
| Full lesson | "完整词语", "全部词语", "第X课所有词", "课本上的词" | `list --category chinese --unit "L..."` |
| Cross-lesson sample | "从第X课到第Y课抽N个", "这几课随机抽N个" | List each lesson, shuffle, take N |

Default batch size is 15 words unless the user or profile says otherwise. Generate one final audio file for the complete requested batch; the generator supports up to 30 words per call.

## Due Review

```bash
python3 ../shared/dictation/scripts/vocab_manager.py due --limit 15 --category chinese
```

With a lesson range:

```bash
python3 ../shared/dictation/scripts/vocab_manager.py due --limit 15 --category chinese --units "L10纸的发明,L11赵州桥"
```

Use the exact unit names from the database or profile mapping. Do not use vague names such as `L10` if the database uses `L10课名`.

## Full Lesson Dictation

Use `list --unit`; do not use `due`.

```bash
python3 ../shared/dictation/scripts/vocab_manager.py list --category chinese --unit "L16课名"
```

After listing, report the word count and ask for confirmation if the count looks wrong. Common reconciliation cases:

- Extra words in the database: dry-run the deletion list and ask for confirmation before deleting.
- Missing textbook words: add them to the requested unit.
- Same word appears in multiple lessons: include it in the dictation list if the requested textbook lesson includes it, even if the database stores the word under another unit.
- Similar character mismatch: ask which form is correct before changing the database.

If a lesson or combined lesson list exceeds 30 words, split audio generation into batches of 30 or fewer.

## Cross-Lesson Sampling

When the user gives several lessons plus a total target smaller than the full list, list all requested lessons, combine the words, shuffle, and take the requested count. This is not `due` and not one full lesson. After grading, review results still update FSRS normally.

## Audio Generation

```bash
python3 ../shared/dictation/scripts/pregenerate_dictation.py generate \
  --words '["乌黑","活泼","春日","轻风","洒落"]' \
  --language chinese
```

The command prints absolute audio paths on stdout, one per line. Send each generated file as:

```text
MEDIA:/absolute/path/to/audio.mp3
```

Use terminal/CLI generation in gateway channels; avoid dynamic `execute_code` for audio generation.

For TTS details and gateway pitfalls, read `references/tts-and-gateway.md`.

The default `fragments` mode uses TTS 1.0. Generate the opening, item numbers, and closing at normal speed; generate each target as one slow paired utterance such as `乌黑。乌黑。`; insert deterministic silence; then concatenate everything into one final file. Use `--generation-mode contextual-segment` only to fall back to the softer TTS 2.0 whole-context behavior.

## Grading Handwritten Chinese

AI visual recognition of handwritten Chinese has a high error rate. Use it as an assistant, not as the final judge. Read `references/handwriting-recognition.md` before grading photos.

Default collaboration workflow:

1. Identify all visible answers from the photo.
2. Mark uncertain or suspicious characters as "needs caregiver confirmation".
3. Ask the caregiver to confirm uncertain items on the original paper.
4. Submit FSRS review only after confirmation.

Rating map:

- `good`: word is correct.
- `hard`: minor handwriting/readability issue but the intended word is likely correct.
- `again`: wrong character, blank, missing word, or caregiver confirms it is wrong.

If the caregiver says a word is wrong, accept that judgment; do not require a detailed description of the wrong character.

For 10 or more words, submit review via file:

```bash
python3 ../shared/dictation/scripts/vocab_manager.py review --category chinese --file /tmp/review.json
```

Before submitting review, count JSON keys and compare with the session word count.

## Adding Textbook Words

Ask for the total textbook word count if the user has not provided it. Repeat the list and count back for confirmation before adding.

```bash
python3 ../shared/dictation/scripts/vocab_manager.py add \
  --unit "L2课名" \
  --category chinese \
  --words '{"乌黑":"","活泼":"","春日":""}'
```

After adding, list the unit and compare with the confirmed count.

To correct a wrong stored word, delete the wrong word with confirmation and add the corrected word. Do not leave duplicate variants unless both are valid textbook words.
