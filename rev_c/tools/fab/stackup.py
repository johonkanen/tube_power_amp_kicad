#!/usr/bin/env python3
"""Write the rev C stack-up and title block into the board file (idempotent; route_chain.sh runs it last).
    stackup.py BOARD.kicad_pcb
1.6 mm 4-layer, 1 oz (35 um) copper on ALL four layers: the heater pours on In1 / In2 carry up to 1.6 A per tube.
Thin prepregs outside, thick core inside: In1 is 1.24 mm of FR-4 from B (the In1 450 V trunks under the B plate
lanes), In2 0.21 mm from B (hence the In2 track ban round the lanes, plate_copper.py). The job file carries this.
"""
import re
import sys

STACKUP = """		(stackup
			(layer "F.SilkS" (type "Top Silk Screen"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "prepreg") (thickness 0.2104) (material "FR4 7628") (epsilon_r 4.4) (loss_tangent 0.02))
			(layer "In1.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 2" (type "core") (thickness 1.02) (material "FR4") (epsilon_r 4.6) (loss_tangent 0.02))
			(layer "In2.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 3" (type "prepreg") (thickness 0.2104) (material "FR4 7628") (epsilon_r 4.4) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen"))
			(copper_finish "None")
			(dielectric_constraints no)
		)
"""
TITLE = """	(title_block
		(title "Tube power amp, 4x EL34 / KT88")
		(rev "C")
		(comment 1 "1.6 mm 4 layers, 1 oz copper on all layers")
	)
"""

p = sys.argv[1]
t = open(p).read()
t = re.sub(r"\t\t\(stackup\n.*?\n\t\t\)\n", "", t, flags=re.S)
t = re.sub(r"\t\(title_block\n.*?\n\t\)\n", "", t, flags=re.S)
assert t.count("\t(setup\n") == 1 and t.count("\t(paper ") == 1
t = t.replace("\t(setup\n", "\t(setup\n" + STACKUP, 1)
t = re.sub(r"(\t\(paper [^\n]*\n)", lambda m: m.group(1) + TITLE, t, count=1)
open(p, "w").write(t)
print(f"{p}: stack-up (1 oz x4, 0.21 / 1.02 / 0.21 mm) and title block rev C")
