#!/usr/bin/env python3
"""Power amp rev C: the silk screen (finishing pass), a chain step on the routed board (copper unchanged).

    tools/p2k/bin/kipy rev_c/tools/layout/silk.py IN.kicad_pcb OUT.kicad_pcb

1. Footprint silk lines are cut where they cross an exposed pad (any part's, either side): the blade tabs'
   outlines run across their own legs, and the sockets' B outlines over the lying screen resistors' pads. Pieces
   shorter than 0.3 mm go. Rectangles and polygons become segments first. Circles stay (test pads).
2. Footprint texts (the tabs' pin numbers) move to the nearest clear spot if they touch the edge, a pad or silk.
3. The legend (LEGEND below: tab functions, HIGH VOLTAGE at the plate lanes) is placed at the nearest clear spot
   to its anchor.
4. Every reference goes on its part's own silk side and is placed like p2k's place_refdes (keep, else above /
   below / left / right / corners of the courtyard, 1.0 then 0.8 mm text), clear of pads (0.1 mm), other silk
   (0.1 mm), the board edge (0.5 mm) and, for all but the connectors, sockets and test pads, the other parts'
   courtyards (a reference on a neighbour's body would be read as the neighbour's). MUST (connectors, tabs,
   sockets) is placed first with a wider search; a part that finds no spot gets its reference on the Fab layer
   (listed in the step's output).
"""
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import layout_frame as LF  # noqa: E402

MUST = ["J101", "J102", "J103", "J104", "J105", "J201", "J501", "J502", "V1", "V2", "V3", "V4"]
PAD_GAP, SILK_GAP, EDGE_GAP, CY_GAP, MIN_PIECE = 0.1, 0.1, 0.5, 0.05, 0.3
CLIP_GAP = 0.0          # lines are cut only where they really touch a pad (DRC min_silk_clearance 0): fewer
                        # footprints differ from their library copy
# (text, (pad ref, pad number) or chassis (x, y), side, size)
LEGEND = [
    ("V_ANODE", ("J101", "1"), "F", 1.2), ("GND_PWR", ("J101", "2"), "F", 1.2),
    ("V_SCREEN", ("J102", "1"), "F", 1.2),
    ("HTR1", ("J103", "1"), "F", 1.2), ("HTR2", ("J103", "2"), "F", 1.2),
    ("OT_A", ("J104", "1"), "F", 1.2), ("OT_CT", ("J104", "3"), "F", 1.2), ("OT_B", ("J104", "2"), "F", 1.2),
    ("-80V", ("J201", "1"), "F", 1.2), ("BIAS_RTN", ("J201", "2"), "F", 1.2),
    ("HIGH VOLTAGE", (395.0, 151.0), "F", 1.5), ("HIGH VOLTAGE", (330.0, 154.0), "B", 1.5),
    ("HIGH VOLTAGE", (430.0, 156.0), "B", 1.5),
]
SIDES = {"F": (pcbnew.F_SilkS, pcbnew.F_Cu, pcbnew.F_Fab, pcbnew.F_CrtYd),
         "B": (pcbnew.B_SilkS, pcbnew.B_Cu, pcbnew.B_Fab, pcbnew.B_CrtYd)}
iu = pcbnew.FromMM
CELL = iu(5.0)


def kpt(X, Y):
    return pcbnew.VECTOR2I(iu(620.0 - X), iu(250.0 - Y))


class Index:
    def __init__(self):
        self.cells = {}

    def _keys(self, bb, grow=0):
        x0, y0 = (bb.GetLeft() - grow) // CELL, (bb.GetTop() - grow) // CELL
        x1, y1 = (bb.GetRight() + grow) // CELL, (bb.GetBottom() + grow) // CELL
        return [(i, j) for i in range(x0, x1 + 1) for j in range(y0, y1 + 1)]

    def add(self, shape, owner=None):
        bb = shape.BBox()
        item = (shape, bb, owner)
        for k in self._keys(bb):
            self.cells.setdefault(k, []).append(item)

    def hits(self, shape, gap, skip=None):
        bb = shape.BBox()
        seen = set()
        for k in self._keys(bb, gap):
            for item in self.cells.get(k, ()):
                if id(item) in seen or (skip is not None and item[2] is skip):
                    continue
                seen.add(id(item))
                ob = item[1]
                if ob.GetLeft() > bb.GetRight() + gap or ob.GetRight() < bb.GetLeft() - gap or \
                        ob.GetTop() > bb.GetBottom() + gap or ob.GetBottom() < bb.GetTop() - gap:
                    continue
                if shape.Collide(item[0], gap):
                    return True
        return False


