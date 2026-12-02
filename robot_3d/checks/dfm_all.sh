#!/usr/bin/env bash
# Rebuild every part, then run the FDM printability check (PETG, 220x220x250 bed) on each.
# Usage: bash checks/dfm_all.sh      (from robot_3d/)
set -u
cd "$(dirname "$0")/.."
OUT=$(for f in src/fit_tests.py src/legs.py src/torso.py src/headarm.py; do cad run "$f" 2>&1; done)
echo "$OUT" | grep -E "^built|  id:" | paste - - | sed -E 's/^built src\/[a-z_]+\.py::([a-z0-9_]+).*id: ([0-9a-f-]+).*/\1 \2/' > checks/part_ids.txt
fail=0
while read -r name id; do
  res=$(cad model dfm "$id" --process printing --technology fdm --material petg --build-volume 220x220x250 2>&1)
  last=$(echo "$res" | tail -1)
  printf '%-18s %s\n' "$name" "$(echo "$last" | cut -c1-200)"
  echo "$res" | grep -E "^(error|warning):" | sed 's/^/      /' | cut -c1-260
  echo "$last" | grep -q "^OK" || fail=1
done < checks/part_ids.txt
exit $fail
