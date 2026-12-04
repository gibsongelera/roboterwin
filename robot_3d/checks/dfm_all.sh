#!/usr/bin/env bash
# Rebuild every part, then run the FDM printability check (PETG, 220x220x250 bed) on each.
# Usage: bash checks/dfm_all.sh      (from robot_3d/)
set -u
cd "$(dirname "$0")/.."
: > checks/part_ids.txt
for f in src/fit_tests.py src/legs.py src/torso.py src/headarm.py src/armhand.py; do
  # a model prints "... file.py::name ..." (built or unchanged) and then its "id:" line
  cad run "$f" 2>&1 | awk '/^ *(rebuilt|not retained)/ {next}
    match($0, /\.py::[a-z0-9_]+/) {name = substr($0, RSTART + 5, RLENGTH - 5)}
    $1 == "id:" {print name, $2}' >> checks/part_ids.txt
done
want=$(grep -hA1 "^@model" src/fit_tests.py src/legs.py src/torso.py src/headarm.py src/armhand.py | grep -c "^def ")
got=$(sort -u checks/part_ids.txt | wc -l)
fail=0
if [ "$want" != "$got" ]; then echo "FAILED: $got of $want parts built"; fail=1; fi
while read -r name id; do
  res=$(cad model dfm "$id" --process printing --technology fdm --material petg --build-volume 220x220x250 2>&1)
  last=$(echo "$res" | tail -1)
  printf '%-18s %s
' "$name" "$(echo "$last" | cut -c1-200)"
  echo "$res" | grep -E "^(error|warning):" | sed 's/^/      /' | cut -c1-260
  echo "$last" | grep -q "^OK" || fail=1
done < checks/part_ids.txt
[ $fail = 0 ] && echo "RESULT: OK, $got parts" || echo "RESULT: FAILED"
exit $fail