def edges_of(g):
    """Segments (VECTOR2I pairs) of a silk line, rectangle or polygon; None for other shapes."""
    st = g.GetShape()
    if st == pcbnew.SHAPE_T_SEGMENT:
        return [(g.GetStart(), g.GetEnd())]
    if st == pcbnew.SHAPE_T_RECTANGLE:
        c = g.GetRectCorners()
        return [(c[i], c[(i + 1) % 4]) for i in range(4)]
    if st == pcbnew.SHAPE_T_POLY:
        out = []
        ps = g.GetPolyShape()
        for o in range(ps.OutlineCount()):
            ol = ps.Outline(o)
            n = ol.PointCount()
            out += [(ol.CPoint(i), ol.CPoint((i + 1) % n)) for i in range(n)]
        return out
    return None


def clip(board, pads, edge):
    """Cut footprint silk lines where they cross exposed pads or come within EDGE_GAP of the edge."""
    cut = 0
    for fp in board.GetFootprints():
        for g in list(fp.GraphicalItems()):
            if g.GetClass() != "PCB_SHAPE" or g.GetLayer() not in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                continue
            k = "F" if g.GetLayer() == pcbnew.F_SilkS else "B"
            es = edges_of(g)
            if es is None:
                continue
            w = g.GetWidth()
            hit = any(pads[k].hits(pcbnew.SHAPE_SEGMENT(a, b, w), iu(CLIP_GAP)) or
                      edge.hits(pcbnew.SHAPE_SEGMENT(a, b, w), iu(CLIP_GAP)) for a, b in es)
            if not hit and g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                continue
            if not hit:
                continue
            pieces = []
            for a, b in es:
                L = math.hypot(b.x - a.x, b.y - a.y)
                n = max(1, int(L / iu(0.05)))
                ok = []
                for i in range(n):
                    p0 = pcbnew.VECTOR2I(int(a.x + (b.x - a.x) * i / n), int(a.y + (b.y - a.y) * i / n))
                    p1 = pcbnew.VECTOR2I(int(a.x + (b.x - a.x) * (i + 1) / n), int(a.y + (b.y - a.y) * (i + 1) / n))
                    s = pcbnew.SHAPE_SEGMENT(p0, p1, w)
                    ok.append(not (pads[k].hits(s, iu(CLIP_GAP)) or edge.hits(s, iu(CLIP_GAP))))
                i = 0
                while i < n:
                    if not ok[i]:
                        i += 1
                        continue
                    j = i
                    while j < n and ok[j]:
                        j += 1
                    p0 = pcbnew.VECTOR2I(int(a.x + (b.x - a.x) * i / n), int(a.y + (b.y - a.y) * i / n))
                    p1 = pcbnew.VECTOR2I(int(a.x + (b.x - a.x) * j / n), int(a.y + (b.y - a.y) * j / n))
                    if math.hypot(p1.x - p0.x, p1.y - p0.y) >= iu(MIN_PIECE):
                        pieces.append((p0, p1))
                    i = j
            for p0, p1 in pieces:
                s = pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_SEGMENT)
                s.SetStart(p0)
                s.SetEnd(p1)
                s.SetWidth(w)
                s.SetLayer(g.GetLayer())
                fp.Add(s)
            fp.Remove(g)
            cut += 1
    return cut


def text_spots(cx, cy, hw, hh, tw, th, gap):
    above, below = (cx, cy - hh - gap - th), (cx, cy + hh + gap + th)
    left, right = (cx - hw - gap - tw, cy), (cx + hw + gap + tw, cy)
    return above, below, left, right


