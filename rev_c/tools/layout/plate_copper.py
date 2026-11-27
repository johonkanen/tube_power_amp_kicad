#!/usr/bin/env python3
"""Power amp rev C: the plate lanes (OT_A, OT_B: 1.25 kV peak with the open-load clamps), the clamp links
(CL_A, CL_B) and the centre-tap tie at the clamps (V_ANODE to J104 pin 3), all on B.

    tools/p2k/bin/kipy rev_c/tools/layout/plate_copper.py IN.kicad_pcb OUT.kicad_pcb

Rules (placement.py DRU): 6.3 mm from OT_A / OT_B / CL_x to everything else on the outer layers. Inside a
socket's area (r 13.5 mm) there is 2.0 mm to the socket's own pins. 8.0 mm to a standoff hole; In1 / In2 have
no pour within 4.2 mm of the lanes (rule areas below); no vias near them (the 6.3 mm rule against the via's
B annulus enforces that).

Paths (chassis mm; lanes 1.5 mm):
- OT_A: J104 tab 1 (309.2 / 314.2, 139) -> D101 / D102 (310.2 / 313.2, 145.5) -> north at x 313.2 to y 158.5
  -> west to V1 pin 3 (302.6, 166) and east to V2 pin 3 (368.7, 166). Each pin 3 is approached from the
  east, so the lane stays >= 2 mm from the socket's pin 2 (heater).
- OT_B: J104 tab 2 (362 / 367, 139) -> D104 (370.5, 137.5) and D105 (363, 145.5) -> y 150 (8.5 mm from
  OT_A's y 158.5) -> past V2 it steps to y 154.5 -> V3 pin 3 (434.7, 166) and V4 pin 3 (500.8, 166).
  y 154.5 at the east end is set by J201's tabs (the lane must be at y >= 154.3 for 6.3 mm) and the
  standoff H1 (y <= 154.7 for 8.0 mm to the hole); a 1.5 mm lane leaves about 0.45 mm on each side.
- CL_A: D102 - D103; CL_B: D106 - D105 (adjacent pads, 3 mm).
- V_ANODE at the clamps: D103 / D106 -> J104 tab 3 (OT_CT, 335.6 / 340.6, 132.5). The trunk to J101 comes
  with the 450 V nets.
"""
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from heater_copper import kpt, mm, net_of, pad_xy  # noqa: E402

B, IN1, IN2 = pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu
LANE_W = 1.5
VOID = 4.2
NETS = ("OT_A", "OT_B", "CL_A", "CL_B")


def track(board, net, layer, w, pts, segs):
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
        segs.append((a, b, w))


def stadium(a, b, r, n=12):
    """Polygon round segment a-b at distance r (chassis mm): a half circle round each end."""
    (x0, y0), (x1, y1) = a, b
    ang = math.atan2(y1 - y0, x1 - x0)
    pts = [(x1 + r * math.cos(ang - math.pi / 2 + math.pi * k / n), y1 + r * math.sin(ang - math.pi / 2 + math.pi * k / n))
           for k in range(n + 1)]
    pts += [(x0 + r * math.cos(ang + math.pi / 2 + math.pi * k / n), y0 + r * math.sin(ang + math.pi / 2 + math.pi * k / n))
            for k in range(n + 1)]
    return pts


def void(board, pts, name, layers=(IN1, IN2), tracks=True, vias=True, fills=False):
    """Rule area (DRC and the router read it): what is NOT allowed inside it on `layers`."""
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowTracks(not tracks)
    z.SetDoNotAllowVias(not vias)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    z.SetDoNotAllowZoneFills(not fills)
    z.SetZoneName(name)
    ls = pcbnew.LSET()
    for l in layers:
        ls.AddLayer(l)
    z.SetLayerSet(ls)
    o = z.Outline()
    o.NewOutline()
    for X, Y in pts:
        p = kpt(X, Y)
        o.Append(p.x, p.y)
    board.Add(z)


def clear_old(board):
    for t in list(board.GetTracks()):
        nm = t.GetNetname().rsplit("/", 1)[-1]
        if nm in NETS or (nm == "V_ANODE" and t.GetLayer() == B and t.IsLocked()):
            board.Remove(t)
    for z in list(board.Zones()):
        if z.GetZoneName().startswith(("plate void", "plate via ban", "HV pad fence")):
            board.Remove(z)


