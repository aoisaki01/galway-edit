# Editorial Craft, Modern RC Style & Anti-Slop Standards

Distilled from iterative studio QA on talking-head documentary and explainer cuts. Prefer restrained, legible, purposeful graphics over busy overlays. For exact copy-paste hex tables, speed-graph numbers, ideation routing, and the 3D Web Article + Stabilo blueprint, load [the scene director playbook](scene-director-playbook.md).

## 1. Color grading & studio look

- **Warm tungsten default (headless-safe):** never use `ADBE Lumetri` in `-noui` mode. Replace cold grey desaturation (`Master Saturation -30`) with subtle natural saturation (`-10` bright studio / `-6` moody dark studio) plus warm amber `ADBE Color Balance 2` (`Shadow +4/+1/-6`, `Midtone +10/+4/-11`, `Highlight +14/+6/-13`, Preserve Luminosity ON) and `ADBE Photo Filter` `#EC8A00` Warming 85 at `14–16%`. On moody dark podcast studios, lift gently first with `ADBE Brightness & Contrast 2` (`Brightness +8`, `Contrast +10`).
- **Seamless reframing without roto halos:** when shifting a studio talking-head left for side-by-side typography, shift the genuine studio footage directly with a wide soft feathered mask (`240px` horizontal feather) into a color-matched warm radial backdrop (`#32271D -> #0E0B09`). This avoids moving-hand matte halos completely.

## 2. Kinetic typography discipline

- **Pure vertical motion:** animate talking-head captions and stacked editorial headlines using **bottom-to-top `Position` only** (zero `Scale` bounce, zero horizontal X drift) paired with a crisp `0.06s` opacity fade.
- **Fast pacing:** word pops should land in `0.21s` (at `12 fps` on-2s over `24 fps` footage) or `0.19s` (at `15 fps` on-2s over `30 fps` footage); headline bars and red underlines should complete in `0.18–0.35s`. Sluggish `0.40s+` eases lag behind speech.
- **Exact measurement only:** always measure text bounding boxes, word spacing, Stabilo widths, and crimson underlines via `sourceRectAtTime(t, false)` in AE (never estimate width by `string.length * fontSize`).
- **Selective on-2s cadence:** lock kinetic text layers, editorial cards, and minimalist diagrams to exact on-2s (`12 fps` on `24 fps` timelines, `15 fps` on `29.97/30 fps` timelines to avoid 3:2 judder) while keeping talking-head video and 3D camera motion smooth at full frame rate.
- **Hierarchy:** mix weight, size, and serif/sans contrast (clean sans kicker + massive bold uppercase white with soft glow + warm gold `Georgia-Italic` payoff) rather than adding boxes, pills, or decorative labels behind the speaker.

## 3. Visual cohesion without template repetition (Zero-Badge Dark Aesthetic)

