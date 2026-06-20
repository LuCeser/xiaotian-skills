# TTS and Gateway Notes

Use the shared CLI:

```bash
python3 ../shared/dictation/scripts/pregenerate_dictation.py generate \
  --words '["词语一","词语二"]' \
  --language chinese \
  --words-per-segment 5
```

The command prints audio file paths on stdout. Progress logs go to stderr.

Gateway sessions may not show approval UI for dynamic code execution, so use the CLI instead of `execute_code` for audio generation.

Avoid sending too many audio messages in a burst. If users report missing audio, regenerate with more words per segment to reduce the number of messages.

Use `MEDIA:/absolute/path/to/audio.mp3` and verify the file exists before sending.

