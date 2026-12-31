"""Turn the watertight STL parts into cells of the flow grid."""
import numpy as np
import numba as nb


def read_stl(path):
    """Triangles (n, 3, 3) of a binary STL, in mm."""
    raw = open(path, "rb").read()
    count = int.from_bytes(raw[80:84], "little")
    rec = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return np.frombuffer(raw, dtype=rec, offset=84, count=count)["v"].astype(np.float64)


@nb.njit
def _hits(tri, xs, ys):
    """Where vertical rays through the sample columns (xs, ys) cross the surface."""
    col, height = [], []
    for t in range(tri.shape[0]):
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = tri[t, 0], tri[t, 1], tri[t, 2]
        det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(det) < 1e-12:
            continue
        for i in range(np.searchsorted(xs, min(ax, bx, cx)), np.searchsorted(xs, max(ax, bx, cx))):
            for j in range(np.searchsorted(ys, min(ay, by, cy)), np.searchsorted(ys, max(ay, by, cy))):
                u = ((by - cy) * (xs[i] - cx) + (cx - bx) * (ys[j] - cy)) / det
                v = ((cy - ay) * (xs[i] - cx) + (ax - cx) * (ys[j] - cy)) / det
                w = 1.0 - u - v
                if u >= 0 and v >= 0 and w >= 0:
                    col.append(i * ys.size + j)
                    height.append(u * az + v * bz + w * cz)
    return col, height


def fraction_inside(tri, x0, y0, z0, shape, dx, sub=4):
    """Share of each cell inside the part. y runs downwards from y0 (the air moves towards -y)."""
    nx, ny, nz = shape
    off = (np.arange(sub) + 0.5) / sub
    # tiny irrational-looking shifts keep rays off triangle edges
    xs = x0 + (np.arange(nx)[:, None] + off).ravel() * dx + 1.3e-4
    ys = y0 - ny * dx + (np.arange(ny)[:, None] + off).ravel() * dx + 1.7e-4
    zs = z0 + (np.arange(nz)[:, None] + off).ravel() * dx
    col, height = _hits(tri, xs, ys)
    col, height = np.array(col), np.array(height)
    order = np.lexsort((height, col))
    col, height = col[order], height[order]
    inside = np.zeros((xs.size, ys.size, zs.size), bool)
    ids, start, n = np.unique(col, return_index=True, return_counts=True)
    for c, s, k in zip(ids, start, n):
        i, j = divmod(int(c), ys.size)
        for a in range(0, k - 1, 2):
            lo, hi = np.searchsorted(zs, (height[s + a], height[s + a + 1]))
            inside[i, j, lo:hi] = True
    frac = inside.reshape(nx, sub, ny, sub, nz, sub).mean(axis=(1, 3, 5))
    return frac[:, ::-1, :]
