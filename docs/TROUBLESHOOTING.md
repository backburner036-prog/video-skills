# Troubleshooting — video-skills

38 skill video buat Muse: bikin, bedah jadi prompt, edit, Shorts/viral, animasi, ffmpeg

## First checks

- Confirm you are on the default branch (`main`) and have the latest changes.
- Read the README setup section end to end before changing code; most failures are a skipped setup step.
- Never paste secrets, tokens, private keys, or `.env` contents into an issue, log, or chat. Redact them first.

## Stack notes

- Python — use a fresh virtual environment and the Python version named in CI/README.
- Static HTML — serve the folder over HTTP instead of opening files directly, so relative assets and fetch calls behave as in production.

## Reproduce CI locally

CI in this repository runs:

```bash
python3 tests/smoke.py
```

If a check fails locally and in CI with the same output, fix that first. If it only fails in CI, compare versions (runtime, OS, dependency lockfile) between your machine and the workflow file under `.github/workflows/`.

## Repository layout

- `.github`
- `AGENTS.md`
- `CHANGELOG.md`
- `CODE_OF_CONDUCT.md`
- `CONTRIBUTING.md`
- `FAQ.md`
- `README.md`
- `SECURITY.md`
- `auto-editor`
- `auto-editor-effects`
- `auto-editor-export`
- `auto-editor-transcribe`
- `auto-editor-transitions`
- `belajar-video-shorts`
- `clipper-distribusi`
- `clipwise`
- `docs`
- `ffmpeg-detect`
- `ffmpeg-quality`
- `ffmpeg-shorts`
- `ffmpeg-skill`
- `godot-animation`
- `heygen`
- `muse-animated-short-film`
- `muse-video-prompt-skill`

## Still stuck?

Open an issue with: what you ran, what you expected, the exact error output (secrets redacted), and your OS/runtime versions. Small, reproducible reports get fixed fastest.

## Documentation

- [README](../README.md)
- [Development](DEVELOPMENT.md)
- [Architecture](ARCHITECTURE.md)
- [FAQ](../FAQ.md)
- [Agent guide](../AGENTS.md)
- [Changelog](../CHANGELOG.md)
