# Architecture — video-skills

**Docs:** [FAQ](FAQ.md) · [AGENTS.md](AGENTS.md) · [CHANGELOG](CHANGELOG.md)

## Layout

Top-level entries: `.github`, `AGENTS.md`, `CHANGELOG.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `FAQ.md`, `README.md`, `SECURITY.md`, `auto-editor`, `auto-editor-effects`, `auto-editor-export`, `auto-editor-transcribe`, `auto-editor-transitions`, `belajar-video-shorts`, `clipper-distribusi`, `clipwise`, `ffmpeg-detect`, `ffmpeg-quality`, `ffmpeg-shorts`, `ffmpeg-skill`, `godot-animation`, `heygen`, `muse-animated-short-film`, `muse-video-prompt-skill`, `muse-video-skill`, `openshorts`, `pixijs-rendering`, `podcast-editing`, `remotion-render`, `short-taker`, `short-video-distribution`, `technical-editing`, `threejs-animation`, `video-captions`, `video-edit-teks`, `video-editing`, `video-generation`, `video-hooks`, `video-lirik-code`, `video-qc`, `video-stabilization`, `video-thumbnails`, `video-to-prompt`, `viral-short-form-ideas`, `viral-youtube-shorts`, `visual-edit-precision`.

Key files:

- `AGENTS.md`
- `CHANGELOG.md`
- `CODE_OF_CONDUCT.md`
- `CONTRIBUTING.md`
- `FAQ.md`
- `README.md`
- `SECURITY.md`
- `auto-editor-effects/SKILL.md`
- `auto-editor-export/SKILL.md`
- `auto-editor-transcribe/SKILL.md`
- `auto-editor-transitions/SKILL.md`
- `auto-editor/SKILL.md`
- `belajar-video-shorts/SKILL.md`
- `clipper-distribusi/SKILL.md`
- `clipwise/SKILL.md`
- `clipwise/references/viral-rubric.md`
- `clipwise/scripts/_common.py`
- `clipwise/scripts/fetch.py`
- `clipwise/scripts/look.py`
- `clipwise/scripts/render.py`
- `clipwise/scripts/run.py`
- `clipwise/scripts/sfx.py`
- `clipwise/scripts/transcribe.py`
- `ffmpeg-detect/SKILL.md`
- `ffmpeg-quality/SKILL.md`

## Notes for contributors

- Keep changes small and covered by the existing CI smoke/test workflow.
- Never commit secrets, tokens, or personal data; use environment variables.
- Update `CHANGELOG.md` and the README Docs links when behaviour or layout changes.
- See `AGENTS.md` for agent-specific guardrails and `FAQ.md` for common questions.
