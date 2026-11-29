#!/usr/bin/env python3
"""Rev C assembly files: CPL (F side SMD, assembler format) and a BOM split SMD / THT.
    cpl_bom.py POS_FRONT.csv BOM.csv OUTDIR
POS_FRONT.csv is kicad-cli's pos export (csv, mm, front, SMD only); BOM.csv is rev_c/bom (draw_all.py).
"""
import csv
import os
import sys

pos, bom, out = sys.argv[1:4]
smd = {}
with open(pos) as f:
    for r in csv.DictReader(f):
        smd[r["Ref"]] = r
with open(os.path.join(out, "cpl_front_smd.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Val", "Package", "Mid X", "Mid Y", "Rotation", "Layer"])
    for ref in sorted(smd, key=lambda s: (s.rstrip("0123456789"), int("0" + s[len(s.rstrip("0123456789")):]))):
        r = smd[ref]
        w.writerow([ref, r["Val"], r["Package"], f'{float(r["PosX"]):.3f}mm', f'{float(r["PosY"]):.3f}mm',
                    f'{float(r["Rot"]):.1f}', "Top"])
rows, seen = [], set()
with open(bom) as f:
    for r in csv.DictReader(f):
        refs = r["refs"].split()
        seen.update(refs)
        kind = "SMD" if all(x in smd for x in refs) else ("THT" if not any(x in smd for x in refs) else "MIXED")
        rows.append([kind, ",".join(refs), r["qty"], r["value"], r["footprint"].split(":")[-1], r["candidate part"], r["note"]])
missing = sorted(set(smd) - seen)
if missing or any(x[0] == "MIXED" for x in rows):
    sys.exit(f"BOM / board mismatch: SMD refs not in BOM {missing}, mixed lines {[x[1] for x in rows if x[0] == 'MIXED']}")
rows.sort(key=lambda x: (x[0] != "SMD", x[1]))
with open(os.path.join(out, "bom_assembly.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Type", "Designator", "Qty", "Comment", "Footprint", "Part", "Note"])
    w.writerows(rows)
n_smd = sum(int(x[2]) for x in rows if x[0] == "SMD")
n_tht = sum(int(x[2]) for x in rows if x[0] == "THT")
print(f"CPL: {len(smd)} F-side SMD parts; BOM: {len(rows)} lines, {n_smd} SMD + {n_tht} THT parts")
