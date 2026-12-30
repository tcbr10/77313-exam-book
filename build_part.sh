#!/bin/bash
# usage: ./build_part.sh NAME   (compiles parts/NAME.tex alone -> out/NAME.pdf, prints warnings/overfull boxes)
cd "$(dirname "$0")"; mkdir -p out
N="$1"
printf '\\input{preamble.tex}\n\\begin{document}\n\\input{parts/%s.tex}\n\\end{document}\n' "$N" > "_part_$N.tex"
tectonic -X compile --keep-logs --outdir out "_part_$N.tex" 2>&1 | grep -v "^note: downloading" | grep -E "error|Error|^!|warning" | head -40
if [ -f "out/_part_$N.log" ]; then
  echo "--- Overfull hboxes (>3pt):"; grep -E "Overfull \\\\hbox \(([3-9]|[1-9][0-9]+)\." "out/_part_$N.log" | head -30
  echo "--- undefined control sequences / missing:"; grep -E "Undefined control|Missing|Runaway|Emergency" "out/_part_$N.log" | head -20
fi
[ -f "out/_part_$N.pdf" ] && mv "out/_part_$N.pdf" "out/$N.pdf" && pdfinfo "out/$N.pdf" | grep Pages
rm -f "_part_$N.tex"
