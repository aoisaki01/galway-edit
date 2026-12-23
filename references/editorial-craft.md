# Editorial Craft, Modern RC Style & Anti-Slop Standards

Distilled from iterative studio QA on talking-head documentary and explainer cuts. Prefer restrained, legible, purposeful graphics over busy overlays.

## 1. Color grading & studio look

- **Warm tungsten default:** replace cold grey desaturation (`Master Saturation -30`) with a subtle natural saturation (`-10`) plus warm amber midtones/highlights (`ADBE Color Balance 2` Shadow `+4/+1/-6`, Midtone `+11/+4/-12`, Highlight `+15/+7/-14`, Preserve Luminosity ON; `ADBE Photo Filter` `#EC8A00` Warming 85 at `16%`).
- **Seamless reframing without roto halos:** when shifting a studio talking-head left for side-by-side typography, prefer shifting the genuine studio footage directly with a wide soft feathered mask (`240px` horizontal feather) into a color-matched warm radial backdrop (`#32271D -> #0E0B09`). This avoids moving-hand matte halos completely.

## 2. Kinetic typography discipline

- **Pure vertical motion:** animate talking-head captions and stacked editorial headlines using **bottom-to-top `Position` only** (zero `Scale` bounce, zero horizontal X drift) paired with a crisp `0.06s` opacity fade.
- **Fast pacing:** word pops should land in `0.13s` (at 30 fps) or `0.19s` (at 15 fps on-2s); headline bars and red underlines should complete in `0.18–0.22s`. Sluggish `0.35s+` eases feel stiff and lag behind speech.
- **Selective on-2s cadence:** lock kinetic text layers, editorial question cards, monitor UI, and minimalist vector explainers to exact on-2s (`15 fps` on `29.97/30 fps` timelines, `12 fps` on `24 fps` timelines to avoid 3:2 judder) while keeping talking-head video and 3D camera motion smooth at full frame rate.
- **Hierarchy:** mix weight, size, and serif/sans contrast (e.g., clean light sans kicker + massive bold uppercase white with soft glow + warm gold italic serif payoff) rather than adding boxes, grids, or decorative labels behind the speaker.

## 3. Visual cohesion without template repetition

- **One visual DNA, bespoke compositions:** Keep ONE cohesive editorial style across projects (warm tungsten grade, archival cream/obsidian palette, `#261414` ink + `#D61922` crimson + Multiply Stabilo yellow `#FFF22F` accents, selective on-2s motion over smooth video), but **NEVER recycle identical scene templates across different videos**.
- **Derive visual metaphors from the actual script beat:** Do not clone a previous project's browser dashboard, 4-circle feed, or 3-card + 5-people row verbatim. Vary composition, polarity (light archival paper vs dark obsidian UI), and kinetic mechanics to fit the exact point being spoken.
- **Example compositions sharing the same editorial DNA:**
  1. **Side-by-Side Glowing Stacked Typography (Talking Head):**
     - Speaker framed cleanly left with soft right-edge shade/feather into warm obsidian studio space.
     - Right column: on-2s pure vertical pop-in stack — light sans kicker (`#F2EAD8`), massive bold white focal word (`#FFFBF2` + soft glow), italic gold serif payoff (`Georgia-Italic` `#F5D94E`).
  2. **Warm Obsidian Editorial Question / Chapter Card:**
     - Warm radial spotlight (`#231B15 -> #0B0908`), thin archival border frame (`18%` opacity) with crisp corner L-brackets (`52%`), minimal corner metadata, centered glowing crimson badge (`#D61922`), stacked bold ivory + italic gold question, rough-edged crimson brush underline (`ADBE Roughen Edges` `Border 2.2`, `Scale 24`), gentle `100% -> 104%` drift.
  3. **Archival Broadsheet Newspaper Clipping & Density Comparison:**
     - Warm newsprint canvas (`#F2ECE0`), double masthead rules, crisp serif/bold front-page headline with `Multiply` yellow Stabilo sweep (`#FFF22F`), hand-drawn crimson spike curve (`ADBE Vector Filter - Trim` + `ADBE Roughen Edges`), and a smooth whip-pan down to a lower broadsheet section (e.g., side-by-side silhouette density comparison).
  4. **Physical 3D RGB LCD Monitor Precomp (Vary the UI Surface):**
     - Match the screen interface to the topic (e.g., dark matte-obsidian `#0E1117` AI CLI/terminal with live typewriter prompt, mint throughput meter, cascading `[OK]`/`[!!]` logs, and crimson warning stamp — or a light editorial data sheet) rather than repeating the same feed layout.
     - Multiply a calibrated RGB subpixel triad PNG (`scripts/generate_assets.py`; `100%` on light UI, `~74%` on dark UI so text contrast stays crisp) + subtle phosphor bloom *inside* the on-2s precomp, then tilt in 3D inside the main comp filmed by a full-fps 3D camera with shallow DOF (`Aperture ~62–68`) and rack-focus entry blur (`32 -> 0`). Keep core UI inside a safe center box (`~x=220..1700, y=135..945`) so 3D zoom never clips edges.
  5. **Minimalist Archival Graph-Paper Kinetic Diagrams:**
     - Warm archival graph paper (`rc_graph_paper.png` via `scripts/generate_assets.py`) with strict 3-color vector ink (`#261414` espresso, `#D61922` crimson, `#F5F4F0` cream + muted slate/grey).
     - Vary structure per topic: e.g., **full-width horizontal kinetic meter rows** (advancing time track + spinning minimalist clock, physically draining savings bar + `LOW` stamp, salary bar colliding with a hard vertical crimson wall + `= 0%`) instead of always repeating identical rounded cards and character rows.

## 4. Audio curation & broadcast loudness

- **BGM mixing:** duck real BGM (e.g., `bgm-default.wav`) reactively from the actual voice RMS envelope so music sits ~`11–13 dB` below active speech and rises smoothly ~`4 dB` during pauses, with `0.40s` fade-in and `1.15s` fade-out.
- **Curated vintage docuvlog foley:** keep tactile, warm foley (`camera.wav`, low-passed brushed soft `scroll`, `click`, `paper`, `pencil`, `marker`, `whoosh`, `type`, `keys`, `burn`). Avoid harsh mechanical `shutter.wav`, clicking `scroll_burst.wav`, and heavy cinematic `hit.wav`/`slash.wav` impacts.
- **Voice lift & safety:** measure raw source voice RMS/peak first. Quiet talking-head recordings (~`-30 dBFS`) should be lifted cleanly (e.g., `+8 dB` AE Audio Levels) so the final mixed master lands around `-21` to `-16 dB` mean volume with true peak strictly below `-1.0 dB`.

## 5. Watermarks & Before/After showcases

- **Studio corner watermark:** place a discreet lowercase bold wordmark in the bottom-right corner (`~30px`, warm white `#FFFDF8` at `74–80%` opacity with subtle dark drop shadow, `~52px` right / `~40px` bottom margin) and hide cleanly during the final fade to black.
- **Minimal Before/After comparison (`scripts/make_before_after.py`):** avoid busy dark dashboards, neon borders, pill badges, or progress bars. Use a pure `#FFFFFF` `9:16` (`1080x1920`) vertical canvas: plain bold black `After` above a larger rounded-corner `16:9` card (`1012x569`, soft neutral shadow), plain bold black `Before` above a smaller rounded-corner `16:9` card (`796x448`, soft neutral shadow), and a single clean credit/model line underneath.
