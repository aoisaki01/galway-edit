# Native Headless After Effects 2024 Workflow

Use this reference when building an editable `.aep` project headlessly (`AfterFX.com -noui`) and rendering at maximum speed (`aerender.exe` MFR + NVIDIA NVENC).

## 1. Headless `.aep` build rules (Windows / AE 24.x)

- **Exact invocation:** invoke `AfterFX.com -noui -r <posix_path.jsx>` through Node `spawnSync` (not raw PowerShell quoting, which mangles `$.evalFile` arguments).
- **Never pass `-m` with `-noui`** on AE 2024 (`24.6.x`); it exits with code `1` or hangs silently.
- **Pure ASCII ES3, no UTF-8 BOM:** PowerShell `Set-Content -Encoding UTF8` writes a BOM that breaks ExtendScript ES3 parsing. Write BOM-less UTF-8/ASCII and syntax-check with `new Function(src)` before launching `AfterFX.com`.
- **Never call `app.newProject()` in `-noui` mode:** reuse the already-open empty `app.project`, build comps, call `proj.save(new File(outPath))`, `proj.close(CloseOptions.DO_NOT_SAVE_CHANGES)`, and `app.quit()` inside `finally`.
- Enable `app.beginSuppressDialogs()` at start and `app.endSuppressDialogs(false)` in `finally`. Always write build status and caught errors (`err.line + ": " + err.toString()`) to a log file.
- Verify installed PostScript font names (`app.fonts`) instead of guessing display names (e.g., `PragmaticaBlack`, `Pragmatica-Bold`, `Georgia-Italic`, `CourierNewPS-BoldMT`).

## 2. Verified AE 2024 effect matchNames & property indices

Never wrap unknown matchNames in silent `try {} catch (e) {}` without testing. These exact matchNames and 1-based property indices are verified on AE 2024:

| Effect | Verified MatchName | Verified Property Indices | Gotcha |
|---|---|---|---|
| Gaussian Blur (GPU DOF) | `ADBE Gaussian Blur 2` | `1:Blurriness`, `3:Repeat Edge Pixels` | `ADBE Fast Box Blur` does **not** exist and fails silently |
| Fast Box Blur | `ADBE Box Blur2` | `1:Blur Radius`, `2:Iterations`, `4:Repeat Edge Pixels` | Use `ADBE Box Blur2`, not `ADBE Fast Box Blur` |
| Camera Lens Blur | `ADBE Camera Lens Blur` | `1:Blur Radius` | True iris bokeh; heavier than Gaussian Blur 2 |
| Roughen Edges | `ADBE Roughen Edges` | **`3:Border`**, **`6:Scale`** | `2` is Edge Color and `4` is Sharpness — wrong indices produce flat strokes |
| Grid | `ADBE Grid` | **`1:Anchor`**, **`3:Corner`**, **`6:Border`** | `2` is Size From and `5` is Height |
| Posterize Time | `ADBE Posterize Time` | `1:Frame Rate` | Does **not** posterize `Transform.Position` by itself (see §3) |
| Color Balance | `ADBE Color Balance 2` | `1..3` Shadow R/G/B, `4..6` Midtone R/G/B, `7..9` Highlight R/G/B, `10:Preserve Luminosity` | Pair with `ADBE Photo Filter` for warm tungsten grade |
| Photo Filter | `ADBE Photo Filter` | `2:Color`, `3:Density`, `4:Preserve Luminosity` | `#EC8A00` (Warming 85) at `14–18%` density |
| Glow | `ADBE Glo2` | `2:Threshold`, `3:Radius`, `4:Intensity` | Avoid on pure crimson `#D70826` (shifts hue toward magenta) |
| Drop Shadow | `ADBE Drop Shadow` | `1:Color`, `2:Opacity`, `3:Direction`, `4:Distance`, `5:Softness` | Use crimson Drop Shadow (`Dist 0`, `Softness 42`) for red bar glow |
| Hue/Saturation | `ADBE HUE SATURATION` | Named: `"Master Saturation"`, `"Master Lightness"` | Keep saturation around `-10` for warm editorial look |
| Gradient Ramp | `ADBE Ramp` | `1:Start`, `2:Start Color`, `3:End`, `4:End Color`, `5:Ramp Shape` (`2` = Radial) | Seamless studio backdrop extensions |

## 3. True 15 fps text over smooth 29.97/30 fps video

In After Effects, Effects evaluate **before** Transform properties. Putting `ADBE Posterize Time (15)` on a text layer alone leaves `Transform.Position` moving at 30 fps.

