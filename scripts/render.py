"""Headless 16:9 edit from a narration-driven JSON timeline."""

import argparse
import json
import math
import subprocess as sp
from contextlib import ExitStack, contextmanager
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import sound
import style

TOOLS = ["ffmpeg", "-nostdin", "-v", "error"]
FOLEY = {"keys", "paper", "tap", "thud", "pop", "write", "sweep"}
DEFAULTS = {"music": 0.64, "fx": 0.97, "voice": 1.0}


def probe(path):
    if not path.is_file():
        raise ValueError(f"Missing file: {path}")
    meta = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                str(path),
            ]
        )
    )
    video = next(
        (
            x
            for x in meta["streams"]
            if x["codec_type"] == "video"
            and not x.get("disposition", {}).get("attached_pic")
        ),
        None,
    )
    if video is None:
        raise ValueError(f"No video stream in {path}")
    duration = float(video.get("duration") or meta["format"]["duration"])
    return video, duration, any(x["codec_type"] == "audio" for x in meta["streams"])


def validate(plan, root, duration, rate):
    """Resolve relative local media and check every cue before starting an export."""
    scenes = plan["scenes"]
    if not scenes or scenes[0]["start"] != 0:
        raise ValueError("First scene must start at 0")
    cues = []
    cuts = []
    burns = []
    for j, scene in enumerate(scenes):
        preset = style.theme["presets"][scene["preset"]]
        at = scene["start"]
        scene["end"] = scenes[j + 1]["start"] if j + 1 < len(scenes) else duration
        length = scene["end"] - at
        if not 1 / float(rate) - 1e-6 <= length <= duration:
            raise ValueError(f"Invalid scene duration at {at}")
        required = preset.get("lines", len(preset.get("rows", [])))
        lines = scene.get("lines", [])
        if len(lines) != required or not all(
            isinstance(t, str) and t.strip() for t in lines
        ):
            raise ValueError(f"Scene {j + 1} needs {required} nonempty lines")
        scene["lines"] = [" ".join(t.split()) for t in lines]
        if scene.get("burn"):
            burns.append(at)
        for k, times in scene.get("words", {}).items():
            idx = int(k)
            if (
                idx < 0
                or idx >= len(preset.get("rows", []))
                or preset["rows"][idx]["effect"] != "words"
            ):
                raise ValueError(f"Invalid word timing row {k} in scene {j + 1}")
            if (
                len(times) != len(scene["lines"][idx].split())
                or sorted(times) != times
                or not 0 <= times[0] <= times[-1] < length
            ):
                raise ValueError(f"Check word timing for scene {j + 1}, line {k}")
        if preset["mode"] == "locator":
            scene["geojson"] = str((root / scene["geojson"]).resolve())
            if len(scene["pin"]) != 2 or scene["scale"] <= 0:
                raise ValueError("Expected [longitude, latitude] and positive scale")
            style.land(scene["geojson"], *scene["pin"], scene["scale"])
        if "clip" in scene:
            if preset["mode"] != "video":
                raise ValueError("Clip requires a video preset")
            cuts.append(
                {
                    "start": at,
                    "end": scene["end"],
                    "file": scene["clip"],
                    "offset": scene.get("offset", 0),
                }
            )
        zoom = scene.get("zoom", [1, 1])
        focus = scene.get("focus", [0.5, 0.5])
        if (
            len(zoom) != 2
            or min(zoom) < 1
            or len(focus) != 2
            or not all(0 <= k <= 1 for k in focus)
        ):
            raise ValueError(f"Invalid camera values at {at}")
        if (
            scene.get("side", "left") not in ("left", "right")
            or "side" in scene
            and "side" not in preset
        ):
            raise ValueError("Set side only on side text presets")
        if plan.get("auto_fx", True):
            for fraction, name in style.theme["sounds"].get(scene["preset"], []):
                cues.append((at + length * fraction, name))
            if scene.get("burn"):
                cues.append((at, "sweep"))
    for at, name in plan.get("sounds", []):
        if name not in FOLEY or not 0 <= at < duration:
            raise ValueError(f"Invalid sound {at} {name}")
        cues.append((at, name))
    cuts.extend(plan.get("cutaways", []))
    cuts.sort(key=lambda x: x["start"])
    prev = 0
    for cut in cuts:
        path = (root / cut["file"]).resolve()
        _, available, _ = probe(path)
        offset = cut.get("offset", 0)
        if (
            not prev <= cut["start"] < cut["end"] <= duration
            or not 0 <= offset <= available - (cut["end"] - cut["start"]) + 1e-5
        ):
            raise ValueError(f"Overlapping or out-of-range cutaway: {cut}")
        if any(
            s["start"] < cut["end"]
            and s["end"] > cut["start"]
            and style.theme["presets"][s["preset"]]["mode"] != "video"
            for s in scenes
        ):
            raise ValueError("Cutaways must stay on video scenes")
        cut["path"] = path
        prev = cut["end"]
    levels = {**DEFAULTS, **plan.get("audio", {})}
    if set(levels) != set(DEFAULTS) or not all(0 <= v <= 4 for v in levels.values()):
        raise ValueError("Audio accepts voice, music and fx multipliers from 0 to 4")
    return scenes, cuts, burns, sorted(cues), levels


