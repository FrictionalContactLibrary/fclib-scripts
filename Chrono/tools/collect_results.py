"""Copy the output of demo_SICONOS_fclib_scenes into Chrono/Global/<Scene>/<Scene>_0/.

Usage: python -I collect_results.py <scene_dir> <Name> <dest_root>
  <scene_dir>: output of one scene (fclib/*.hdf5, fclib/*.png, check.log, <scene>.png, ../<scene>.log)
  Files are renamed as in the other collections: Chrono_<Name>-ndof-<n>-nc-<nc>-<call>.hdf5 (and .png).
"""
import re, shutil, sys
from pathlib import Path

src, name, root = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
scene = src.name
dest = root / name / f"{name}_0"
dest.mkdir(parents=True, exist_ok=True)
rows = [l.split() for l in (src / "check.log").read_text().splitlines() if l.split() and l.split()[0].endswith(".hdf5")]
for f, n, nc, *_ in rows:
    call = int(re.search(r"-(\d+)\.hdf5$", f).group(1))
    stem = f"Chrono_{name}-ndof-{n}-nc-{nc}-{call}"
    shutil.copy2(src / "fclib" / f, dest / f"{stem}.hdf5")
    png = (src / "fclib" / f).with_suffix(".png")
    if png.exists():
        shutil.copy2(png, dest / f"{stem}.png")
shutil.copy2(src / f"{scene}.png", root / name / f"{name}.png")
shutil.copy2(src / "check.log", dest / "check.log")
shutil.copy2(src.parent / f"{scene}.log", dest / "generation.log")
print(f"{name}: {len(rows)} problems -> {dest}")
