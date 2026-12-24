---
name: galway-edit
description: >-
  Edit and render narrated 16:9 talking-head, documentary, or explainer videos headlessly (no GUI), either via Python/FFmpeg or native Adobe After Effects 2024 (.aep + aerender MFR + GPU NVENC). Use for editorial docuvlog edits, Raymond Chin / Galway style cuts, on-2s kinetic typography (12/15fps) over smooth warm-graded footage, real web-article 3D shallow-DOF Stabilo focus shots, physical 3D RGB monitors, minimalist graph-paper vector diagrams, and clean Before/After reels.
---

# Galway Edit

Deliver a finished, studio-grade 1080p MP4 (`< 20 MB`) without opening After Effects GUI. Preserve the source video, spoken language, natural pauses, and human reactions. Derive every headline, chart, web quote, and timecode strictly from the actual recording.

## Mandatory Reading Before Designing or Coding

Load these references in order so colors, speed graphs, ideation, and AE headless calls are 100% deterministic (never guess easing curves, hex colors, or AE matchNames):
1. **[Scene Director Playbook](references/scene-director-playbook.md)** — exact hex color palette, **Zero-Badge Dark Aesthetic**, exact `KeyframeEase` speed-graph dictionary, spoken-beat → visual-archetype ideation matrix, anti-boredom pacing law (`<= 4–6s`), **Real Web Article + 3D Optical Blur + DOM Stabilo** blueprint, and the 10-point fail-safe gate.
2. **[Editorial Craft & Anti-Slop Standards](references/editorial-craft.md)** — warm tungsten grading, pure vertical on-2s kinetic text, bespoke visual variety, curated vintage foley, and double-BGM prevention.
3. **Production Engine Reference:**
   - **Native Headless AE 2024 mode** (default when After Effects, `.aep`, true 3D camera + shallow DOF, real web-article Stabilo blur, or `ae-turbo-render` is requested): load **[AE 2024 Headless Workflow](references/ae-headless-workflow.md)**.
   - **Fast Python + FFmpeg mode** (when no `.aep` is requested): load **[Preset Guide](references/presets.md)** and render with `scripts/render.py`.

## Workflow

### 1. Study the source, detect cuts & lock CFR timeline
- Download cleanly with HLS H.264 + AAC (`270+140` / `m3u8_native`) and CFR-lock `source.mp4` (`-ss` + `fps=<FPS>,setpts=PTS-STARTPTS` + `asetpts=PTS-STARTPTS`).
- Probe resolution, exact CFR frame rate (`24/1`, `25/1`, or `30/1`), duration, and audio RMS/peak + 10th-percentile noise floor (`p10`).
- Detect original camera cuts (`ffmpeg -v info -i source.mp4 -vf "select='gt(scene,0.18)',showinfo"`) so genuine reaction shots and wide 2-shots become clean breathing cutaways.
- Obtain word-level timestamps (local Whisper JSON) and verify exact phrasing before writing any headline or SFX timestamp.

### 2. Design bespoke scenes & capture real assets
- Map spoken beats using the **Ideation Matrix** in `references/scene-director-playbook.md`: pick **2–3 distinct visual metaphors** matching the argument (Proportional Horizontal Bar Ledger, Real Web Article + 3D Optical Blur + DOM Stabilo, Closed-Loop Circuit, 2x2 Matrix, Zero-Badge 3D RGB LCD Monitor, Zero-Badge Warm Obsidian Verdict Card). Never clone a template from a previous video and never hold a static graphic `> 6s`.
- Whenever the speaker cites a real brand, case study, news event, or quote, capture a clean `2560x1440` Retina screenshot + exact DOM Stabilo pixel boxes with:
  ```sh
  python scripts/capture_web_article.py <url> --out-img web_plate.png --out-boxes boxes.json \
    --scroll-to-text "<anchor>" --phrases "<phrase 1>" "<phrase 2>"
  ```
  Always visually inspect captured PNGs via `read_file` before wiring into AE.
- Generate reusable editorial plates (`rc_graph_paper.png`, `lcd_rgb_triad_1920x1080.png`) with `scripts/generate_assets.py`.

### 3. Mix audio bed cleanly (zero double-BGM!)
- Check `source.mp4` noise floor `p10`:
  - **`p10 > -38 dBFS`** → source already has baked-in BGM! Run `scripts/mix_audio_bed.py ... --no-bgm` (curated vintage foley ONLY).
  - **`p10 <= -42 dBFS`** → dry studio/podcast voice! Run `scripts/mix_audio_bed.py ... --bgm bgm-default.wav --voice-boost-db <dB>`.
- Save `edit.json` (source URL + exact timestamp + SFX cues) inside the project folder.

### 4. Build, 2-frame QA, render & lock broadcast peak
- **Native AE 2024 mode:**
  1. Write BOM-less pure-ASCII ES3 JSX (`charCodeAt <= 127` + `new Function(src)` check), reusing `app.project` (never `app.project.close()`/`app.newProject()`, never `ADBE Lumetri`).
  2. Build `.aep` via `AfterFX.com -noui -r <script.jsx>`.
  3. Visually QA **every scene** via `ae_render_stills` (**max 2 frames per batch**, `~13s`/batch) and inspect every PNG with `read_file` before full render.
  4. Render full comp via `aerender.exe -mfr ON 100` (`workers: 1`) + GPU `h264_nvenc` (`maxSizeMb: 19`).
  5. Lock broadcast peak (`<= -1.0 dB`) with zero video re-encode:
     ```sh
     ffmpeg -y -i master.mp4 -c:v copy -af "alimiter=limit=0.82:level=disabled:attack=0.5:release=50" \
       -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart tmp.mp4
     ```
- **Python mode:**
  ```sh
  python scripts/render.py source.mp4 edit.json draft.mp4 --width 960
  python scripts/audit.py source.mp4 edit.json draft.mp4 review-draft
  python scripts/render.py source.mp4 edit.json final.mp4
  ```

### 5. Verify decoded output before delivery
Run `scripts/verify_render.py` on the final MP4 (including mid-transition motion frames) and visually inspect `qa_final_master.png` via `read_file`:
- Confirm all 10 points of the **Fail-Safe Gate** in `references/scene-director-playbook.md` pass (`1920x1080` CFR, `< 20 MB`, `mean_volume` `-21` to `-16 dB`, `max_volume <= -1.0 dB`, zero dark-screen badges, crisp on-2s cadence, clean Stabilo alignment).
- If a Before/After showcase is requested, render the minimal `9:16` white comparison with `scripts/make_before_after.py`.
