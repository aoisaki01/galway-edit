"""Render a clean minimal pure-white 9:16 (1080x1920) After/Before comparison reel with optional corner watermark."""

import argparse
import subprocess as sp
from pathlib import Path
import cv2
import numpy as np
import skia


def _encoder_args(maxrate: str) -> list[str]:
    enc = sp.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    if "h264_nvenc" in enc:
        return ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "19", "-b:v", "0", "-maxrate", maxrate, "-bufsize", "8400k"]
    return ["-c:v", "libx264", "-preset", "fast", "-crf", "19", "-maxrate", maxrate, "-bufsize", "8400k"]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("before_mp4", type=Path, help="Original raw 16:9 source video.")
    ap.add_argument("after_mp4", type=Path, help="Final edited 16:9 video (audio taken from here).")
    ap.add_argument("output_mp4", type=Path, help="Output 9:16 1080x1920 MP4.")
    ap.add_argument("--credit", type=str, default="", help="Optional single-line credit/model text below the Before card.")
    ap.add_argument("--watermark", type=str, default="", help="Optional discreet bottom-right watermark applied inside the After card.")
    ap.add_argument("--maxrate", type=str, default="4200k", help="Video maxrate cap to stay comfortably under 20 MB.")
    args = ap.parse_args()

    w, h = 1080, 1920
    ax, ay, aw, ah, ar = 34, 432, 1012, 569, 28
    bx, by, bw, bh, br = 142, 1172, 796, 448, 24

    buf = np.full((h, w, 4), 255, dtype=np.uint8)
    surf = skia.Surface.MakeRasterDirect(skia.ImageInfo.MakeN32Premul(w, h), buf)
    c = surf.getCanvas()

    for x, y, rw, rh, rad, bl, dy, al in [
        (ax, ay, aw, ah, ar, 28, 12, 78),
        (bx, by, bw, bh, br, 26, 10, 86),
    ]:
        p = skia.Paint(Color=skia.Color(0, 0, 0, al), AntiAlias=True)
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, bl))
        c.drawRoundRect(skia.Rect.MakeXYWH(x, y + dy, rw, rh), rad, rad, p)

    clear_p = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear)
    c.drawRoundRect(skia.Rect.MakeXYWH(ax, ay, aw, ah), ar, ar, clear_p)
    c.drawRoundRect(skia.Rect.MakeXYWH(bx, by, bw, bh), br, br, clear_p)

    sb = skia.FontStyle(skia.FontStyle.kBold_Weight, skia.FontStyle.kNormal_Width, skia.FontStyle.kUpright_Slant)
    tf = skia.Typeface("Pragmatica", sb) or skia.Typeface("Arial", sb) or skia.Typeface.MakeDefault()
    f_after, f_before, f_credit = skia.Font(tf, 134), skia.Font(tf, 90), skia.Font(tf, 38)
    for ff in (f_after, f_before, f_credit):
        ff.setEdging(skia.Font.Edging.kAntiAlias)

    ink = skia.Paint(Color=skia.Color(12, 12, 12, 255), AntiAlias=True)
    ink_sub = skia.Paint(Color=skia.Color(28, 28, 28, 255), AntiAlias=True)
    c.drawString("After", (w - f_after.measureText("After")) / 2.0, 402, f_after, ink)
    c.drawString("Before", (w - f_before.measureText("Before")) / 2.0, 1144, f_before, ink)
    if args.credit:
        c.drawString(args.credit, (w - f_credit.measureText(args.credit)) / 2.0, 1678, f_credit, ink_sub)

    if args.watermark:
        f_wm = skia.Font(tf, 20)
        f_wm.setEdging(skia.Font.Edging.kAntiAlias)
        wx = ax + aw - 24 - f_wm.measureText(args.watermark)
        wy = ay + ah - 20
        sh = skia.Paint(Color=skia.Color(0, 0, 0, 180), AntiAlias=True)
        sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4))
        c.drawString(args.watermark, wx, wy + 1.5, f_wm, sh)
        c.drawString(args.watermark, wx, wy, f_wm, skia.Paint(Color=skia.Color(255, 253, 248, 205), AntiAlias=True))

    args.output_mp4.parent.mkdir(parents=True, exist_ok=True)
    fg_png = args.output_mp4.with_name("_tmp_ba_overlay.png")
    cv2.imwrite(str(fg_png), buf)

    try:
        fc = (
            "color=c=white:s=1080x1920:r=30000/1001:d=600[base];"
            f"[1:v]scale={aw}:{ah}:flags=lanczos,setsar=1[aft];"
            f"[2:v]scale={bw}:{bh}:flags=lanczos,setsar=1[bef];"
            f"[base][aft]overlay={ax}:{ay}:shortest=1[t1];"
            f"[t1][bef]overlay={bx}:{by}:shortest=1[t2];"
            "[t2][0:v]overlay=0:0:shortest=1,format=yuv420p[vout]"
        )
        cmd = [
            "ffmpeg", "-nostdin", "-v", "error", "-y",
            "-loop", "1", "-r", "30000/1001", "-i", str(fg_png),
            "-i", str(args.after_mp4),
            "-i", str(args.before_mp4),
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "1:a:0",
            *_encoder_args(args.maxrate),
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart",
            str(args.output_mp4),
        ]
        sp.run(cmd, check=True)
    finally:
        fg_png.unlink(missing_ok=True)

    sz = args.output_mp4.stat().st_size / (1024 * 1024)
    print(f"Wrote {args.output_mp4} ({sz:.2f} MB)")


if __name__ == "__main__":
    main()
