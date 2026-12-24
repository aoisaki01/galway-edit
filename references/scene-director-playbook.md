# Scene Director Playbook (Exact Colors, Speed Graphs, Ideas & 3D Web Stabilo)

This playbook translates senior motion-design judgment into **exact numbers, copy-paste formulas, and binary rules** so any agent executes at consistent studio quality without drifting into generic AI templates or stiff motion.

Follow every table and guardrail literally unless the user explicitly overrides it.

---

## 1. Locked Color System & Polarity Rules

Never invent random accent colors (no neon cyan, purple, teal, or gradient blobs). Every video uses **one cohesive editorial palette** across four surface types:

### A. Archival Cream Paper Surfaces (Diagrams, Proportional Ledgers, Circuits)
| Role | Exact Hex | AE RGB / Usage |
|---|---|---|
| Paper Canvas | `#F3EFE6` | Base solid under `rc_graph_paper.png` (`Multiply`, `52%` opacity) |
| Recessed Track / Card Fill | `#EAE3D5` | Bar tracks or diagram boxes with `2px` `#261414` stroke |
| Primary Espresso Ink | `#261414` | Headlines, borders, compact comparison bars |
| Secondary Ink / Italic Notes | `#5C4D42` | Subtitles, right-aligned context notes (`Georgia-Italic`) |
| Muted Scale / Hairlines | `#7A6D5E` / `#CFC5B4` | Axis ticks (`CourierNewPS-BoldMT`), dividers (`1.5px`) |
| Crimson Accent | `#D61922` | Primary emphasis bars, kicker tags, verdicts, rough wavy brush strokes |
| Stabilo Highlighter | `#FFF22F` | Left-anchored shape (`Multiply` blend + `ADBE Roughen Edges`) |

### B. Dark Warm Obsidian Surfaces (Verdict Cards, Dark Monitors) — STRICT ZERO-BADGE RULE
> **HARD BAN:** NEVER put solid red pill badges, rounded red header tags, or solid red rectangular footer bars on ANY dark-background scene. Use **pure restrained typography**, thin archival frames, corner L-brackets, hairlines, and rough crimson wavy brush strokes only.

| Role | Exact Hex | Usage |
|---|---|---|
| Obsidian Canvas | `#0E0B09` | Closing verdict / chapter cards (`#0B0908` for 3D monitors) |
| Thin Archival Frame | `#3A312A` | `2px` stroke border (inset `~150px` H, `~165px` V), zero fill |
| Corner L-Brackets | `#9E9180` | `3px` stroke, `36–38px` arm length at all 4 frame corners |
| Corner Metadata (Left / Right) | `#A89E92` / `#D61922` | `CourierNewPS-BoldMT` `23–24px`, tracking `45` (plain text, NO box!) |
| Kicker | `#D8CEC0` | `Pragmatica-Bold` `40px`, tracking `40` |
| Hero Word / Verdict | `#FFFFFF` / `#FFFBF2` | `PragmaticaBlack` `92–114px` + soft `ADBE Glo2` (`thresh 58, rad 30, int 0.36`) |
| Gold Serif Payoff | `#F5D94E` | `Georgia-Italic` `44px` |
| Crimson Wavy Underline | `#D61922` | `8–11px` stroke, `ADBE Roughen Edges` (`3:Border 2.2`, `6:Scale 24`) |

### C. Talking-Head Lower-Third Typography
- Normal words: `#FFFBF2` (`PragmaticaBlack`, `60–88px`, `ADBE Drop Shadow` opacity `225`, dist `6`, soft `16`, `#000000`).
- Highlighted keyword (max 1–2 words per row): `#FFF22F` + `ADBE Glo2` (`thresh 55, rad 22, int 0.48`).
- Backdrop legibility: `bottom_shade.png` at `76–82%` opacity ONLY while talking-head captions are visible (`HOLD` keyframe to `0%` on full-screen graphics).
- Discreet studio watermark (when requested): lowercase `Pragmatica-Bold` `30px` `#FFFDF8` at `74%` opacity, right-aligned at `[W - 54, H - 42]`, `ADBE Drop Shadow` (`195, 2, 8`), ending `0.30s` before final fade-out.

### D. Headless-Safe Warm Tungsten Color Grade (NEVER Use `ADBE Lumetri` in `-noui`!)
`ADBE Lumetri` can abort or crash `AfterFX.com -noui` on restricted GPUs. Always use this 100% headless-safe native stack:

