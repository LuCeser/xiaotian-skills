---
name: english-dictation
description: English spelling dictation and review workflow using the shared dictation FSRS database and TTS audio generator. Use when the user asks for English dictation, spelling practice, word review, adding English words, generating dictation audio, grading spelling results, or checking English vocabulary progress.
---

# English Dictation

Use the shared dictation tools from the sibling `shared/dictation/scripts/` directory. Resolve the path from this skill directory, or use an absolute path if the runtime exposes one.

```bash
python3 ../shared/dictation/scripts/vocab_manager.py stats --category english
```

Runtime data and credentials must come from environment variables or a local `.env`; never hard-code them in this skill. Use `DICTATION_DB_PATH` for the FSRS database and `DICTATION_ENV_FILE` for local TTS credentials.

## Decision Flow

1. Read the configured English profile file if `DICTATION_ENGLISH_PROFILE` is set.
2. If the profile says the current unit range is uncertain and the user did not specify a range, ask the caregiver to confirm the allowed unit range before calling `due`.
3. Use `due` for normal review. Use `list --unit` only when the user explicitly requests a full unit.
4. Generate TTS 1.0 split-and-concatenated audio with `pregenerate_dictation.py generate`.
5. Wait for all student results for the current session, then submit one `review`.
6. Answer with a concise summary of correct words and words needing review.

## Review Modes

| Mode | User wording | Command |
|---|---|---|
| Due review | "dictation", "review", "spelling practice" | `due --limit N --category english` |
| Full unit | "all words", "full unit", "Unit X words" | `list --category english --unit "..."` |
| Range-limited due review | User gives a learned unit boundary | `due --limit N --category english --units "..."` |

Default batch size is 15 words unless the user or profile says otherwise. Generate one final audio file for the complete requested batch; the generator supports up to 30 words per call.

## Taking Words

Use FSRS `due` as the source of truth for normal review.

```bash
python3 ../shared/dictation/scripts/vocab_manager.py due --limit 15 --category english
```

If a unit range is required:

```bash
python3 ../shared/dictation/scripts/vocab_manager.py due --limit 15 --category english --units "M3U1,M3U2"
```

Rules:

- Do not randomly choose words for normal review.
- Do not reuse old audio manifests as word lists.
- Use `--peek` only for inspection; it does not fetch-lock words.
- If `due` returns fewer than requested, use what is available.
- If `due` returns no words, tell the user all due English words are complete.

## Audio Generation

Use the CLI subcommand, not dynamic Python execution.

```bash
python3 ../shared/dictation/scripts/pregenerate_dictation.py generate \
  --words '["apple","go away","children"]' \
  --language english
```

The `--words` argument accepts either a string array or objects with a `word` field. The command prints absolute audio paths on stdout, one per line. Send each generated file as:

```text
MEDIA:/absolute/path/to/audio.mp3
```

When using gateway channels, avoid `execute_code` for audio generation because approval UI may not be visible to the user. Use the CLI command above.

For TTS details and gateway pitfalls, read `references/tts-and-gateway.md`.

The default `fragments` mode uses TTS 1.0. Generate the opening, item numbers, and closing at normal speed; generate each target as one slow paired utterance such as `apple. apple.`; insert deterministic silence; then concatenate everything into one final file. Use `--generation-mode contextual-segment` only to fall back to the softer TTS 2.0 whole-context behavior.

## Grading

Wait until the user reports all answers for the current session. If the user requests 15 words, then another 15, and finally reports 30 results, submit one review covering all 30 words.

Rating map:

- `good`: exact spelling is correct.
- `hard`: one minor spelling issue, capitalization issue, or small typo.
- `again`: many spelling mistakes, blank answer, or clearly not remembered.

For 10 or more words, write the review JSON to a temporary file and use `--file`; long JSON command lines can trigger approval friction in gateway sessions.

```bash
python3 ../shared/dictation/scripts/vocab_manager.py review --category english --file /tmp/review.json
```

Before submitting review, count JSON keys and compare with the session word count. If the `updated` result count is smaller than expected, find and submit the missing words.

## Adding Words

```bash
python3 ../shared/dictation/scripts/vocab_manager.py add \
  --category english \
  --unit "Unit 3" \
  --words '{"apple":"苹果","banana":"香蕉"}'
```

For bulk input, use `--file` instead of large inline JSON.

## Progress Queries

Use live FSRS data before answering progress questions.

```bash
python3 ../shared/dictation/scripts/vocab_manager.py stats --category english
python3 ../shared/dictation/scripts/vocab_manager.py export --category english
```

Treat profile files as supplemental notes; update them if they conflict with live FSRS data and the environment allows edits.
