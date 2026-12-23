---
name: galway-edit
description: >-
  Edit and render narrated 16:9 talking-head, documentary, or explainer videos headlessly (no GUI), either via Python/FFmpeg or native Adobe After Effects 2024 (.aep + aerender MFR + GPU NVENC). Use for editorial docuvlog edits, Raymond Chin / Galway style cuts, 15fps kinetic typography over 30fps warm-graded footage, physical 3D RGB monitors, minimalist graph-paper vector explainers, and clean Before/After reels.
---

# Galway Edit

Deliver a finished 1080p MP4 without opening After Effects GUI. Preserve the source video, spoken language, full narration, natural pauses, and ending unless the brief asks for cuts. Derive every headline, icon, chart, and timecode from the actual recording.

## Choose the production engine

1. **Fast Python + FFmpeg mode** (default when no `.aep` is requested): build `edit.json` from [the preset guide](references/presets.md) and render with `scripts/render.py`.
2. **Native Headless After Effects 2024 mode** (when the user requests After Effects, an editable `.aep`, true 3D camera + shallow DOF, physical RGB LCD monitor precomps, or `ae-turbo-render`): follow [the AE 2024 headless workflow](references/ae-headless-workflow.md).

Load [the editorial craft & visual standards](references/editorial-craft.md) before designing scenes, typography, color grading, or audio mixes.

## Workflow

### 1. Study the source and lock the timeline
- Probe resolution, frame rate, duration, and audio RMS/peak with `ffprobe` and `ffmpeg volumedetect`.
- Obtain word-level timestamps (e.g., local Whisper JSON) and verify names, phrasing, and pauses against the real audio.
- Map each beat to one clear, bespoke visual metaphor (talking-head typography, editorial question turn, archival newspaper clipping, topic-matched 3D screen surface, kinetic graph-paper diagram, climax payoff). Keep **one cohesive visual DNA** across videos, but never recycle identical scene templates verbatim. Leave ordinary dialogue clean so emphasis lands.
- Save the timeline plan (`edit.json`) and source attribution inside the project directory for targeted revisions.

### 2. Build assets and audio bed
- Generate reusable high-resolution editorial plates (`rc_graph_paper.png`, `lcd_rgb_triad_1920x1080.png`) with `scripts/generate_assets.py`.
- Mix speech-ducked BGM and curated vintage foley into a 48 kHz stereo bed with `scripts/mix_audio_bed.py`, or configure `"audio"` in `edit.json`. Keep active dialogue clearly leading (~11–13 dB above BGM during speech; target final mix around −20 to −16 LUFS and true peak below −1.0 dBTP).

### 3. Build, slice-QA, and render
- **Python mode:**
  ```sh
  python scripts/render.py source.mp4 edit.json draft.mp4 --width 960
  python scripts/audit.py source.mp4 edit.json draft.mp4 review-draft
  python scripts/render.py source.mp4 edit.json final.mp4
  ```
- **Native AE 2024 headless mode:** write a BOM-less ES3 ExtendScript builder, generate `.aep` via `AfterFX.com -noui -r <script.jsx>`, render **short 45–100 frame QA slices** of complex scenes first (`~17–25s` each), visually inspect contact strips, fix every framing/cadence/effect issue, and only then run the full 1080p render (`aerender.exe -mfr ON 100` + GPU `h264_nvenc`, capped `<20 MB` when sharing online).

### 4. Verify decoded output before delivery
Run `scripts/verify_render.py` and visually inspect actual decoded frames (never trust logs alone):
- Check multi-frame motion strips mid-transition (not only settled frames) for clipping, overlap, haloing, or detached overlays.
- When mixing `15 fps` kinetic text over smooth `29.97/30 fps` footage, verify empirically that the text region steps on-2s while the speaker region updates every frame.
- Confirm `ffprobe` stream specs (`1920x1080`, constant CFR matching source, `AAC 48 kHz stereo`), file size budget, and `volumedetect` peak below `-1.0 dB`.
- If a Before/After showcase or discreet studio corner watermark is requested, render the minimal `9:16` white comparison with `scripts/make_before_after.py`.