To get genuine, tack-sharp on-2s `15 fps` text animation while video footage stays smooth `29.97 fps`:
1. Apply `ADBE Posterize Time` (`15`) to the text layer.
2. Attach `posterizeTime(15); value;` expressions directly to animated `Transform.Position` and `Transform.Opacity`.
3. Set `lyr.motionBlur = false` on `15 fps` text layers so each stepped frame stays crisp instead of blurring between frames.
4. Use ~`0.19s` vertical travel (`~40–48px` Expo-Out) on `15 fps` pop-ins so 3 stepped positions read cleanly to the eye (durations under `0.13s` collapse to 1–2 steps).

**3D + Posterize Time guardrail:** never put `ADBE Posterize Time` directly on a 3D layer filmed by a moving 30 fps 3D camera — it desyncs from the camera, causing detached highlights, text washout, and ghosted lines. Always place `15 fps` inside a **flat 2D Precomp** (e.g., monitor UI, editorial chapter card, graph-paper vector board), and film the precomp at smooth `29.97 fps`.

## 4. AE 3D camera, shapes & speed graph pitfalls

- **1:1 3D Camera Framing:** AE's default 35mm camera sits at `Z = -2666.7`. When setting `Zoom = 1866`, explicitly set `Position = [960, 540, -1866]` and `Point of Interest = [960, 540, 0]`, or 3D layers shrink to ~70%.
- **Shape Layer Paint Order:** Inside an AE Shape Layer `Contents` group, **index 1 renders ON TOP of later groups**. Add foreground elements (eyes, hair cap, gauge center hub) FIRST and background silhouettes (head, torso, needle) LAST.
- **3D Parenting Counter-Rotation:** Parent child layers while parent `Z Rotation = 0`, zero child `Orientation = [0, 0, 0]`, and keyframe parent `Position`/`Rotation` LAST.
- **Spatial Bezier Boomerang on Cuts:** At hard camera cut boundaries, call `setSpatialAutoBezierAtKey(k, false)`, `setSpatialContinuousAtKey(k, false)`, and `setSpatialTangentsAtKey(k, [0,0,0], [0,0,0])`.
- **Fluid Camera Paths:** For multi-beat camera movement, avoid forcing zero velocity (`speed = 0`) at every interior waypoint. Use `setTemporalAutoBezierAtKey(k, true)` and `setTemporalContinuousAtKey(k, true)` on interior keys so the camera glides continuously.
- **Snappy Asymmetric Speed Graphs:** Replace flat/linear curves with:
  - `Expo-Out` (`key1 out 10–14%`, `key2 in 92–94%`) for text pops, Stabilo wipes, and card entries.
  - `S-Curve Whip` (`out 68–74%`, `in 86–90%`) for cursor glides, feed scrolls, and light leaks.

## 5. Fast headless rendering (`aerender.exe` + NVENC)

- **Command pattern:**
  ```sh
  aerender.exe -project proj.aep -comp Main -s 0 -e 1002 \
    -RStemplate "Best Settings" -OMtemplate "High Quality" \
    -mfr ON 100 -sound OFF -close DO_NOT_SAVE_CHANGES \
    -v ERRORS_AND_PROGRESS -output G:\ae_turbo_tmp\chunk_00.mov
  ```
- **Omit `-mem_usage`:** pairing `-mem_usage` with `-mfr ON` hangs `aerender.exe` at 0% CPU on AE 24.6.x.
- **Preserve Windows Environment:** when spawning `aerender.exe` from Node/MCP stdio servers, explicitly pass `USERPROFILE`, `APPDATA`, `LOCALAPPDATA`, `COMMONPROGRAMFILES`, `ALLUSERSPROFILE`, `PROGRAMDATA`, `TEMP`, and `TMP` so Adobe prefs/licensing resolve cleanly.
- **Worker Count & Disk Routing:** default to `workers = 1` with `-mfr ON 100` (avoids simultaneous Adobe IPC deadlocks and RAM pagefile thrashing; stagger by >=4s if using >1 worker on >32 GB RAM). Route ProRes `.mov` temp files to a drive with plenty of free space (`G:\ae_turbo_tmp`).
- **NVENC Delivery Encode:** transcode ProRes `.mov` to final `bt709 yuv420p` MP4 via `ffmpeg -c:v h264_nvenc -preset p5 -rc vbr` (`~6s` for a 33s 1080p cut on RTX 3060). For `<20 MB` web sharing, target `19 MB` with bitrate `floor((maxSizeMb * 0.88 * 8192) / dur) - audioKbps` and `-movflags +faststart`.
- **Slice-First QA Loop:** render 45–100 frame slices (`~17–25s`) of revised scenes and inspect multi-frame contact strips before launching a full ~4-minute master render.