| Effect (Exact MatchName) | Bright Studio Preset | Moody Dark Podcast Preset |
|---|---|---|
| `ADBE Brightness & Contrast 2` | *(omit or `0 / 6`)* | `1:Brightness = 8`, `2:Contrast = 10` |
| `ADBE HUE SATURATION` | `Master Saturation = -10` | `Master Saturation = -6` |
| `ADBE Color Balance 2` | Shadow `+4/+1/-6`, Mid `+10/+4/-11`, High `+14/+6/-13`, Preserve Lum `1` | Shadow `+4/+1/-5`, Mid `+10/+4/-10`, High `+13/+6/-12`, Preserve Lum `1` |
| `ADBE Photo Filter` | Color `#EC8A00`, `3:Density = 15`, `4:Preserve Lum = 1` | Color `#EC8A00`, `3:Density = 14`, `4:Preserve Lum = 1` |

---

## 2. Exact Speed-Graph & Keyframe Dictionary

Never rely on AE's default `33%` Easy Ease — it produces sluggish, amateur curves. Use these exact `KeyframeEase(speed, influence)` recipes:

| Motion Archetype | Exact Ease (`in / out`) | Duration | `motionBlur` | Cadence / Extra Rule |
|---|---|---|---|---|
| **Kinetic Text Pop** (`setExpoOut`) | `k1`: `(0,12) / (0,10)` → `k2`: `(0,94) / (0,14)` | `0.21s` (`24fps`) / `0.19s` (`30fps`) | **`false`** | **Pure vertical `Position` only** (`risePx = 30–46px`). ZERO scale bounce. `posterizeTime(FPS/2); value;` on `Position` & `Opacity`. |
| **Stabilo & Bar Wipe** (`setExpoOut`) | `k1`: `(0,12) / (0,10)` → `k2`: `(0,94) / (0,14)` | `0.55–0.90s` | `true` | Left-anchored `Anchor = [-w/2, 0]`, `Scale [0,100] → [100,100]`. |
| **Crimson Wavy Brush** (`Trim Paths`) | `k1`: `(0,12) / (0,10)` → `k2`: `(0,94) / (0,14)` | `0.30–0.45s` | `false` | 26-step sine arch + `ADBE Roughen Edges (Border 2.2, Scale 24)` + `posterizeTime(FPS/2)`. |
| **Web 3D Living Drift** (Golden Sweet Spot) | `LINEAR` on `Anchor Point`, `Position.Z`, `Focus Distance` | Per beat (`2–3.5s`) | `true` | **ZERO X/Y/Z rotation keyframes!** Gentle `30–42px` rightward reading pan + `~2.5–3%` Z push-in + `1:1` `Focus Distance = 1866 + Z` + `cam.Position` breath `wiggle(0.45, 3.5)`. |
| **Web Vertical Snap Scroll** | `k1: LINEAR`, `k2: (0,14)/(0,14)`, `k3: (0,90–92)/(0,14)`, `k4: LINEAR` | **`0.18–0.24s`** | **`true`** (180° shutter) | Pure vertical `Anchor Point` jump along the tilted webpage plane (keeps new paragraph 100% inside the optical focal plane!). |
| **Light-Leak Sweep** (`setWhipKeys`) | `outInf = 70`, `inInf = 88` | `0.44s` (`-0.16` to `+0.24` around cut) | `true` | Solid `#FF9933` `ADD` + radial `ADBE Ramp` (`#FFFFD8 → #F53810`), peak opacity `62%` right at cut. |
| **Talking-Head Push-In** (`setGlideKeys`) | `48 / 48` | `5–12s` | `true` | Subtle `103% → 109%` anchored strictly on the speaker's eye-line (e.g., `[860, 310]` or `[960, 320]`). |
| **Aperture / Shade Switches** (`setHoldKeys`) | `HOLD` | Instant | — | Zero unwanted fade lag across hard cuts. |

---

## 3. How to Think Like a Director: Clip Selection, Ideation & Anti-Monotony

