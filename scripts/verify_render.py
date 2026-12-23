"""Verify a rendered MP4: ffprobe stream specs, audio volumedetect, contact sheet extraction & optional 15fps cadence check."""

import argparse
import json
import re
import subprocess as sp
from pathlib import Path
import cv2
import numpy as np


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", type=Path, help="Rendered MP4 to inspect.")
    ap.add_argument("--sheet", type=Path, default=None, help="Optional PNG path for 6-frame contact sheet.")
    ap.add_argument("--times", type=str, default="", help="Comma-separated timestamps in seconds (6 values recommended).")
    ap.add_argument("--cadence-frames", type=str, default="", help="Optional start:end frame range to check 15fps text vs 30fps video.")
    args = ap.parse_args()

    meta = json.loads(sp.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames,sample_rate,channels",
        "-show_entries", "format=duration,size,bit_rate",
        "-of", "json", str(args.video),
    ]))
    fmt = meta["format"]
    sz_mb = int(fmt["size"]) / (1024 * 1024)
    print(f"File: {args.video} | {sz_mb:.2f} MB | {float(fmt['duration']):.3f}s")
    for s in meta["streams"]:
        if s.get("codec_type") == "video":
            print(f"  Video: {s['codec_name']} {s['width']}x{s['height']} @ {s['avg_frame_rate']} ({s.get('nb_frames', '?')} frames)")
        elif s.get("codec_type") == "audio":
            print(f"  Audio: {s['codec_name']} {s['sample_rate']} Hz {s['channels']}ch")

    vd = sp.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(args.video), "-af", "volumedetect", "-f", "null", "-"],
                capture_output=True, text=True).stderr
    for key in ("mean_volume", "max_volume"):
        m = re.search(rf"{key}:\s*([-0-9.]+ dB)", vd)
        if m:
            print(f"  {key}: {m.group(1)}")

    cap = cv2.VideoCapture(str(args.video))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0

    if args.cadence_frames:
        f0, f1 = [int(x) for x in args.cadence_frames.split(":")]
        prev_l = prev_r = None
        print(f"--- Cadence Check (frames {f0}..{f1}: left=video, right=text) ---")
        for f in range(f0, min(n, f1 + 1)):
            cap.set(cv2.CAP_PROP_POS_FRAMES, f)
            ok, fr = cap.read()
            if not ok:
                break
            h, w = fr.shape[:2]
            l_roi = fr[int(h * 0.15) : int(h * 0.55), int(w * 0.18) : int(w * 0.42)].astype(np.float32)
            r_roi = fr[int(h * 0.30) : int(h * 0.65), int(w * 0.52) : int(w * 0.92)].astype(np.float32)
            if prev_l is not None:
                print(f"  f={f-1}->{f}: right_text_diff={np.mean(np.abs(r_roi - prev_r)):.2f}, left_video_diff={np.mean(np.abs(l_roi - prev_l)):.2f}")
            prev_l, prev_r = l_roi, r_roi

    if args.sheet:
        dur = n / fps
        times = [float(x) for x in args.times.split(",") if x.strip()] if args.times else [dur * p for p in (0.12, 0.30, 0.45, 0.65, 0.78, 0.94)]
        tiles = []
        for t in times[:6]:
            idx = max(0, min(n - 1, int(round(t * fps))))
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, fr = cap.read()
            if not ok:
                continue
            fr = cv2.resize(fr, (640, 360))
            cv2.putText(fr, f"f={idx} ({t:.2f}s)", (12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 255), 2, cv2.LINE_AA)
            tiles.append(fr)
        while len(tiles) < 6 and tiles:
            tiles.append(np.zeros_like(tiles[0]))
        if tiles:
            grid = np.vstack([np.hstack(tiles[:3]), np.hstack(tiles[3:6])])
            args.sheet.parent.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(args.sheet), grid)
            print(f"Wrote contact sheet: {args.sheet}")


if __name__ == "__main__":
    main()
