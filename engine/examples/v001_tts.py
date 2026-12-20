import json, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro

LINES = [
    "You could fit every planet in the solar system... between Earth and the Moon.",
    "When the Moon is at its farthest, the gap is about four hundred thousand kilometers.",
    "Now, line up the planets.",
    "Mercury.", "Venus.", "Mars.", "Jupiter.", "Saturn.", "Uranus.", "And Neptune.",
    "Side by side, they add up to about three hundred eighty thousand kilometers.",
    "They fit. With about seventeen thousand kilometers to spare.",
    "Follow Brainquake for more facts that break your brain.",
]
GAPS = [0.35, 0.3, 0.2, 0.12, 0.12, 0.12, 0.12, 0.12, 0.12, 0.35, 0.35, 0.45, 0.6]
k = Kokoro("/home/claude/models/kokoro.onnx", "/home/claude/models/voices.bin")
out, gap = [], 0.35
info = []
t = 0.3
sr = 24000
audio = [np.zeros(int(sr * t), dtype=np.float32)]
for i, line in enumerate(LINES):
    s, sr = k.create(line, voice="am_michael", speed=1.12, lang="en-us")
    info.append({"i": i, "start": t, "dur": len(s) / sr, "text": line})
    g=GAPS[i]
    audio += [s.astype(np.float32), np.zeros(int(sr * g), dtype=np.float32)]
    t += len(s) / sr + g
sf.write("/home/claude/voice.wav", np.concatenate(audio), sr)
json.dump(info, open("/home/claude/timing.json", "w"), indent=1)
print(json.dumps(info, indent=1), "total", t)
