"""Galway vector presets. Each draw owns a single synchronous Skia canvas."""

import json
import math
import os
import random
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import cv2 as cv
import numpy as np
import skia as sk

W, H = 1920, 1080
theme = json.loads(
    (Path(__file__).resolve().parents[1] / "assets" / "galway.json").read_text(
        encoding="utf-8"
    )
)
B, K, R, V, Y, A, L, F, G, GR, BL = [
    int(theme["colors"][key], 16)
    for key in (
        "black",
        "ink",
        "red",
        "bright",
        "yellow",
        "aqua",
        "lime",
        "white",
        "grey",
        "green",
        "blue",
    )
]


def face(key):
    roots = [
        Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
        Path.home() / ".fonts",
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/System/Library/Fonts/Supplemental"),
    ]
    for filename in theme["fonts"][key]:
        for root in roots:
            fontfile = root / filename
            if fontfile.is_file():
                f = sk.Typeface.MakeFromFile(str(fontfile))
                if f:
                    return f
    raise ValueError(
        f"Missing font for {key}. Install a font from {theme['fonts'][key]}"
    )


ty = {key: face(key) for key in theme["fonts"]}
T = 0.0
c: sk.Canvas
lerp = lambda a, b, u: a + (b - a) * u
cl = lambda a: min(1.0, max(0.0, a))


def sm(u):
    u = cl(u)
    return u * u * (3 - 2 * u)


def ease(u):
    return 1 - (1 - cl(u)) ** 4


def pop(u):
    t = cl(u) - 1
    return 1 + 2.5 * t * t * t + 1.5 * t * t


def P(t, d=0.26, fun=ease):
    return fun((T - t) / d)


def blend(a, b, t, d=0.4, fun=sm):
    return lerp(a, b, P(t, d, fun))


def col(k, o=1):
    return (round(255 * cl(o)) << 24) | k


def paint(k, o=1, lw=0, bl=0):
    p = sk.Paint(AntiAlias=True, Color=col(k, o))
    if lw:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(lw)
        p.setStrokeJoin(sk.Paint.kRound_Join)
        p.setStrokeCap(sk.Paint.kRound_Cap)
    if bl:
        p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle, bl))
    return p


def rect(x, y, w, h, k, o=1, r=0, lw=0, blur=0):
    if w <= 0 or h <= 0 or o <= 0:
        return
    c.drawRoundRect(sk.Rect.MakeXYWH(x, y, w, h), r, r, paint(k, o, lw, blur))


def oval(x, y, rx, ry, k, o=1, lw=0, bl=0):
    c.drawOval(sk.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), paint(k, o, lw, bl))


def circ(x, y, r, k, o=1, lw=0):
    oval(x, y, r, r, k, o, lw)


def path(pts, k, lw=0, o=1, close=False):
    if len(pts) < 2:
        return
    a = sk.Path()
    a.moveTo(*pts[0])
    for pt in pts[1:]:
        a.lineTo(*pt)
    if close or not lw:
        a.close()
    c.drawPath(a, paint(k, o, lw))


def line(x, y, xx, yy, k, lw=2, o=1):
    path([(x, y), (xx, yy)], k, lw, o)


@lru_cache(40)
def backdrop(w, x, y, a, b, k, oo, vv):
    h = w * 9 // 16
    l = np.linspace(0, W, w) if b == y else np.linspace(0, H, h)
    values = (
        np.interp(
            l,
            (x if b == y else y) + np.array(vv) * ((a - x) if b == y else (b - y)),
            oo,
        )
        if a > x or b > y
        else np.interp(
            l,
            (x if b == y else y)
            + np.array(vv)[::-1] * ((a - x) if b == y else (b - y)),
            oo[::-1],
        )
    )
    z = np.zeros((h, w, 4), np.uint8)
    z[:, :, 3] = np.round(255 * (values if b == y else values[:, None]))
    for i in range(3):
        z[:, :, i] = (z[:, :, 3].astype("f") * ((k >> (8 * i)) & 255) / 255).astype(
            "uint8"
        )
    return sk.Image.fromarray(
        z,
        colorType=sk.ColorType.kBGRA_8888_ColorType,
        alphaType=sk.AlphaType.kPremul_AlphaType,
    )


def shade(x, y, a, b, k, oo, vv):
    w = c.getBaseLayerSize().width()
    c.save()
    c.resetMatrix()
    c.drawImage(backdrop(w, x, y, a, b, k, tuple(oo), tuple(vv)), 0, 0)
    end()


