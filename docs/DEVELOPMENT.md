# Development — video-skills

38 skill video buat Muse: bikin, bedah jadi prompt, edit, Shorts/viral, animasi, ffmpeg

## Repository layout

Top-level entries in this repository:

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
- `muse-video-skill`
- `openshorts`
- `pixijs-rendering`
- `podcast-editing`
- `remotion-render`

## Stack

- Python sources present
- Static HTML entry point present

## Checks

CI runs the following commands (taken from the workflow files in this repo):

```bash
python3 tests/smoke.py
```

Run the same checks locally before pushing. A pull request should only be merged when CI is green.

## Documentation

- [README](../README.md)
- [Architecture](ARCHITECTURE.md)
- [FAQ](../FAQ.md)
- [Agent guide](../AGENTS.md)
- [Changelog](../CHANGELOG.md)

## Safety

- Never commit secrets, tokens, private keys, or `.env` files.
- Keep changes small and describe how they were verified in the pull request.
