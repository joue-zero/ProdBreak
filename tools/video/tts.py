import json, os, sys
import soundfile as sf
import os as _o; sys.path.insert(0, _o.environ.get("LABDIR", "/home/claude/video/lab03")); sys.path.insert(0, "/home/claude/video")
from script import BEATS
if sys.argv[1] == "meta":   # write /tmp/vid/audio/meta.json once all beats are synthesized
    meta = []
    for i, b in enumerate(BEATS):
        data, sr = sf.read(f"/tmp/vid/audio/b{i:02d}.wav"); meta.append({"i": i, "dur": len(data) / sr, "sr": sr})
    json.dump(meta, open("/tmp/vid/audio/meta.json", "w")); print("meta", len(meta)); sys.exit()
shard, nshards = int(sys.argv[1]), int(sys.argv[2])
os.makedirs("/tmp/vid/audio", exist_ok=True)
from kokoro_onnx import Kokoro
k = Kokoro("/tmp/tts/kokoro.onnx", "/tmp/tts/voices.bin")
for i, b in enumerate(BEATS):
    if i % nshards != shard: continue
    path = f"/tmp/vid/audio/b{i:02d}.wav"
    if os.path.exists(path) and os.path.getsize(path) > 1000: continue
    samples, sr = k.create(b["say"], voice="af_heart", speed=1.0, lang="en-us")
    sf.write(path + ".tmp.wav", samples, sr); os.rename(path + ".tmp.wav", path)
    print(i, round(len(samples) / sr, 2), flush=True)