def trans(x=0, y=0, z=1, ang=0):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(z, z)


def cam(z=1, ang=0, x=960, y=540):
    trans(960, 540, z, ang)
    c.translate(-x, -y)


def end():
    c.restore()


@lru_cache(500)
def font(size, kind):
    f = sk.Font(ty[kind], size)
    f.setEdging(sk.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    f.setLinearMetrics(True)
    f.setHinting(sk.FontHinting.kNone)
    return f


def width(s, sz, kind="b"):
    return font(sz, kind).measureText(s)


def txt(s, x, y, sz, kind="b", k=F, align="c", o=1, shadow=0):
    if not s or o <= 0.005:
        return
    f = font(sz, kind)
    xp = x - f.measureText(s) * {"l": 0, "c": 0.5, "r": 1}[align]
    yp = y + 0.355 * sz
    if shadow:
        c.drawString(s, xp + 2, yp + 5, f, paint(0, o * shadow * 0.86, bl=7))
        c.drawString(s, xp, yp + 3, f, paint(0, o * shadow * 0.78, bl=2))
    c.drawString(s, xp, yp, f, paint(k, o))


def tag(s, t, y=713, sz=77, x=960, kind="b", delay=0.04, k=V, fg=F, tilt=0, typ=0):
    if T < t:
        return
    w = width(s, sz, kind) + sz * 0.42
    h = sz * 1.05
    p = P(t, 0.23)
    q = P(t + delay, 0.36, sm)
    trans(x, y + (1 - p) * 27, 1, tilt)
    rect(-w * 0.5, -h * 0.49, w * q, h, k, 0.95)
    if typ:
        n = int(len(s) * P(t, typ, cl))
        txt(s[:n], -(w - sz * 0.42) / 2, 0, sz, kind, fg, "l", p, 0.45)
    else:
        txt(s, 0, 0, sz, kind, fg, "c", p, 0.48)
    end()


def words(s, times, y=735, sz=91, x=960, kind="b", k=F, dur=0.17, dist=49):
    a = s.split(" ")
    assert len(a) == len(times), s
    xx = x - width(s, sz, kind) / 2
    for i, (w, t) in enumerate(zip(a, times)):
        p = P(t, dur)
        txt(
            w,
            xx,
            y + dist * (1 - p),
            sz,
            kind,
            k[i] if type(k) == list else k,
            "l",
            p,
            0.83,
        )
        xx += width(w + " ", sz, kind)


def typeon(s, t, d, x=960, y=740, sz=94, kind="b", k=F, bar=False):
    n = round(len(s) * P(t, d, cl))
    w = width(s, sz, kind)
    if bar:
        u = P(t + d - 0.05, min(0.35, d + 0.12), sm)
        rect(x - w / 2 - 25, y - sz * 0.515, (w + 50) * u, sz * 1.08, R)
    txt(s[:n], x - w / 2, y, sz, kind, k, "l", 1, 0.72)


def marker(x, y, w, u, k=V, lw=10):
    if u < 0.02:
        return
    for j in range(2):
        a = [
            (
                x + i * w / 55 + 4 * j,
                y - 8 * sin(i * pi / 55) + 3 * sin(0.4 * i + j) + j * 4,
            )
            for i in range(int(56 * u))
        ]
        path(a, k, lw - j * 5, 0.87 - j * 0.27)


def ring(x, y, w, h, u, k=R, lw=6):
    pts = []
    for j in range(int(140 * cl(u))):
        a = j * 0.049 - 1.74
        r = 1 + 0.017 * sin(a * 7) + 0.008 * cos(27 * a) + 0.024 * sin(a * 3)
        pts.append((x + w * cos(a) * r - 15 * sin(a), y + h * sin(a) * r - j * 0.08))
    path(pts, k, lw, 0.97)


def arrow(x, y, xx, yy, k, lw=6, size=25):
    line(x, y, xx, yy, k, lw)
    a = math.atan2(yy - y, xx - x)
    for i in [-1, 1]:
        line(
            xx, yy, xx - size * cos(a + 0.65 * i), yy - size * sin(a + 0.65 * i), k, lw
        )


def tick(x, y, r, k=F, lw=9, u=1):
    pts = [(x - r, y), (x - 0.25 * r, y + 0.67 * r), (x + r, y - r * 0.72)]
    if u < 0.04:
        return
    if u < 0.4:
        line(*pts[0], *np.add(pts[0], np.subtract(pts[1], pts[0]) * u / 0.4), k, lw)
    else:
        path(
            pts[:2]
            + [np.add(pts[1], np.subtract(pts[2], pts[1]) * cl((u - 0.4) / 0.6))],
            k,
            lw,
        )


sampling = sk.SamplingOptions(sk.FilterMode.kLinear)


def img(a, x=0, y=0, w=W, h=H, pt=None):
    c.drawImageRect(a, sk.Rect.MakeXYWH(x, y, w, h), sampling, pt)


def bitmap(a):
    return sk.Image.fromarray(
        a,
        colorType=sk.ColorType.kBGRA_8888_ColorType,
        alphaType=sk.AlphaType.kOpaque_AlphaType,
    )


def texture(base, d, seed):
    rng = np.random.default_rng(seed)
    a = np.zeros((H, W), np.float32)
    for n, m in [(1, 4.6), (3, 1.85), (14, 1.2), (80, 1.4), (321, 1.8)]:
        a += cv.resize(
            rng.normal(0, m, (H // n, W // n)).astype("f"),
            (W, H),
            interpolation=cv.INTER_CUBIC,
        )
    for j in range(2700):
        x, y = map(int, rng.integers([0, 0], [W, H]))
        cv.line(
            a,
            (x, y),
            (x + int(rng.integers(-4, 5)), y + int(rng.integers(-4, 5))),
            float(rng.uniform(-52, 32)),
            1,
        )
    return bitmap(
        cv.cvtColor(
            np.clip(
                np.array(base[::-1], np.float32) + a[:, :, None] * d, 0, 255
            ).astype("uint8"),
            cv.COLOR_BGR2BGRA,
        )
    )


paper = texture((239, 237, 230), 1, 15)
index = texture((214, 205, 194), 1.22, 31)
black = texture((27, 27, 29), 0.61, 99)


@lru_cache(10)
def vg(w, op):
    h = w * 9 // 16
    x = np.linspace(-960 / 1340, 960 / 1340, w)
    y = np.linspace(-540 / 804, 540 / 804, h)
    z = np.zeros((h, w, 4), np.uint8)
    z[:, :, 3] = np.interp(
        np.sqrt(x * x + y[:, None] ** 2),
        [0, 0.32, 0.72, 1],
        [0, 0, op * 0.31 * 255, op * 255],
    ).astype(np.uint8)
    return sk.Image.fromarray(
        z,
        colorType=sk.ColorType.kBGRA_8888_ColorType,
        alphaType=sk.AlphaType.kPremul_AlphaType,
    )


def vignette(op=0.58):
    w = c.getBaseLayerSize().width()
    c.save()
    c.resetMatrix()
    c.drawImage(vg(w, op), 0, 0)
    end()


def paperbg():
    img(paper)
    for j in range(10):
        for i in range(17):
            circ(55 + 114 * i, 30 + 114 * j, 1.8, K, 0.24)
    vignette(0.34)


def bottom(o=0.9):
    shade(
        0, 310, 0, 1080, 0x060508, [0, 0.05 * o, 0.62 * o, 0.97 * o], [0, 0.22, 0.7, 1]
    )


def fit(text, limit, size, kind="b"):
    return min(size, limit * 100 / max(1, width(text, 100, kind)))


def backdrop_video(pic, spec, progress):
    sat, r, g, b, off = theme["grades"]["cutaway" if "clip" in spec else "studio"]
    rows = []
    for i, mul in enumerate((r, g, b)):
        rows.append(
            [
                mul * (v * (1 - sat) + sat * int(i == j))
                for j, v in enumerate([0.22, 0.67, 0.11])
            ]
            + [255 * off]
        )
    matrix = np.array([[*row[2::-1], row[3]] for row in rows[::-1]], np.float32)
    pic = cv.transform(pic, matrix)
    zoom = lerp(*spec["zoom"], sm(progress))
    w = c.getBaseLayerSize().width()
    x, y = spec["focus"]
    transform = np.array(
        [[zoom, 0, x * w * (1 - zoom)], [0, zoom, y * w * 9 / 16 * (1 - zoom)]],
        np.float32,
    )
    a = cv.warpAffine(
        pic,
        transform,
        (w, w * 9 // 16),
        flags=cv.INTER_LINEAR,
        borderMode=cv.BORDER_REPLICATE,
    )
    c.save()
    c.resetMatrix()
    c.drawImage(bitmap(cv.cvtColor(a, cv.COLOR_BGR2BGRA)), 0, 0)
    end()
    vignette(0.61)
    if spec["shade"]:
        bottom(spec["shade"])
    if spec.get("side"):
        left = spec["side"] == "left"
        shade(960, 0, 0 if left else 1920, 0, B, [0, 0.62, 0.89], [0, 0.54, 1])


def overlay(spec, scene, duration):
    x = spec.get("x", 960)
    y = spec["y"]
    kind = spec.get("font", "b")
    k = int(theme["colors"][spec.get("color", "white")], 16)
    effect = spec["effect"]
    start = spec["at"] * duration
    offsets = scene.get("words", {}).get(str(spec["line"]))
    if T < (offsets[0] if offsets else start):
        return
    span = spec["span"] * duration
    text = scene["lines"][spec["line"]]
    sz = fit(text, spec.get("width", 1590), spec["size"], kind)
    if effect == "words":
        if offsets is not None:
            times = offsets
        else:
            tokens = text.split()
            times = [
                start + span * i / max(1, len(tokens) - 1) for i in range(len(tokens))
            ]
        words(
            text,
            times,
            y,
            sz,
            x,
            kind,
            k,
            min(0.17, 0.18 * duration),
            spec.get("rise", 49),
        )
    elif effect == "tag":
        tag(
            text,
            start,
            y,
            sz,
            x,
            kind,
            min(span, 0.24),
            fg=k,
            typ=span if spec.get("type") else 0,
        )
    elif effect in ["type", "strip", "strike"]:
        typeon(text, start, span, x, y, sz, kind, k, effect == "strip")
        if effect == "strike":
            w = width(text, sz, kind)
            trans(x, y, 1, -1.5)
            marker(-w / 2 - 39, sz * 0.25, w + 78, P(start + span, 0.22), V, 11)
            end()
    elif effect == "underline":
        txt(text, x, y, sz, kind, k, o=P(start), shadow=0.8)
        w = width(text, sz, kind)
        marker(x - w / 2, y + 0.64 * sz, w, P(start + span, 0.35), V, 12)
    else:
        raise ValueError(effect)


def swoop(x, y, u=1):
    trans(x, y, 1.25 * (1 - 0.18 * sin(u * pi)))
    pts = [(0, 0), (0, 46), (12, 34), (21, 54), (30, 50), (21, 30), (39, 30)]
    path(pts, F, 7, 1, True)
    path(pts, 0x151617)
    end()


def paperhead(a, b, t):
    sz = 92
    w1 = width(a, 77, "s")
    w2 = width(b, sz, "h") + 48
    trans(960, 192, min(1, 1600 / (w1 + 35 + w2)))
    c.translate(-960, -192)
    x = 960 - (w1 + 35 + w2) / 2
    q = P(t, 0.3)
    txt(a, x, 192 + (1 - q) * 35, 77, "s", K, "l", q)
    rect(x + w1 + 35, 144, w2 * P(t + 0.09, 0.34), 106, R)
    txt(b, x + w1 + 59, 195, sz, "h", F, "l", P(t + 0.1))
    end()


def icon(j, center_x, center_y, s=1, k=K):
    trans(center_x, center_y, s)
    q = 7
    if j == 0:
        rect(-64, -48, 128, 90, k, 1, 25, q)
        path([(-36, 45), (-42, 63), (-13, 43)], k, q)
        for i in (-1, 0, 1):
            circ(i * 28, -3, 7, R)
    elif j == 1:
        rect(-68, -49, 136, 98, k, 1, 8, q)
        circ(-29, -9, 13, k, 1, q)
        path([(-49, 25), (-42, 14), (-29, 11), (-16, 14), (-9, 25)], k, q)
        for y, w in [(-17, 37), (0, 30), (17, 17)]:
            line(9, y, 9 + w, y, R, q)
    elif j == 2:
        rect(-55, -50, 110, 106, k, 1, 9, q)
        line(-54, -18, 54, -18, k, q)
        for x in [-30, 30]:
            line(x, -60, x, -40, k, q + 1)
        tick(0, 18, 24, R, q + 1)
    elif j == 3:
        rect(-66, -49, 132, 98, k, 1, 12, q)
        path([(-64, -39), (0, 8), (64, -39)], R, q)
        line(-64, 39, -22, 0, k, q)
        line(64, 39, 22, 0, k, q)
    elif j == 4:
        rect(-53, -56, 106, 120, k, 1, 7, q)
        for i in range(3):
            line(-15, i * 31 - 27, 30, i * 31 - 27, k, q)
            circ(-32, i * 31 - 27, 5, R)
        rect(-24, -65, 48, 15, R, 1, 3)
    end()


def flow(lines):
    paperbg()
    u = P(2.72, 0.62, sm)
    if T < 2.92:
        paperhead(*lines[:2], 0.02)
    else:
        paperhead(*lines[2:4], 2.92)
    cam(1.0 + 0.035 * P(0.0, 4.35, sm))
    if u > 0.8:
        for i in range(2):
            x = 669 + i * 582
            p = P(3.19 + i * 0.24, 0.26)
            if p:
                arrow(x - 77, 625, x - 77 + 148 * p, 625, R, 7, 30 * p)
    for j in (0, 2, 1):
        a = [0.12, 0.67, 0.39][j]
        q = P(a, 0.45, pop)
        if q <= 0:
            continue
        x = lerp([721, 927, 1191][j], 378 + 582 * j, u)
        y = lerp([585, 641, 571][j], 623, u)
        if j == 1:
            y -= 110 * sin(pi * u)
        trans(
            x,
            y + 700 * (1 - q),
            0.88 + 0.12 * q,
            lerp([-13, 6, 11][j], [-3, 1.6, -1.9][j], u),
        )
        rect(-201, -172, 425, 381, B, 0.27, 6, blur=18)
        rect(-212, -189, 424, 378, 0xFFFDF5, 1, 4)
        line(-211, -181, 209, -181, R, 14)
        for l in range(4):
            line(-194, 38 + l * 37, 194, 38 + l * 37, 0x527AAA, 2, 0.13)
        txt("0" + str(j + 1), -178, -134, 35, "c", R, "l")
        icon(j, 0, -35, 1.24)
        txt(lines[4 + j], 0, 103, fit(lines[4 + j], 356, 60), "b", K)
        p = P(3.25 + 0.29 * j, 0.24, pop)
        if p:
            circ(185, -158, 52 * p, GR)
            tick(185, -158, 25, F, 8, p)
        end()
    if T < 2.77:
        ring(961, 613, 579, 342, P(1.38, 0.46, sm) * (1 - P(2.64, 0.13)))
    else:
        marker(754, 901, 417, P(4.03, 0.33))
    end()


@lru_cache(4)
def land(file, lon, lat, scale):
    data = json.loads(Path(file).read_text(encoding="utf-8-sig"))
    if data["type"] == "Feature":
        data = data["geometry"]
    if data["type"] not in ("Polygon", "MultiPolygon"):
        raise ValueError("Use a GeoJSON Polygon or MultiPolygon")
    p = sk.Path()
    p.setFillType(sk.PathFillType.kEvenOdd)
    for poly in (
        [data["coordinates"]] if data["type"] == "Polygon" else data["coordinates"]
    ):
        for ring_points in poly:
            p.addPoly(
                [
                    ((x - lon) * scale * cos(lat * pi / 180), (lat - y) * scale)
                    for x, y, *_ in ring_points
                ],
                True,
            )
    return p


def locator(lines, scene):
    paperbg()
    for i in range(-8, 9):
        line(960 + i * 114, 0, 960 + i * 114, H, K, 1, 0.13)
        line(0, 540 + 188 * i, W, 540 + 188 * i, K, 1, 0.13)
    trans(1280 + 37 * P(0.1, 2.17, sm), 530, 1 + P(0, 2.33, sm) * 0.19, -2)
    outline = land(scene["geojson"], *scene["pin"], scene["scale"])
    trans(7, 11)
    c.drawPath(outline, paint(K, 0.29, bl=10))
    end()
    c.drawPath(outline, paint(0x516956))
    c.drawPath(outline, paint(0xF6F4E9, 1, 7))
    c.drawPath(outline, paint(K, 1, 2))
    q = P(0.39, 0.42, pop)
    if q:
        circ(0, 0, 84 * q, R, 0.3)
        circ(0, 0, 72 * q, R, 0.8, 3)
        circ(0, 0, 24 * q, F)
        circ(0, 0, 19 * q, V)
        line(-16, 0, -478, 0, V, 4, 0.92)
    end()
    trans(434, 509, 1, -3)
    txt(lines[0], 0, -33, fit(lines[0], 586, 143, "h"), "h", K, "c", P(0.27))
    if T > 0.73:
        rect(-202, 61, 404 * P(0.73), 91, R)
        txt(lines[1], 0, 104, fit(lines[1], 376, 69), "b", F, "c", P(0.77))
    ring(0, 12, 335, 214, P(1.11, 0.54))
    end()


def dossier(a, b, start, t1, t2, d1, d2, no, scene):
    img(black)
    for i in range(16):
        line(48 + 125 * i, 0, 48 + 125 * i, H, 0xC7C3BE, 1, 0.15)
    for i in range(9):
        line(0, 50 + i * 125, W, 50 + i * 125, 0xC7C3BE, 1, 0.16)
    for x in [48, 1798]:
        for y in [175, 925]:
            line(x - 15, y, x + 15, y, F, 1, 0.58)
            line(x, y - 15, x, y + 15, F, 1, 0.58)
    txt(scene.get("header", "FIELD NOTES"), 100, 89, 21, "c", F, "l", 0.43)
    txt(scene.get("footer", ""), 1816, 991, 20, "c", F, "r", 0.37)
    q = P(start, 0.37)
    trans(
        960 - 2010 * (1 - q),
        541 + 88 * (1 - q),
        0.973 + 0.045 * P(start, 3.3, sm),
        1.1 - 6 * (1 - q),
    )
    rng = random.Random(12)
    for j in [1, 0]:
        trans(31 * j, 10 * j, 1, -2.6 * j)
        rect(-767, -300, 1556, 635, 0, 0.64, 1, blur=25)
        pts = [(-778, -317), (778, -317), (778, 310)] + [
            (x, 314 + rng.randint(-6, 6)) for x in range(774, -779, -9)
        ]
        p = sk.Path()
        p.addPoly(pts, True)
        c.save()
        c.clipPath(p, doAntiAlias=True)
        img(index, -780, -325, 1560, 666)
        for x in [-410, 322]:
            line(x, -308, x - 58, -64, F, 3, 0.24)
            line(x - 58, -64, x, 319, K, 5, 0.09)
        end()
        end()
    rect(-842, -211, 145, 105, 0xB7B3A8, 0.47)
    for j in range(11):
        line(-842 + j * 13, -199, -842 + j * 13, -110, K, 1, 0.24)
    txt(
        scene.get("chapter", "CHAPTER") + "  " + str(no),
        -682,
        -199,
        37,
        "c",
        0x921A20,
        "l",
    )
    line(-383, -196, 388, -196, 0x901A26, 2)
    circ(389, -196, 6, R)
    line(-686, 226, 698, 226, K, 2, 0.65)
    for o in (5, 0):
        trans(650 + o, -297 + o, 1, 11)
        pts = (
            [(-13, 59), (-13, -30)]
            + [
                (16 * cos(i * pi / 16 + pi), -29 + 16 * sin(i * pi / 16 + pi))
                for i in range(17)
            ]
            + [(16, 80)]
            + [
                (23 * cos(i * pi / 16) - 7, 80 + 23 * sin(i * pi / 16))
                for i in range(17)
            ]
            + [(-30, -52)]
            + [
                (30 * cos(i * pi / 16 + pi), -52 + 30 * sin(i * pi / 16 + pi))
                for i in range(17)
            ]
            + [(30, 33)]
        )
        path(pts, 0, 11, 0.45)
        if o == 0:
            path(pts, 0xE1DFD5, 7)
            path(pts, 0x646462, 2)
        end()
    size = min(111, math.floor(1340 / max(width(a, 1, "r"), width(b, 1, "r"))))
    for j, (s, t, d) in enumerate(((a, t1, d1), (b, t2, d2))):
        if T < t:
            continue
        n = round(len(s) * P(t, d, cl))
        y = -47 + j * size * 1.15
        txt(s[:n], -684, y, size, "r", 0x382E2A, "l")
        if (j == 0 and T < t2) or (j == 1 and (n < len(s) or int(T * 4) % 2)):
            rect(-679 + width(s[:n], size, "r"), y - size * 0.45, 6, size * 0.99, K)
    if scene.get("underline", True):
        marker(-684, 142, width(b, size, "r") - 0.04 * size, P(t2 + d2, 0.37), R, 11)
    end()
    vignette(0.49)


def phone(lines):
    paperbg()
    collapse = P(2.16, 0.69, sm)
    if T < 2.43:
        paperhead(*lines[:2], 0.69)
    else:
        paperhead(*lines[2:4], 2.43)
    trans(960, 658 - 56 * collapse, 0.92 + 0.21 * collapse)
    # hand-drawn phone
    rect(-141, -248, 282, 496, B, 0.18, 46, blur=12)
    rect(-149, -255, 298, 498, 0xFDFCF6, 1, 45)
    rect(-149, -255, 298, 498, K, 1, 45, 9)
    rect(-47, -238, 94, 17, K, 1, 9)
    line(-45, 211, 45, 211, K, 9)
    for i in range(3):
        trans(0, -106 + i * 101, 1 - collapse * 0.98)
        if collapse < 0.89:
            rect(-114, -38, 228, 76, K, 1, 12, 4)
            circ(-81, 0, 16, R, 0.8)
            line(-46, -7, 77, -7, K, 6)
            line(-46, 11, 40, 11, G, 5)
        end()
    q = P(2.79, 0.34, pop)
    if q:
        circ(0, -28, 80 * q, GR)
        tick(0, -28, 39, F, 12, P(2.87, 0.26))
        txt(lines[4], 0, 110, fit(lines[4], 247, 44), "b", K, "c", q)
    end()
    for i, (x, y) in enumerate(
        [(-550, 426), (537, 414), (-563, 804), (603, 814), (332, 653)]
    ):
        p = P(0.42 + i * 0.25, 0.33, pop)
        if p == 0 or collapse == 1:
            continue
        trans(
            960 + x * (1 - collapse),
            lerp(647, y, 1 - collapse) - 140 * (1 - p) - 70 * sin(collapse * pi),
            p * (1 - collapse),
            [-7, 9, 6, -8, 5][i] + 1.6 * sin(4 * T + i),
        )
        rect(-113, -89, 239, 192, 0, 0.23, 18, blur=12)
        rect(-119, -97, 238, 194, 0xFEFCF4, 1, 17)
        rect(-119, -97, 238, 194, K, 1, 17, 5)
        icon(i, 0, 0, 1.09)
        circ(113, -87, 32, R)
        txt("!", 113, -87, 46, "h")
        end()


def browser(title, section):
    rect(-700, -450, 3320, 2200, 0xF7F8FA)
    rect(-520, -200, 2980, 295, 0xE1E3E8)
    for n, color in enumerate([0xF07262, 0xFFBC41, 0x53BB82]):
        circ(20 + 42 * n, 37, 12, color)
    rect(180, 4, 1670, 69, F, 1, 34)
    txt(title, 250, 36, 30, "p", 0x596071, "l")
    rect(-500, 95, 3000, 129, F)
    line(-500, 224, 2400, 224, 0xCFD4DD)
    for i in range(3):
        line(53, 144 + i * 15, 99, 144 + i * 15, K, 5)
    txt(section, 149, 158, 54, "b", K, "l")
    circ(1670, 159, 38, 0x43496B)
    txt("G", 1670, 159, 36, "b")
    for i in range(3):
        circ(1781 + i * 14, 161, 4, G)


def inbox(lines, scene):
    cam(1.165 + 0.02 * P(0.0, 3.26, sm), -1.25, 952, 503 + P(1.09, 1.39, sm) * 320)
    browser("Messages    /    Requests", "Inbox")
    rect(186, 249, 1548, 1046, F, 1, 26)
    txt("Message requests", 264, 326, 52, "b", K, "l")
    rect(1332, 285, 272, 75, 0xE7F1FD, 1, 36)
    txt("Unread", 1468, 322, 34, "b", BL)
    for i, (s, t) in enumerate(zip(lines, [0.03, 0.7, 1.42, 2.09])):
        p = P(t, 0.36)
        if not p:
            continue
        trans(263 + 148 * (1 - p), 498 + i * 195)
        line(0, -106, 1372, -106, 0xDDE0E5, 2)
        if i % 2:
            circ(71, 0, 57, 0x2360D9)
            txt("f", 71, 12, 105, "a")
        else:
            rect(15, -57, 113, 113, 0xC92B72, 1, 31)
            rect(34, -38, 75, 75, F, 1, 24, 8)
            circ(71, 0, 17, F, 1, 7)
            circ(94, -21, 5, F)
        txt("Facebook" if i % 2 else "Instagram", 175, -37, 38, "b", K, "l")
        txt(s, 175, 27, fit(s, 1070, 45, "p"), "p", K, "l")
        circ(1318, 0, 13, BL)
        end()
    swoop(blend(1630, 1254, 1.73, 0.73), blend(568, 1035, 1.7, 0.74), P(2.61, 0.17))
    end()
    vignette(0.54)
    rect(0, 965, 1920, 115, B, 0.78)
    txt(scene.get("caption", "Illustrative messages"), 960, 1014, 41, "p", F)


def film(frame, burns):
    rng = random.Random(82 + frame // 2)
    for i in range(rng.randint(7, 22)):
        x = rng.randint(3, W)
        y = rng.randint(3, H)
        line(
            x,
            y,
            x + rng.randrange(5),
            y + rng.randrange(3),
            0xFFFAE2,
            rng.uniform(1, 3),
            rng.uniform(0.1, 0.44),
        )
    if rng.random() < 0.20:
        x = rng.randint(0, W)
        line(x, 0, x + 2, H, F, 1, rng.uniform(0.09, 0.24))
    for t in burns:
        u = (T - t + 0.155) / 0.32
        if 0 < u < 1:
            trans(2500 - 2910 * u, 500 + 341 * sin(u * 6.28), 1, 6 * sin(T * 15))
            c.scale(1.0, 1.61)
            p = sk.Paint(
                Shader=sk.GradientShader.MakeRadial(
                    (0, 0),
                    1480,
                    [
                        col(0xFFFFEF, 0.95),
                        col(0xFFDA69, 0.85),
                        col(0xF55A16, 0.42),
                        col(0xFA3415, 0.13),
                        0,
                    ],
                    [0, 0.24, 0.47, 0.74, 1],
                ),
                BlendMode=sk.BlendMode.kPlus,
            )
            c.drawRect(sk.Rect.MakeLTRB(-1600, -1700, 1600, 1700), p)
            end()
            rect(0, 0, W, H, 0xFFEBD8, 0.38 * sin(u * pi) ** 5)


def draw(i, seconds, duration, w, scene, frame_pixels, burns, fade):
    global c, T
    out = np.empty((w * 9 // 16, w, 4), np.uint8)
    surface = sk.Surface.MakeRasterDirect(
        sk.ImageInfo.MakeN32Premul(w, w * 9 // 16), out
    )
    c = surface.getCanvas()
    c.scale(w / W, w / W)
    c.clear(col(B))
    local = seconds - scene["start"]
    span = scene["end"] - scene["start"]
    preset = theme["presets"][scene["preset"]]
    progress = local / span
    T = progress * preset.get("length", span)
    lines = scene.get("lines", [])
    mode = preset["mode"]
    if mode == "chapter":
        dossier(*lines, 0, 0.32, 1.38, 1.03, 1.40, scene.get("number", "01"), scene)
    elif mode == "flow":
        flow(lines)
    elif mode == "phone":
        phone(lines)
    elif mode == "inbox":
        inbox(lines, scene)
    elif mode == "locator":
        locator(lines, scene)
    elif mode == "video":
        spec = {**theme["camera"], **preset, **scene}
        backdrop_video(frame_pixels, spec, progress)
        for row in preset["rows"]:
            row = row.copy()
            if spec.get("side") == "right":
                row["x"] = 1920 - row["x"]
            overlay(row, scene, span)
        if preset.get("arrows"):
            q = P(span * 0.43, 0.38)
            v = 858 + 11 * sin((T - span * 0.43) * 7)
            if q:
                for xx in (911, 1009):
                    arrow(xx, v, xx, v + 89 * q, F, 8, 33 * q)
    else:
        raise ValueError(mode)
    T = seconds
    film(i, burns)
    if fade:
        rect(0, 0, W, H, 0, P(max(0, duration - fade), fade * 0.88, sm))
    if scene.get("defocus") and 0 <= local < 0.165:
        cv.GaussianBlur(
            out, (0, 0), max(0.28, (1 - local / 0.165) ** 2 * 12 * w / W), dst=out
        )
    del c
    return out