def main():
    src, out = sys.argv[1], sys.argv[2]
    board = pcbnew.LoadBoard(src)
    fps = list(board.GetFootprints())
    pads = {k: Index() for k in SIDES}
    silk = {k: Index() for k in SIDES}
    court = {k: Index() for k in SIDES}
    edge = Index()
    for fp in fps:
        fp.BuildCourtyardCaches()
        for pad in fp.Pads():
            for k, (_, cu, _, _) in SIDES.items():
                if pad.IsOnLayer(cu):
                    pads[k].add(pad.GetEffectiveShape(cu), fp)
        k = "B" if fp.IsFlipped() else "F"
        cy = fp.GetCourtyard(SIDES[k][3])
        if cy.OutlineCount():
            court[k].add(pcbnew.SHAPE_POLY_SET(cy), fp)
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            edge.add(d.GetEffectiveShape())
    ncut = clip(board, pads, edge)

    # silk obstacles after the clip: footprint graphics (texts are handled below), board drawings
    for fp in fps:
        for g in fp.GraphicalItems():
            for k, (sl, _, _, _) in SIDES.items():
                if g.GetLayer() == sl and g.GetClass() != "PCB_TEXT":
                    silk[k].add(g.GetEffectiveShape(), fp)
    for d in board.GetDrawings():
        for k, (sl, _, _, _) in SIDES.items():
            if d.GetLayer() == sl:
                silk[k].add(d.GetEffectiveShape() if d.GetClass() != "PCB_TEXT" else d.GetEffectiveTextShape())

    def clear(t, k, own=None, courts=True):
        sh = t.GetEffectiveTextShape()
        return not (pads[k].hits(sh, iu(PAD_GAP)) or silk[k].hits(sh, iu(SILK_GAP)) or edge.hits(sh, iu(EDGE_GAP))
                    or (courts and court[k].hits(sh, iu(CY_GAP), skip=own)))

    def ring_search(t, k, x0, y0, rmax, own=None, courts=True, step=0.25):
        """Nearest clear position to (x0, y0) (KiCad iu) on rings of growing radius, both orientations."""
        angs = [t.GetTextAngleDegrees()]
        angs += [a for a in (0.0, 90.0) if a not in angs]
        r = 0.0
        while r <= rmax + 1e-9:
            n = 1 if r == 0 else max(8, int(2 * math.pi * r / step))
            for i in range(n):
                a = 2 * math.pi * i / n
                p = pcbnew.VECTOR2I(int(x0 + iu(r) * math.cos(a)), int(y0 + iu(r) * math.sin(a)))
                for ang in angs:
                    t.SetTextAngleDegrees(ang)
                    t.SetPosition(p)
                    if clear(t, k, own, courts):
                        return True
            r += step
        return False

    # 2. footprint texts (pin numbers)
    moved_txt = []
    for fp in fps:
        for g in fp.GraphicalItems():
            if g.GetClass() != "PCB_TEXT" or not g.IsVisible():
                continue
            for k, (sl, _, _, _) in SIDES.items():
                if g.GetLayer() != sl:
                    continue
                if not clear(g, k, courts=False):
                    p = g.GetPosition()
                    if ring_search(g, k, p.x, p.y, 4.0, courts=False):
                        moved_txt.append(f"{fp.GetReference()}:{g.GetText()}")
                    else:
                        g.SetVisible(False)
                        moved_txt.append(f"{fp.GetReference()}:{g.GetText()} hidden")
                silk[k].add(g.GetEffectiveTextShape(), fp)

    # 3. legend
    placed_legend, failed_legend = [], []
    for txt, anchor, k, size in LEGEND:
        t = pcbnew.PCB_TEXT(board)
        t.SetText(txt)
        t.SetLayer(SIDES[k][0])
        t.SetTextSize(pcbnew.VECTOR2I(iu(size), iu(size)))
        t.SetTextThickness(iu(size * 0.15))
        if k == "B":
            t.SetMirrored(True)
        if isinstance(anchor[0], str):
            f = board.FindFootprintByReference(anchor[0])
            ps = [p.GetPosition() for p in f.Pads() if p.GetNumber() == anchor[1]]
            x0 = sum(p.x for p in ps) // len(ps)
            y0 = sum(p.y for p in ps) // len(ps)
        else:
            q = kpt(*anchor)
            x0, y0 = q.x, q.y
        t.SetTextAngleDegrees(0.0)
        if ring_search(t, k, x0, y0, 8.0, courts=False):
            board.Add(t)
            silk[k].add(t.GetEffectiveTextShape())
            placed_legend.append(txt)
        else:
            failed_legend.append(txt)

    # 4. references
    def cbox(fp, k):
        cy = fp.GetCourtyard(SIDES[k][3])
        return cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)

    order = [board.FindFootprintByReference(r) for r in MUST if board.FindFootprintByReference(r)]
    rest = [fp for fp in fps if fp.GetReference() not in MUST and not fp.GetReference().startswith("H")]
    rest.sort(key=lambda fp: (cbox(fp, "B" if fp.IsFlipped() else "F").GetArea(), fp.GetReference()))
    fab, small = [], []
    for fp in order + rest:
        must = fp.GetReference() in MUST
        tp = fp.GetReference().startswith("TP")
        k = "B" if fp.IsFlipped() else "F"
        f = fp.Reference()
        f.SetLayer(SIDES[k][0])
        f.SetVisible(True)
        f.SetMirrored(k == "B")
        bb = cbox(fp, k)
        cx, cy = bb.Centre().x, bb.Centre().y
        hw, hh = bb.GetWidth() // 2, bb.GetHeight() // 2
        placed = False
        for size in (1.0, 0.8):
            f.SetTextSize(pcbnew.VECTOR2I(iu(size), iu(size)))
            f.SetTextThickness(iu(max(0.12, size * 0.15)))
            spots = []
            for ang in (0.0, 90.0):
                f.SetTextAngleDegrees(ang)
                f.SetPosition(pcbnew.VECTOR2I(cx, cy))
                tb = f.GetEffectiveTextShape().BBox()
                tw, th = tb.GetWidth() // 2, tb.GetHeight() // 2
                above, below, left, right = text_spots(cx, cy, hw, hh, tw, th, iu(0.15))
                base = [above, below] if ang == 0.0 else [left, right]
                other = [left, right] if ang == 0.0 else [above, below]
                shifted = [(px + s * max(hw - tw, 0), py) for (px, py) in base for s in (-1, 1)]
                shifted += [(px, py + s * max(hh - th, 0)) for (px, py) in other for s in (-1, 1)]
                corners = [(cx + sx * (hw + iu(0.15) + tw), cy + sy * (hh + iu(0.15) + th)) for sy in (-1, 1) for sx in (-1, 1)]
                spots += [(ang, p) for p in base + other + shifted + corners]
            spots += [(0.0, (cx, cy)), (90.0, (cx, cy))]
            for ang, (px, py) in spots:
                f.SetTextAngleDegrees(ang)
                f.SetPosition(pcbnew.VECTOR2I(int(px), int(py)))
                if clear(f, k, fp, courts=not (must or tp)):
                    placed = True
                    break
            if not placed and (must or tp):        # wider: rings round the part, up to 6 mm out
                f.SetTextAngleDegrees(0.0)
                placed = ring_search(f, k, cx, cy, max(hw, hh) / 1e6 + 6.0, own=fp, courts=False, step=0.3)
            if placed:
                if size != 1.0:
                    small.append(fp.GetReference())
                break
        if placed:
            silk[k].add(f.GetEffectiveTextShape(), fp)
            continue
        f.SetTextSize(pcbnew.VECTOR2I(iu(1.0), iu(1.0)))
        f.SetTextThickness(iu(0.15))
        f.SetTextAngleDegrees(0.0)
        f.SetPosition(pcbnew.VECTOR2I(cx, cy))
        f.SetLayer(SIDES[k][2])
        fab.append(fp.GetReference())
    pcbnew.SaveBoard(out, board)
    print(f"{out}: silk lines cut at pads: {ncut}; footprint texts moved: {', '.join(moved_txt) or 'none'}; "
          f"legend: {len(placed_legend)} placed, failed: {', '.join(failed_legend) or 'none'}; "
          f"references 0.8 mm: {', '.join(small) or 'none'}; on Fab ({len(fab)}): {', '.join(sorted(fab))}")
    missing = [r for r in MUST if r in fab]
    if missing:
        print(f"silk: MUST references on Fab: {missing}")
        sys.exit(1)


if __name__ == "__main__":
    main()
