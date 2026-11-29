#!/usr/bin/env bash
# Rev C routing chain: structure (build.sh) -> ground vias -> KiCadRoutingTools steps by net group, each locked
# -> pours -> ground stubs -> refill -> unlock -> silk (silk.py) -> fab fixes (fab_fixes.py, no fiducials). Work files build/revc/NN_step.kicad_pcb; result in rev_c/kicad.
#   rev_c/tools/layout/route_chain.sh [LAST_STEP]
set -euo pipefail
R="$(cd "$(dirname "$0")/../../.." && pwd)"
SK="${ROUTING_SKILL:-$HOME/.claude/skills/kicad-agentic-routing/scripts}"
source "$R/tools/p2k/bin/kicad_env.sh" > /dev/null
export KICAD_PYTHON="$KICAD_MOUNT/bin/python3.11" KICAD_CLI="$R/tools/p2k/bin/kicad-cli"
source "$SK/kenv.sh"
export ROUTING_CONFIG="$R/rev_c/routing.json"
LAST="${1:-}"
W="$R/build/revc"; mkdir -p "$W"
OUT="$R/rev_c/kicad/tube_power_amp_revc.kicad_pcb"
KIPY="$R/tools/p2k/bin/kipy"; L="$R/rev_c/tools/layout"
proj() { for x in kicad_pro kicad_dru; do cp "$R/rev_c/kicad/tube_power_amp_revc.$x" "${1%.kicad_pcb}.$x"; done; }

"$L/build.sh"                                            # placement + heater / plate / 450 V copper -> $OUT
cp "$OUT" "$W/00_structure.kicad_pcb"; proj "$W/00_structure.kicad_pcb"
"$KIPY" "$L/ground_vias.py" "$W/00_structure.kicad_pcb" "$W/01_gvias.kicad_pcb" 2>&1 | grep -v "memory leak" | tail -1
proj "$W/01_gvias.kicad_pcb"
python3 "$L/net_clearances.py" "$W/01_gvias.kicad_pcb" "$W/net_clearances.json"
kpy "$SK/lock_tracks.py" "$W/01_gvias.kicad_pcb" lock-all | tail -1
[ "$LAST" = "structure" ] && exit 0
N=1; CUR="$W/01_gvias.kicad_pcb"
step() {    # step NAME GROUPS [route.py options]
    N=$((N + 1)); local out="$W/$(printf %02d "$N")_$1.kicad_pcb"
    echo "== $1"
    python3 -I "$SK/route_step.py" "$CUR" "$out" "${@:2}" 2>&1 | cut -c1-600 || true
    [ -f "$out" ] || cp "$CUR" "$out"
    CUR="$out"
    kpy "$SK/lock_tracks.py" "$CUR" lock-all | tail -1
    if [ "$LAST" = "$1" ]; then echo "stopped after $1: $CUR"; exit 0; fi
}
step supply supply --power-nets '+5V' '+15V' '*M80_IN' --power-nets-widths 0.4 0.4 0.5
step sockets sockets --track-width 0.3
# (BIAS1 / BIAS2, K1 / KELV1, K2 / KELV2 and the V1 / V2 cathode copper: west_copper.py in build.sh)
step cathode cathode --power-nets 'K*' '*/K*' --power-nets-widths 0.6 0.6
step kelvin kelvin,cathode --track-width 0.25        # (with the K nets: their sense runs left open at 0.6 mm)
step bias bias
step ref ref
step i2c i2c
N=$((N + 1)); P="$W/$(printf %02d "$N")_pour.kicad_pcb"
"$KIPY" "$L/pours.py" "$CUR" "$P" 2>&1 | grep -v "memory leak" | tail -1; CUR="$P"; proj "$CUR"
[ "$LAST" = "pour" ] && { echo "stopped after pour: $CUR"; exit 0; }
step grounds grounds --power-nets 'GND' 'GNDD' '*M80' --power-nets-widths 0.4 0.4 0.5 --layer-costs 1 1 1
N=$((N + 1)); P="$W/$(printf %02d "$N")_refill.kicad_pcb"
kpy "$SK/fill_zones.py" "$CUR" "$P" | tail -1; CUR="$P"; proj "$CUR"
kpy "$SK/lock_tracks.py" "$CUR" unlock | tail -1
N=$((N + 1)); P="$W/$(printf %02d "$N")_silk.kicad_pcb"
"$KIPY" "$L/silk.py" "$CUR" "$P" 2>&1 | grep -v "memory leak" | tail -2; CUR="$P"; proj "$CUR"
N=$((N + 1)); P="$W/$(printf %02d "$N")_fab.kicad_pcb"
kpy "$SK/fab_fixes.py" "$CUR" "$P" --no-fiducials 2>&1 | tail -3; CUR="$P"; proj "$CUR"
cp "$CUR" "$OUT"
python3 - "$OUT" <<'PY'
import sys
p = sys.argv[1]; t = open(p).read()
open(p, "w").write(t.replace('(paper "A4")', '(paper "A3")', 1))
PY
python3 "$R/rev_c/tools/fab/stackup.py" "$OUT"
echo "wrote $OUT"
