"""Build a 48 kHz 24-bit stereo audio bed combining speech-ducked BGM and curated vintage docuvlog foley."""

import argparse
import json
import math
import subprocess as sp
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, resample_poly, sosfilt

SR = 48000

# Curated vintage docuvlog foley bank (excludes harsh shutter.wav, scroll_burst.wav, hit.wav, slash.wav)
FOLEY_BANK = {
    "click": [("click.wav", 0.055, 0.01, 0.35)],
    "shutter": [("camera.wav", 0.056, 0.015, 0.50)],
    "whoosh": [
        ("whoosh-short.wav", 0.052, 0.22, 0.85),
        ("mid-whoosh.wav", 0.050, 0.18, 0.78),
        ("air-whoosh.wav", 0.048, 0.16, 0.72),
    ],
    "sweep": [("air-whoosh.wav", 0.052, 0.18, 0.78), ("mid-whoosh.wav", 0.050, 0.18, 0.78)],
    "pencil": [("pencil-write-short.wav", 0.054, 0.02, 0.60), ("pencil-write-long.wav", 0.052, 0.02, 0.95)],
    "write": [("pencil-write-short.wav", 0.054, 0.02, 0.60), ("marker-short.wav", 0.050, 0.02, 0.38)],
    "marker": [
        ("marker-short.wav", 0.056, 0.02, 0.40),
        ("marker-quick.wav", 0.054, 0.015, 0.32),
        ("marker-circle.wav", 0.056, 0.03, 0.85),
    ],
    "paper": [
        ("paper-slide.wav", 0.054, 0.08, 0.60),
        ("paper-flip-2.wav", 0.052, 0.06, 0.62),
        ("paper-snap.wav", 0.050, 0.05, 0.65),
        ("paper-flip-3.wav", 0.052, 0.06, 0.60),
    ],
    "keys": [("typing-burst.wav", 0.052, 0.01, 0.64), ("key-tap.wav", 0.048, 0.005, 0.24)],
    "type": [("typewriter.wav", 0.052, 0.01, 0.95), ("typing-burst.wav", 0.050, 0.01, 0.64)],
    "burn": [("burn-1.wav", 0.052, 0.10, 0.65), ("burn-2.wav", 0.052, 0.12, 0.70)],
    "tap": [("key-tap.wav", 0.048, 0.005, 0.24), ("click.wav", 0.046, 0.008, 0.28)],
    "pop": [("click.wav", 0.048, 0.008, 0.25)],
}


