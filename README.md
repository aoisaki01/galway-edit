# Galway Edit

Headless documentary & editorial talking-head video editing skill for coding agents (Antigravity, Codex, Claude Code). Supports **two 100% non-GUI production paths**:

1. **Fast Python + FFmpeg renderer** — 17 visual presets, stereo score, timed SFX, and automated visual/audio auditing with zero After Effects installation required.
2. **Native Headless Adobe After Effects 2024 workflow** — builds editable `.aep` projects via `AfterFX.com -noui -r`, renders fast via `aerender.exe` Multi-Frame Rendering + GPU NVENC (`<20 MB` 1080p MP4 in ~4 minutes), and enforces verified visual craft: warm tungsten color grading, true on-2s `15 fps` kinetic text over smooth `29.97 fps` video, physical 3D RGB LCD monitor precomps, minimalist archival graph-paper vector explainers, and speech-ducked BGM + curated vintage foley.

## Install

Install Python 3.12 and make `ffmpeg` and `ffprobe` available on your `PATH`. On Windows (PowerShell):

```powershell
$skill = Join-Path $HOME ".gemini/config/skills/galway-edit"
$venv  = Join-Path $HOME ".codex/venvs/galway-edit"
git clone https://github.com/aoisaki01/galway-edit.git $skill
py -3.12 -m venv $venv
& "$venv/Scripts/python.exe" -m pip install -r "$skill/scripts/requirements.txt"
```

> For Codex installations, clone into `$HOME/.codex/skills/galway-edit` instead.

## Quick usage

### 1. Python / FFmpeg headless mode
```powershell
& "$venv/Scripts/python.exe" "$skill/scripts/render.py" source.mp4 edit.json draft.mp4 --width 960
& "$venv/Scripts/python.exe" "$skill/scripts/audit.py" source.mp4 edit.json draft.mp4 review-draft
& "$venv/Scripts/python.exe" "$skill/scripts/render.py" source.mp4 edit.json final.mp4
```

### 2. Helper tools for AE headless & editorial production
- **Generate archival graph paper & physical RGB LCD subpixel mask:**
  ```powershell
  & "$venv/Scripts/python.exe" "$skill/scripts/generate_assets.py" ./ae_native
  ```
- **Mix speech-ducked BGM + curated vintage foley bed:**
  ```powershell
  & "$venv/Scripts/python.exe" "$skill/scripts/mix_audio_bed.py" source.mp4 edit.json ./sfx ./ae_native/bed_clean.wav --bgm ./sfx/bgm-default.wav --voice-boost-db 8
  ```
- **Verify rendered MP4 (ffprobe, loudness, contact sheet, 15fps vs 30fps cadence):**
  ```powershell
  & "$venv/Scripts/python.exe" "$skill/scripts/verify_render.py" final.mp4 --sheet qa_final.png
  ```
- **Build minimal white `9:16` After/Before comparison reel (optional corner watermark):**
  ```powershell
  & "$venv/Scripts/python.exe" "$skill/scripts/make_before_after.py" source.mp4 final.mp4 comparison_9x16.mp4 --credit "Gemini Hidrogen (Extra High)" --watermark "ixtaworks"
  ```

## Docs & references
- [SKILL.md](SKILL.md) — main agent workflow & decision router
- [references/ae-headless-workflow.md](references/ae-headless-workflow.md) — verified AE 2024 headless CLI flags, effect matchNames, 15fps expression trick, 3D camera rules, and MFR + NVENC rendering
- [references/editorial-craft.md](references/editorial-craft.md) — warm color grading, pure-vertical kinetic text rules, modern RC scene archetypes, audio curation, and anti-slop standards
- [references/presets.md](references/presets.md) — JSON timeline presets for the Python renderer
