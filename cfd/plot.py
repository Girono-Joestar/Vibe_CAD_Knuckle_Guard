"""Draw the flow images from the two runs:  python plot.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyvista as pv

from voxelize import read_stl

HERE = Path(__file__).resolve().parent
IMG = HERE / "images"
IMG.mkdir(exist_ok=True)
D = {f: np.load(HERE / "out" / f"lbm{f}.npz") for f in (0, 1)}
J = {f: json.loads((HERE / "results" / f"lbm{f}.json").read_text()) for f in (0, 1)}
pv.OFF_SCREEN = True


# ---- 3D streamlines -------------------------------------------------------
def guard_surface():
    tri = np.vstack([read_stl(HERE.parent / "stl" / f"{n}.stl") for n in ("Backbone_6061", "Shield")])
    faces = np.c_[np.full(len(tri), 3), np.arange(3 * len(tri)).reshape(-1, 3)].ravel()
    return pv.PolyData(tri.reshape(-1, 3), faces)


def flow_grid(d):
    u = d["um"][:, :, ::-1, :].astype(float)
    xc, yc, zc = d["xc"], d["yc"][::-1], d["zc"]
    g = pv.ImageData(dimensions=(len(xc), len(yc), len(zc)), spacing=(3, 3, 3), origin=(xc[0], yc[0], zc[0]))
    g["U"] = np.stack([c.ravel(order="F") for c in (u[0], -u[1], u[2])], 1)
    g["speed"] = np.linalg.norm(g["U"], axis=1)
    g.set_active_vectors("U")
    return g


def streamlines(f, view, surf):
    hand = pv.Cylinder(center=(-55, 0, 0), direction=(1, 0, 0), radius=30, height=90, resolution=80)
    grip = pv.Cylinder(center=(-61, 0, 0), direction=(1, 0, 0), radius=16.5, height=110, resolution=60)
    X, Z = np.meshgrid(np.linspace(-125, 15, 9), np.linspace(-36, 44, 7))
    seeds = pv.PolyData(np.c_[X.ravel(), np.full(X.size, 235.0), Z.ravel()])
    lines = flow_grid(D[f]).streamlines_from_source(seeds, vectors="U", integration_direction="forward",
                                                    max_length=900, max_steps=4000, terminal_speed=1e-4)
    p = pv.Plotter(off_screen=True, window_size=(1500, 1000))
    p.set_background("white")
    p.add_mesh(lines.tube(radius=0.9), scalars="speed", cmap="viridis", clim=(0, 1.4), show_scalar_bar=False)
    if f:
        p.add_mesh(surf, color="#3a3a3a")
    p.add_mesh(grip, color="#777777")
    p.add_mesh(hand, color="#e8871e")
    if view == "iso":
        p.camera_position = [(330, 430, 260), (-55, 70, 0), (0, 0, 1)]
        p.camera.zoom(1.25)
    else:
        p.enable_parallel_projection()
        p.camera_position = [(700, 55, 0), (-55, 55, 0), (0, 0, 1)]
        p.camera.parallel_scale = 135
    p.enable_anti_aliasing()
    shot = p.screenshot(return_img=True)
    p.close()
    return shot


surf = guard_surface()
for view, name, size in (("iso", "streamlines_3d", (13, 5)), ("side", "streamlines_side", (13, 4.2))):
    fig, axes = plt.subplots(1, 2, figsize=size, layout="constrained")
    for ax, f, title in zip(axes, (0, 1), ("Without guard", "With guard")):
        shot = streamlines(f, view, surf)
        ys, xs = np.where((shot < 250).any(axis=2))
        ax.imshow(shot[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
        ax.axis("off")
        ax.set_title(title, loc="left")
    sm = plt.cm.ScalarMappable(cmap="viridis", norm=plt.Normalize(0, 1.4))
    fig.colorbar(sm, ax=axes, shrink=0.7, label="air speed / riding speed")
    fig.savefig(IMG / f"{name}.png", dpi=130)
    plt.close(fig)

# ---- velocity slices ------------------------------------------------------
fig, axes = plt.subplots(2, 2, figsize=(12, 9), layout="constrained")
solids = matplotlib.colors.ListedColormap(["#e8871e", "#111111"])
for k, (f, title) in enumerate(((0, "Without guard"), (1, "With guard"))):
    d = D[f]
    speed = np.linalg.norm(d["um"], axis=0)
    xc, yc, zc, s = d["xc"], d["yc"], d["zc"], d["solid"]
    i, mid = int(np.argmin(abs(xc + 52))), int(np.argmin(abs(zc)))
    views = ((yc, zc, speed[i].T, s[i].T, (-120, 230), (-100, 100), "side slice through the hand", "forward, mm", "height, mm"),
             (xc, yc, speed[:, :, mid].T, s[:, :, mid].T, (-200, 80), (-70, 220), "top slice at bar height", "along bar, mm", "forward, mm"))
    for row, (H, V, S, M, xl, yl, what, xlab, ylab) in enumerate(views):
        ax = axes[row, k]
        h = ax.pcolormesh(H, V, np.ma.array(S, mask=M > 0), cmap="viridis", vmin=0, vmax=1.4, shading="auto")
        ax.pcolormesh(H, V, np.ma.array(M, mask=M == 0), cmap=solids, vmin=1, vmax=2, shading="auto")
        ax.set(xlim=xl, ylim=yl, aspect="equal", xlabel=xlab, ylabel=ylab)
        ax.set_title(f"{title}: {what}", loc="left", fontsize=10)
fig.colorbar(h, ax=axes, shrink=0.6, label="air speed / riding speed")
fig.savefig(IMG / "velocity_slices.png", dpi=130)
plt.close(fig)

# ---- drag and air speed against riding speed ------------------------------
v = np.array([30, 50, 60, 75, 80])
q = 0.5 * 1.164 * (v / 3.6) ** 2  # dynamic pressure, air at 30 C
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2), layout="constrained")
for label, color, cda, marker in (("guard", "#222222", J[1]["CdA_guard"], "o"),
                                  ("hand alone, no guard", "#e8871e", J[0]["CdA_hand"], "s")):
    a.plot(v, q * cda, marker=marker, color=color, label=label)
    for x, y in zip(v, q * cda):
        a.annotate(f"{y:.1f}", (x, y), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=9)
a.set(xticks=v, xlabel="riding speed, km/h", ylabel="drag, N", ylim=(-0.3, 7.5))
a.legend(frameon=False)
x = np.arange(len(v))
for k, (f, label, color) in enumerate(((0, "no guard", "#e8871e"), (1, "with guard", "#222222"))):
    y = v * J[f]["zone_speed"]
    bars = b.bar(x + (k - 0.5) * 0.38, y, 0.36, color=color, label=label)
    b.bar_label(bars, fmt="%.0f", fontsize=9)
b.set_xticks(x, v)
b.set(xlabel="riding speed, km/h", ylabel="air speed just ahead of hand, km/h")
b.legend(frameon=False)
for ax in (a, b):
    ax.spines[["top", "right"]].set_visible(False)
fig.savefig(IMG / "drag_and_air_speed.png", dpi=130)
print("wrote", sorted(p.name for p in IMG.glob("*.png")))
