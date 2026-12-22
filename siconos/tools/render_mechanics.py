"""Render one frame of a Siconos mechanics HDF5 file (siconos.io) to a PNG with pyvista, off screen.

  python render_mechanics.py file.hdf5 out.png [--time T] [--title TEXT] [--up z|y]
         [--azimuth A] [--elevation E] [--hide-static-larger L]

Bodies are colored by speed, static bodies in light steel blue; contact points of the frame (data/cf)
are drawn as small spheres colored by log10 of the impulse norm.
"""
import argparse

import h5py
import numpy as np
import pyvista as pv
from scipy.spatial import ConvexHull

pv.OFF_SCREEN = True

ap = argparse.ArgumentParser()
ap.add_argument("file")
ap.add_argument("out")
ap.add_argument("--time", type=float, default=None, help="time of the frame (default: last)")
ap.add_argument("--title", default="")
ap.add_argument("--up", default="z")
ap.add_argument("--azimuth", type=float, default=35)
ap.add_argument("--elevation", type=float, default=25)
ap.add_argument("--zoom", type=float, default=1.0)
ap.add_argument("--hide-static-larger", type=float, default=None, help="drop static shapes larger than this")
ap.add_argument("--max-bodies", type=int, default=60000)
a = ap.parse_args()

f = h5py.File(a.file, "r")
d = f["data"]
ref = d["ref"]


def quat_rot(q):  # q = (w, x, y, z)
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


_cache = {}


def shape_mesh(name):
    if name in _cache:
        return _cache[name]
    ds = ref[name]
    kind = ds.attrs.get("primitive", ds.attrs.get("type", ""))
    kind = kind.decode() if isinstance(kind, bytes) else str(kind)
    v = np.array(ds[()], dtype=float).ravel() if ds.shape else np.array([])
    m = None
    if kind == "convex":
        pts = np.array(ds[()], dtype=float).reshape(-1, 3)
        hull = ConvexHull(pts)
        faces = np.hstack([[3, *s] for s in hull.simplices])
        m = pv.PolyData(pts, faces)
    elif kind == "Box":
        m = pv.Box(bounds=(-v[0] / 2, v[0] / 2, -v[1] / 2, v[1] / 2, -v[2] / 2, v[2] / 2))
    elif kind == "Sphere":
        m = pv.Sphere(radius=v[0], theta_resolution=16, phi_resolution=12)
    elif kind == "Capsule":  # Bullet: axis y, (radius, cylinder length)
        r, l = v[0], v[1]
        m = pv.Cylinder(radius=r, height=l, direction=(0, 1, 0), resolution=16).triangulate()
        m = m.merge(pv.Sphere(radius=r, center=(0, l / 2, 0), theta_resolution=16, phi_resolution=8))
        m = m.merge(pv.Sphere(radius=r, center=(0, -l / 2, 0), theta_resolution=16, phi_resolution=8))
    elif kind == "Cylinder":
        m = pv.Cylinder(radius=v[0], height=v[1], direction=(0, 1, 0), resolution=20).triangulate()
    elif kind == "Cone":
        m = pv.Cone(radius=v[0], height=v[1], direction=(0, 1, 0), resolution=20).triangulate()
    elif ds.attrs.get("type", "") in ("vtp", "stl", "obj") or kind in ("vtp", "stl"):
        m = None
    _cache[name] = m
    return m


# bodies: id -> list of (shape name, local translation, local orientation)
bodies, static_pose = {}, {}
for name, obj in d["input"].items():
    if not isinstance(obj, h5py.Group):
        continue
    bid = int(obj.attrs.get("id", -1))
    parts = []
    for cname, c in obj.items():
        sn = c.attrs.get("shape_name", None)
        if sn is None:
            continue
        sn = sn.decode() if isinstance(sn, bytes) else str(sn)
        parts.append((sn, np.array(c.attrs.get("translation", [0, 0, 0]), float),
                      np.array(c.attrs.get("orientation", [1, 0, 0, 0]), float)))
    typ = obj.attrs.get("type", "")
    typ = typ.decode() if isinstance(typ, bytes) else str(typ)
    bodies.setdefault((typ == "static", bid if typ != "static" else name), parts)
    if typ == "static":
        static_pose[name] = (np.array(obj.attrs.get("translation", [0, 0, 0]), float),
                             np.array(obj.attrs.get("orientation", [1, 0, 0, 0]), float))

