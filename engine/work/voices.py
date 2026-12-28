import sys, re; from common import *; from scripts import S
for n in [int(x) for x in sys.argv[1:]] or S:
    l, g, h = S[n]
    sp = [re.sub(r"\{([^|]*)\|[^}]*\}", r"\1", x) for x in l + [CTA]]
    info, T = tts(sp, g + [.6], f"{HERE}/v{n:03d}"); print(n, round(T + .4, 1), [round(d["start"], 2) for d in info])