def main():
    src, out = sys.argv[1], sys.argv[2]
    board = pcbnew.LoadBoard(src)
    clear_old(board)
    P = lambda r, n: pad_xy(board, r, n)   # noqa: E731
    segs = {"OT_A": [], "OT_B": [], "CL": [], "VA": []}
    # --- OT_A
    j1 = [(309.2, 139.0), (314.2, 139.0)]           # J104 tab 1, both legs
    d101, d102 = P("D101", "1"), P("D102", "1")
    v1, v2 = P("V1", "3"), P("V2", "3")
    s = segs["OT_A"]
    track(board, "OT_A", B, LANE_W, [j1[0], d101], s)
    track(board, "OT_A", B, LANE_W, [j1[1], d102], s)
    track(board, "OT_A", B, LANE_W, [d101, d102], s)
    YA = 158.5                                   # 2.35 mm from V2 pin 2 (heater); 7.0 mm from OT_B at y 150
    track(board, "OT_A", B, LANE_W, [d102, (d102[0], YA), (v1[0] + 4.4, YA), v1], s)
    track(board, "OT_A", B, LANE_W, [(d102[0], YA), (v2[0] + 1.3, YA), v2], s)
    # --- OT_B
    j2 = [(362.0, 139.0), (367.0, 139.0)]
    d105, d104 = P("D105", "1"), P("D104", "1")
    v3, v4 = P("V3", "3"), P("V4", "3")
    s = segs["OT_B"]
    track(board, "OT_B", B, LANE_W, [j2[0], d105], s)
    track(board, "OT_B", B, LANE_W, [j2[1], d104], s)
    track(board, "OT_B", B, LANE_W, [j2[0], j2[1]], s)          # the tab's two legs
    YB0, YB1 = 150.0, 154.5
    track(board, "OT_B", B, LANE_W, [d105, (d105[0] + 3.0, YB0), (378.0, YB0), (382.5, YB1), (v4[0] + 1.2, YB1), v4], s)
    track(board, "OT_B", B, LANE_W, [(v3[0] + 1.8, YB1), v3], s)
    # --- clamp links and the centre-tap tie
    s = segs["CL"]
    track(board, "CL_A", B, LANE_W, [P("D102", "2"), P("D103", "1")], s)
    track(board, "CL_B", B, LANE_W, [P("D106", "1"), P("D105", "2")], s)
    s = segs["VA"]
    va = [P("D103", "2"), P("D106", "2")]
    ct = sorted(p for p in [(335.6, 132.5), (340.6, 132.5)])
    mid = ((va[0][0] + va[1][0]) / 2, va[0][1])
    track(board, "V_ANODE", B, LANE_W, [va[0], va[1]], s)
    track(board, "V_ANODE", B, LANE_W, [ct[0], ct[1]], s)
    track(board, "V_ANODE", B, LANE_W, [mid, ((ct[0][0] + ct[1][0]) / 2, ct[0][1])], s)
    # --- rule areas round the 1.25 kV copper:
    #   In1 / In2: no pour within 4.2 mm; In2 (0.21 mm of prepreg from B) also no track there;
    #   every layer: no via within 6.3 mm of the lane (a via's B annulus) -> 0.75 + 6.3 + 0.45 = 7.5 mm.
    k = 0
    for key in ("OT_A", "OT_B", "CL"):
        for a, b, w in segs[key]:
            k += 1
            void(board, stadium(a, b, w / 2 + VOID), f"plate void In1 {k}", layers=(IN1,))
            void(board, stadium(a, b, w / 2 + VOID), f"plate void In2 {k}", layers=(IN2,), tracks=False)
            void(board, stadium(a, b, w / 2 + 6.75), f"plate via ban {k}",
                 layers=(pcbnew.F_Cu, IN1, IN2, B), vias=False, fills=True)
    # router-only fences: KRT does not hold 6.3 mm round the 1.25 kV PADS (clamps, J104 tabs, socket pin 3), so
    # keep tracks out of a 6.3 mm + pad radius + 0.3 mm circle on F / B. pours.py removes them before the fill.
    n = 0
    for f in board.GetFootprints():
        for p in f.Pads():
            if p.GetNetname().rsplit("/", 1)[-1] in NETS:
                X, Y = 620.0 - pcbnew.ToMM(p.GetPosition().x), 250.0 - pcbnew.ToMM(p.GetPosition().y)
                r = max(pcbnew.ToMM(p.GetSize().x), pcbnew.ToMM(p.GetSize().y)) / 2 + 6.6
                # (socket pin 3 too: a track that also leaves the socket's area needs the full 6.3 mm; the
                #  socket's own GRID / G1 / G2 copper stays outside this circle)
                n += 1
                void(board, [(X + r * math.cos(2 * math.pi * k / 32), Y + r * math.sin(2 * math.pi * k / 32)) for k in range(32)],
                     f"HV pad fence {n}", layers=(pcbnew.F_Cu, B), tracks=False, fills=True)
    # and along the lanes on B (front-band pass 5: KRT put K2 6.22 mm from OT_B's 45-degree segment): 6.55 mm from
    # the lane edge (the 12-step stadium's chords cut up to 0.06 mm), router-only like the pad fences.
    for key in ("OT_A", "OT_B", "CL"):
        for a, b, w in segs[key]:
            n += 1
            void(board, stadium(a, b, w / 2 + 6.55), f"HV pad fence lane {n}", layers=(B,), tracks=False, fills=True)
    filler = pcbnew.ZONE_FILLER(board)
    zones = board.Zones()                              # (a temporary zone list crashes KiCad 10)
    filler.Fill(zones)
    pcbnew.SaveBoard(out, board)
    print(f"{out}: plate lanes OT_A / OT_B, CL links, CT tie on B (locked); {k} x 3 rule areas (voids, In2 track ban, via ban)")


if __name__ == "__main__":
    main()
