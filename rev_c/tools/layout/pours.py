#!/usr/bin/env python3
"""Power amp rev C layout: the pours (grounding.md 4; layout decisions 2026-11-25).
    tools/p2k/bin/kipy rev_c/tools/layout/pours.py IN.kicad_pcb OUT.kicad_pcb

- GND (AGND, star at J101-2 GND_PWR) on all four layers over the whole board; In1 is the plane.
- GNDD (the DGND island: J501, J502, W09's BIAS_RTN tab J201-2) on all four layers inside DGND, higher
  priority; it meets GND only through the soft tie R305 || C301.
- M80 on In2 under the -80 V bulk and the four OPA462 (M80_AREA): their PowerPADs sit on V- and spread
  their 0.35 W into it through the footprint's thermal vias. Highest of the three.
- The heater pours (heater_copper.py, priority 10) and the plate-lane voids (plate_copper.py rule areas)
  stay as they are. The HV clearances come from the net classes and the custom rules.
"""
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import layout_frame as LF  # noqa: E402

LAYERS = (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)
DGND = [(478.0, 127.05), (519.09, 127.05), (519.09, 157.5), (505.0, 157.5), (505.0, 148.0), (478.0, 148.0)]
M80_AREA = [(387.0, 127.05), (479.0, 127.05), (479.0, 129.6), (444.0, 129.6), (444.0, 142.9), (387.0, 142.9)]
# (routing pass 4: a finger along the front edge, under the precision cluster, to R201 and the -80 V divider R314)
NAMES = ("GND pour", "GNDD pour", "M80 pour")


def mm(v):
    return pcbnew.FromMM(v)


def kpt(X, Y):
    return pcbnew.VECTOR2I(mm(620.0 - X), mm(250.0 - Y))


def zone(board, net, layer, poly, prio, name):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net)
    z.SetZoneName(name)
    z.SetAssignedPriority(prio)
    z.SetMinThickness(mm(0.25))
    z.SetLocalClearance(mm(0.3))
    z.SetThermalReliefGap(mm(0.35))
    z.SetThermalReliefSpokeWidth(mm(0.5))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)   # SMD pads solid, through-hole pads with reliefs
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    o = z.Outline()
    o.NewOutline()
    for X, Y in poly:
        p = kpt(X, Y)
        o.Append(p.x, p.y)
    board.Add(z)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    b = pcbnew.LoadBoard(src)
    for z in list(b.Zones()):
        if (not z.GetIsRuleArea() and z.GetZoneName().startswith(NAMES)) or z.GetZoneName().startswith(("HV pad fence", "heater fence")):
            b.Delete(z)                          # (the router-only fences round the 1.25 kV pads go too)
    nets = {}
    for name, ni in b.GetNetsByName().items():
        nets.setdefault(str(name).rsplit("/", 1)[-1], ni)
    x0, y0, x1, y1 = LF.OUTLINE
    whole = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for layer in LAYERS:
        zone(b, nets["GND"], layer, whole, 0, "GND pour")
        zone(b, nets["GNDD"], layer, DGND, 1, "GNDD pour")
    zone(b, nets["M80"], pcbnew.In2_Cu, M80_AREA, 2, "M80 pour")
    # The connectors' GNDD pins (J201 tab, J501 / J502 headers) connect solid: tracks beside them left one thermal
    # spoke on F (DRC starved_thermal, a different pin each run), and a pin in the small GNDD pour needs no relief.
    for f in b.GetFootprints():
        if f.GetReference() in ("J201", "J501", "J502"):
            for p in f.Pads():
                if p.GetNetname().rsplit("/", 1)[-1] == "GNDD":
                    p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    zones = b.Zones()
    pcbnew.ZONE_FILLER(b).Fill(zones)
    pcbnew.SaveBoard(dst, b)
    print(f"{dst}: GND / GNDD pours on 4 layers, M80 on In2 under the op amps, filled")


if __name__ == "__main__":
    main()
