"""Does the arm work? Left arm (the right one is its mirror image):

  1. elbow: -20..85 degrees in 5 degree steps, upper arm against forearm + hand
  2. jaw: 0..60 degrees in 5 degree steps, hand against jaw, and the open hand against the upper arm
  3. shoulder: lift turns about X, so the arm keeps its X range at every angle; it must stay clear of
     everything else on the robot except the shoulder servo it sits on
  4. length: 130.0 mm from shoulder top to fingertips; parts printed twice from one file are symmetric
  5. grip: for round objects of several sizes, the jaw angle at which both fingers touch and how far
     the two contacts are from squarely opposite (they must stay inside the friction cone)
  6. payload: shoulder and elbow torque from the real volumes

A planted fault (jaw pushed 10 degrees through the fixed finger) must be caught.
Run from robot_3d/:  cad run checks/arm_sweep.py
"""
import math
import sys
from pathlib import Path

import build123d as bd  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from lib import *  # noqa: E402,F401,F403
import assembly as AS  # noqa: E402
import armhand as A  # noqa: E402
import legs as L  # noqa: E402
import torso as T  # noqa: E402

EPS = 1e-3
bad = 0


def verdict(ok, text):
    global bad
    bad += not ok
    print("OK     " if ok else "FAILED ", text, flush=True)


def overlap(p, q):
    a, b = p.bounding_box(), q.bounding_box()
    if any(p1 < q0 or q1 < p0 for p0, p1, q0, q1 in zip(tuple(a.min), tuple(a.max), tuple(b.min), tuple(b.max))):
        return 0.0
    r = p & q
    try:
        return r.volume
    except AttributeError:
        return sum(s.volume for s in r) if r else 0.0


def clashes(ga, gb):
    return [f"{p.label}/{q.label} {v:.1f} mm3" for p in ga for q in gb if (v := overlap(p, q)) > EPS]


upper, fore, jaw = AS.arm_groups()


def turned(group, axis, angle):
    out = []
    for s in group:
        r = s.rotate(axis, angle)
        r.label = s.label
        out.append(r)
    return out


def steps(lo, hi, d=5):
    return [lo + d * i for i in range(int((hi - lo) / d) + 1)]


# 1 + 2 ------------------------------------------------------------------------------
hand_home = fore + turned(jaw, A.AX_JAW, JAW_HOME)
hit = {}
for e in steps(*ELBOW):
    c = clashes(upper, turned(hand_home, A.AX_EL, e))
    if c:
        hit[e] = c
verdict(not hit, f"elbow {ELBOW[0]:.0f}..{ELBOW[1]:.0f} in 5 degree steps, upper arm against forearm and hand {hit or ''}")
hit = {}
for j in steps(*JAW):
    c = clashes(fore, turned(jaw, A.AX_JAW, j))
    if c:
        hit[j] = c
verdict(not hit, f"jaw {JAW[0]:.0f}..{JAW[1]:.0f} in 5 degree steps, hand against jaw {hit or ''}")
hit = {}
for e in (-20, 0, 40, 85):
    for j in (0, 60):
        c = clashes(upper, turned(turned(jaw, A.AX_JAW, j), A.AX_EL, e))
        if c:
            hit[(e, j)] = c
verdict(not hit, f"jaw shut and wide open against the upper arm at elbow -20, 0, 40, 85 {hit or ''}")
c = clashes(fore, turned(jaw, A.AX_JAW, -10))
verdict(bool(c), f"planted fault, jaw 10 degrees through the finger: {'caught' if c else 'NOT CAUGHT'} {c}")

# 3 ----------------------------------------------------------------------------------
printed = [s for s in upper + hand_home + turned(jaw, A.AX_JAW, 0) if s.label != "shoulder_horn"]
x_arm = min(s.bounding_box().min.X for s in printed)
body = [T.pelvis_robot(), T.torso_front_robot(), T.torso_back_robot(), T.shoulder_plate_robot(), T.shoulder_bracket_robot()]
x_body = max(s.bounding_box().max.X for s in body)
x_leg = max(s.bounding_box().max.X for s in AS._leg(0, 0, 0, "L") + AS._leg(0, 0, 30, "L") + AS._leg(0, 0, -30, "L")
            if s.bounding_box().max.Z > 150)
verdict(x_arm - x_body > 4, f"shoulder at any angle: arm starts at X {x_arm:.1f}, body ends at X {x_body:.1f} "
                            f"({x_arm - x_body:.1f} mm gap), upper legs end at X {x_leg:.1f}")

# 4 ----------------------------------------------------------------------------------
top = upper[0].bounding_box().max.Z
tip = min(fore[0].bounding_box().min.Z, jaw[0].bounding_box().min.Z)
verdict(abs(top - tip - ARM_LEN) < 0.01, f"arm length {top - tip:.2f} mm")

# 4b: parts printed twice from one file must be front/back symmetric, or the right one will not fit
def asymmetry(shape, plane):
    m = shape.mirror(plane)
    return overlap(shape, shape) - overlap(shape, m)


for s in (upper[0], fore[1]):
    a = asymmetry(s, bd.Plane.XZ)
    verdict(abs(a) < 0.5, f"{s.label}: one file fits both arms (front/back difference {a:.2f} mm3)")
