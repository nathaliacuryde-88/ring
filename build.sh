#!/usr/bin/env bash
# Export print-ready STLs and preview images from nfc_ring.scad.
#
#   ./build.sh                 # US sizes 5-11, 12 mm round tag
#   TAG_D=10 TAG_T=0.5 ./build.sh 8   # only US 8, 10 mm x 0.5 mm tag
#
# Requires OpenSCAD (and xvfb-run for the PNG previews on a headless machine).
set -euo pipefail
cd "$(dirname "$0")"

TAG_D="${TAG_D:-12}"
TAG_T="${TAG_T:-0.6}"
SIZES=("${@:-5 6 7 8 9 10 11}")
SIZES=(${SIZES[*]})
COMMON=(-D "tag_diameter=$TAG_D" -D "tag_thickness=$TAG_T")

mkdir -p stl images
for s in "${SIZES[@]}"; do
  out="stl/nfc_ring_body_us${s}_tag${TAG_D}mm.stl"
  echo "-> $out"
  # Body is exported flipped onto its flat top face, ready to slice.
  openscad -q -o "$out" "${COMMON[@]}" -D "ring_size_us=$s" -D 'part="print_body"' nfc_ring.scad
done

cover="stl/nfc_ring_cover_tag${TAG_D}mm.stl"
echo "-> $cover"
openscad -q -o "$cover" "${COMMON[@]}" -D 'part="cover"' nfc_ring.scad

if command -v xvfb-run >/dev/null; then
  run() { xvfb-run -a openscad "${COMMON[@]}" --colorscheme=Tomorrow "$@" nfc_ring.scad 2>/dev/null; }
  run -o images/assembly.png -D 'part="assembly"' --imgsize=1200,900 --camera=0,0,4,60,0,30,70
  run -o images/section.png  -D 'part="section"'  --imgsize=1200,700 --camera=0,0,7,90,0,180,40 --render --projection=o
  run -o images/print_layout.png -D 'part="print"' --imgsize=1200,700 --render --camera=0,0,0,55,0,20,0 --viewall --autocenter
fi
