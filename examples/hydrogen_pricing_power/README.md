# Hydrogen Director Version — Reference Blueprint

Complete working AE 2024 headless reference (`Timothy_PricingPower_Hydrogen_16x9`) generated on branch `hydrogen` following [Scene Director Playbook](../../references/scene-director-playbook.md).

## Visual Beats (`48.375s`, `24 fps`, `12 fps` on-2s kinetic typography)
1. **`0.00 – 5.40s` Side-by-Side Dark Hook:** Speaker left (`Anchor [710, 320]`), feathered warm-obsidian right panel (`#0E0B09`, `x=1130`, `feather=250px`), `12 fps` stacked `TANPA / 1 JUTA / CUSTOMER` + crimson wavy strike-throughs.
2. **`5.40 – 10.90s` Broadsheet 2-Column Density Comparison (`S2A_Density_Broadsheet`):** Archival cream (`#F3EFE6`) — `1.000.000+ USER` 60-dot single-layer grid slashed vs `BLOOMBERG L.P.` (`325K KLIEN` vs `#1 PROFIT DUNIA` crimson pillar + yellow Stabilo).
3. **`10.90 – 15.80s` Real Wikipedia `Bloomberg_Terminal` 3D Optical Web + DOM Stabilo:** Static tilted macro shot with subtle living drift + optical bokeh highlighting `more than 85 percent of Bloomberg` and `starts at $30,000 per user per year.`.
4. **`15.80 – 19.65s` Double Punch Close-Up:** Warm-lit speaker close-up landing `KARENA HARGANYA MAHAL.`.
5. **`19.65 – 31.90s` Ferry Reaction + Side-by-Side 3-Lever Stack:** Preserves uncluttered host smile (`19.65–23.35s`), then builds muted `01 OPERASIONAL`, `02 VOLUME`, glowing **`03 PRICING`** + crimson wavy brush → `MENGUBAH SEMUANYA`.
6. **`31.90 – 45.00s` See's Candies 3-Beat Proof:**
   - `31.90 – 35.50s`: Real editorial blog essay (`Buffett and Munger on See's Candies` → vertical snap to *"raise prices 10% a year and no one cared."*).
   - `35.50 – 38.95s`: Authentic wide 2-shot chalkboard cutaway aligned to actual camera cut `35.50s`.
   - `38.95 – 45.00s`: Real SBO Financial article (`consistently raised prices every year... 17%!`) → `0.24s` vertical snap onto authentic `1973–1983 PRICE INCREASE` bar chart inside seamless `#F6F0E3` backdrop.
7. **`45.00 – 48.375s` Zero-Badge Warm Obsidian Verdict Card:** Thin archival border + corner brackets, `ATURAN SATU KEPUTUSAN / PRICING POWER. / See's Candies / Bloomberg / Coca-Cola.` + discreet `ixtaworks` watermark.

## Re-running on Your Machine
- Update `PROJ_DIR` in `build_hydrogen_ae.jsx` to point to your local project folder containing `source.mp4`, generated archival plates (`scripts/generate_assets.py`), Playwright web captures (`scripts/capture_web_article.py`), and `ae_native/bed_clean.wav` (`scripts/mix_audio_bed.py`).
- Build `.aep` with `AfterFX.com -noui -r build_hydrogen_ae.jsx`, verify scenes in 2-frame batches via `ae_render_stills`, render with `aerender.exe -mfr ON 100` + NVENC, and lock true peak via FFmpeg `alimiter=limit=0.82:level=disabled:attack=0.5:release=50`.
