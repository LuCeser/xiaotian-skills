# TTS and Gateway Notes

Use the shared CLI:

```bash
python3 ../shared/dictation/scripts/pregenerate_dictation.py generate \
  --words '["apple","go away"]' \
  --language english \
  --words-per-segment 10
```

The command prints audio file paths on stdout. Progress logs go to stderr.

Gateway sessions may not show approval UI for dynamic code execution, so use the CLI instead of `execute_code` for audio generation.

English multi-word phrases can be misread by some TTS voices as letter-by-letter spelling. The generator keeps the original phrase as the cache key but may internally add punctuation to encourage natural phrase reading.

Avoid sending too many audio messages in a burst. If users report missing audio, regenerate with more words per segment to reduce the number of messages.

Use `MEDIA:/absolute/path/to/audio.mp3` and verify the file exists before sending.

