"""Original synth bed and foley. Write stereo PCM in bounded blocks."""

import math

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

sr = 48000


def block(duration, start, stop, cues, levels):
    n = stop - start
    rng = np.random.default_rng(38 + start)
    music = np.zeros((n, 2), np.float32)
    fx = music.copy()
    offset = start / sr

    def unit(y):
        return y / max(0.0001, abs(y).max())

    def noise(t, lo, hi):
        x = rng.normal(size=len(t))
        return unit(sosfilt(butter(2, [lo, hi], "bandpass", fs=sr, output="sos"), x))

    def tm(d):
        return np.arange(round(sr * d), dtype=np.float32) / sr

    def add(dst, y, start, vol, pan=0):
        i = round(sr * (start - offset))
        j = min(n, i + len(y))
        if j <= 0 or i >= n:
            return
        if i < 0:
            y = y[-i:]
            i = 0
        y = y[: j - i] * vol
        dst[i:j, 0] += y * (1 - pan) ** 0.5
        dst[i:j, 1] += y * (1 + pan) ** 0.5

    def tone(midi):
        return 440 * 2 ** ((midi - 69) / 12)

    tau = 2 * math.pi

    def key(start, midi, g, pan=0):
        t = tm(3.75)
        f = tau * tone(midi)
        y = t * 0.0
        for h, w in [(1, 1), (2, 0.34), (3, 0.15), (4, 0.078), (5, 0.05), (7, 0.03)]:
            a = f * h * (1 + 0.00016 * h * h) * t
            y += (
                w
                * (np.sin(a) + 0.44 * np.sin(a * 1.002 + 0.12))
                * np.exp(-t * (1.03 + 0.55 * h))
            )
        y += (noise(t, 660, 2900) * np.exp(-60 * t)) * 0.1
        y *= 1 - np.exp(-310 * t)
        add(music, unit(y), start, g, pan)

    def pad(start, midi, volume, d, pan):
        t = tm(d + 1.05)
        f = tau * tone(midi)
        env = (
            np.minimum(np.clip(t / 0.85, 0, 1), np.clip((d + 1.05 - t) / 1.19, 0, 1))
            ** 1.32
        )
        y = sum(
            np.sin(
                f * t * q
                + rng.uniform(0, tau)
                + 0.21 * np.sin(t * rng.uniform(1, 3))
                + 0.04 * np.sin(2 * f * t)
            )
            for q in [1.001, 0.998, 1]
        )
        add(music, unit(y) * env, start, volume, pan)

    chords = [
        [38, 53, 57, 60, 64],
        [34, 53, 57, 60, 62],
        [41, 53, 57, 60, 67],
        [36, 52, 55, 60, 62],
        [31, 50, 53, 57, 58],
        [34, 50, 53, 57, 60],
        [38, 53, 57, 60, 64],
        [36, 52, 55, 60, 62],
        [34, 53, 57, 60, 62],
        [36, 52, 55, 60, 62],
        [38, 53, 57, 60, 64],
        [33, 52, 55, 57, 61],
        [34, 53, 57, 60, 62],
        [36, 52, 55, 60, 64],
        [38, 53, 57, 60, 64],
        [41, 53, 57, 60, 67],
        [31, 50, 53, 57, 58],
        [34, 50, 53, 57, 60],
        [38, 53, 57, 60, 64],
        [36, 52, 55, 60, 62],
        [34, 53, 57, 60, 62],
        [36, 52, 55, 60, 64],
        [41, 53, 57, 60, 67],
        [41, 53, 57, 60, 65],
    ]
    d = 2.91
    for i in range(
        max(0, math.floor((offset - 7) / d)),
        math.ceil((stop / sr + 1) / d) if levels["music"] else 0,
    ):
        ch = chords[i % len(chords)]
        pos = i * d
        for j, m in enumerate(ch):
            pad(
                pos - 0.21 + j * 0.022,
                m,
                [0.041, 0.014, 0.014, 0.011, 0.008][j],
                d,
                [0, -0.54, 0.58, 0.36, -0.37][j],
            )
        key(pos + 0.027, ch[0] + 12, 0.034, 0.03)
        key(pos + 0.06, ch[2 if i % 3 else 1] + 12, 0.045, -0.24)
        if i % 4 != 3:
            key(pos + d * 0.5, ch[4] + (12 if i % 3 == 0 else 0), 0.032, 0.36)
        if i in (3, 6, 9, 13, 14, 16, 19, 21):
            key(pos + d * 0.75, ch[3] + 12, 0.021, -0.21)
        if 4 <= i <= 21:
            for j in (0, 1, 2, 3):
                t = tm(0.54)
                h = unit(
                    np.sin(tau * (tone(ch[0]) * t + 1.1 * (1 - np.exp(-29 * t))))
                    * (1 - np.exp(-146 * t))
                    * np.exp(-10 * t)
                )
                add(music, h, pos + j * d / 4, 0.042 if j in [0, 2] else 0.019)
                if 9 <= i <= 20:
                    a = noise(t, 3900, 9500) * np.exp(-t * 31)
                    add(
                        music, unit(a), pos + j * d / 4 + d / 8, 0.008, (-1) ** j * 0.15
                    )
    for side in [0, 1] if levels["music"] else []:
        t = tm(2.3)
        rv = noise(t, 150, 5800) * np.exp(-2.6 * t) * np.minimum(1, 30 * t)
        rv = rv / np.sqrt(np.sum(rv**2))
        music[:, side] += 0.32 * fftconvolve(music[:, side], rv, mode="full")[:n]

    def click(at, v=0.045, pan=0):
        t = tm(0.094)
        f = rng.uniform(540, 910)
        y = (
            noise(t, 1200, 7350) * np.exp(-140 * t)
            + 0.29 * np.sin(tau * f * t) * np.exp(-85 * t)
            + 0.09 * np.sin(tau * f * 3 * t) * np.exp(-105 * t)
        )
        add(fx, unit(y), at, v, pan)

    def tap(at, v=0.079, pan=0):
        click(at, v, pan)
        click(at + 0.044, v * 0.48, pan)

    def thud(at, level=0.074):
        t = tm(1.12)
        y = np.sin(tau * (51 * t + 2.6 * (1 - np.exp(-32 * t)))) * np.exp(-5 * t)
        y += noise(t, 50, 200) * 0.26 * np.exp(-4 * t)
        add(fx, unit(y) * (1 - np.exp(-t * 380)), at, level)

    def sweep(at, v=0.057, dur=0.48, paper=False):
        t = tm(dur)
        x = t / dur
        a = noise(t, 165, 850 if not paper else 3800)
        b = noise(t, 900, 5500 if not paper else 9300)
        y = (a + 0.29 * b) * (np.sin(np.pi * x) ** 3)
        if paper:
            y *= 0.08 + 0.92 * np.abs(np.sin(140 * t + 2 * np.sin(58 * t)) ** 3)
        for j in [0, 1]:
            add(
                fx,
                unit(y) * ((1 - j) * (1 - x) + j * x),
                at - dur * 0.54 + 0.006 * j,
                v,
                (j - 0.5) * 1.5,
            )

    def pop(at, f=530, v=0.055):
        t = tm(0.33)
        y = (
            np.sin(tau * f * (t - 0.012 * (1 - np.exp(-50 * t))))
            * np.exp(-21 * t)
            * (1 - np.exp(-135 * t))
        )
        add(fx, unit(y), at, v)

    def keys(t1, t2, total, vol):
        for i in range(total):
            tt = t1 + (i + rng.uniform(-0.21, 0.21)) * (t2 - t1) / total
            click(tt, vol * rng.uniform(0.6, 1), rng.uniform(-0.32, 0.32))
            click(tt + 0.022, vol * 0.29)

    def write(t1, t2):
        t = tm(t2 - t1)
        a = noise(t, 1300, 5900) * (
            0.24 + 0.66 * np.abs(np.sin(25 * t)) + 0.1 * np.cos(110 * t)
        )
        add(
            fx,
            unit(a) * (np.sqrt(np.maximum(0, np.sin(np.pi * t / (t2 - t1))))),
            t1,
            0.035,
            -0.24,
        )

    for at, name in cues:
        if not levels["fx"] or not offset - 2 <= at < stop / sr + 0.4:
            continue
        if name == "paper":
            sweep(at, 0.094, 0.42, True)
        elif name == "write":
            write(at, at + 0.39)
        elif name == "keys":
            keys(at, at + 0.71, 10, 0.074)
        elif name == "pop":
            pop(at, rng.choice([441, 554, 662]), 0.043)
        elif name == "tap":
            tap(at, 0.059)
        elif name == "thud":
            thud(at)
        elif name == "sweep":
            sweep(at, 0.058)
        else:
            raise ValueError(name)
    t = np.arange(start, stop) / sr
    fade = np.clip(np.minimum(t / 0.2, (duration - t) / 0.97), 0, 1)
    return music * (fade * levels["music"])[:, None] + fx * levels["fx"]


def compose(path, duration, cues, levels):
    # Crossfade neighbouring blocks so synth tails never stop on a block boundary.
    end = round(sr * duration)
    chunk = 24 * sr
    overlap = 2 * sr
    tail = None
    with sf.SoundFile(str(path), "w", sr, 2, subtype="FLOAT") as out:
        for start in range(0, end, chunk):
            stop = min(end, start + chunk + overlap)
            buf = block(duration, start, stop, cues, levels)
            if tail is not None:
                w = np.linspace(0, 1, len(tail))[:, None]
                buf[: len(tail)] = tail * (1 - w) + buf[: len(tail)] * w
            out.write(buf[:chunk])
            tail = buf[chunk:].copy()
