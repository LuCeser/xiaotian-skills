# xiaotian-skills

Version-managed Hermes skills for learning workflows.

## Skills

| Skill | Purpose |
|---|---|
| [english-dictation](./english-dictation/) | English spelling dictation, FSRS review, audio generation, grading, and progress queries |
| [chinese-dictation](./chinese-dictation/) | Chinese textbook word dictation, full-lesson review, cross-lesson sampling, handwriting grading, and progress queries |
| [math-checking](./math-checking/) | Primary-school math homework checking, calculation verification, visual-recognition safeguards, and P1-P8 error attribution |

Shared dictation scripts live in [shared/dictation](./shared/dictation/). Runtime databases, caches, audio files, `.env` files, and real credentials are intentionally excluded from version control.

## Hermes Loading

Configure the Hermes profile to load this repository as an external skills directory:

```yaml
skills:
  external_dirs:
    - /path/to/xiaotian-skills
```

After changing the config, run `/reload-skills` in Hermes or restart the session.

Local profile skills with the same `name` take precedence over external skills. Archive or remove old local copies under the Hermes profile before relying on this repository as the source of truth.

## Safety Rules

Do not commit:

- `.env` files or real API credentials
- FSRS databases, SQLite files, caches, generated audio, or logs
- student names, school/class details, contact details, or private learning records
- profile-specific session files or gateway logs

Use placeholders and environment variables in committed docs and scripts.
