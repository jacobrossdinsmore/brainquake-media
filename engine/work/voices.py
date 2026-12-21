import sys; from common import *; from scripts import S
import re
for n,(l,g,h) in S.items():
    sp=[re.sub(r"\{([^|]*)\|[^}]*\}", r"\1", x) for x in l+[CTA]]
    info,T=tts(sp,g+[.6],f"{HERE}/v{n:03d}"); print(n,round(T+.4,1),[round(d["start"],2) for d in info])
