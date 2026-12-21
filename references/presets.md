# Galway preset guide

Use [the plan](../assets/example.json) as a syntax example for a 17-second master. Write a new plan against the current recording. Each scene starts at `start` in seconds, continues to the next scene and ends exclusively. The first start is 0. The last scene extends to the end of the source. The renderer keeps the original audio rolling through every graphic and cutaway.

## Choose by narrative purpose

Supply one string in `lines` for each item in the last column, in order. Preserve intentional case. The durations are starting points for editorial judgement.

| Preset | Typical seconds | Content |
|---|---|---|
| `clean` | 1–4 | No lines. Small push, space for the speaker |
| `hook` | 0.9–2 | One short spoken phrase |
| `punch` | 0.7–1.4 | One bold phrase that completes the hook |
| `tag` | 1–2 | One central term typed over red |
| `headline` | 2–3 | Small red topic, larger white takeaway |
| `highlight` | 2–3 | White setup, yellow emphasis |
| `montage` | 1.8–3.5 | Context, subject on a red sweep. Keep this scene continuous over several cutaways |
| `underline` | 1–2 | Short name or place in italic serif |
| `strike` | 1–2 | A rejected option with a red pen mark |
| `stat` | 1.5–3 | Small qualifier, big value, italic unit. Set `side` to `left` or `right` for the text |
| `result` | 2.5–4 | Red label, white context, yellow payoff |
| `cta` | 2–3 | Action, target. Down arrows assume the next step is below |
| `chapter` | 3–5 | Two lines of a question or chapter heading. Optional `number`, `chapter`, `header`, `footer`, `underline` |
| `flow` | 4–5 | Before lead, before emphasis, after lead, after emphasis, then three short labels for message, contact, calendar |
| `phone` | 4–5 | Before lead, before emphasis, after lead, after emphasis, final status. Five notification icons fold into a phone |
| `inbox` | 3–5 | Four short illustrative messages. Instagram and Facebook alternate. Localise `caption` to disclose the illustration |
| `locator` | 2–3 | Place and region. Provide `geojson`, `pin` and `scale` as described below |

Use `clean` when a graphic would imply something untrue. For a different app, number of objects, or process, adapt a project-local copy of the relevant drawing function or supply a suitable original cutaway. Keep the shared defaults intact.

## Timing and media

- Set `words` to an object with zero-based line numbers as keys. Each array lists seconds **relative to the scene start**, one per whitespace-delimited word. This overrides the default entrance for rows whose effect is `words`. Time ordinary speech to real syllables, and let the last keyword settle before cutting.
- On video presets, `zoom` gives start and end scales, both at least 1. The point in `focus` stays fixed as the image scales, in fractions of width and height. Start near the hairline to protect headroom. A `shade` of 0 removes the lower gradient. Try 0.85 for bright sets.
- Set `burn` to true on a scene beginning at a meaningful transition. Light sweeps across its first frame. Set `defocus` to true for a brief soft-to-sharp entrance. A top-level `fade` controls the final fade in seconds and defaults to 0.28. Use 0 for a hard ending.
- To cover an entire video scene, set `clip` to a local video path and `offset` to seconds into that clip. For multiple shots under one title use top-level `cutaways` with absolute timeline times as below. Do not overlap these ranges. Paths resolve relative to the plan file. Footage is centre-cropped to fill, muted, and graded separately. Check licences, framing and source length before use.

```json
{
  "scenes": [
    {"start": 0, "preset": "hook", "lines": ["How we started"], "words": {"0": [0.06, 0.31, 0.48]}},
    {"start": 1.2, "preset": "montage", "lines": ["ONE", "SIMPLE IDEA"]},
    {"start": 3.5, "preset": "clean", "defocus": true, "zoom": [1.02, 1.08], "focus": [0.51, 0.16]}
  ],
  "cutaways": [
    {"start": 1.2, "end": 2.4, "file": "wide.mp4", "offset": 0.4},
    {"start": 2.4, "end": 3.5, "file": "detail.mp4", "offset": 1.2}
  ]
}
```

For `locator`, supply a local WGS84 GeoJSON Polygon, MultiPolygon or one Feature containing either. Use `pin: [longitude, latitude]` with accurate coordinates and `scale` in design pixels per degree of latitude. Start near 700 divided by the north–south extent in degrees. Inspect the composition and adjust until coastlines and labels fit. This simple local projection is intended for a regional locator.

## Sound and revision

The generated stereo bed follows the duration. A plan can set `"audio": {"voice": 1.0, "music": 0.64, "fx": 0.97}`. Values are linear gains, from 0 to 4. Use 0 for an unwanted layer. Automatic cues in [galway.json](../assets/galway.json) use fractions of the scene length. Set `"auto_fx": false` for manual placement only. Additional top-level cues such as `"sounds": [[1.2, "tap"], [3.5, "sweep"]]` always use absolute seconds. Supported sounds are `keys`, `paper`, `tap`, `thud`, `pop`, `write`, and `sweep`.

Render a short draft to test a change. Within a project, edit just the affected entries in the saved plan. Use the source master for another export to avoid recompressing the previous edit. The encoder writes a fresh movie, so keep the last accepted version until review.

The underlying design uses a 1920 × 1080 canvas. The theme's `at` and `span` are fractions of a video scene. Paper scenes run on their own time scale, stretched to the actual scene duration. The theme also stores font fallbacks, foreground colours, camera settings, grade coefficients and cue sequences. Fonts, GeoJSON, original project media and stock footage are supplied separately.
