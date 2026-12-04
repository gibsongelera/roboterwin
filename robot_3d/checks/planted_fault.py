"""Planted fault: knee bent 170 degrees must make the shin hit the thigh. If the
interference check says OK here, the check itself is broken."""
import sys

import build123d as bd  # noqa: F401  (tells cad run to add the build123d integration)
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from cad import model
import assembly


@model
def planted_knee_170():
    return assembly.robot(knee=170.0)


if __name__ == "__main__":
    planted_knee_170()
