#!/usr/bin/env python3
"""Caption-free video, one picture, EN + AR audio. Needs /tmp/vid/audio (EN) and /tmp/vid_ar/audio (AR)."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
os.environ["NOCAP"] = "1"
import os as _o; sys.path.insert(0, _o.environ.get("LABDIR", "/home/claude/video/lab03")); sys.path.insert(0, "/home/claude/video")
import render as R
from script import BEATS
OUT = "/tmp/vid_nc"; FPS = 30; SR = 24000
NAME = sys.argv[1] if len(sys.argv) > 1 else "Lab03-service-wont-start-or-stay-up"
os.makedirs(OUT, exist_ok=True)
scenes = []
for b in BEATS:
    if b["scene"] not in scenes: scenes.append(b["scene"])
beat_dur = {}
for sc in scenes:
    R.main(sc)
    beat_dur.update({int(k): v for k, v in json.load(open(f"{OUT}/beat_dur_{sc}.json")).items()})
os.makedirs(f"{OUT}/scenes", exist_ok=True)
for sc in scenes:
    tmp, final = f"{OUT}/scenes/{sc}.tmp.mp4", f"{OUT}/scenes/{sc}.mp4"
    if os.path.exists(final): continue
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/frames/{sc}.txt",
                    "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                    "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], check=True)
    os.rename(tmp, final); print("scene", sc, flush=True)
def narration(src, dst):
    chunks = []
    for i, b in enumerate(BEATS):
        data, sr = sf.read(f"{src}/audio/b{i:02d}.wav"); assert sr == SR
        n = int(round(beat_dur[i] * SR)); buf = np.zeros(n, dtype=np.float32); lead = int(0.3 * SR)
        seg = data.astype(np.float32)[: n - lead]; buf[lead: lead + len(seg)] = seg; chunks.append(buf)
    sf.write(dst, np.concatenate(chunks), SR)
narration("/tmp/vid", f"{OUT}/en.wav"); narration("/tmp/vid_ar", f"{OUT}/ar.wav")
with open(f"{OUT}/scenes.txt", "w") as fh:
    for sc in scenes: fh.write(f"file '{OUT}/scenes/{sc}.mp4'\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/scenes.txt", "-c", "copy", f"{OUT}/silent.mp4"], check=True)
def mux(out, tracks):
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/silent.mp4"]
    for t in tracks: cmd += ["-i", f"{OUT}/{t[0]}.wav"]
    cmd += ["-map", "0:v"] + sum([["-map", f"{k+1}:a"] for k in range(len(tracks))], [])
    cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "160k"]
    for k, t in enumerate(tracks):
        cmd += [f"-metadata:s:a:{k}", f"language={t[1]}", f"-metadata:s:a:{k}", f"title={t[2]}",
                f"-disposition:a:{k}", "default" if k == 0 else "0"]
    cmd += ["-movflags", "+faststart", out + ".tmp.mp4"]
    subprocess.run(cmd, check=True); os.rename(out + ".tmp.mp4", out)
EN = ("en", "eng", "English"); AR = ("ar", "ara", "Arabic")
mux(f"{OUT}/{NAME}.mp4", [EN, AR])
mux(f"{OUT}/{NAME}-EN.mp4", [EN])
mux(f"{OUT}/{NAME}-AR.mp4", [AR])
print("total seconds", round(sum(beat_dur.values()), 1))
