#!/usr/bin/env bash
# Swell in whole US sizes: regular (12 mm tag) and slim (10 mm tag).
#   ./build_swell.sh                      all sizes, 0.6 mm thick tags
#   TAG_T=0.4 SIZES="7 7.5" ./build_swell.sh
#   KINDS=slim SIZES="6.5" ./build_swell.sh   (slim, regular or both)
set -euo pipefail
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1
mkdir -p swell
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
one() {
  read -r us tag name <<<"$1"
  python3 sculpted_rings.py swell --us "$us" --tag-d "$tag" --tag-t "${TAG_T:-0.6}" --out "$tmp/$name$us" \
    | sed "s/^swell /$name US $us:/"
  mv "$tmp/$name$us/swell_body.stl" "swell/${name}_us${us}_body.stl"
  mv "$tmp/$name$us/swell_plug.stl" "swell/${name}_us${us}_plug.stl"
}
export -f one; export tmp
for us in ${SIZES:-5 6 7 8 9 10}; do
  [ "${KINDS:-both}" = slim ] || echo "$us 12 swell"
  [ "${KINDS:-both}" = regular ] || echo "$us 10 swell-slim"
done \
  | xargs -P 4 -I{} bash -c 'one "{}"'
# Flat chip as thick as the plastic over the tag: coat it, then read a tag through it.
python3 -c "import trimesh; trimesh.creation.cylinder(radius=9, height=0.9, sections=128).export('swell/finish_test_chip.stl')"