dyn = d["dynamic"]
times = np.unique(dyn[:, 0]) if dyn.shape[0] < 3_000_000 else None
t = a.time if a.time is not None else float(dyn[-1, 0])
if times is not None:
    t = float(times[np.argmin(abs(times - t))])
rows = dyn[()]
rows = rows[np.isclose(rows[:, 0], t)]
vel = d["velocities"][()] if "velocities" in d else None
speed = {}
if vel is not None and vel.shape[0]:
    vv = vel[np.isclose(vel[:, 0], t)]
    speed = {int(r[1]): float(np.linalg.norm(r[2:5])) for r in vv}

pl = pv.Plotter(off_screen=True, window_size=(1200, 900))
pl.set_background("white")

blocks, svals = [], []
for r in rows[: a.max_bodies]:
    bid = int(r[1])
    parts = bodies.get((False, bid))
    if not parts:
        continue
    R, x = quat_rot(r[5:9]), r[2:5]
    for sn, lt, lq in parts:
        m = shape_mesh(sn)
        if m is None:
            continue
        T = np.eye(4)
        T[:3, :3] = R @ quat_rot(lq)
        T[:3, 3] = R @ lt + x
        mm = m.transform(T, inplace=False)
        mm.point_data["speed"] = np.full(mm.n_points, speed.get(bid, 0.0))
        blocks.append(mm)
if blocks:
    allb = blocks[0].merge(blocks[1:]) if len(blocks) > 1 else blocks[0]
    pl.add_mesh(allb, scalars="speed", cmap="viridis", show_edges=False, smooth_shading=False,
                scalar_bar_args=dict(title="body speed", vertical=True, position_x=0.86, position_y=0.55,
                                     width=0.05, height=0.35, color="black"))

for name, (x, q) in static_pose.items():
    R = quat_rot(q)
    for sn, lt, lq in bodies[(True, name)]:
        m = shape_mesh(sn)
        if m is None:
            continue
        if a.hide_static_larger and max(np.ptp(np.array(m.bounds).reshape(3, 2), axis=1)) > a.hide_static_larger:
            continue
        T = np.eye(4)
        T[:3, :3] = R @ quat_rot(lq)
        T[:3, 3] = R @ lt + x
        pl.add_mesh(m.transform(T, inplace=False), color="lightsteelblue", opacity=0.6)

cf = d["cf"]
ncontacts = 0
if cf.shape[0]:
    c = cf[()]
    c = c[np.isclose(c[:, 0], t)]
    ncontacts = len(c)
    if len(c):
        P = pv.PolyData(c[:, 2:5].astype(float))
        P["log10 |impulse|"] = np.log10(np.linalg.norm(c[:, 11:14], axis=1) + 1e-30)
        lo, hi = np.percentile(P["log10 |impulse|"], [20, 99])
        pl.add_mesh(P, scalars="log10 |impulse|", cmap="autumn_r", clim=(lo, hi), render_points_as_spheres=True,
                    point_size=6, scalar_bar_args=dict(title="log10 contact impulse", color="black"))

title = a.title or a.file.split("/")[-1]
txt = f"{title}   t = {t:.3f} s" + (f"   contacts: {ncontacts}" if ncontacts else "")
pl.add_text(txt, font_size=12, color="black")
if a.up == "z":
    pl.camera_position = "xz"
    pl.camera.up = (0, 0, 1)
else:
    pl.camera_position = "xy"
    pl.camera.up = (0, 1, 0)
if blocks:
    lo, hi = np.percentile(rows[:, 2:5], [1, 99], axis=0)
    pad = 0.1 * max(hi - lo) + 0.5 * max(np.ptp(np.array(b.bounds).reshape(3, 2), axis=1).max() for b in blocks[:50])
    pl.reset_camera(bounds=[lo[0] - pad, hi[0] + pad, lo[1] - pad, hi[1] + pad, lo[2] - pad, hi[2] + pad])
else:
    pl.reset_camera()
pl.camera.azimuth = a.azimuth
pl.camera.elevation = a.elevation
pl.camera.zoom(a.zoom)
pl.screenshot(a.out)
print(a.out, "t =", t, "bodies", len(rows), "contacts", ncontacts)
