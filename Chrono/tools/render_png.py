"""Render PNG illustrations of the Chrono FCLIB scenes from their VTK frames.

Usage: python -I render.py <scene_dir> [<scene_dir> ...]
  <scene_dir> holds vtk/{bodies,mesh,contacts}.pvd and fclib/*.hdf5 (written by
  demo_SICONOS_fclib_scenes). Writes <scene_dir>/<scene>.png (frame at 2/3 of the run) and,
  next to each fclib/Chrono-<scene>-<call>.hdf5, a .png of the frame of that step.
"""

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pyvista as pv

pv.OFF_SCREEN = True


def read_series(pvd):
    """[(time, path)] of a .pvd collection."""
    root = ET.parse(pvd).getroot()
    return [(float(d.get("timestep")), pvd.parent / d.get("file")) for d in root.iter("DataSet")]


def drop_large_cells(grid, factor=15.0):
    """Remove the cells much larger than the median (the fixed floors), by body id."""
    if grid.n_cells == 0 or "id" not in grid.cell_data:
        return grid
    ids = np.asarray(grid.cell_data["id"])
    keep = np.ones(grid.n_cells, dtype=bool)
    sizes = {}
    for b in np.unique(ids):
        sub = grid.extract_cells(np.where(ids == b)[0])
        lo, hi = np.array(sub.bounds[0::2]), np.array(sub.bounds[1::2])
        sizes[b] = np.linalg.norm(hi - lo)
    med = np.median(list(sizes.values()))
    for b, s in sizes.items():
        if s > factor * med and len(sizes) > 2:
            keep[ids == b] = False
    return grid.extract_cells(np.where(keep)[0]) if not keep.all() else grid


def load(path):
    try:
        m = pv.read(str(path))
        return m if m.n_points > 0 else None
    except Exception:
        return None


def render(scene_dir, frame, out_png, title, bounds=None):
    vtk = scene_dir / "vtk"
    bodies = load(read_series(vtk / "bodies.pvd")[frame][1])
    mesh = load(read_series(vtk / "mesh.pvd")[frame][1])
    contacts = load(read_series(vtk / "contacts.pvd")[frame][1])
    t = read_series(vtk / "bodies.pvd")[frame][0]

    p = pv.Plotter(off_screen=True, window_size=(1200, 900))
    p.set_background("white")
    shown = []
    if bodies is not None:
        b = drop_large_cells(bodies)
        if b.n_cells:
            sp = np.asarray(b.cell_data["speed"])
            if sp.max() - sp.min() < 1e-12:  # fixed bodies only
                p.add_mesh(b, color="lightsteelblue")
            else:
                p.add_mesh(b, scalars="speed", cmap="viridis", show_edges=False, smooth_shading=False,
                           scalar_bar_args={"title": "body speed", "vertical": True, "position_x": 0.88,
                                            "position_y": 0.55, "height": 0.35, "color": "black"})
            shown.append(b)
    if mesh is not None and mesh.n_cells:
        surf = mesh.extract_surface(algorithm="dataset_surface")
        speed = np.linalg.norm(np.asarray(mesh.point_data["velocity"]), axis=1)
        mesh.point_data["node speed"] = speed
        p.add_mesh(mesh.extract_cells_by_type(pv.CellType.TETRA).extract_surface(algorithm="dataset_surface"),
                   scalars="node speed", cmap="plasma",
                   show_edges=True, edge_color="gray", line_width=0.5,
                   scalar_bar_args={"title": "node speed", "vertical": True, "position_x": 0.88,
                                    "position_y": 0.1, "height": 0.35, "color": "black"})
        lines = mesh.extract_cells_by_type(pv.CellType.LINE)
        if lines.n_cells:
            p.add_mesh(lines.extract_geometry().tube(radius=0.012), color="darkorange")
        shown.append(surf)
    if contacts is not None and contacts.n_points:
        F = np.linalg.norm(np.asarray(contacts.point_data["F"]), axis=1)
        logF = np.log10(np.maximum(F, 1e-12))
        contacts.point_data["log10 |F|"] = logF
        pos = logF[F > 0]
        clim = [np.percentile(pos, 5), np.percentile(pos, 99)] if pos.size else [0, 1]
        if clim[1] <= clim[0]:
            clim = [clim[0] - 1, clim[0] + 1]
        p.add_mesh(contacts, scalars="log10 |F|", cmap="autumn_r", clim=clim, render_points_as_spheres=True,
                   point_size=6,
                   scalar_bar_args={"title": "log10 |contact force| (N)", "vertical": False, "position_x": 0.3,
                                    "position_y": 0.02, "width": 0.4, "color": "black"})
    p.add_text(f"{title}   t = {t:.3f} s   contacts: {0 if contacts is None else contacts.n_points}",
               font_size=12, color="black")
    # Chrono: y is up. View from +z (towards -z), then turn around y and look slightly down.
    p.view_xy()
    p.camera.up = (0, 1, 0)
    # Frame on the contacts (where the problem is), padded; bodies flying away are left out.
    if contacts is not None and contacts.n_points >= 4:
        pts = np.asarray(contacts.points)
        lo, hi = np.percentile(pts, 1, axis=0), np.percentile(pts, 99, axis=0)
        c, h = (lo + hi) / 2, np.maximum((hi - lo) / 2, 1e-3)
        h = np.maximum(h * 1.3, 0.25 * h.max())
        p.reset_camera(bounds=[c[0] - h[0], c[0] + h[0], c[1] - h[1], c[1] + h[1], c[2] - h[2], c[2] + h[2]])
    elif shown:
        p.reset_camera(bounds=pv.merge(shown).bounds)
    elif bounds is not None:
        p.reset_camera(bounds=bounds)
    p.camera.azimuth = 35
    p.camera.elevation = 25
    p.reset_camera_clipping_range()
    p.camera.zoom(1.15)
    p.screenshot(str(out_png))
    p.close()


