#!/usr/bin/env python3
"""Board-local footprints for the power amp rev C (lib/tube_power_amp_revc.pretty) and the
project's fp-lib-table. Rev C keeps rev B's mechanics, so the footprints are copied unchanged from
rev_b/lib/tube_power_amp_revb.pretty (generated there by rev_b/tools/make_footprints.py: the octal
socket with the pin-circle courtyard, the 5 W resistors, the blade tabs). Everything else comes from
KiCad's stock libraries.
Run: python3 rev_c/tools/make_footprints.py
"""
import os
import shutil

RC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RC, "..", "rev_b", "lib", "tube_power_amp_revb.pretty")
OUT = os.path.join(RC, "lib", "tube_power_amp_revc.pretty")


def shrouded_127(n):
    """2 x n 1.27 mm box header (coordinating session 2026-11-29: hanxia JN1.27-2xNP, XFCN BH127V): KiCad's
    PinHeader_2xNN_P1.27mm_Vertical pads (1.0 mm, 0.65 mm drill, pin 1 square at the origin, rows along +y) plus
    the shroud, 5.0 mm wide, 4.9 mm high, n x 1.27 + 6.3 mm long, centred on the pin field (maker drawings read
    from LCSC by the coordinating session's research agent). Courtyard = shroud + 0.25 mm."""
    name = f"PinHeader_2x{n:02d}_P1.27mm_Vertical_Shrouded"
    cx, cy = 0.635, (n - 1) * 0.635
    hw, hl = 2.5, (n * 1.27 + 6.3) / 2
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hl, cy + hl
    s = [f'(footprint "{name}"', '\t(version 20260206)', '\t(generator "make_footprints")', '\t(layer "F.Cu")',
         f'\t(descr "Box header 2x{n:02d} 1.27 mm, shroud 5.0 x {2 * hl:.2f} x 4.9 mm (hanxia JN1.27-2x{n}P / XFCN '
         f'BH127V); pads as KiCad PinHeader_2x{n:02d}_P1.27mm_Vertical")',
         f'\t(property "Reference" "REF**" (at {cx} {y0 - 1.2:.3f} 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
         f'\t(property "Value" "{name}" (at {cx} {y1 + 1.2:.3f} 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
         '\t(attr through_hole)']
    rect = lambda a, b, c, d, w, layer: (f'\t(fp_rect (start {a:.3f} {b:.3f}) (end {c:.3f} {d:.3f}) (stroke (width {w}) '
                                         f'(type solid)) (fill no) (layer "{layer}"))')
    s.append(rect(x0, y0, x1, y1, 0.1, "F.Fab"))
    s.append(rect(x0 - 0.11, y0 - 0.11, x1 + 0.11, y1 + 0.11, 0.12, "F.SilkS"))
    s.append(rect(x0 - 0.25, y0 - 0.25, x1 + 0.25, y1 + 0.25, 0.05, "F.CrtYd"))
    s.append(f'\t(fp_line (start {x0 - 0.6:.3f} -0.6) (end {x0 - 0.6:.3f} 0.6) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))')
    s.append(f'\t(fp_text user "${{REFERENCE}}" (at {cx} {cy:.3f} 90) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))')
    for k in range(n):
        for col in (0, 1):
            num = 2 * k + col + 1
            shape = "rect" if num == 1 else "circle"
            s.append(f'\t(pad "{num}" thru_hole {shape} (at {col * 1.27:.2f} {k * 1.27:.2f}) (size 1 1) (drill 0.65) '
                     '(layers "*.Cu" "*.Mask"))')
    s.append(")")
    open(os.path.join(OUT, name + ".kicad_mod"), "w").write("\n".join(s) + "\n")


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in sorted(os.listdir(SRC)):
        shutil.copy(os.path.join(SRC, f), os.path.join(OUT, f))
    # J103: Wurth 7471287 6.3 mm tab, legs on 5.08 mm (part check 2026-11-28: no Wurth 6.3 mm tab has legs on
    # 5.00 mm). Same tab spacing (11.5 mm) and 1.4 mm drills; only the legs move 0.04 mm outward.
    src = open(os.path.join(OUT, "BladeTab_6.3mm_x2_P11.50mm.kicad_mod")).read()
    name = "BladeTab_6.3mm_x2_P11.50mm_Legs5.08mm"
    t = src.replace('"BladeTab_6.3mm_x2_P11.50mm"', f'"{name}"')
    for a, b in (("(at -2.50 0.00)", "(at -2.54 0.00)"), ("(at 2.50 0.00)", "(at 2.54 0.00)"),
                 ("(at 9.00 0.00)", "(at 8.96 0.00)"), ("(at 14.00 0.00)", "(at 14.04 0.00)")):
        assert a in t, a
        t = t.replace(a, b)
    t = t.replace("2 legs on 5.00 mm", "2 legs on 5.08 mm (Wurth 7471287)")
    open(os.path.join(OUT, name + ".kicad_mod"), "w").write(t)
    for n in (7, 5):
        shrouded_127(n)
    open(os.path.join(RC, "kicad", "fp-lib-table"), "w").write(
        '(fp_lib_table\n\t(version 7)\n\t(lib (name "tube_power_amp_revc")(type "KiCad")'
        '(uri "${KIPRJMOD}/../lib/tube_power_amp_revc.pretty")(options "")'
        '(descr "rev C board-local footprints, copied from rev B (tools/make_footprints.py)"))\n)\n')
    print(sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
