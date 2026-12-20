import sys, json, shutil
sys.path.insert(0, "/home/claude/shorts"); sys.path.insert(0, "/home/claude")
from lib import *
import render as R   # original planets scene (frame function)

P = "/home/claude/shorts/v001"
tim = json.load(open("/home/claude/timing.json"))
def Ts(i): return tim[i]["start"]
last = len(tim) - 1
DUR = Ts(last) + tim[last]["dur"] + 1.0
QUAKES = [(0.35, 12), Ts(11) + 0.05]
f = brand(R.frame, Ts(last), QUAKES)
if sys.argv[1] == "stills":
    stills(f, [float(x) for x in sys.argv[2:]], P)
else:
    shutil.copy("/home/claude/voice.wav", P + "_voice.wav")
    music(P, DUR + 0.5, pops=[d["start"] + 0.05 for d in tim[3:10]], whooshes=(0.2, Ts(11) - 0.6), seed=3)
    rumble(P + "_fx.wav", [0.35, Ts(11) + 0.05, Ts(last)], DUR)
    render(f, DUR, P, "/home/claude/out/BQ 001 Every Planet Fits Between Earth and Moon.mp4")
