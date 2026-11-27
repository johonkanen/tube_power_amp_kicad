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
- +15V row: F, y 142.45, under each Rg (between its pads), to x 444.6, south down the corridor between channel 4
  and the precision cluster to y 134.35, east between the front strip and the ADC row into C302's pad 1.
- VREF2V5 row: F, y 143.25, a stub to each Rg's pad 2, to x 445.2, south to y 134.85, east to x 455.5. Both rows
  stay below y 143.5 near x 444.6: DRV_B's F / B via (0.8 mm) at (444.6, 146.5) keeps 2.5 mm.
- +5V row: In2, y 142.3 (the rear fringe of the M80 pour; DRV_B runs on In2 at y 143.5, 0.5 mm inner rule),
  east past x 444.6 and under the corridor into ADC1's +5V via (on the B +5V row behind the ADCs).
- DAC1..4: B along the front edge (y 127.75 + 0.5 (n - 1), DAC1 frontmost), a staircase: each lane turns north
  at its channel into Rin's via (y 130.0); at the east end each lane runs on to its fan-out via at U202.
- BIAS: from each channel's via, B lanes in front of the op amps (their B PowerPAD starts at y 133.75): y 132.4
  for BIAS1 / BIAS4, 132.9 for BIAS2 / BIAS3 (the later one passes behind the earlier one's via). BIAS1 / BIAS2
  run west, then 45 degrees (BIAS2 outside BIAS1) under DRV_A's F column to their own vias at the west gate
  (x 380.6 / 381.6, y 139.8: 2.6 mm from DRV_A, in front of the via ban), where the router takes them north on F
  (it had routed BIAS1 through BIAS2's lane end, then boxed BIAS2 in); F columns from the vias north beside
  DRV_A to y 156.5; BIAS3 / BIAS4 east under U202 to the corridor,
  north on B to a via and on F north (x 447.8 / 448.7, clear of DRV_B's via) to y 147.5, crossing the router's
  B runs behind the op amps (K1 / K2 into ADC1) and passing east of the F rows' corridor legs.
The B band y 139.4-143.45 behind the op amps is left free of vias for the router's east-west runs (K1 / K2 /
KELV1 / KELV2 from the west into the ADC1 filters).

Precision cluster (placement.py ADC_BLOCK): each ADS1115 at rotation 90 has its pins 5 / 4 (front pair, N / P)
and 6 / 7 (rear pair, P / N) on its west half. N leaves the outer pin 1.2 mm out, P the inner pin 2.85 mm out,
both turn west through the pair cap's pads into the 1k's S pads (y -3.3 / -4.95 and +3.3 / +4.95 from the centre).
U301's GND pins 1 / 3 and U302's pin 3 share a via in front of the package.
The ADCs' digital pins (rear row: 8 +5V, 9 SDA, 10 SCL, 0.5 mm apart) each get an F stub to a via on one of three
B rows behind the packages (SCL y 144.5, SDA 145.15, +5V 145.8), from ADC1 east past ADC2 to x 471 (the router
joins U303 and the ribbon side). On F they would box each other in, and a row past ADC2 would hit its filter block.
DAC7578 (U202, rotation 0): DAC2 / DAC4 on the west pins, DAC1 / DAC3 on the east. The staircase needs the lanes'
north turns ordered DAC4, DAC3, DAC2, DAC1 from west to east, so DAC4 drops at a via west of its pin and the other
three run on F under the package body (between the pad rows) to vias in that order, then south on B to their lanes.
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
X15_LEG, XREF_LEG, Y15_LOW, YREF_LOW, X15_END, XREF_END = 444.6, 445.2, 134.35, 134.85, 469.275, 455.5
BIAS_LANE = {1: 132.4, 4: 132.4, 2: 132.9, 3: 132.9}
BIAS_WEST = {1: ((388.0, 132.4), (380.6, 139.8)), 2: ((388.5, 132.9), (381.6, 139.8))}   # lane end, gate via
BIAS_UP = {3: (447.8, 139.3), 4: (448.7, 139.3)}      # B -> F via; F north to y 147.5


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


DAC_FAN = {   # net: (F path from the pad, via); the B lane runs from the via south to its y, then west
    "DAC4": ([(447.14, 130.675), (445.9, 130.675)], (445.9, 130.675)),
    "DAC3": ([(452.86, 130.675), (452.0, 130.675), (449.0, 130.2)], (449.0, 130.2)),
    "DAC2": ([(447.14, 131.325), (448.0, 131.325), (450.2, 131.6)], (450.2, 131.6)),
    "DAC1": ([(452.86, 131.325), (452.0, 131.325), (451.4, 132.4)], (451.4, 132.4)),
}
ROW_SCL, ROW_SDA, ROW_5V = 144.5, 145.15, 145.8


def adc_digital(board, u):
    X, Y = PL.ADC_X[u], PL.ADC_Y
    p = lambda dx, y: (round(X + dx, 3), round(y, 3))     # noqa: E731
    for net, pts, v in (("I2C_SCL_A", [(1.0, Y + 2.1), (1.0, Y + 2.95), (2.1, ROW_SCL)], (2.1, ROW_SCL)),
                        ("I2C_SDA_A", [(0.5, Y + 2.1), (0.5, Y + 3.6), (1.1, ROW_SDA)], (1.1, ROW_SDA)),
                        ("+5V", [(0.0, Y + 2.1), (0.0, Y + 4.6), (0.2, ROW_5V)], (0.2, ROW_5V))):
        track(board, net, F, 0.25, [p(*q) for q in pts])
        via(board, net, p(*v))


def kelvin(board):
    """K3 / KELV3 from V3's test pads (TP105 / TP106) to ADC2's front filter (R310 / R311), and KELV4's net tie.

    The router left them open: K3 / KELV3 must cross the channels' F rows and DRV_B's line (x 444.6, only south of
    y 143.5 on F / B) and enter R310 / R311 from the corridor between ADC1 and ADC2. Path: F south from the test pads
    (K3 west of TP106) to vias just in front of the via ban (y 146.55 / 145.8), B east behind the channels (y 146.55 /
    146.0, clear of the C15 GND vias at y 145.3), 45 degrees down past DRV_B's via (3.2 mm from it) to y 143.2 /
    142.7, east under ADC1, south in the corridor (x 459.9 / 459.2) to vias and F into the 1k's K / KELV pads.
    KELV4: N104 (the Kelvin tie at R116, V4's shunt) pad 2 south past R116's pads and between TP107 / TP108 into
    TP108, and from R313 north, 45 degrees across the lane band to x 471.1 (C104's GRID4 pad 2.7 mm west), north,
    45 degrees past H1's keep-out to x 474.6 (2.7 mm east of R115's G2_4 pad, 450 V), north and east into that
    link (the router left N104 open, then R313).
    """
    T = lambda net, layer, pts, w=0.25: track(board, net, layer, w, pts)  # noqa: E731
    T("K3", F, [(418.6, 160.8), (417.2, 159.4), (417.2, 146.55)])
    via(board, "K3", (417.2, 146.55))
    T("K3", B, [(417.2, 146.55), (440.0, 146.55), (443.35, 143.2), (459.9, 143.2), (459.9, 135.95)])
    via(board, "K3", (459.9, 135.95))
    T("K3", F, [(459.9, 135.95), (461.18, 135.95)])
    T("KELV3", F, [(418.6, 157.3), (418.6, 145.8)])
    via(board, "KELV3", (418.6, 145.8))
    T("KELV3", B, [(418.6, 145.8), (418.8, 146.0), (439.6, 146.0), (442.9, 142.7), (459.2, 142.7), (459.2, 137.6)])
    via(board, "KELV3", (459.2, 137.6))
    T("KELV3", F, [(459.2, 137.6), (461.18, 137.6)])
    # KELV2 (V2's Kelvin sense) pairs with K2's B trunk: its own via at the west gate, a B lane behind the op amps
    # at y 140.5 (between the channels' rear vias, top 139.05, and the K trunk), up at x 449.6 just west of the
    # ADC1 block and on F into R309's KELV pad. The router joins V2's set to the gate via (it left KELV2 open).
    T("KELV2", B, [(379.5, 140.5), (449.6, 140.5)])
    via(board, "KELV2", (379.5, 140.5))
    via(board, "KELV2", (449.6, 140.5))
    T("KELV2", F, [(449.6, 140.5), (449.6, 145.5), (449.95, 145.85), (450.78, 145.85)])
    # and its F leg from the gate via 45 degrees north-west across the lane band to N102 (V2's Kelvin tie) pad 2:
    # the router found this path in one run and missed it in the next (it is not deterministic)
    T("KELV2", F, [(379.5, 140.5), (356.25, 163.75), (355.2, 164.2), (351.5, 167.9), (351.5, 169.1), (349.7, 170.9),
                   (349.5, 170.9)])           # (bent round V2 pin 1)
    T("KELV4", F, [(477.6, 170.5), (477.6, 178.6), (479.15, 180.15), (482.6, 180.15), (483.5, 181.05), (483.5, 181.8)])
    T("KELV4", F, [(461.18, 145.85), (461.18, 147.3), (471.1, 157.2), (471.1, 166.0), (474.6, 169.5), (474.6, 179.6),
                   (475.15, 180.15), (479.15, 180.15)])


def mon(board):
    """U303 and its parts (placement.py MON): every pin's escape, the decoupling caps' +5V stubs."""
    X, Y, _ = PL.MON["U303"]
    T = lambda net, pts, w=0.25, layer=F: track(board, net, layer, w, [(round(x, 3), round(y, 3)) for x, y in pts])  # noqa: E731
    yr, yf = Y + 2.1, Y - 2.1                                     # rear / front pad rows
    # digital pins to the B rows (as the ADCs'), pin 1 (ADDR = SCL) round the east side to the SCL via
    T("I2C_SCL_A", [(X + 1.0, yr), (X + 1.0, yr + 0.85), (X + 2.1, ROW_SCL)])
    T("I2C_SCL_A", [(X + 1.0, yf), (X + 1.0, yf - 1.0), (X + 1.3, yf - 1.4), (X + 2.4, yf - 1.4), (X + 2.4, ROW_SCL - 0.3),
                    (X + 2.1, ROW_SCL)])
    via(board, "I2C_SCL_A", (X + 2.1, ROW_SCL))
    T("I2C_SDA_A", [(X + 0.5, yr), (X + 0.5, ROW_SCL), (X + 1.1, ROW_SDA)])
    via(board, "I2C_SDA_A", (X + 1.1, ROW_SDA))
    T("+5V", [(X, yr), (X, ROW_5V - 0.3), (X + 0.2, ROW_5V)])
    via(board, "+5V", (X + 0.2, ROW_5V))
    # C310 (U303 decoupling): the B +5V row runs on to a via beside its +5V pad
    T("+5V", [(X + 0.2, ROW_5V), (X + 2.6, ROW_5V)], layer=B)
    via(board, "+5V", (X + 2.6, ROW_5V))
    T("+5V", [(X + 2.6, ROW_5V), (477.55, 145.975)])
    # analog, rear: VREF west into R315's pad 2; MON_P5 to R319 / R318
    T("VREF2V5", [(X - 1.0, yr), (X - 1.0, 143.45), (470.2, 143.45), (469.65, 142.9)])
    T("MON_P5", [(X - 0.5, yr), (X - 0.5, 144.3), (471.75, 144.3), (471.75, 145.95)])
    T("+5V", [(470.1, 145.95), (469.3, ROW_5V)])                 # R318 pad 1 -> a via on the B +5V row
    via(board, "+5V", (469.3, ROW_5V))
    # analog, front: MON_P15 into R317 / R316; MON_M80 into R314 and C311; GND pin 3 into C311's GND pad
    T("MON_P15", [(X - 1.0, yf), (X - 1.0, 136.6), (469.7, 136.6)])
    T("MON_M80", [(X - 0.5, yf), (X - 0.5, 133.6), (474.54, 133.2)])
    T("MON_M80", [(X - 0.5, 134.575), (475.4, 134.575)])
    T("GND", [(X, yf), (X, 136.4), (474.925, 136.125)])
    T("+15V", [(469.7, 134.775), (469.775, 133.4)])               # R316 pad 1 -> C302 pad 1
    # R314's M80 pad: a via and an In2 stub into the M80 finger (y < 129.6), clear of R201's M80_IN pad
    T("M80", [(477.46, 132.6), (476.3, 131.2), (475.5, 131.0)], 0.3)
    via(board, "M80", (475.5, 131.0))
    T("M80", [(475.5, 131.0), (475.5, 129.3)], 0.3, IN2)
    # the ADCs' decoupling and the +5V bulk cap on the ADC +5V vias
    xa, xb = PL.ADC_X["U301"], PL.ADC_X["U302"]
    T("+5V", [(xa + 0.2, ROW_5V), (457.825, 146.9)])             # C304 pad 1
    T("+5V", [(xa + 0.2, ROW_5V), (455.9, 146.9), (455.675, 147.6)])   # C303 pad 1
    T("+5V", [(xb + 0.2, ROW_5V), (467.025, 147.0)])             # C307 pad 1


def adc(board, u):
    X, Y = PL.ADC_X[u], PL.ADC_Y
    nets = {"U301": ("S1N", "S1P", "S2P", "S2N"), "U302": ("S3N", "S3P", "S4P", "S4N")}[u]
    p = lambda dx, dy: (round(X + dx, 3), round(Y + dy, 3))     # noqa: E731
    T = lambda net, pts, w=0.25: track(board, net, F, w, [p(*q) for q in pts])  # noqa: E731
    nf, pf, pr, nr = nets
    T(nf, [(-1.0, -2.1), (-1.0, -3.3), (-4.175, -3.3)])          # pin 5 -> cap pad 2 -> RNF pad 2
    T(pf, [(-0.5, -2.1), (-0.5, -4.95), (-4.175, -4.95)])        # pin 4 -> cap pad 1 -> RPF pad 2
    T(pr, [(-1.0, 2.1), (-1.0, 3.3), (-4.175, 3.3)])             # pin 6 -> cap pad 1 -> RPR pad 2
    T(nr, [(-0.5, 2.1), (-0.5, 4.95), (-4.175, 4.95)])           # pin 7 -> cap pad 2 -> RNR pad 2
    T("GND", [(0.0, -2.1), (0.0, -3.3), (0.5, -3.75)])
    if u == "U301":                                               # U302's pin 1 is ADDR = +5V
        T("GND", [(1.0, -2.1), (1.0, -3.3), (0.5, -3.75)])
    via(board, "GND", p(0.5, -3.75))


def main():
    src, out = sys.argv[1], sys.argv[2]
    board = pcbnew.LoadBoard(src)
    for n in range(1, 5):
        channel(board, n)
    x1 = PL.CH_X[0]
    track(board, "+15V", F, 0.3, [(x1, Y15), (X15_LEG, Y15), (X15_LEG, Y15_LOW), (X15_END, Y15_LOW),
                                  (X15_END + 0.5, Y15_LOW - 0.5), (X15_END + 0.5, 132.6)])
    track(board, "VREF2V5", F, 0.25, [(x1 + 4.5, YREF), (XREF_LEG, YREF), (XREF_LEG, YREF_LOW), (XREF_END, YREF_LOW)])
    xa5 = round(PL.ADC_X["U301"] + 0.2, 3)                       # ADC1's +5V via on the B +5V row
    track(board, "+5V", IN2, 0.3, [(x1 - 1.75, Y5), (xa5 - 1.8, Y5), (xa5, Y5 + 1.8), (xa5, ROW_5V)])
    for n in range(1, 5):
        y = DAC_Y0 + 0.5 * (n - 1)
        xv = round(PL.CH_X[n - 1] + 0.55, 3)
        pts, v = DAC_FAN[f"DAC{n}"]
        track(board, f"DAC{n}", B, 0.25, [v, (v[0], y), (xv, y), (xv, DAC_VIA_Y)])
        track(board, f"DAC{n}", F, 0.25, pts)
        via(board, f"DAC{n}", v)
    for n in range(1, 5):
        xv, yl = round(PL.CH_X[n - 1] - 3.4, 3), BIAS_LANE[n]
        if n <= 2:
            (xe, ye), v = BIAS_WEST[n]
            track(board, f"BIAS{n}", B, 0.25, [(xv, 130.75), (xv, yl), (xe, ye), v])
            via(board, f"BIAS{n}", v)
            track(board, f"BIAS{n}", F, 0.25, [v, (v[0], 156.5)])      # north along DRV_A (2.6 mm), router on
        else:
            xu, yu = BIAS_UP[n]
            track(board, f"BIAS{n}", B, 0.25, [(xv, 130.75), (xv, yl), (xu, yl), (xu, yu)])
            via(board, f"BIAS{n}", (xu, yu))
            track(board, f"BIAS{n}", F, 0.25, [(xu, yu), (xu, 147.5)])
    for u in PL.ADC_X:
        adc(board, u)
        adc_digital(board, u)
    x0, xm = PL.ADC_X["U301"], PL.MON["U303"][0]
    for net, y, dx in (("I2C_SCL_A", ROW_SCL, 2.1), ("I2C_SDA_A", ROW_SDA, 1.1), ("+5V", ROW_5V, 0.2)):
        track(board, net, B, 0.25, [(round(x0 + dx, 3), y), (round(xm + dx, 3), y)])
    mon(board)
    kelvin(board)
    pcbnew.SaveBoard(out, board)
    print(f"{out}: 4 op amp channels, +15V / VREF2V5 rows (F), +5V row (In2), DAC1-4 staircase and BIAS exits (B), "
          "ADC sense-filter blocks; locked")


if __name__ == "__main__":
    main()
