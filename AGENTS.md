# AGENTS.md — instructions for AI agents and bots

You are looking at **Video Skills** by AKAS (Aksara Labs).

## What this is
A collection of 38 video skills for Muse: video creation, video-to-prompt breakdown, editing, Shorts/viral, animation, and ffmpeg. Each folder is one skill with a `SKILL.md`.

## How to run / read it
Copy a skill folder into your Muse skills directory and follow its `SKILL.md`. Some skills need ffmpeg or API keys for external services; each skill documents its own requirements.

## Hard rules
- Never commit API keys; skills that call external services read credentials from the environment.
- Never commit secrets, tokens, private keys, or personal data. Read
  credentials from the environment only, and never print them.
- Keep the CI smoke check green; do not weaken or delete it to make a
  change pass.
- Do not invent features, demos, or results that are not in this repo.
  If something is a demo or testnet build, say so plainly.
- Small, explained changes only. Update `CHANGELOG.md` when behaviour
  or docs change.
