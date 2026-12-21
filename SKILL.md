---
name: galway-edit
description: >-
  Edit and render a narrated 16:9 talking-head, case study, or explainer in the saved Galway documentary style, headlessly with Python and FFmpeg. Use by default for similar horizontal video editing requests, including “edit kayak kemarin”, “gaya Galway”, “seperti Clip 1”, “gaya Raymond Chin”, and “edit non-GUI”. Respect a different style, vertical format, or native After Effects project when requested.
---

# Galway Edit

Deliver a finished video. Work locally without opening After Effects. Preserve the source, spoken language, full narration, camera changes, and ending unless the brief calls for cuts. Reuse the visual rhythm and sound palette. Derive every title, date, place, illustration, and timecode from the new material.

## Find the story first

1. Probe the source and listen to it. Inspect frames around camera changes, eye lines, hands, and screen content. Obtain a word-timed transcript, using an available local transcriber such as Whisper when needed. Check names and numbers against the audio. If a new reference is provided, use only the requested interval.
2. Mark the opening claim, friction, concrete example, explanation and payoff where they exist. Choose one visual idea per beat. Let an expression or natural pause stand alone. Do not invent a call to action.
3. Write a project-local JSON plan using [the preset guide](references/presets.md) and [example](assets/example.json). Read [the saved values](assets/galway.json) for precise timing or typography. Save the plan and asset credits with the project for later targeted revisions.

## Recognisable details

- Begin on the speaker with a restrained push and a short sentence-case phrase appearing on the spoken words. Land the first important verb or noun in heavier type. Keep captions below eyes and mouth.
- Use small white text on red to introduce a thought, larger white type to finish it, and yellow for the decisive phrase. Let the red bar trail the letters. Position the three-style statistic opposite the face. Keep ordinary dialogue free of persistent decorations.
- Alternate the studio with relevant, cleared cutaways. Keep a single heading stationary over two or three fast changes of footage. A run of roughly 0.7–1.1 seconds per shot works well for successive verbs. Leave room to read the last state. Use a warm light leak at a genuine change of idea.
- Explain an abstract change by moving the same objects from one state into the next. Use warm paper, thin ink outlines, hand-drawn red marks and checks. Use the dark pinned typewriter card for a real chapter turn. Label simulated communications as illustrations. Keep the recorder's own screen footage when it is central to the story.
- Let dialogue lead. Keep the original synth bed low and sync a few taps, paper swipes or keystrokes to visible actions. Reduce or mute the generated bed when music is already present.

## Render, review, refine

Use Python 3.12 with FFmpeg and ffprobe on PATH. Resolve the paths below from this skill directory. Prefer the existing isolated environment at `~/.codex/venvs/galway-edit` if installed. Otherwise create a project-local venv and install `scripts/requirements.txt`. Use that interpreter for every command.

```sh
python scripts/render.py source.mp4 edit.json draft.mp4 --width 960
python scripts/audit.py source.mp4 edit.json draft.mp4 review-draft
python scripts/render.py source.mp4 edit.json final.mp4
python scripts/audit.py source.mp4 edit.json final.mp4 review-final
```

Supply full project paths when working from another directory. Use fresh output names. The renderer targets a square-pixel, constant-frame-rate 16:9 master and defaults to 1920 × 1080. Prepare a separate compatible master if needed and keep the original intact.

Review actual decoded frames at full and small sizes. Listen across the start, scene joins and end. Inspect the middle of text wipes and peak blur as well as the settled frame. Check illustration labels, headroom, legibility, sync and peaks. Aim around −16 LUFS with true peak below −1 dBTP for spoken web video. Treat weak waveform correlations as prompts to listen. Refine the specific beats that need work, rerender and verify the final export. Deliver the MP4 and state any unverified limitations.
