#!/usr/bin/env python3
"""voice_ar/ (sentence wavs from Colab) -> /tmp/vid_ar/audio/bNN.wav + meta.json (per-sentence durations)."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
import os as _o; sys.path.insert(0, _o.environ.get("LABDIR", "/home/claude/video/lab03")); sys.path.insert(0, "/home/claude/video")
from ar_script import AR
SRC = sys.argv[1]; OUT = "/tmp/vid_ar/audio"; SR = 24000; GAP = 0.25
os.makedirs(OUT, exist_ok=True); os.makedirs("/tmp/vid_ar/rs", exist_ok=True)
meta = []
for i, sents in enumerate(AR):
    parts, durs = [], []
    for j, _ in enumerate(sents):
        p = f"{SRC}/s{i}_{j}.wav"
        data, sr = sf.read(p)
        if data.ndim > 1: data = data.mean(axis=1)
        if sr != SR:
            q = f"/tmp/vid_ar/rs/s{i}_{j}.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-ar", str(SR), "-ac", "1", q], check=True)
            data, _ = sf.read(q)
        data = data.astype(np.float32)
        # trim leading/trailing near-silence
        thr = 0.01 * max(np.abs(data).max(), 1e-6)
        idx = np.where(np.abs(data) > thr)[0]
        if len(idx): data = data[max(idx[0] - int(0.03 * SR), 0): idx[-1] + int(0.08 * SR)]
        gap = np.zeros(int(GAP * SR), dtype=np.float32)
        seg = np.concatenate([data, gap]); parts.append(seg); durs.append(len(seg) / SR)
    full = np.concatenate(parts)
    sf.write(f"{OUT}/b{i:02d}.wav", full, SR)
    meta.append({"i": i, "dur": len(full) / SR, "sr": SR, "sents": durs})
json.dump(meta, open(f"{OUT}/meta.json", "w"))
print("beats", len(meta), "total audio s", round(sum(m["dur"] for m in meta), 1))
