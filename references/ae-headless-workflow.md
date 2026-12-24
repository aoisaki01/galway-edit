# Native Headless After Effects 2024 Workflow

Use this reference when building an editable `.aep` project headlessly (`AfterFX.com -noui`) and rendering at maximum speed (`aerender.exe` MFR + NVIDIA NVENC). Pair with [the scene director playbook](scene-director-playbook.md) for exact colors, speed graphs, and 3D web article formulas.

## 1. Source acquisition & exact CFR locking

- **Reliable YouTube download:** prefer HLS H.264 + AAC (`-f "270+140/270+234-1/bestvideo[height<=1080][vcodec^=avc1][protocol=m3u8_native]+bestaudio[protocol=m3u8_native]/bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]"`) to avoid DASH `403` errors and empty VP9-in-MP4 streams.
- **Exact CFR sync (eliminates keyframe pre-roll drift):** after `--download-sections`, always normalize `source.mp4` with `-ss` before `-i` AND reset both stream timestamps:
  ```powershell
  ffmpeg -nostdin -v error -y -ss <start> -t <dur> -i raw.mp4 `
    -vf "fps=<FPS>,setpts=PTS-STARTPTS,format=yuv420p" `
    -af "asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.06,afade=t=out:st=<dur-0.32>:d=0.32" `
    -c:v libx264 -crf 15 -preset fast -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart source.mp4
  ```
- **Windows PowerShell 5.1 traps:** never chain commands with `&&` (use `; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }`). Never overwrite an existing MP4 with `Move-Item -Force` (fails on Windows when destination exists); use `Copy-Item $tmp $mp4 -Force; Remove-Item $tmp -Force`.

## 2. Headless `.aep` build rules (Windows / AE 24.x)

- **Exact invocation:** run `AfterFX.com -noui -r <posix_path.jsx>`. Never pass `-m` with `-noui` on AE 2024 (`24.6.x`); it exits with code `1` or hangs silently.
- **Pure ASCII ES3, no UTF-8 BOM:** check `charCodeAt(i) <= 127` (watch out for em-dashes `—` or smart quotes in comments!) and syntax-check with `new Function(src)` via Node before launching `AfterFX.com`.
- **NEVER call `app.project.close()` or `app.newProject()` at startup in `-noui` mode:** AE headless already starts with a clean project — closing it immediately triggers headless teardown (`AE_EXIT=1`). Simply use `var proj = app.project;`, build comps, call `proj.save(new File(outPath))`, `proj.close(CloseOptions.DO_NOT_SAVE_CHANGES)`, and `app.quit()` inside `finally`.
- **NEVER use `ADBE Lumetri` in `-noui` mode:** it can crash/abort headless AE on restricted GPUs. Always use `ADBE Brightness & Contrast 2` + `ADBE HUE SATURATION` + `ADBE Color Balance 2` + `ADBE Photo Filter`.
- Enable `app.beginSuppressDialogs()` at start and `app.endSuppressDialogs(false)` in `finally`. Clear/log build progress and `err.line + ": " + err.toString()` to `build_log.txt`.
- Verify installed PostScript font names (`app.fonts`) instead of guessing display names (e.g., `PragmaticaBlack`, `Pragmatica-Bold`, `Georgia-Italic`, `CourierNewPS-BoldMT`).

## 3. Verified AE 2024 effect matchNames & property indices

Never wrap unknown matchNames in silent `try {} catch (e) {}` without testing. These exact matchNames and 1-based property indices are verified on AE 2024:

| Effect | Verified MatchName | Verified Property Indices | Gotcha |
|---|---|---|---|
| Gaussian Blur (GPU DOF / Tilt-Shift) | `ADBE Gaussian Blur 2` | `1:Blurriness`, `3:Repeat Edge Pixels` | `ADBE Fast Box Blur` does **not** exist |
| Fast Box Blur | `ADBE Box Blur2` | `1:Blur Radius`, `2:Iterations`, `4:Repeat Edge Pixels` | Use `ADBE Box Blur2`, not `ADBE Fast Box Blur` |
| Camera Lens Blur | `ADBE Camera Lens Blur` | `1:Blur Radius` | True iris bokeh; heavier than Gaussian Blur 2 |
| Roughen Edges | `ADBE Roughen Edges` | **`3:Border`**, **`6:Scale`** | `2` is Edge Color and `4` is Sharpness — wrong indices produce flat strokes |
| Grid | `ADBE Grid` | **`1:Anchor`**, **`3:Corner`**, **`6:Border`** | `2` is Size From and `5` is Height |
| Posterize Time | `ADBE Posterize Time` | `1:Frame Rate` | Does **not** posterize `Transform.Position` by itself (see §4) |
| Brightness & Contrast | `ADBE Brightness & Contrast 2` | `1:Brightness`, `2:Contrast` | Headless-safe exposure lift for moody dark studios |
| Color Balance | `ADBE Color Balance 2` | `1..3` Shadow R/G/B, `4..6` Midtone R/G/B, `7..9` Highlight R/G/B, `10:Preserve Luminosity` | Pair with `ADBE Photo Filter` for warm tungsten grade |
| Photo Filter | `ADBE Photo Filter` | `2:Color`, `3:Density`, `4:Preserve Luminosity` | `#EC8A00` (Warming 85) at `14–16%` density |
| Glow | `ADBE Glo2` | `2:Threshold`, `3:Radius`, `4:Intensity` | Avoid on pure crimson `#D61922` (shifts hue toward magenta) |
| Drop Shadow | `ADBE Drop Shadow` | `1:Color`, `2:Opacity`, `3:Direction`, `4:Distance`, `5:Softness` | `225 / 6 / 16` black shadow for crisp lower-thirds |
| Hue/Saturation | `ADBE HUE SATURATION` | Named: `"Master Saturation"`, `"Master Lightness"` | `-6` to `-10` for warm editorial tone |
| Gradient Ramp | `ADBE Ramp` | `1:Start`, `2:Start Color`, `3:End`, `4:End Color`, `5:Ramp Shape` (`2` = Radial) | Warm optical light-leak sweeps |

