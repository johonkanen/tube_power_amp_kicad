#!/usr/bin/env python3
"""Write build/revc/net_clearances.json for KiCadRoutingTools (--net-clearances): every net of a non-default
class with the clearance the router keeps from it (the outer-layer values of the DRU: 6.3 / 2.5 / 0.25 / 0.25 mm).
    python3 rev_c/tools/layout/net_clearances.py BOARD.kicad_pcb OUT.json"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CLASS_NETS = {}
exec(re.search(r"CLASS_NETS = \{.*?\n\}", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "placement.py")).read(),
               re.S).group(0))
VAL = {"HV1250": 6.45, "HV450": 2.5, "BIAS80": 0.25, "HTR": 0.25}   # BIAS80: B4 under solder mask (placement.py)
# HV1250: the DRU says 6.3 mm; the router gets 6.45 because KRT came 0.08 mm short of 6.3 next to the OT_B lane's
# 45-degree segment (front-band pass 5). Router margin only; the DRC rule is unchanged.
txt = open(sys.argv[1]).read()
names = set(re.findall(r'\(net \d+ "([^"]*)"\)', txt)) | set(re.findall(r'\(net "([^"]*)"\)', txt))
out = {}
for cls, nets in CLASS_NETS.items():
    if cls in VAL:
        for n in names:
            if n.rsplit("/", 1)[-1] in nets:
                out[n] = VAL[cls]
os.makedirs(os.path.dirname(sys.argv[2]), exist_ok=True)
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(f"{sys.argv[2]}: {len(out)} nets")
