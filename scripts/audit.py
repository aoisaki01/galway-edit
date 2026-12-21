"""Check a master against its source and sample the actual export at editorial beats."""

import json
import subprocess as sp
from argparse import ArgumentParser
from fractions import Fraction
from pathlib import Path

import cv2 as cv
import numpy as np
from render import TOOLS, probe
from scipy.signal import correlate


def mono(path, start, duration):
    args = TOOLS + [
        "-ss",
        str(start),
        "-i",
        str(path),
        "-t",
        str(duration),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-f",
        "f32le",
        "-",
    ]
    return np.frombuffer(sp.check_output(args), dtype="<f4")


def check(source, plan, movie, folder):
    src, seconds, voice = probe(source)
    video, length, audio = probe(movie)
    rate = Fraction(video["avg_frame_rate"])
    if (
        rate != Fraction(src["avg_frame_rate"])
        or abs(seconds - length) > 0.51 / float(rate)
        or not audio
    ):
        raise ValueError(f"Unexpected export: {length}s, {rate} fps, audio={audio}")
    if not voice:
        print("No source audio to compare")
    else:
        for at in np.linspace(0, max(0, length - 3), min(6, max(1, round(length / 3)))):
            x = mono(source, at, 3)
            y = mono(movie, at, 3)
            if not len(x) or not len(y):
                continue
            r = correlate(y, x)
            best = np.argmax(r)
            strength = r[best] / max(1.0e-10, np.linalg.norm(x) * np.linalg.norm(y))
            lag = (best - len(x) + 1) / 16
            status = (
                "listen" if strength < 0.4 or abs(lag) > 500 / float(rate) else "ok"
            )
            print(
                f"{at:.2f}s: estimated lag {lag:.2f} ms, correlation {strength:.2f} ({status})"
            )
    scenes = json.loads(plan.read_text(encoding="utf-8-sig"))["scenes"]
    stops = [s["start"] for s in scenes[1:]] + [seconds]
    cap = cv.VideoCapture(str(movie))
    n = int(video["nb_frames"])
    want = {
        min(n - 1, int((s["start"] + q * (stop - s["start"])) * rate))
        for s, stop in zip(scenes, stops)
        for q in (0.13, 0.55, 0.88)
    }
    folder.mkdir(parents=True, exist_ok=False)
    tiles = []
    page = 0
    decoded = 0
    for i in range(n):
        ok, pic = cap.read()
        if not ok:
            break
        decoded += 1
        if i not in want:
            continue
        tile = cv.resize(pic, (384, 216), interpolation=cv.INTER_AREA)
        tile = cv.copyMakeBorder(
            tile, 0, 26, 0, 0, cv.BORDER_CONSTANT, value=(24, 24, 24)
        )
        cv.putText(
            tile,
            f"{float(i / rate):.3f}s    /    {i}",
            (10, 235),
            cv.FONT_HERSHEY_SIMPLEX,
            0.49,
            (240, 240, 240),
            1,
            cv.LINE_AA,
        )
        tiles.append(tile)
        if len(tiles) == 15 or i == max(want):
            while len(tiles) % 3:
                tiles.append(np.zeros_like(tile))
            page += 1
            sheet = np.vstack(
                [np.hstack(tiles[k : k + 3]) for k in range(0, len(tiles), 3)]
            )
            if not cv.imwrite(str(folder / f"review-{page:02}.jpg"), sheet):
                raise OSError("Cannot save review sheet")
            tiles = []
    cap.release()
    if decoded != n:
        raise RuntimeError(f"Decoded {decoded} of {n} frames")
    print(f"{decoded} frames, {seconds:.3f}s, {rate} fps, {page} contact sheets")
    log = sp.run(
        TOOLS[:-1]
        + [
            "info",
            "-hide_banner",
            "-i",
            str(movie),
            "-vn",
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        check=True,
    ).stderr
    print(log.decode(errors="replace").split("Summary:")[-1][-600:])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for arg in ["source", "plan", "movie", "new_folder"]:
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    check(args.source, args.plan, args.movie, args.new_folder)