## 4. True on-2s text (`12/15 fps`) over smooth video (`24/30 fps`)

In After Effects, Effects evaluate **before** Transform properties. Putting `ADBE Posterize Time` on a text layer alone leaves `Transform.Position` moving at full comp FPS.

To get genuine, tack-sharp on-2s text (`12 fps` on `24 fps` timelines, `15 fps` on `29.97/30 fps` timelines) over smooth full-fps footage:
1. Apply `ADBE Posterize Time` (`FPS/2`) to the text layer.
2. Attach `posterizeTime(FPS/2); value;` expressions directly to animated `Transform.Position` and `Transform.Opacity`.
3. Set `lyr.motionBlur = false` on stepped text layers so each stepped frame stays crisp.
4. Measure exact rendered word widths and vertical center anchors using `sourceRectAtTime(inT + 0.05, false)` (`[rect.left, rect.top + rect.height * 0.5]`) — never estimate character width.
5. Use `0.21s` (`24 fps`) or `0.19s` (`30 fps`) pure vertical travel (`risePx = 30–46px` Expo-Out) with zero scale bounce.

**3D + Posterize Time guardrail:** never put `ADBE Posterize Time` directly on a 3D layer filmed by a moving full-fps 3D camera — it desyncs from the camera. Place on-2s elements inside flat 2D precomps, and film the precomp at smooth full FPS.

## 5. AE 3D camera, tilt-shift focus, & speed graph pitfalls

