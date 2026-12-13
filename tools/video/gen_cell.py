#!/usr/bin/env python3
"""python3 gen_cell.py NN [SPEAKER] -> labNN/colab_cell.txt (Colab cell 3 for the Arabic voice)."""
import sys, json, os
n = sys.argv[1]; spk = sys.argv[2] if len(sys.argv) > 2 else "Sarah"
sys.path.insert(0, f"/home/claude/video/lab{n}")
from ar_script import AR, spoken
lines = [dict(scene=i, idx=j, text=spoken(t)) for i, s in enumerate(AR) for j, t in enumerate(s)]
cell = f'''from voicetut_tts import VoiceTutTTS
import json, os
SPEAKER = "{spk}"  # change per run: any speaker from `voicetut --list-speakers`
tts = VoiceTutTTS.from_pretrained("mohammedaly22/VoiceTut-TTS")
LINES = json.loads(r\'\'\'{json.dumps(lines, ensure_ascii=False)}\'\'\')
os.makedirs("voice_ar", exist_ok=True)
man = {{"sentences": []}}
for L in LINES:
    f = f"s{{L['scene']}}_{{L['idx']}}.wav"
    tts.synthesize(L["text"], speaker=SPEAKER, output=os.path.join("voice_ar", f))
    man["sentences"].append({{"scene": L["scene"], "idx": L["idx"], "file": f, "text": L["text"]}})
    print("done", f)
json.dump(man, open("voice_ar/manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
!zip -qr voice_ar.zip voice_ar
import shutil
shutil.copy('voice_ar.zip', '/content/drive/MyDrive/prodbreak-voice/lab{n}_voice_ar.zip')
print('saved to Drive')'''
open(f"/home/claude/video/lab{n}/colab_cell.txt", "w").write(cell)
print(n, len(lines), "lines")