- **One visual DNA, bespoke compositions:** Keep ONE cohesive editorial style across projects (warm tungsten grade, archival cream `#F3EFE6` & warm obsidian `#0E0B09` polarity, `#261414` espresso ink + `#D61922` crimson + Multiply Stabilo yellow `#FFF22F` + warm gold `#F5D94E`, selective on-2s motion over smooth video), but **NEVER recycle identical scene templates across different videos**.
- **STRICT ZERO-BADGE DARK RULE:** On ALL dark-background scenes (Warm Obsidian verdict cards, dark 3D RGB LCD monitors, dark chapter cards), **NEVER add solid red pill badges, rounded red tags, or solid red rectangular footer banners**. Use pure typography, thin `#3A312A` archival borders, `#9E9180` corner L-brackets, hairlines, and rough-edged crimson wavy brush strokes (`ADBE Roughen Edges`) instead.
- **Anti-boredom rule (`<= 4–6s` per static visual beat):** Never hold a static dark text slide for `10–12s`. Split longer case studies into rhythmic beats combining real web articles, live podcast reaction/wide 2-shot cutaways, and snappy vertical scroll transitions.
- **Proven bespoke visual archetypes sharing one DNA:**
  1. **Real Web Article Screenshot + 3D Optical Blur + DOM Stabilo (`scripts/capture_web_article.py`):** Capture authentic `2560x1440` public articles (headline + real photo, or serif quote paragraphs), tint warmly (`#F8F1E1` Multiply `46–48%`), add DOM-measured Multiply yellow Stabilo + subtle `18%` RGB screen texture, and film with a static-rotation 3D camera (`Aperture 215–235`) + feathered tilt-shift focus band + living micro-drift (`30–42px` + `wiggle(0.45, 3.5)`) + crisp `0.18–0.24s` vertical Position snaps.
  2. **Proportional Horizontal Bar Ledger (Archival Cream):** Full-width crimson bar stacked above a tiny espresso ink bar with Multiply yellow Stabilo callout and scale ticks (`0` → `325K` → `1M+`) to visualize massive ratio asymmetry at a glance.
  3. **Archival 4-Node Closed-Loop Circuit / 2x2 Matrix / Broadsheet:** Clean ink-outlined diagrams over `rc_graph_paper.png` (`Multiply` `52%`) with animated Trim Paths arrows, Multiply Stabilo on the focal node, and crimson verdict underline.
  4. **Zero-Badge Physical 3D RGB LCD Monitor:** Dark `#0B0908` glass with thin archival frame + corner L-brackets, `lcd_rgb_triad_1920x1080.png` (`Multiply` `56–74%` on dark UI) + subtle warm phosphor bloom, filmed by a 3D camera with shallow DOF.
  5. **Zero-Badge Warm Obsidian Verdict Card (`3–4s` closing mic-drop):** `#0E0B09` canvas, thin border + corner L-brackets, plain corner metadata (no pill!), kicker + bold white hero + rough crimson wavy brush underline + gold `Georgia-Italic` payoff, gentle `100% -> 104%` drift.

## 4. Audio curation, double-BGM prevention & broadcast loudness

- **Mandatory source-BGM check:** Before adding `bgm-default.wav`, inspect the 10th-percentile RMS noise floor (`p10`) of `source.mp4`. If `p10 > -38 dBFS`, the source video **already contains baked-in music** — pass `--no-bgm` to `scripts/mix_audio_bed.py` so only curated vintage SFX are layered (never stack 2 BGMs!). If `p10 <= -42 dBFS` (clean dry studio/podcast voice), duck `bgm-default.wav` ~`11.5 dB` below active speech and rise `~4 dB` in pauses.
- **Curated vintage docuvlog foley:** keep warm, tactile foley (`camera.wav`, low-passed brushed soft `scroll`, `click`, `paper`, `pencil`, `marker`, `whoosh`, `type`, `keys`, `burn`). **BANNED:** harsh `shutter.wav`, clicking `scroll_burst.wav`, and heavy `hit.wav`/`slash.wav`.
- **Voice lift & broadcast true-peak lock:** boost quiet dry podcasts cleanly in AE (e.g., `+4.5 dB` to `+8 dB`) so mean volume lands between `-21` and `-16 dB`. After NVENC encode, run a single lossless-video limiter pass (`-c:v copy -af "alimiter=limit=0.82:level=disabled:attack=0.5:release=50"`) so true peak stays strictly below `-1.0 dB` (typically `-1.4` to `-1.8 dB`).

## 5. Watermarks & Before/After showcases

- **Studio corner watermark:** place a discreet lowercase bold wordmark in the bottom-right corner (`30px`, `#FFFDF8` at `74%` opacity with drop shadow `195 / 2 / 8`, `54px` right / `42px` bottom margin) and hide cleanly `0.30s` before final fade to black.
- **Minimal Before/After comparison (`scripts/make_before_after.py`):** pure `#FFFFFF` `9:16` (`1080x1920`) vertical canvas: plain bold black `After` above a larger rounded `16:9` card (`1012x569`, soft neutral shadow), plain bold black `Before` above a smaller `16:9` card (`796x448`), and one clean credit/model line underneath.