def scene_bounds(scene_dir, frames):
    """Bounds over a few frames (fixed camera for a scene)."""
    vtk = scene_dir / "vtk"
    series_b = read_series(vtk / "bodies.pvd")
    series_m = read_series(vtk / "mesh.pvd")
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    for f in frames:
        for series in (series_b, series_m):
            m = load(series[f][1])
            if m is None or m.n_cells == 0:
                continue
            if series is series_b:
                m = drop_large_cells(m)
            if m.n_cells == 0:
                continue
            bb = np.array(m.bounds)
            lo, hi = np.minimum(lo, bb[0::2]), np.maximum(hi, bb[1::2])
    if not np.all(np.isfinite(lo)):
        return None
    c, h = (lo + hi) / 2, np.maximum((hi - lo) / 2, 1e-3)
    h = np.minimum(h, 4 * np.median(h) + 1e-3)  # bodies flying away do not shrink the view
    return [c[0] - h[0], c[0] + h[0], c[1] - h[1], c[1] + h[1], c[2] - h[2], c[2] + h[2]]


def main():
    for arg in sys.argv[1:]:
        scene_dir = Path(arg)
        name = scene_dir.name
        times = [t for t, _ in read_series(scene_dir / "vtk" / "bodies.pvd")]
        n = len(times)
        bounds = scene_bounds(scene_dir, sorted({0, n // 3, (2 * n) // 3, n - 1}))
        render(scene_dir, (2 * n) // 3, scene_dir / f"{name}.png", f"Chrono {name}", bounds)
        print(f"{name}: {scene_dir / (name + '.png')}")
        count = 0
        for h5 in sorted((scene_dir / "fclib").glob("*.hdf5")):
            call = int(re.search(r"-(\d+)\.hdf5$", h5.name).group(1))
            # Solve() call k is in step k+1, at t = (k+1) h: closest VTK frame in time
            h = times[1] - times[0] if n > 1 else 1.0
            step_h = None
            # step size from the log line "h = ..." if present
            log = scene_dir.parent / f"{name}.log"
            if log.exists():
                mt = re.search(r"h = ([0-9.eE+-]+),", log.read_text(errors="ignore"))
                if mt:
                    step_h = float(mt.group(1))
            t_call = (call + 1) * (step_h if step_h else h)
            frame = int(np.argmin(np.abs(np.array(times) - t_call)))
            render(scene_dir, frame, h5.with_suffix(".png"), h5.stem, bounds)
            count += 1
        print(f"  {count} problem illustrations in {scene_dir / 'fclib'}")


if __name__ == "__main__":
    main()