@contextmanager
def decode(path, rate, w, count, offset=0, cover=False):
    h = w * 9 // 16
    filters = f"fps={rate},scale={w}:{h}"
    if cover:
        filters += f":force_original_aspect_ratio=increase,crop={w}:{h}"
    cmd = TOOLS + [
        "-ss",
        str(offset),
        "-i",
        str(path),
        "-map",
        "0:V:0",
        "-vf",
        filters + ",setsar=1,tpad=stop_mode=clone:stop=1",
        "-frames:v",
        str(count),
        "-threads",
        "2",
        "-pix_fmt",
        "bgr24",
        "-f",
        "rawvideo",
        "-",
    ]
    with sp.Popen(cmd, stdout=sp.PIPE) as proc:

        def read():
            pixels = proc.stdout.read(h * w * 3)
            if len(pixels) != h * w * 3:
                raise RuntimeError(
                    f"Unexpected end of frames: {path}. Check duration and FPS."
                )
            return np.frombuffer(pixels, np.uint8).reshape(h, w, 3)

        try:
            yield read
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.stdout.close()


def frames(source, rate, w, total, scenes, cuts, burns, fade):
    duration = float(total / rate)
    j = k = 0
    with decode(source, rate, w, total) as host, ExitStack() as active:
        cut_read = None
        for i in range(total):
            t = float(i / rate)
            pic = host()
            if j + 1 < len(scenes) and t >= scenes[j + 1]["start"]:
                j += 1
            while k < len(cuts) and t >= cuts[k]["end"]:
                active.close()
                cut_read = None
                k += 1
            scene = scenes[j]
            if k < len(cuts) and t >= cuts[k]["start"]:
                cut = cuts[k]
                if cut_read is None:
                    count = max(1, math.ceil(cut["end"] * rate - 1e-8) - i)
                    cut_read = active.enter_context(
                        decode(cut["path"], rate, w, count, cut.get("offset", 0), True)
                    )
                pic = cut_read()
                scene = {**scene, "clip": cut["file"]}
            yield style.draw(i, t, duration, w, scene, pic, burns, fade)


def run(source, plan_file, output, width):
    if output.suffix.lower() != ".mp4" or output.exists():
        raise ValueError("Use a fresh .mp4 output path")
    video, duration, audio = probe(source)
    if abs(video["width"] / video["height"] - 16 / 9) > 0.01 or video.get(
        "sample_aspect_ratio", "1:1"
    ) not in ["1:1", "N/A"]:
        raise ValueError("Prepare a square-pixel 16:9 master first")
    if any(x.get("rotation", 0) % 180 for x in video.get("side_data_list", [])):
        raise ValueError("Normalise source rotation before using this 16:9 layout")
    rate = Fraction(video["avg_frame_rate"])
    if rate != Fraction(video["r_frame_rate"]) and rate.denominator > 1001:
        raise ValueError("Normalise variable frame rate to a constant rate first")
    total = round(duration * rate)
    if total < 1 or not 1 <= rate <= 120:
        raise ValueError(f"Check duration and frame rate: {duration}, {rate}")
    duration = float(total / rate)
    plan = json.loads(plan_file.read_text(encoding="utf-8-sig"))
    scenes, cuts, burns, cues, levels = validate(plan, plan_file.parent, duration, rate)
    fade = plan.get("fade", 0.28)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        bed = Path(temp) / "bed.wav"
        result = Path(temp) / "render.mp4"
        sound.compose(bed, duration, cues, levels)
        cmd = TOOLS + [
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgra",
            "-s",
            f"{width}x{width * 9 // 16}",
            "-framerate",
            str(rate),
            "-i",
            "-",
            "-i",
            str(bed),
        ]
        filt = "[1:a]"
        if audio:
            cmd += ["-i", str(source)]
            filt = f"[2:a:0]aresample=48000:async=1:first_pts=0,highpass=f=65,volume={levels['voice']}[voice];[1:a][voice]amix=inputs=2:duration=first:normalize=0,"
        cmd += [
            "-filter_complex",
            filt + "alimiter=limit=0.84:level=false:latency=1[mix]",
            "-map",
            "0:v",
            "-map",
            "[mix]",
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "15",
            "-x264-params",
            "aq-mode=3:aq-strength=0.8",
            "-c:a",
            "aac",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-b:a",
            "256k",
            "-movflags",
            "+faststart",
            str(result),
        ]
        with sp.Popen(cmd, stdin=sp.PIPE) as enc:
            try:
                for frame in frames(
                    source, rate, width, total, scenes, cuts, burns, fade
                ):
                    enc.stdin.write(frame)
            finally:
                enc.stdin.close()
            if enc.wait():
                raise RuntimeError("FFmpeg encode failed")
        stream, actual, soundtrack = probe(result)
        if (
            not soundtrack
            or abs(actual - duration) > 0.5 / float(rate)
            or int(stream.get("nb_frames", 0)) != total
        ):
            raise RuntimeError("Check encoded frame count, duration and audio")
        result.replace(output)
    print(f"{output}: {total} frames, {rate} fps, {duration:.3f} s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--width", type=int, choices=[480, 960, 1280, 1920], default=1920
    )
    a = parser.parse_args()
    run(a.source.resolve(), a.plan.resolve(), a.output.resolve(), a.width)
