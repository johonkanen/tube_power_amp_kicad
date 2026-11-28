#!/usr/bin/env python3
"""Power amp rev C: the west-gate runs, drawn and locked (finishing pass; before this the router drew them, wiggly
and different every run).

    tools/p2k/bin/kipy rev_c/tools/layout/west_copper.py IN.kicad_pcb OUT.kicad_pcb

Nets: BIAS1 / BIAS2 (op amp channels 1 / 2 -> grid leaks R101 / R105), K1 / KELV1 (V1's shunt R104 -> ADC1's
front filter R306 / R307), K2 / KELV2 (V2's shunt R108 -> ADC1's rear filter R308 / R309), and the cathode
copper round both shunts (tube pins 1 / 8, shunt, S3M, test pads). Chassis mm, as channel_copper.py.

The gate: every net between the front band and the sockets crosses the plate-lane band on F (no vias there), and
the only F path past the clamps west of DRV_A's F column (x 384.8, 2.5 mm) is the strip x 378-382. Five vias sit
on one 45-degree line there (BIAS1, K1, KELV1, K2, KELV2 from south-west to north-east, 0.68 mm apart on each
axis), so that:
- on B the four sense nets leave east (each lane 0.68 mm from the next via), close up to 0.4 mm lanes behind the
  op amps (y 140.0 / 140.4 / 140.8 / 141.2) and run to ADC1, in the order of R306-R309's pads (K1, KELV1, K2, KELV2 south to north);
- on F all five leave north-west as parallel rays (0.5 mm pitch) through the corridor between OT_B's clamp D105
  and V2's plate pin 3 (each ray steps north from its via first, so the rays close up from 0.96 to 0.5 mm).
BIAS2's via is south-east of the line (it arrives on B from the south-east); it goes north on F along DRV_A
(2.8 mm), through J103's HTR1 tab gap, round C102's grid pad to R105. R105 is turned 180 degrees (placement.py),
so its BIAS2 pad is the east one and BIAS2 does not cross GRID2.

At V2: K2's ray turns west into R108's K2 pad (the Kelvin point), KELV2's runs up between R108 and V2's pin 1
into N102 and on west of TP103 to TP104. BIAS1, K1 and KELV1 turn west under D108 (y 157-158), north west of it
(the strip between D108 and DRV_A's F column at x 334) to three vias, and west on B under DRV_A (y 166.6-168:
between OT_A's B fence and R103's 450 V pads). BIAS1 comes up at R101; K1 / KELV1 come up east of V1's plate pin
and run west on F between the clamps and V1's pin 3 (y 154.5 / 155.9) into TP101 / TP102.

Cathode copper (0.6 mm, up to 0.15 A): each tube's pins 1 and 8 are tied on B inside the pin circle. V1: pin 1 on
F down between D107 and R104 into R104's K pad, a branch to D107, R104 on to TP101. V2: pin 8 on B to a via west
of R108, F down into R108's K pad and D108; pin 8 to TP103 on F.
"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from channel_copper import track, via  # noqa: E402

F, B, IN2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In2_Cu
W, WK = 0.25, 0.6

# the gate (see the docstring); c = x + y of each north-west ray, 0.7071 apart (0.5 mm pitch)
GATE = [("BIAS1", 378.2, 139.2), ("K1", 378.88, 139.88), ("KELV1", 379.56, 140.56),
        ("K2", 380.24, 141.24), ("KELV2", 380.92, 141.92)]
RAY_C0, RAY_DC = 520.05, 0.70711
LANE = {"K1": 140.0, "KELV1": 140.4, "K2": 140.8, "KELV2": 141.2}    # B lanes east (0.4 mm pitch, Default class)
LANE_STEP_X = 383.0
TURN_Y = {"BIAS1": 157.0, "K1": 157.5, "KELV1": 158.0, "K2": 163.0, "KELV2": 163.5}   # rays turn west here
COL_X = {"BIAS1": 338.0, "K1": 338.68, "KELV1": 339.36}       # north between DRV_A and D108 to the B hop
HOP_Y = {"BIAS1": 166.6, "K1": 167.28, "KELV1": 167.96}
WEST_VIA = {"BIAS1": (324.04, 166.6), "K1": (312.18, 167.28), "KELV1": (311.5, 167.96)}
BIAS2_VIA = (381.6, 139.15)


def T(b, net, layer, pts, w=W):
    track(b, net, layer, w, [(round(x, 3), round(y, 3)) for x, y in pts])


def gate(b):
    for k, (net, x, y) in enumerate(GATE):
        via(b, net, (x, y))
        c = RAY_C0 + RAY_DC * k
        y1 = c - x                                   # the step north before the ray
        ty = TURN_Y[net]
        pts = [(x, y)] + ([(x, y1)] if y1 - y > 0.01 else []) + [(c - ty, ty)]
        if net == "K2":
            pts += [(350.8, ty)]                                       # into R108's K2 pad (east edge)
        elif net == "KELV2":
            pts += [(352.3, ty), (352.3, 169.6), (351.0, 170.9), (349.5, 170.9)]   # up beside R108 into N102
        else:
            cx, hy = COL_X[net], HOP_Y[net]
            pts += [(cx, ty), (cx, hy)]
            via(b, net, (cx, hy))
            wx, wy = WEST_VIA[net]
            T(b, net, B, [(cx, hy), (wx, wy)])
            via(b, net, (wx, wy))
        T(b, net, F, pts)
        if net in LANE:                               # B: east behind the op amps to ADC1
            ly = LANE[net]
            T(b, net, B, [(x, y), (LANE_STEP_X, y), (LANE_STEP_X + abs(ly - y), ly)] + adc_end_b(net, ly))


def adc_end_b(net, ly):
    """The B lane's east end and the via / F stub into the ADC1 filter resistor's pad (R306-R309, x 450.775)."""
    ends = {"K1": [(449.55, 140.0), (449.75, 139.8)], "KELV1": [(450.8, 140.4), (450.8, 139.0)],
            "K2": [(449.85, 140.8), (450.15, 141.1)], "KELV2": [(449.05, 141.2), (449.4, 141.55)]}
    return ends[net]


def adc_end_f(b):
    via(b, "K1", (449.75, 139.8))
    T(b, "K1", F, [(449.75, 139.8), (449.75, 136.4), (450.2, 135.95), (450.775, 135.95)])
    via(b, "KELV1", (450.8, 139.0))
    T(b, "KELV1", F, [(450.8, 139.0), (450.775, 137.6)])
    via(b, "K2", (450.15, 141.1))
    T(b, "K2", F, [(450.15, 141.1), (450.15, 143.75), (450.6, 144.2), (450.775, 144.2)])
    via(b, "KELV2", (449.4, 141.55))       # (vias below y 141.7: the In2 +5V row runs at y 142.3)
    T(b, "KELV2", F, [(449.4, 141.55), (449.4, 145.4), (449.85, 145.85), (450.775, 145.85)])


def west_ends(b):
    # BIAS1 up into R101's BIAS1 pad; K1 / KELV1 south of V1's plate pin, west into TP101 / TP102
    T(b, "BIAS1", F, [WEST_VIA["BIAS1"], (324.04, 170.0)])
    x, y = WEST_VIA["K1"]
    T(b, "K1", F, [(x, y), (x, 155.0), (x - 0.5, 154.5), (299.2, 154.5), (296.8, 152.4)])
    x, y = WEST_VIA["KELV1"]
    T(b, "KELV1", F, [(x, y), (x, 156.4), (x - 0.5, 155.9), (296.8, 155.9)])
    T(b, "KELV1", F, [(294.8, 160.5), (296.2, 160.5), (296.8, 159.9), (296.8, 155.9)])   # N101 -> TP102


def cathodes(b):
    # V1: pins 1 / 8 on B; pin 1 -> R104 K pad (between D107 and R104), D107 branch, R104 -> TP101
    T(b, "K1", B, [(290.469, 166.048), (287.952, 172.13)], WK)
    T(b, "K1", F, [(290.469, 166.048), (288.8, 164.38), (288.8, 153.6), (289.36, 153.04), (292.0, 153.04),
                   (296.8, 152.4)], WK)
    T(b, "K1", F, [(288.8, 159.4), (285.5, 159.4)], WK)
    # V2: pins 1 / 8 on B, pin 8 -> via west of R108 (B), F down to R108's K pad and D108; pin 8 -> TP103
    T(b, "K2", B, [(356.509, 166.048), (353.991, 172.13)], WK)
    T(b, "K2", B, [(353.991, 172.13), (346.7, 166.8)], WK)
    via(b, "K2", (346.7, 166.8))
    T(b, "K2", F, [(346.7, 166.8), (346.7, 162.54), (349.5, 162.54)], WK)
    T(b, "K2", F, [(346.7, 162.54), (344.0, 159.84), (344.0, 159.6)], WK)
    T(b, "K2", F, [(353.991, 172.13), (350.5, 174.0)], 0.4)
    # KELV2: N102 west of TP103 into TP104
    T(b, "KELV2", F, [(349.5, 170.9), (348.9, 171.5), (348.9, 176.0), (349.5, 176.6), (350.5, 177.5)])


def bias(b):
    # B from the channels' BIAS vias (channel_copper.py) west in front of the op amps; BIAS1 north at x 378.2 to
    # its gate via, BIAS2 45 degrees to its own via, then F north along DRV_A, through J103's HTR1 gap to R105
    T(b, "BIAS1", B, [(401.5, 130.75), (401.5, 132.4), (378.2, 132.4), (378.2, 139.2)])
    vx, vy = BIAS2_VIA
    T(b, "BIAS2", B, [(412.1, 130.75), (412.1, 132.9), (388.5, 132.9), (vx + 0.65, vy), (vx, vy)])
    via(b, "BIAS2", (vx, vy))
    T(b, "BIAS2", F, [(vx, vy), (vx, 160.3), (383.0, 161.7), (383.0, 176.0), (379.5, 179.5), (379.5, 181.6),
                      (375.3, 181.6), (373.96, 182.94), (373.96, 185.2)])


def rear(b):
    """Off the heater pours (finishing pass): the router ran GRID1 and BIAS3 / BIAS4 across the In2 HTR1 pour to vias
    in the rear band; heater_copper.py now fences In2 there, and these three are drawn on F.
    - GRID1: V1's stopper R102 out between pins 5 and 6, east over standoff H2 (y 183.8) into C101's grid pad, and
      on to R101's GRID1 pad.
    - BIAS3 / BIAS4: from channel_copper.py's F columns (x 447.8 / 448.7) north beside DRV_B's column (2.8 mm, below
      C104's DRV_B pad), an In2 hop under DRV_B's F run (y 172.2; vias at y 164-165 and 175.4, in front of the
      pours), then F 45 degrees north-east into R109 / R113's BIAS pads (R109 turned 180 so GRID3 does not cross)."""
    T(b, "GRID1", F, [(298.466, 174.046), (298.466, 177.3), (299.57, 179.47), (303.6, 183.5), (303.9, 183.8),
                      (318.0, 183.8), (321.5, 180.3), (321.5, 178.5)], 0.3)
    T(b, "GRID1", F, [(321.5, 178.5), (324.5, 175.5), (328.5, 171.5), (330.0, 171.5)], 0.3)
    for net, x, y0, rx, y1 in (("BIAS3", 447.8, 164.0, 450.96, 176.0), ("BIAS4", 448.7, 165.0, 457.04, 175.4)):
        T(b, net, F, [(x, 147.5), (x, y0)])
        via(b, net, (x, y0))
        T(b, net, IN2, [(x, y0), (x, 175.4)])
        via(b, net, (x, 175.4))
        T(b, net, F, [(x, 175.4), (x, y1), (rx, y1 + rx - x), (rx, 185.2)])     # (BIAS3 1.06 mm from BIAS4)


def main():
    src, out = sys.argv[1], sys.argv[2]
    b = pcbnew.LoadBoard(src)
    bias(b)
    gate(b)
    adc_end_f(b)
    west_ends(b)
    cathodes(b)
    rear(b)
    pcbnew.SaveBoard(out, b)
    print(f"{out}: west gate (BIAS1 / BIAS2, K1 / KELV1, K2 / KELV2) and the V1 / V2 cathode copper; locked")


if __name__ == "__main__":
    main()