- **1:1 3D Camera Framing:** AE's default 35mm camera sits at `Z = -2666.7`. When setting `Zoom = 1866`, explicitly set `Position = [960, 540, -1866]` and `Point of Interest = [960, 540, 0]`, or 3D layers shrink to ~70%.
- **Web Article 3D Camera Rule (No Stiff Rotation!):** Never animate `X/Y/Z Rotation` on web article screenshots. Lock static tilt (`setValue` only), animate **ONLY** `Anchor Point` (gentle `30–42px` `LINEAR` reading drift + fast `0.18–0.24s` vertical Expo-Out snap scroll with `motionBlur = true`) and subtle `Position.Z` push-in (`~2.5–3%`), match `Focus Distance = 1866 + Position.Z` linearly 1:1, and add subtle `cam.Position` breath `wiggle(0.45, 3.5)`.
- **Sliding Along a Tilted Plane:** Always scroll a tilted 3D webpage by moving **`Anchor Point`**, NOT `Position.Y`. Moving `Position.Y` shifts where the new paragraph intersects the Z focal plane (pushing it out of focus); moving `Anchor Point` glides the webpage straight along its own plane so every highlighted line lands dead-sharp in focus!
- **Tilt-Shift Optical Focus Mask:** Always set `m.maskMode = MaskMode.ADD; m.inverted = true;` (explicit across all AE versions) on the feathered `ADBE Gaussian Blur 2` adjustment layer.
- **Side-by-Side Feathered Panel (Zero Roto Halos):** When speaker sits in the left third looking right (`Anchor [710, 320]`), feather `#0E0B09` solid at `x = 1130..2040` with `Mask Feather = [250, 0]` (`HOLD 94%` during side stacks, `0%` otherwise) and left-align text at `x = 1175`.
- **Single-Layer Vector Grids:** For multi-dot mass icons (`5x12` grid of 60 blocks), append all `ADBE Vector Group` rectangles inside ONE Shape Layer rather than spawning 60 separate AE layers.
- **Shape Layer Paint Order:** Inside an AE Shape Layer `Contents` group, **index 1 renders ON TOP of later groups**.
- **Spatial Bezier Boomerang on Cuts:** At hard cut boundaries, disable spatial auto-bezier (`setSpatialAutoBezierAtKey(k, false)`) or use `setHoldKeys`.

## 6. Fast headless QA & rendering (`ae_render_stills` + `aerender.exe` + NVENC)

- **RAM-safe visual QA before full render:** render key frames across every scene via MCP `ae_render_stills` in **batches of at most 2 frames per call** (`~13s` per batch at full 1080p PNG). Inspect every PNG with `read_file`, fix every alignment/blur/framing detail, and only then launch the full render.
- **Command pattern (`aerender.exe`):**
  ```sh
  aerender.exe -project proj.aep -comp Main -s 0 -e 1160 \
    -RStemplate "Best Settings" -OMtemplate "High Quality" \
    -mfr ON 100 -sound OFF -close DO_NOT_SAVE_CHANGES \
    -v ERRORS_AND_PROGRESS -output G:\ae_turbo_tmp\chunk_00.mov
  ```
- **Omit `-mem_usage`:** pairing `-mem_usage` with `-mfr ON` hangs `aerender.exe` at 0% CPU on AE 24.6.x.
- **Worker Count & Disk Routing:** default to **`workers: 1` with `-mfr ON 100`** (especially mandatory for 3D Camera DOF + `2560x1440` web comps so RAM never thrashes or deadlocks; expect `~3–4.5 min` for a 50–60s 1080p comp). Route ProRes `.mov` temp files to a drive with plenty of free space (`G:\ae_turbo_tmp`).
- **NVENC Delivery + Broadcast Limiter:** transcode via `h264_nvenc -preset p5 -rc vbr` targeting `maxSizeMb: 19` (`~7s` on RTX GPU), then immediately apply a lossless-video `-1.4 dB` peak lock (`-c:v copy -af "alimiter=limit=0.82:level=disabled:attack=0.5:release=50" -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart`).
- **Audio-only revisions take 2 seconds:** when fixing audio or removing double BGM after video is verified, overwrite `bed_clean.wav` (keeping `.aep` synced) and remux with `-c:v copy` — never re-render identical AE pixels!