def _resample(arr: np.ndarray, rate: int) -> np.ndarray:
    if rate == SR:
        return arr.astype(np.float32)
    g = math.gcd(rate, SR)
    return resample_poly(arr, SR // g, rate // g, axis=0).astype(np.float32)


def _load_foley(path: Path, target_rms: float, max_dur: float) -> np.ndarray:
    data, rate = sf.read(str(path), always_2d=True, dtype="float32")
    mono = _resample(data.mean(axis=1), rate)
    mono = mono[: round(max_dur * SR)].copy()
    mono -= mono.mean()
    fi, fo = min(len(mono) // 6, 120), min(len(mono) // 4, 1400)
    if fi > 1:
        mono[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    if fo > 1:
        mono[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
    rms = float(np.sqrt(np.mean(mono * mono)))
    peak = float(np.max(np.abs(mono)))
    gain = min(target_rms / max(rms, 1e-6), 0.28 / max(peak, 1e-6))
    return (mono * gain).astype(np.float32)


def _soft_scroll(sfx_dir: Path) -> np.ndarray:
    raw = _load_foley(sfx_dir / "paper-slide.wav", 0.030, 0.34)
    y = sosfilt(butter(2, 180, "highpass", fs=SR, output="sos"),
                sosfilt(butter(2, 2400, "lowpass", fs=SR, output="sos"), raw)).astype(np.float32)
    env = np.maximum(0.0, np.sin(np.pi * np.linspace(0.0, 1.0, len(y), dtype=np.float32))) ** 1.4
    y *= env
    rms = float(np.sqrt(np.mean(y * y)))
    return (y * (0.024 / rms)).astype(np.float32) if rms > 1e-6 else y


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path, help="Source talking-head video for speech ducking.")
    ap.add_argument("plan", type=Path, help="edit.json containing top-level 'sounds' cues.")
    ap.add_argument("sfx_dir", type=Path, help="Folder containing foley WAV files.")
    ap.add_argument("output", type=Path, help="Destination 24-bit stereo WAV path.")
    ap.add_argument("--bgm", type=Path, default=None, help="Background music WAV path (e.g. bgm-default.wav). Omit or pass --no-bgm when source already has BGM.")
    ap.add_argument("--no-bgm", action="store_true", help="Skip BGM and render curated vintage SFX only (use when source video already has baked-in BGM).")
    ap.add_argument("--voice-boost-db", type=float, default=8.0, help="Expected dB lift applied to source voice in AE.")
    ap.add_argument("--fx-gain", type=float, default=1.45, help="Linear gain multiplier for foley cues.")
    args = ap.parse_args()

    tmp_voice = args.output.with_name("_tmp_voice_env.wav")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sp.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(args.source),
            "-vn", "-ac", "2", "-ar", str(SR), "-acodec", "pcm_s16le", str(tmp_voice)], check=True)
    voice, _ = sf.read(str(tmp_voice), dtype="float32")
    tmp_voice.unlink(missing_ok=True)

    v_mono = voice.mean(axis=1)
    n_samples = len(v_mono)
    dur = n_samples / SR

    hop = SR // 100
    v_pad = np.pad(v_mono, (0, (-n_samples) % hop))
    rms_100 = np.sqrt(np.mean(v_pad.reshape(-1, hop) ** 2, axis=1) + 1e-12)
    p10_db = 20 * math.log10(float(np.percentile(rms_100, 10)) + 1e-12)
    active_rms = float(np.percentile(rms_100, 75))
    boosted_active_db = 20 * math.log10(active_rms) + args.voice_boost_db

    if args.no_bgm or args.bgm is None:
        buf = np.zeros((n_samples, 2), dtype=np.float32)
    else:
        if p10_db > -38.0:
            print(f"WARNING: Source noise floor p10={p10_db:.1f} dBFS (> -38 dB) -> source likely already has baked-in BGM! Consider --no-bgm.")
        bgm, bsr = sf.read(str(args.bgm), dtype="float32")
        if bgm.ndim == 1:
            bgm = np.stack([bgm, bgm], axis=1)
        bgm = _resample(bgm[:, :2], bsr)
        if len(bgm) < n_samples:
            bgm = np.tile(bgm, (n_samples // len(bgm) + 1, 1))
        bgm = bgm[:n_samples].copy()
        bgm_rms = float(np.sqrt(np.mean(bgm ** 2) + 1e-12))

        # Duck BGM ~11.5 dB below boosted active speech, rise ~4 dB in pauses
        duck_target_db = boosted_active_db - 11.5
        base_target_db = boosted_active_db - 7.5
        duck_gain = (10 ** (duck_target_db / 20.0)) / bgm_rms
        base_gain = (10 ** (base_target_db / 20.0)) / bgm_rms

        peak_env = maximum_filter1d(rms_100, size=18)
        speech_active = np.clip((peak_env - active_rms * 0.22) / (active_rms * 0.55), 0.0, 1.0)
        smooth_speech = uniform_filter1d(speech_active, size=35)
        env_100 = base_gain * (1.0 - smooth_speech) + duck_gain * smooth_speech
        env = np.interp(np.arange(n_samples, dtype=np.float32), np.linspace(0, n_samples - 1, len(env_100)), env_100).astype(np.float32)

        t = np.arange(n_samples, dtype=np.float32) / SR
        fade = np.clip(np.minimum(t / 0.40, (dur - t) / 1.15), 0.0, 1.0)
        buf = bgm * (env * fade)[:, None]

    plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
    cues = sorted(plan.get("sounds", []))
    counts = {}
    for idx, (at, name) in enumerate(cues):
        pan = [-0.18, 0.16, -0.10, 0.12, 0.0][idx % 5]
        if name == "scroll" and (args.sfx_dir / "paper-slide.wav").exists():
            y, lead = _soft_scroll(args.sfx_dir), 0.08
        else:
            variants = FOLEY_BANK.get(name)
            if not variants:
                continue
            fname, rms, lead, max_d = variants[counts.get(name, 0) % len(variants)]
            counts[name] = counts.get(name, 0) + 1
            fp = args.sfx_dir / fname
            if not fp.exists():
                continue
            y = _load_foley(fp, rms, max_d)
        a = round((at - lead) * SR)
        i, j = max(0, a), min(n_samples, a + len(y))
        if j > i:
            seg = y[i - a : j - a] * args.fx_gain
            buf[i:j, 0] += seg * ((1.0 - pan) ** 0.5)
            buf[i:j, 1] += seg * ((1.0 + pan) ** 0.5)

    pk = float(np.max(np.abs(buf)))
    if pk > 0.85:
        buf *= 0.85 / pk
    sf.write(str(args.output), buf, SR, subtype="PCM_24")
    out_rms = 20 * math.log10(float(np.sqrt(np.mean(buf ** 2))) + 1e-12)
    out_pk = 20 * math.log10(float(np.max(np.abs(buf))) + 1e-12)
    print(f"Wrote {args.output} ({dur:.2f}s, RMS={out_rms:.1f} dBFS, Peak={out_pk:.1f} dBFS, cues={len(cues)})")


if __name__ == "__main__":
    main()
