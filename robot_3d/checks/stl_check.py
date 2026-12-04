"""Checks every exported STL in robot_3d/stl:
  - fits the bed (220 x 220 x 250 mm) and sits on it (min z = 0)
  - watertight: every edge is shared by exactly 2 triangles
  - consistently oriented (every edge is used once in each direction) with outward
    normals (positive enclosed volume)
A planted fault (one triangle removed from a mesh) must be caught on every run.

Run from robot_3d/:  cad run checks/stl_check.py
"""
import struct
import sys
from collections import Counter
from pathlib import Path

import build123d as bd  # noqa: F401  (gives cad run its numpy)
import numpy as np

BED = (220.0, 220.0, 250.0)
STL = Path(__file__).resolve().parent.parent / "stl"


def read_stl(path):
    data = path.read_bytes()
    n = struct.unpack_from("<I", data, 80)[0]
    if 84 + 50 * n == len(data):                      # binary
        rec = np.frombuffer(data, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]),
                            count=n, offset=84)
        return rec["v"].astype(np.float64)
    pts = [list(map(float, ln.split()[1:4])) for ln in data.decode().splitlines() if ln.strip().startswith("vertex")]
    return np.array(pts).reshape(-1, 3, 3)


def judge(tris):
    out = []
    lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
    size = hi - lo
    if any(s > b + 1e-6 for s, b in zip(size, BED)):
        out.append(f"too big for the bed {size.round(1).tolist()}")
    if abs(lo[2]) > 1e-3:
        out.append(f"not on the bed (min z {lo[2]:.3f})")
    # weld vertices (1 micron)
    keys = np.round(tris.reshape(-1, 3) * 1000).astype(np.int64)
    _, idx = np.unique(keys, axis=0, return_inverse=True)
    f = idx.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]   # drop slivers
    directed = Counter()
    for a, b, c in f:
        directed[(a, b)] += 1
        directed[(b, c)] += 1
        directed[(c, a)] += 1
    open_edges = sum(1 for (a, b) in directed if (b, a) not in directed)
    dup = sum(1 for k, v in directed.items() if v > 1)
    if open_edges:
        out.append(f"not watertight ({open_edges} open edges)")
    if dup:
        out.append(f"{dup} edges used twice in one direction (flipped or non-manifold)")
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    vol = np.einsum("ij,ij->i", v0, np.cross(v1, v2)).sum() / 6.0
    if vol <= 0:
        out.append(f"normals point inward (volume {vol:.0f})")
    return out, size, vol, len(tris)


if __name__ == "__main__":
    files = sorted(STL.glob("*.stl"))
    bad = 0
    for p in files:
        problems, size, vol, n = judge(read_stl(p))
        bad += bool(problems)
        status = "OK" if not problems else "FAILED: " + "; ".join(problems)
        print(f"{p.name:32s} {size[0]:6.1f} x {size[1]:6.1f} x {size[2]:6.1f} mm  {vol / 1000:6.1f} cm3  {n:6d} tris  {status}")
    planted = read_stl(files[0])[1:]                    # one triangle removed
    problems, *_ = judge(planted)
    print(f"planted fault (1 triangle removed from {files[0].name}) -> {'caught: ' + problems[0] if problems else 'NOT CAUGHT'}")
    bad += not problems
    print("RESULT:", f"OK, {len(files)} STLs watertight, outward, on the bed and inside 220x220x250" if not bad else f"FAILED ({bad})")
    sys.exit(1 if bad else 0)
