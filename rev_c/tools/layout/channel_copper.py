#!/usr/bin/env python3
"""Power amp rev C: the four op amp bias channels' copper and the front-band buses, drawn and locked.

    tools/p2k/bin/kipy rev_c/tools/layout/channel_copper.py IN.kicad_pcb OUT.kicad_pcb

Placement is placement.py CH_TEMPLATE at CH_X[n] (op amp centre, rotation 0; dx east, Y rear, chassis mm).
Op amp pins: east column 1 GND (rear), 2 FB, 3 IN, 4 M80 (front); west column 5 NC (front), 6 OA, 7 +15V, 8 +5V.
The PowerPAD's thermal vias pierce every layer, so nothing passes under an op amp on In1 / In2 / B.

Per channel (F unless noted):
- OA: pin 6 west to x -4.6, then a column from Ro's OA pad (front) to y 139.95 and east into Rf's pad 1.
- FB: pin 2 east to x 4.5, then a column north into Rg's pad 1, with a branch west into Rf's pad 2 (y 140.7).
  Pin 1 (GND), boxed in by it, has its own via behind the pad.
- IN: pin 3 east to x 4.25, south into Rsh's IN pad, then a row (y 132.4) through Cin's and Rin's IN pads.
  Rin's DAC pad has a via to the DAC bus on B.
- BIAS: Ro's pad 2 to Co's pad 1 and a via (B, the router takes it on).
- M80: C80's pad 2 straight to the PowerPAD (its thermal vias reach the In2 M80 pour).
- +15V: pin 7 west to x -3.95, north to y 139.4, east to x 0, then north under Rf (between its pads) to the
  +15V row. C15 stands east of Rg across the VREF row (pad 1 on the +15V row, GND pad behind, via at y 145.3);
  channel 4's stands in front of the rows (DRV_B's via), its GND via at y 138.6.
- +5V: pin 8 to a via at once (-1.75, 138.75), then In2 north to the +5V row.

Buses:
- +15V row: F, y 142.45, under each Rg (between its pads), east to x 445.0.
- VREF2V5 row: F, y 143.25, a stub to each Rg's pad 2, east to x 445.0. Both rows stay below y 143.5: DRV_B's
  F / B via at (444.6, 146.5) keeps 2.5 mm, so everything leaving the channels eastward passes south of it.
- +5V row: In2, y 142.3 (the rear fringe of the M80 pour; DRV_B runs on In2 at y 143.5, 0.5 mm inner rule),
  east past x 444.6 and down to a via at (445.3, 138.6).
- DAC1..4: B along the front edge (y 127.75 + 0.5 (n - 1), DAC1 frontmost), a staircase: each lane turns north
  at its channel into Rin's via (y 130.0). East ends at x 445.2 for the router to join to U202.
The B band y 139.4-143.45 behind the op amps is left free of vias for the router's east-west runs (K1 / K2 /
KELV1 / KELV2 from the west, BIAS out of the channels).
"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from heater_copper import kpt, mm, net_of  # noqa: E402
import placement as PL  # noqa: E402

F, B, IN1, IN2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu
VIA, DRILL = 0.6, 0.3
Y15, YREF, Y5, X_END = 142.45, 143.25, 142.3, 445.0
DAC_Y0, DAC_VIA_Y, DAC_X_END = 127.75, 130.0, 445.2
V5_END = (445.3, 138.6)


def track(board, net, layer, w, pts):
    n = net_of(board, net)
    for a, b in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(kpt(*a))
        t.SetEnd(kpt(*b))
        t.SetLayer(layer)
        t.SetWidth(mm(w))
        t.SetNet(n)
        t.SetLocked(True)
        board.Add(t)


def via(board, net, p):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(kpt(*p))
    v.SetWidth(mm(VIA))
    v.SetDrill(mm(DRILL))
    v.SetNet(net_of(board, net))
    v.SetLocked(True)
    board.Add(v)


def channel(board, n):
    X = PL.CH_X[n - 1]
    p = lambda dx, y: (round(X + dx, 3), y)     # noqa: E731
    T = lambda net, pts, w=0.25, layer=F: track(board, net, layer, w, [p(*q) for q in pts])  # noqa: E731
    V = lambda net, q: via(board, net, p(*q))    # noqa: E731
    oa, fb, inn, bias, dac = (f"{s}{n}" for s in ("OA", "FB", "IN", "BIAS", "DAC"))
    # OA
    T(oa, [(-2.7, 135.365), (-4.6, 135.365)])
    T(oa, [(-4.6, 132.425), (-4.6, 139.95), (-1.46, 139.95)])
    # FB
    T(fb, [(2.7, 136.635), (4.5, 136.635), (4.5, 141.438)])
    T(fb, [(4.5, 140.7), (1.46, 140.7)])
    # GND pin 1
    T("GND", [(2.7, 137.905), (3.0, 138.75)], 0.4)
    V("GND", (3.0, 138.75))
    # IN
    T(inn, [(2.7, 135.365), (4.25, 135.365), (4.25, 132.325)])
    T(inn, [(4.25, 132.4), (0.55, 132.4)])
    # DAC via at Rin's DAC pad
    T(dac, [(0.55, 130.775), (0.55, DAC_VIA_Y)])
    V(dac, (0.55, DAC_VIA_Y))
    # BIAS: Ro pad 2 -> Co pad 1, and a via
    T(bias, [(-4.6, 130.775), (-5.25, 130.125), (-5.25, 128.9)])
    T(bias, [(-4.6, 130.775), (-3.4, 130.75)])
    V(bias, (-3.4, 130.75))
    # M80: C80 pad 2 -> PowerPAD
    T("M80", [(-1.6, 132.3), (-1.0, 133.9)], 0.4)
    # +15V: pin 7 -> under Rf -> row; C15 on the row, its GND via in the gap
    T("+15V", [(-2.7, 136.635), (-3.95, 136.635), (-3.95, 139.4), (0.0, 139.4), (0.0, Y15)])
    if n < 4:      # C15 across the VREF row: GND pad behind it, via further back (clear of the B band)
        T("GND", [(6.5, 144.025), (6.5, 145.3)], 0.4)
        V("GND", (6.5, 145.3))
    else:          # channel 4: C15 in front of the rows (placement.py CH4_C15), via in front of the B band
        dx = PL.CH4_C15[0]
        T("+15V", [(dx, 141.775), (dx, Y15)], 0.3)
        T("GND", [(dx, 140.225), (dx, 138.6)], 0.4)
        V("GND", (dx, 138.6))
    # +5V: pin 8 -> via -> In2 row
    T("+5V", [(-2.4, 137.905), (-1.75, 138.75)])
    V("+5V", (-1.75, 138.75))
    T("+5V", [(-1.75, 138.75), (-1.75, Y5)], 0.3, IN2)
    # VREF stub to Rg pad 2
    T("VREF2V5", [(4.5, YREF), (4.5, 143.8)])


def main():
    src, out = sys.argv[1], sys.argv[2]
    board = pcbnew.LoadBoard(src)
    for n in range(1, 5):
        channel(board, n)
    x1 = PL.CH_X[0]
    track(board, "+15V", F, 0.3, [(x1, Y15), (X_END, Y15)])
    track(board, "VREF2V5", F, 0.25, [(x1 + 4.5, YREF), (X_END, YREF)])
    track(board, "+5V", IN2, 0.3, [(x1 - 1.75, Y5), (V5_END[0], Y5), V5_END])
    via(board, "+5V", V5_END)
    for n in range(1, 5):
        y = DAC_Y0 + 0.5 * (n - 1)
        xv = round(PL.CH_X[n - 1] + 0.55, 3)
        track(board, f"DAC{n}", B, 0.25, [(DAC_X_END, y), (xv, y), (xv, DAC_VIA_Y)])
    pcbnew.SaveBoard(out, board)
    print(f"{out}: 4 op amp channels, +15V / VREF2V5 rows (F), +5V row (In2), DAC1-4 staircase (B), locked")


if __name__ == "__main__":
    main()
