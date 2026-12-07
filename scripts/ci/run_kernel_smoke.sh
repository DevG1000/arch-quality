#!/usr/bin/env bash
# run_kernel_smoke.sh - Compile & run the OCCT kernel smoke probe (G0 substrate check).
set -euo pipefail
OCCT_CACHE="${OCCT_CACHE:-$PWD/.occt-cache}"
OCCT_LABEL="${OCCT_LABEL:-}"
if [ -n "$OCCT_LABEL" ]; then
  DEFAULT_PREFIX="$OCCT_CACHE/$OCCT_LABEL/install"
  DEFAULT_OUT="$OCCT_CACHE/runtime_checks.$OCCT_LABEL.json"
else
  DEFAULT_PREFIX="$OCCT_CACHE/install"
  DEFAULT_OUT="$OCCT_CACHE/runtime_checks.json"
fi
PREFIX="${OCCT_PREFIX:-$DEFAULT_PREFIX}"
OUT="${OCCT_OUT:-$DEFAULT_OUT}"
CXX="${CXX:-g++}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

"$CXX" -std=c++17 "$HERE/kernel_smoke.cpp" \
  -I"$PREFIX/include/opencascade" \
  -L"$PREFIX/lib" \
  -lTKernel -lTKMath -lTKG2d -lTKG3d -lTKGeomBase -lTKGeomAlgo \
  -lTKBRep -lTKTopAlgo -lTKPrim -lTKShHealing -lTKBO -lTKBool \
  -o "$OCCT_CACHE/kernel_smoke"

LD_LIBRARY_PATH="$PREFIX/lib:${LD_LIBRARY_PATH:-}" "$OCCT_CACHE/kernel_smoke"

# H3 WP-5 B2/B3 runtime probes (JSON, non-blocking summary)
"$CXX" -std=c++17 "$HERE/runtime_checks.cpp" \
  -I"$PREFIX/include/opencascade" \
  -L"$PREFIX/lib" \
  -lTKernel -lTKMath -lTKG2d -lTKG3d -lTKGeomBase -lTKGeomAlgo \
  -lTKBRep -lTKTopAlgo -lTKPrim -lTKShHealing -lTKBO -lTKBool \
  -o "$OCCT_CACHE/runtime_checks"

LD_LIBRARY_PATH="$PREFIX/lib:${LD_LIBRARY_PATH:-}" "$OCCT_CACHE/runtime_checks" \
  > "$OUT"
python scripts/aggregate_runtime_checks.py "$OUT"