a = asymmetry(fore[0], bd.Plane.XZ)
verdict(a > 100, f"the check sees that the forearm does need a left and a right file (difference {a:.0f} mm3)")
# a cradle without its side window is symmetric, so this is what the window alone contributes
window = asymmetry(L.side_exit(cradle()), bd.Plane.XZ)
verdict(abs(asymmetry(cradle(), bd.Plane.XZ)) < 0.5, "servo cradle without the side window is symmetric")
for name, part, plane in (("hip_mount", L.hip_mount_robot(), bd.Plane.XZ), ("thigh", L.thigh_robot(), bd.Plane.XZ),
                          ("shin", L.shin_robot(), bd.Plane.YZ.offset(X_ANKLE)),
                          ("foot", L.foot_robot(), bd.Plane.YZ.offset(X_ANKLE)),
                          ("foot_idler", L.foot_idler_robot(), bd.Plane.YZ.offset(X_ANKLE)),
                          ("shoulder_bracket", T.shoulder_bracket_robot(), bd.Plane.XZ)):
    a = asymmetry(part, plane)
    want = window if name in ("thigh", "shin") else 0.0      # these two have one side cable window, nothing else
    verdict(abs(a - want) < 0.5, f"{name}: one file fits both sides (difference {a:.1f} mm3, cable window {want:.1f})")

# 5 ----------------------------------------------------------------------------------
hand, finger = fore[0], jaw[0]
MU = 0.35                                    # PETG on smooth objects; rubber pads are about 0.8
half_cone = math.degrees(math.atan(MU))
ym = (Y_GW + Y_JB) / 2


def contact(shape, centre):
    """Distance and direction (in the XZ plane) from the object's axis to a finger."""
    if any(sol.is_inside(centre) for sol in shape.solids()):
        return 0.0, (0.0, 0.0)               # axis inside the plastic: certainly touching
    line = bd.Vertex(*centre)
    d, p, _ = shape.distance_to_with_closest_points(line)
    return d, (p.X - centre[0], p.Z - centre[2])


def grasp(dia):
    """Best hold for a round bar of this diameter, axis along Y: (tilt, jaw angle, depth below palm)."""
    best = None
    for depth in range(int(dia / 2) + 1, 34):
        z = Z_PALM - depth
        lo, hi = ARM_XI, 160.0               # slide the bar sideways until it rests on the fixed finger
        for _ in range(14):
            x = (lo + hi) / 2
            d, _dir = contact(hand, (x, ym, z))
            lo, hi = (x, hi) if d < dia / 2 else (lo, x)
        c = (hi, ym, z)
        _d, u = contact(hand, c)
        a0, a1 = 0.0, 60.0                   # close the jaw until it touches (0 = fingers meet)
        if contact(finger.rotate(A.AX_JAW, a1), c)[0] < dia / 2:
            continue                         # does not fit between the open fingers here
        if contact(finger, c)[0] > dia / 2:
            continue                         # rattles loose in the closed hand here
        for _ in range(12):
            m = (a0 + a1) / 2
            a0, a1 = (m, a1) if contact(finger.rotate(A.AX_JAW, m), c)[0] < dia / 2 else (a0, m)
        _d, v = contact(finger.rotate(A.AX_JAW, a1), c)
        cosang = (u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v))
        tilt = 180 - math.degrees(math.acos(max(-1, min(1, cosang))))
        if best is None or tilt < best[0]:
            best = (tilt, a1, depth)
    return best


for dia in (2, 6, 10, 15, 20, 25, 30, 35):
    g = grasp(dia)
    ok = g is not None and g[0] / 2 <= half_cone
    verdict(ok, f"grips a {dia} mm round object: " + (
        f"jaw {g[1]:.0f} degrees, {g[2]} mm below the palm, contacts {g[0]:.0f} degrees off square "
        f"(limit {2 * half_cone:.0f})" if g else "does not fit"))
for j in (JAW_HOME, 50, 60):
    d = finger.rotate(A.AX_JAW, j).distance_to(hand & box(0, 300, -50, 50, ARM_TIP, ARM_TIP + 10))
    print(f"       opening between the fingertips at jaw {j:.0f}: {d:.0f} mm")

# 6 ----------------------------------------------------------------------------------
FILL, RHO = 0.6, 1.27e-3                     # share of the solid volume that is plastic, g/mm3
parts = [(s, s.volume * RHO * FILL) for s in (upper[0], fore[0], fore[1], jaw[0])]
parts += [(upper[2], 9.0), (fore[3], 9.0)]
mass = sum(m for _, m in parts)
sh = sum(m * (Z_SH - s.center().Z) for s, m in parts) / 1e4          # kg cm, arm held level
el = sum(m * (Z_EL - s.center().Z) for s, m in parts if s not in (upper[0], upper[2]) and s.center().Z < Z_EL) / 1e4
r_sh, r_el = (Z_SH - (ARM_TIP + 10)) / 10, (Z_EL - (ARM_TIP + 10)) / 10
SH_T, EL_T = 1.8, 1.2                        # MG90S and a weak SG90 clone at 4.8 V, kg cm stall
print(f"       arm mass about {mass:.0f} g; holding itself level needs {sh:.2f} kg cm at the shoulder, {el:.2f} at the elbow")
lift_sh = (SH_T / 2 - sh) / r_sh * 1000
lift_el = (EL_T / 2 - el) / r_el * 1000
print(f"       object it can hold at full reach using half the stall torque: shoulder {lift_sh:.0f} g, elbow {lift_el:.0f} g")
verdict(min(lift_sh, lift_el) >= 30, f"payload about {min(lift_sh, lift_el):.0f} g")

print("RESULT:", "OK" if not bad else f"FAILED ({bad})")
sys.exit(1 if bad else 0)
