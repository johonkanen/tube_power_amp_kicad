#!/usr/bin/env python3
"""Power amp rev C: heater pour check on a filled board (finishing pass).

    tools/p2k/bin/kipy rev_c/tools/layout/heater_audit.py BOARD.kicad_pcb

Prints, per heater pour (HTR2 on B, HTR1 on In1 and In2), the number of filled islands, and the narrowest copper
cross-section of the rear band (y 179.5 to the edge) measured across it (north-south cuts every 0.25 mm) between
the outermost sockets' pin 7 / spur junctions, for HTR2 and for In1 + In2 together. Cuts through the J103 finger
junction and the socket pin circles are included: the number is what the current has to pass.
"""
import sys

import pcbnew

iu = pcbnew.FromMM


def kx(X):
    return iu(620.0 - X)


def ky(Y):
    return iu(250.0 - Y)


def main():
    b = pcbnew.LoadBoard(sys.argv[1])
    fills = {}
    for z in b.Zones():
        nm = z.GetZoneName()
        if z.GetIsRuleArea() or not nm.startswith(("HTR1 rear", "HTR2 rear")):
            continue
        for lay in z.GetLayerSet().Seq():
            fills[(nm, b.GetLayerName(lay))] = z.GetFilledPolysList(lay)
    for (nm, lay), ps in sorted(fills.items()):
        print(f"{nm} ({lay}): {ps.OutlineCount()} island(s)")

    def cut(ps, X):
        r = pcbnew.SHAPE_POLY_SET()
        r.NewOutline()
        for x, y in ((X, 179.0), (X + 0.01, 179.0), (X + 0.01, 188.0), (X, 188.0)):
            r.Append(kx(x), ky(y))
        c = pcbnew.SHAPE_POLY_SET(ps)
        c.BooleanIntersection(r)
        return c.Area() / iu(0.01) / 1e6 if c.OutlineCount() else 0.0

    # sections by current: J103 (x 383) feeds 3.2 A each way to the first socket's junction, 1.6 A beyond it.
    # Junctions: pin 7 (HTR2, socket x - 6.1) and the HTR1 spur (socket x + 3.0); the ends stop 1 mm inside them.
    secs = [("V1-V2 (1.6 A)", 297.0, 356.0), ("V2-J103 (3.2 A)", 366.0, 379.0), ("J103-V3 (3.2 A)", 387.0, 422.0),
            ("V3-V4 (1.6 A)", 432.0, 488.0)]
    for label, keys in (("HTR2 (B)", [k for k in fills if k[0].startswith("HTR2")]),
                        ("HTR1 (In1 + In2)", [k for k in fills if k[0].startswith("HTR1")])):
        for sec, x0, x1 in secs:
            best = None
            X = x0
            while X <= x1:
                per = {k[1]: round(cut(fills[k], X), 2) for k in keys}
                w = sum(per.values())
                if best is None or w < best[0]:
                    best = (w, X, per)
                X += 0.25
            print(f"{label} {sec}: narrowest {best[0]:.2f} mm at x {best[1]:.2f} {best[2]}")


if __name__ == "__main__":
    main()
