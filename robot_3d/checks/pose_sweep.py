"""Intermediate poses between home and the limit poses (1/3 and 2/3 of every joint's
travel, in the same four direction patterns as robot_limits_a..d), so the collision check
is not only taken at the ends of each joint's travel.

Run from robot_3d/:  cad run checks/pose_sweep.py   then  cad model interference <id>  for each
"""
import sys
from pathlib import Path

import build123d as bd  # noqa: F401
from cad import model

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from spec import ELBOW, JAW, RANGE  # noqa: E402
import assembly  # noqa: E402

PATTERNS = {"a": (1, 1, 1, 1, 1), "b": (-1, -1, -1, -1, -1), "c": (1, -1, 1, 1, -1), "d": (-1, 1, -1, -1, 1)}
KEYS = ("hip", "knee", "ankle", "head", "arm")


def pose(pattern, frac):
    s = PATTERNS[pattern]
    return assembly.robot(*[s[i] * frac * RANGE[k] for i, k in enumerate(KEYS)], right_sign=-1,
                          elbow=(frac * ELBOW[1], frac * ELBOW[0]), jaw=(frac * JAW[1], (1 - frac) * JAW[1]))


@model
def sweep_a33(): return pose("a", 1 / 3)
@model
def sweep_a67(): return pose("a", 2 / 3)
@model
def sweep_b33(): return pose("b", 1 / 3)
@model
def sweep_b67(): return pose("b", 2 / 3)
@model
def sweep_c33(): return pose("c", 1 / 3)
@model
def sweep_c67(): return pose("c", 2 / 3)
@model
def sweep_d33(): return pose("d", 1 / 3)
@model
def sweep_d67(): return pose("d", 2 / 3)


if __name__ == "__main__":
    for m in (sweep_a33, sweep_a67, sweep_b33, sweep_b67, sweep_c33, sweep_c67, sweep_d33, sweep_d67):
        m()
