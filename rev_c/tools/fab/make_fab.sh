#!/usr/bin/env bash
# Rev C fab outputs from rev_c/kicad/tube_power_amp_revc.kicad_pcb -> rev_c/fab/
#   rev_c/tools/fab/make_fab.sh
# Gate: DRC 0 errors (zones refilled), 0 unconnected, schematic parity 0. Then Gerbers (4 Cu, masks, silks,
# F paste, edge), Excellon drill (PTH / NPTH separate, PDF map), CPL (F side SMD), BOM, job file, zip.
set -euo pipefail
R="$(cd "$(dirname "$0")/../../.." && pwd)"
SK="${ROUTING_SKILL:-$HOME/.claude/skills/kicad-agentic-routing/scripts}"
source "$R/tools/p2k/bin/kicad_env.sh" > /dev/null
export KICAD_PYTHON="$KICAD_MOUNT/bin/python3.11" KICAD_CLI="$R/tools/p2k/bin/kicad-cli"
source "$SK/kenv.sh"
export ROUTING_CONFIG="$R/rev_c/routing.json"
K="$R/tools/p2k/bin/kicad-cli"
PCB="$R/rev_c/kicad/tube_power_amp_revc.kicad_pcb"
SCH="$R/rev_c/kicad/tube_power_amp_revc.kicad_sch"
F="$R/rev_c/fab"; G="$F/gerbers"; W="$R/build/revc_fab"
rm -rf "$F" "$W"; mkdir -p "$G" "$W"

# --- gate
"$K" sch erc --severity-error --exit-code-violations -o "$W/erc.rpt" "$SCH" > /dev/null
"$K" pcb drc --refill-zones --schematic-parity --severity-error --exit-code-violations --format json \
     -o "$W/drc.json" "$PCB" > /dev/null
python3 - "$W/drc.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
e = [v for v in d.get("violations", []) if v["severity"] == "error"]
u, p = len(d.get("unconnected_items", [])), len(d.get("schematic_parity", []))
print(f"gate: DRC errors {len(e)}, unconnected {u}, parity {p}")
sys.exit(1 if e or u or p else 0)
PY

# --- Gerbers + job file, drill
LAYERS="F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,F.Paste,Edge.Cuts"
"$K" pcb export gerbers --check-zones --subtract-soldermask -l "$LAYERS" -o "$G/" "$PCB" | tail -1
"$K" pcb export drill --excellon-separate-th --generate-map --map-format pdf -o "$G/" "$PCB" | tail -1

# --- placement (F side SMD; everything on B is through hole) and BOM
"$K" pcb export pos --side front --smd-only --format csv --units mm -o "$W/pos_front.csv" "$PCB" > /dev/null
"$K" pcb export pos --side both --format csv --units mm -o "$F/positions_all.csv" "$PCB" > /dev/null
python3 "$R/rev_c/tools/fab/cpl_bom.py" "$W/pos_front.csv" "$R/rev_c/bom/tube_power_amp_revc_bom.csv" "$F"

# --- assembly drawings (fab layers) and the zip
"$K" pcb export pdf -l F.Fab,Edge.Cuts --mode-single -o "$F/assembly_F.pdf" "$PCB" > /dev/null
"$K" pcb export pdf -l B.Fab,Edge.Cuts --mirror --mode-single -o "$F/assembly_B.pdf" "$PCB" > /dev/null
REV="$(git -C "$R" rev-parse --short HEAD)$(git -C "$R" diff --quiet -- rev_c/kicad || echo -dirty)"
echo "$REV" > "$F/SOURCE_COMMIT"
cp "$R/rev_c/tools/fab/ORDER_NOTES.md" "$F/README.md"
(cd "$G" && zip -q -r "$F/tube_power_amp_revc_gerbers_$REV.zip" .)
echo "wrote $F (source $REV)"; ls "$G" | sed 's/^/  /'
