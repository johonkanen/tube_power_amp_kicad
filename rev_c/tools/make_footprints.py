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
    open(os.path.join(RC, "kicad", "fp-lib-table"), "w").write(
        '(fp_lib_table\n\t(version 7)\n\t(lib (name "tube_power_amp_revc")(type "KiCad")'
        '(uri "${KIPRJMOD}/../lib/tube_power_amp_revc.pretty")(options "")'
        '(descr "rev C board-local footprints, copied from rev B (tools/make_footprints.py)"))\n)\n')
    print(sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
