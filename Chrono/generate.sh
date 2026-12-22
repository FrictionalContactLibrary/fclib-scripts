#!/bin/bash
# Generate the Chrono collection: run the scenes, check the files, render the PNGs and copy the
# results into Global/<Scene>/<Scene>_0/.
#
# Usage: CHRONO_BUILD=<chrono build dir> PYTHON=<python with pyvista> ./generate.sh [scene ...]
#   Chrono build: branch feature/siconos_numerics of Chrono, ENABLE_MODULE_SICONOS=ON
#   (targets demo_SICONOS_fclib_scenes and demo_SICONOS_fclib_check).
#   OUT (default ./output): raw output of the runs; NFILES (30), SOLVER (NSGS), TOL (1e-5),
#   MAXIT (10000).
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
: "${CHRONO_BUILD:?set CHRONO_BUILD to the Chrono build directory}"
PYTHON=${PYTHON:-python3}
OUT=${OUT:-$HERE/output}; NFILES=${NFILES:-30}; SOLVER=${SOLVER:-NSGS}; TOL=${TOL:-1e-5}; MAXIT=${MAXIT:-10000}
bin() { local b="$CHRONO_BUILD/bin/$1"; [ -x "$b.app/Contents/MacOS/$1" ] && echo "$b.app/Contents/MacOS/$1" || echo "$b"; }
SCENES_BIN=$(bin demo_SICONOS_fclib_scenes); CHECK_BIN=$(bin demo_SICONOS_fclib_check)

name_of() {  # scene of the demo -> collection name
    case $1 in wall) echo Wall;; jenga) echo Jenga;; stack) echo Stack;; emitter) echo Emitter;;
        cluster) echo Cluster;; trimesh) echo TrackShoes;; fea_stack) echo FEA_Stack;; fea_tire) echo FEA_Tire;;
        fea_stack_large) echo FEA_Stack_Large;; fea_tire_fine) echo FEA_Tire_Fine;; esac
}
SCENES=${*:-wall jenga stack emitter cluster trimesh fea_stack fea_tire}
mkdir -p "$OUT"
for s in $SCENES; do
    echo "== $s"
    (cd "$OUT" && "$SCENES_BIN" $s "$OUT" $NFILES $SOLVER $TOL $MAXIT 1 > "$OUT/$s.log" 2>&1)
    (cd "$OUT/$s/fclib" && "$CHECK_BIN" -s 605 -t $TOL -n $MAXIT *.hdf5 > "$OUT/$s/check.log" 2>&1) || true  # non-zero when a file is flagged
    "$PYTHON" -I -W ignore "$HERE/tools/render_png.py" "$OUT/$s"
    "$PYTHON" -I "$HERE/tools/collect_results.py" "$OUT/$s" $(name_of $s) "$HERE/Global"
    tail -1 "$OUT/$s/check.log"
done
