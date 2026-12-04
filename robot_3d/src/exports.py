"""Write every printable part to robot_3d/stl (print orientation, millimetres) and the
assembly to robot_3d/step + a GLB for viewing. Run: cad run src/exports.py
Only some parts (by name): cad run src/exports.py upper_arm forearm elbow_cap jaw fit_test_arm
"""
import sys
from pathlib import Path

import build123d as bd  # noqa: F401  (cad run adds the build123d integration)
from cad import model

import legs
import torso
import headarm
import armhand
import fit_tests
import assembly

ROOT = Path(__file__).resolve().parent.parent

# (model, quantity to print)
PARTS = [
    (fit_tests.fit_test_servo, 1), (fit_tests.fit_test_panel, 1),
    (legs.hip_mount, 2), (legs.thigh, 2), (legs.shin, 2), (legs.foot, 2), (legs.foot_idler, 2),
    (legs.horn_arm_mg996r, 4), (legs.idler_arm_mg996r, 4), (legs.idler_sleeve, 6), (legs.idler_cap, 6),
    (torso.pelvis, 1), (torso.deck_lower, 1), (torso.deck_upper, 1), (torso.torso_front, 1),
    (torso.torso_back, 1), (torso.shoulder_plate, 1), (torso.shoulder_bracket, 2),
    (headarm.head_shell, 1), (headarm.head_back, 1),
    (armhand.upper_arm, 2), (armhand.forearm_left, 1), (armhand.forearm_right, 1),
    (armhand.elbow_cap, 2), (armhand.jaw_left, 1), (armhand.jaw_right, 1),
    (fit_tests.fit_test_arm, 1),
]

if __name__ == "__main__":
    (ROOT / "stl").mkdir(exist_ok=True)
    (ROOT / "step").mkdir(exist_ok=True)
    for i, (m, qty) in enumerate(PARTS, 1):
        name = f"{i:02d}_{m.__name__}_x{qty}"
        if sys.argv[1:] and not any(w in m.__name__ for w in sys.argv[1:]):
            continue
        h = m()
        model.export(h, ROOT / "stl" / f"{name}.stl", tolerance=0.02, angle=5)
        model.export(h, ROOT / "step" / f"{name}.step")
        print("wrote", name)
    home = assembly.robot_home()
    model.export(home, ROOT / "step" / "erwin_robot_assembly.step")
    model.export(home, ROOT / "renders" / "erwin_robot_assembly.glb", tolerance=0.05, angle=8)
    print("wrote assembly")
