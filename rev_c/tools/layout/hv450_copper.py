#!/usr/bin/env python3
"""Power amp rev C: the 450 V class copper (V_ANODE, V_SCREEN, DRV_A, DRV_B, G2_1..4), drawn and locked.

    tools/p2k/bin/kipy rev_c/tools/layout/hv450_copper.py IN.kicad_pcb OUT.kicad_pcb

Rules (placement.py DRU): HV450 keeps 2.5 mm on F / B (1.25 mm to another HV450 net), 0.5 mm inside, and
6.3 / 3.2 mm from the 1.25 kV class. Inside a socket's area (r 13.5 mm) there is 2.0 mm to that socket's pins.
4.2 mm to a standoff hole on F / B; 2.0 mm to the board edge.

Layer use in the plate-lane band (y about 145-166), where the B lanes sit:
- In1 (1.27 mm of FR-4 from B) carries the long east-west 450 V runs. The band is pour-free on In1 / In2
  anyway, so they cut no plane: V_ANODE at y 152 and V_SCREEN at y 159. G2_3 / G2_4 run at y 160.55, in the
  2 mm between V_SCREEN and the sockets' front pins.
- F carries only north-south crossings: DRV_A at x 384.8 / 401.5 and x 334, DRV_B at x 444.6.
- In2 (0.21 mm from B) carries nothing in the band. DRV_B runs on In2 in front of the band; DRV_A runs on F
  along the front edge (y 129.5).

Paths (chassis mm):
- V_ANODE (2.0 mm): J101 tab 1 -> F hop (x 510.4; 6.7 mm east of V4's OT_B pin 3) -> via (510.4, 157) ->
  In1 (507, 152) -> y 152 west to x 345 -> D106 pad 2. That is the centre-tap tie on B: D103 / D106 /
  J104 tab 3 (plate_copper.py).
- V_SCREEN (1.0 mm): J102 -> In1 y 159 west to x 340.7. Branches north to R115 (x 442), R107 / R111
  (x 405 -> 404 -> R111) and R103 (x 340.7).
- DRV_A (0.6 mm): J105 pin 2 -> F (exits to the front between pins 1 and 3, 2.55 mm each) -> clear of H4 ->
  y 129.5 along the front edge (1.4 mm from J104's centre-tap tab, 2.05 mm from the edge).
  - C101 branch: F -> via (332, 129.5) -> In1 x 332.5 -> via (333, 150.5) -> F x 334 north -> C101 pad 1.
  - C102: F north at x 384.8 (2.7 mm from D104's GND pad) -> (401.5, 160) -> via (401.5, 163) -> In1 ->
    C102 pad 1. On F, R107's V_SCREEN pad would leave only 1.0 mm.
- DRV_B (0.6 mm): J105 pin 4 -> In2 between J105's two pin rows -> x 297.1 south -> y 132.5. It jogs to
  y 135.2 over J104's centre-tap tab, then y 131.8 past J104's OT_B tab and D104 (In2 keep-out 4.95 mm). At x 383.5 it turns north, then
  runs at y 143.5 behind the front band: under the op amps the PowerPAD thermal vias go through every layer,
  and the OT_B lane's In2 limit starts at y 149.55. -> via (444.6, 146.5) -> F -> C104 pad 1 -> y 172.2 ->
  C103 pad 1.
- G2_1, G2_2: F, straight from the screen resistor to pin 4.
- G2_3 (R111 in the V2-V3 gap to V3 pin 4 on its east side) and G2_4 (R115 in the V3-V4 gap to V4 pin 4):
  In1 at y 160.55, then north east of pin 3 (3.2 mm) to pin 4.
"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from heater_copper import kpt, mm, net_of, pad_xy  # noqa: E402

F, B, IN1, IN2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu
NETS = ("V_ANODE", "V_SCREEN", "DRV_A", "DRV_B", "G2_1", "G2_2", "G2_3", "G2_4")
TAG = "hv450"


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


def via(board, net, p, size, drill):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(kpt(*p))
    v.SetWidth(mm(size))
    v.SetDrill(mm(drill))
    v.SetNet(net_of(board, net))
    v.SetLocked(True)
    board.Add(v)


def clear_old(board):
    for t in list(board.GetTracks()):
        nm = t.GetNetname().rsplit("/", 1)[-1]
        if nm in NETS and not (nm == "V_ANODE" and t.GetLayer() == B):     # B = the CT tie of plate_copper.py
            board.Delete(t)


def main():
    src, out = sys.argv[1], sys.argv[2]
    board = pcbnew.LoadBoard(src)
    clear_old(board)
    P = lambda r, n: pad_xy(board, r, n)   # noqa: E731

    # ---- V_ANODE
    track(board, "V_ANODE", F, 2.0, [(514.5, 174.0), (514.5, 169.0), (510.4, 166.0), (510.4, 157.0)])
    via(board, "V_ANODE", (510.4, 157.0), 1.2, 0.6)
    track(board, "V_ANODE", IN1, 2.0, [(510.4, 157.0), (507.0, 152.0), (345.0, 152.0), P("D106", "2")])
    # ---- V_SCREEN
    YS = 159.0
    track(board, "V_SCREEN", IN1, 1.0, [(514.5, 163.8), (514.5, 158.8), (512.5, YS), (342.7, YS), (340.7, 161.0),
                                         P("R103", "1")])
    track(board, "V_SCREEN", IN1, 1.0, [(405.0, YS), P("R107", "1"), P("R111", "1")])
    track(board, "V_SCREEN", IN1, 1.0, [(442.0, YS), (442.0, 170.0), P("R115", "1")])
    # ---- DRV_A
    YA = 129.5
    track(board, "DRV_A", F, 0.6, [P("J105", "2"), (290.7, 139.0), (292.5, 134.0), (292.5, YA), (384.8, YA),
                                    (384.8, 158.0), (401.5, 160.0), (401.5, 163.0)])
    via(board, "DRV_A", (401.5, 163.0), 0.8, 0.4)
    track(board, "DRV_A", IN1, 0.6, [(401.5, 163.0), (401.5, 176.0), P("C102", "1")])
    via(board, "DRV_A", (332.0, YA), 0.8, 0.4)
    track(board, "DRV_A", IN1, 0.6, [(332.0, YA), (332.5, 131.0), (333.0, 150.5)])
    via(board, "DRV_A", (333.0, 150.5), 0.8, 0.4)          # via edge 7.6 mm from OT_A (via ban 7.5)
    track(board, "DRV_A", F, 0.6, [(333.0, 150.5), (334.0, 151.5), (334.0, 176.0), P("C101", "1")])
    # ---- DRV_B
    track(board, "DRV_B", IN2, 0.6, [P("J105", "4"), (288.6, 143.75), (297.1, 143.75), (297.1, 132.5), (318.0, 132.5),
                                      (330.0, 135.2), (345.0, 135.2), (352.0, 131.8), (383.5, 131.8), (383.5, 143.5),
                                      (444.6, 143.5), (444.6, 146.5)])
    via(board, "DRV_B", (444.6, 146.5), 0.8, 0.4)
    track(board, "DRV_B", F, 0.6, [(444.6, 146.5), P("C104", "1"), (447.0, 172.2), (464.5, 172.2), P("C103", "1")])
    # ---- G2
    track(board, "G2_1", F, 0.6, [P("R103", "2"), P("V1", "4")])
    track(board, "G2_2", F, 0.6, [P("R107", "2"), P("V2", "4")])
    YG = 160.55
    track(board, "G2_3", IN1, 0.6, [P("R111", "2"), (406.7, YG), (440.2, YG), (440.2, 170.0), P("V3", "4")])
    track(board, "G2_4", IN1, 0.6, [P("R115", "2"), (470.4, YG), (506.4, YG), (506.4, 170.0), P("V4", "4")])

    zones = board.Zones()
    pcbnew.ZONE_FILLER(board).Fill(zones)
    pcbnew.SaveBoard(out, board)
    print(f"{out}: 450 V copper (V_ANODE, V_SCREEN, DRV_A, DRV_B, G2_1..4), locked")


if __name__ == "__main__":
    main()
