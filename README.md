# Galway Edit

A Codex skill for editing narrated 16:9 videos with Python and FFmpeg. It includes 17 visual presets, a generated stereo score, timed sound effects and an export checker. Rendering runs without an After Effects installation or GUI.

## Install for Codex

Install Python 3.12 and make `ffmpeg` and `ffprobe` available on your PATH. On Windows, run these commands in PowerShell for a fresh installation.

```powershell
$skill = Join-Path $HOME ".codex/skills/galway-edit"
$venv = Join-Path $HOME ".codex/venvs/galway-edit"
git clone https://github.com/aoisaki01/galway-edit.git $skill
py -3.12 -m venv $venv
& "$venv/Scripts/python.exe" -m pip install -r "$skill/scripts/requirements.txt"
```

If you already have a copy, keep any local changes before updating it. The skill uses locally installed fonts with fallbacks defined in [galway.json](assets/galway.json).

Start a new Codex chat and attach a video or provide its local path.

> Use $galway-edit to edit this interview. Preserve the narration, time the titles to the speaker, and render a 1080p MP4. Save the edit plan for revisions.

## Render a plan directly

The renderer reads a JSON timeline. Adapt the [17-second example](assets/example.json) to the timing and language of your source. Put the plan and any local cutaways in your project directory. From that directory, use the PowerShell variables above to render and inspect a draft.

```powershell
& "$venv/Scripts/python.exe" "$skill/scripts/render.py" source.mp4 edit.json draft.mp4 --width 960
& "$venv/Scripts/python.exe" "$skill/scripts/audit.py" source.mp4 edit.json draft.mp4 review-draft
& "$venv/Scripts/python.exe" "$skill/scripts/render.py" source.mp4 edit.json final.mp4
```

Use fresh output names and a constant-frame-rate, square-pixel 16:9 source. The final render defaults to 1920 × 1080. Supply your own media and any geographic data required for locator scenes.

See the [preset guide](references/presets.md) for timing, cutaways and sound controls, or read the [editing workflow](SKILL.md).