### Step A — Selecting the Strongest Clip from a Long Podcast/YouTube Video
1. Target **`45–65 seconds`** of continuous, uncut speech (never Frankenstein-splice separate sentences unless explicitly requested).
2. Score candidate segments on 3 mandatory ingredients:
   - **0–3s Contrarian or Concrete Hook** (immediately challenges a common belief, e.g., *"Gue gak suka bikin bisnis customer 1 juta"* or *"Formula paling berbahaya"*).
   - **1–2 Concrete Proof Points** (real brands, numbers, or verifiable case studies: *Bloomberg 325.000 customer*, *Warren Buffett See's Candies $2 → $20*, *150 → 15 karyawan*).
   - **Clean Closing Mic-Drop** (ends on a finished thought with a natural pause so the final verdict card lands cleanly).
3. **Detect real camera cuts BEFORE storyboarding:**
   ```powershell
   ffmpeg -nostdin -v info -i source.mp4 -vf "select='gt(scene,0.18)',showinfo" -f null NUL 2>&1 | Select-String "pts_time"
   ```
   Map every host reaction shot (smiling, nodding) and wide 2-shot. **Always preserve 2–3s of genuine human reactions clean with ZERO graphic clutter**, and use real wide 2-shots as mid-sequence breathing cutaways!

### Step B — Spoken-Beat → Bespoke Visual-Archetype Matrix (Zero Template Repetition!)
Pick **2–3 distinct visual archetypes** per video directly from what the speaker is explaining. **Never repeat the same graphic layout across two consecutive videos:**

| What the Speaker Says | Bespoke Visual Archetype to Build | Surface Polarity |
|---|---|---|
| **Mass Crowd vs Elite Margin** (*"Gak mau 1 juta user vs Bloomberg 325k"*) | **2-Column Broadsheet Density Comparison** — dense `5x12` ink-dot grid inside a SINGLE Shape Layer (slashed in crimson) vs towering vertical crimson profit pillar + yellow Stabilo | Light Archival Cream |
| **Size / Ratio / Asymmetry** (*"Smallest customers vs biggest net profit"*) | **Proportional Horizontal Bar Ledger** — full-width crimson bar stacked above a tiny dark-ink bar + Multiply yellow Stabilo + axis scale ticks | Light Archival Cream |
| **Real-World Proof, Brand Story, Historical Quote, or Revenue Chart** (*"Buffett bought See's Candies / raised prices every year"*) | **Real Web Article Screenshot + 3D Optical Blur + DOM-Measured Stabilo** (or headline → `0.24s` vertical snap onto real growth chart! See §4) | Warm-Tinted Real Newsprint/Web |
| **Vicious Cycle / Repeating Trap** (*"School → Job → Trade Time → Repeat"*) | **4-Node Closed-Loop Circuit Diagram** with directional ink/crimson arrows + Stabilo on the trap node | Light Archival Cream |
| **2-Axis Decision / Hierarchy** (*"Operasional / Volume / Pricing"*) | **Side-by-Side Feathered Right Panel Stack** (`Mask ADD` `#0E0B09` at `x=1130..2040`, `Feather=[250,0]`, `HOLD 94%`) with muted `01/02` and glowing `#FFF22F` `03` hero at `x=1175` | Warm Dark Studio |
| **Formula / Technical / System Metric** (*"Time → Money" / CLI / Terminal*) | **Zero-Badge Physical 3D RGB LCD Monitor** (dark obsidian glass + thin frame + corner L-brackets + RGB subpixel triad, NO red pill badges) | Dark Warm Obsidian |
| **Closing Thesis / Mic-Drop** (*"Pricing Power." / "Formula Lu Salah."*) | **Zero-Badge Warm Obsidian Verdict Card** (`3–4s` max; thin frame + corner brackets + hero + rough crimson wavy brush + gold serif proof line) | Dark Warm Obsidian |

### Step C — The Anti-Boredom Pacing Law (`<= 4–6s` Visual Refresh Rule)
- **NEVER hold a static dark text card or unmoving webpage for > 6 seconds.**
- If a case study lasts `10–14 seconds`, break it into **3 rhythmic beats** (proven on *Pricing Power*):
  1. `3.5s` — Real Web Article #1 (Headline + Hero Photo + 2–3 Stabilo sweeps + `0.18s` vertical snap).
  2. `3.3s` — Cutaway back to the real podcast (wide 2-shot or speaker reaction + punchy `12 fps` lower-third).
  3. `5.6s` — Real Web Article #2 (Macro serif quote + Stabilo sweep #1 → `0.24s` pure-vertical snap scroll → Stabilo sweep #2 + crimson wavy underline).

---

## 4. Real Web Article + 3D Optical Blur + DOM Stabilo Recipe

Whenever the speaker cites a real person, company, news event, study, or quote, **do NOT make a boring text slide** — capture a real public article and film it in AE 3D space:

### Step 1: Capture Clean `2560x1440` Retina Screenshots + Exact DOM Boxes
Use the built-in helper script (only on public, non-paywalled pages; never bypass CAPTCHAs or paywalls):
```powershell
python scripts/capture_web_article.py "https://..." `
  --out-img ae_native/web_plate1.png --out-boxes ae_native/boxes1.json `
  --scroll-y 268 --whiten-right-x 1620 --whiten-top-y 260 `
  --phrases "Warren Buffett's favorite business" "8000%" "See's Candies"
```
For an interior quote paragraph, use `--scroll-to-text "key substring"` so Playwright centers it cleanly.
**MANDATORY:** Inspect every captured PNG via `read_file` BEFORE coding AE! Confirm zero ad banners, zero blank pages, and verify every phrase matched in `boxes.json`.

### Step 2: Build the `2560x1440` Web Precomp
1. Import the `2560x1440` PNG at `[1280, 720]`.
2. Add warm newsprint harmonization solid: `#F8F1E1`, `BlendingMode.MULTIPLY`, `Opacity = 46–48%` (keeps whites warm like editorial paper instead of harsh digital `#FFFFFF`).
3. Add exact DOM-measured Stabilo strips using `boxes.json` coordinates (`+10px` X pad, `+6px` Y pad, `#FFF22F`, `BlendingMode.MULTIPLY`, left-anchored `Scale [0,100] → [100,100]` ExpoOut, `ADBE Roughen Edges` `Border 2.2, Scale 30`).
4. Add subtle physical LCD screen sheen: `lcd_rgb_triad_1920x1080.png` scaled `[134, 134]`, `BlendingMode.MULTIPLY`, **`Opacity = 18%`** (never `56%+` on light web pages, or text turns murky).

### Step 3: Film in Main Comp with 3D Optical Blur + Golden Middle-Ground Camera
1. **Match backdrop color cleanly:** behind light web pages, add warm editorial paper solid `#F6F0E3` (not dark `#14100C` if panning near top `y=0`, so zero black gap ever shows above the header; use `#14100C` only when zoomed deep inside dark margins).
2. Place the `2560x1440` precomp as `threeDLayer = true`, `motionBlur = true`.
3. **Lock 3D rotation STATIC (ZERO rotation keyframes!):**
   - Web #1: `X = 11.5`, `Y = -6.0..-7.5`, `Z = -0.8..-1.0`.
   - Web #2 (opposite tilt for fresh visual angle): `X = 11.0..14.0`, `Y = +4.2..+5.5`, `Z = +0.6..+0.8`.
4. **Symmetric Centering & Macro Framing Math (`Zoom = 1866`, Camera at `[960, 540, -1866]`):**
   - Always set `Anchor Point.X = Math.round((spanLeft + spanRight) / 2)` from `boxes.json` (e.g., if article text spans `x=304..2222`, center strictly at `1260`, never visually guess `1185` or the right edge will clip!).
   - Wide full-column article + chart margins (`~1900px` span): `Position.Z = +100 → +60`, `Focus Distance = 1966 → 1926` (`LINEAR`), `Aperture = 225`.
   - Medium editorial column (`Wikipedia` / `Blog`, `~1.35×`): `Position.Z = -340 → -580`, `Focus Distance = 1526 → 1286` (`LINEAR`), `Aperture = 220–225`.
   - Tight serif macro quote (`~1.57×`): `Position.Z = -660 → -720`, `Focus Distance = 1206 → 1146` (`LINEAR`), `Aperture = 235`.
   - Formula: **`Focus Distance(t) = 1866 + Layer.Position.Z(t)`** — keeps the focal plane 100% locked onto the active text line!
5. **Living Micro-Movement (Anchor Point + Subtle Breath ONLY):**
   - Gentle `LINEAR` `30–42px` horizontal reading drift in `Anchor Point` during each beat + subtle `wiggle(0.45, 3.5)` on `cam.Position`.
   - Between paragraphs on the same page, snap `Anchor Point` vertically over **`0.18–0.24s`** (`k2 14/14 → k3 90–92/14`, `motionBlur = true`) so it slides along the tilted plane directly into focus.
6. **Unmistakable Tilt-Shift Optical Focus Band (`addTiltShiftFocusBand`):**
   - Add an `Adjustment Layer` over the web scene with `ADBE Gaussian Blur 2` (`14px` on headlines, `20px` on dense serif paragraphs, `Repeat Edge Pixels = 1`).
   - Add a rectangular mask across the sharp center reading strip (`y = 225..815` for headlines, `y = 345..735` for quotes), set **`maskMode = MaskMode.ADD`**, **`m.inverted = true`**, and **`Mask Feather = [0, 150–155]`**.
   - Top with `vignette_61.png` at `58–64%` opacity.

---

## 5. Audio Intelligence & Broadcast Ceiling Playbook

### A. Mandatory Source-BGM Detection (ZERO Double-BGM Collisions!)
Before mixing audio, ALWAYS measure the 10th-percentile noise floor of `source.mp4`:
```python
# In 0.25s windows across source.mp4:
# p10 <= -42 dBFS -> Clean dry studio/podcast voice -> USE --bgm bgm-default.wav
# p10 >  -38 dBFS -> Source ALREADY has baked-in YouTube BGM -> MUST PASS --no-bgm!
```
`scripts/mix_audio_bed.py` automatically warns if `p10 > -38 dB` and supports `--no-bgm` (rendering pure curated vintage foley so the source's native music is never collided with a second BGM).

### B. Curated Foley Event Mapping
| Visual Event | Cue Name in `edit.json` | Underlying Sound |
|---|---|---|
| Stabilo yellow highlighter sweep | `"marker"` | `marker-short.wav` / `marker-quick.wav` |
| Crimson strike-through / wavy underline | `"pencil"` | `pencil-write-short.wav` / `pencil-write-long.wav` |
| Vertical web article snap scroll | `"scroll"` | Low-passed brushed soft paper slide |
| Cut to archival cream paper diagram | `"paper"` | `paper-slide.wav` / `paper-flip-2.wav` |
| Hero headline / web cut / verdict punch | `"shutter"` | `camera.wav` (soft vintage shutter) |
| Light-leak transition / chart wipe | `"whoosh"` + `"burn"` | `whoosh-short.wav` + `burn-1.wav` |
| Kinetic lower-third word / clause pop | `"click"` / `"tap"` | `click.wav` / `key-tap.wav` |

**BANNED SFX (never use):** `shutter.wav` (harsh), `scroll_burst.wav` (clicking), `hit.wav`, `slash.wav`.

### C. Mandatory Post-Render Broadcast Limiter (Lossless Video Copy)
Run ONE transparent limiter pass immediately after NVENC encode so true peak lands strictly at `-1.2` to `-1.8 dB` with zero video re-encode:
```powershell
ffmpeg -nostdin -v error -y -i master.mp4 -c:v copy `
  -af "alimiter=limit=0.82:level=disabled:attack=0.5:release=50" `
  -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart tmp.mp4
Copy-Item tmp.mp4 master.mp4 -Force; Remove-Item tmp.mp4 -Force
```
*(Always include `level=disabled` — FFmpeg's `alimiter` defaults to auto-makeup back to `0 dB`! Use `attack=0.5` so sharp foley transients never slip past.)*

---

## 6. 10-Point Fail-Safe Gate (Do NOT Deliver Until All 10 Pass)

1. **Exact CFR Sync:** `source.mp4` cut with `-ss` + `-vf "fps=<FPS>,setpts=PTS-STARTPTS,format=yuv420p"` and `-af "asetpts=PTS-STARTPTS,afade=..."` — audio & video durations match within `0.05s`.
2. **Zero Double-BGM:** Verified `source.mp4` `p10` noise floor (`--no-bgm` if `> -38 dB`, `--bgm bgm-default.wav` if dry studio).
3. **Zero Dark-Screen Badges:** Zero solid red pills, boxes, or red footer bars on ANY dark scene.
4. **Zero Template Cloning:** At least 2 bespoke visual metaphors tailored to this video's script; zero static slide held `> 6s`.
5. **Measured Geometry Only:** Every text anchor, word-row width, Stabilo strip, and crimson underline measured via `sourceRectAtTime` or Playwright DOM `getClientRects()` — never guessed.
6. **Pure-ASCII ES3 + Headless Safe:** Verified `charCodeAt <= 127` + `new Function(src)`, NO `app.project.close()`/`app.newProject()`, NO `ADBE Lumetri`.
7. **Pre-Render Visual QA:** Rendered all distinct scenes via `ae_render_stills` (**max 2 frames per batch**) and visually inspected every PNG via `read_file` BEFORE full render.
8. **Natural Web Motion:** Static locked 3D rotation (zero orientation keyframes), living micro-drift (`30–42px` + `wiggle(0.45, 3.5)`), `0.18–0.24s` vertical snap scroll with 180° motion blur, and `Focus Distance = 1866 + Z`.
9. **File & Audio Budget:** `< 20 MB` (`maxSizeMb: 19`), `1920x1080` exact CFR, `mean_volume` `-21` to `-16 dB`, `max_volume <= -1.0 dB`.
10. **Decoded Final Contact Sheet:** Ran `scripts/verify_render.py` on the final MP4 (including mid-transition frames!) and visually inspected `qa_final_master.png` via `read_file`.
