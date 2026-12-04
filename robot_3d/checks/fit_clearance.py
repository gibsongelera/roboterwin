"""Measures every component fit in the REAL robot parts: each pocket / hole must be the
component's nominal size + 0.5 mm (0.25 mm per side).

How: a block the size of the component, grown by g on every side, is put where the
component goes. At g = C2 - 0.01 (0.24) it must not touch the part; at g = C2 + 0.01 (0.26) it must. So the gap
is 0.25 +/- 0.01 mm per side. A planted 0.30 mm pocket is checked on every run and must be
caught, which shows the check can fail.

Run from robot_3d/:  cad run checks/fit_clearance.py
"""
import sys
from pathlib import Path

import build123d as bd  # noqa: F401  (cad run adds the build123d integration)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from lib import *  # noqa: E402,F401,F403
import legs as L  # noqa: E402
import torso as T  # noqa: E402
import headarm as H  # noqa: E402
import armhand as A  # noqa: E402

LO, HI = C2 - 0.01, C2 + 0.01   # C2 = CLEARANCE / 2 from spec.py (0.25)

EPS = 1e-4  # mm3


def touch(part, env):
    r = part & env
    try:
        return r.volume
    except Exception:
        return sum(s.volume for s in r) if r else 0.0


# --- envelopes, each a function of g (growth per side) -----------------------------
def mg996r_pocket(F):
    cx = (CR_X0 + CR_X1) / 2
    return lambda g: F * box(cx - S6_L / 2 - g, cx + S6_L / 2 + g, -S6_W / 2 - g, S6_W / 2 + g, 0.5, 25)


def disc_horn(F):
    return lambda g: F * cyl(S6_HORN_D + 2 * g, HORN_ZI + 0.1, HORN_ZI + HORN_RECESS - 0.1)


def idler_sleeve_hole(F):
    return lambda g: F * cyl(SLEEVE_OD + 2 * g, IDL_ZO + 0.1, IDL_ZI - 0.1)


def key_slot(F, zf, sgn):
    rm = -(BR_RIN + BR_ROUT) / 2
    z0, z1 = sorted((zf + sgn * 0.1, zf + sgn * (KEY_H - 0.1)))
    return lambda g: F * box(rm - KEY_D / 2 - g, rm + KEY_D / 2 + g, -KEY_W / 2 - g, KEY_W / 2 + g, z0, z1)


def mg90s_cut(F, plate):
    cx = (S9_CUT_X0 + S9_CUT_X1) / 2
    return lambda g: F * box(cx - S9_L / 2 - g, cx + S9_L / 2 + g, -S9_W / 2 - g, S9_W / 2 + g, -plate + 0.1, -0.1)


def mg90s_cross_horn(F):
    zf = S9_HORN_ABOVE - S9_HORN_RECESS

    def env(g):
        a, b = S9_HORN_L / 2 + g, S9_HORN_W / 2 + g
        return F * (box(-a, a, -b, b, zf + 0.1, zf + S9_HORN_RECESS - 0.1)
                    + box(-b, b, -a, a, zf + 0.1, zf + S9_HORN_RECESS - 0.1))
    return env


def sg90_body_env(F):
    cx = (SG_CUT_X0 + SG_CUT_X1) / 2          # above the cable chambers
    return lambda g: F * box(cx - SG_L / 2 - g, cx + SG_L / 2 + g, -SG_W / 2 - g, SG_W / 2 + g, -7.5, -0.5)


def sg90_horn_env(F, arms):
    zf = SG_HORN_FACE - SG_HORN_RECESS
    xt = SG_HORN_L / 2 - SG_HORN_TIP / 2

    def env(g):
        r = None
        for a in arms:
            h = hull_plate(zf + 0.1, zf + SG_HORN_RECESS - 0.1,
                           [(0, 0, SG_HORN_HUB / 2 + g), (a * xt, 0, SG_HORN_TIP / 2 + g)], [])
            r = h if r is None else r + h
        return F * r
    return env


def wall_hole(d, x, z, y0, y1):
    return lambda g: cyly(d + 2 * g, y0, y1, x=x, z=z)


def rod_hole(x, y, z0, z1):
    return lambda g: cyl(3.0 + 2 * g, z0 + 0.1, z1 - 0.1, x=x, y=y)


# --- the fits ----------------------------------------------------------------------
def fits():
    hip, thigh, shin = L.hip_mount_robot(), L.thigh_robot(), L.shin_robot()
    foot, fidl = L.foot_robot(), L.foot_idler_robot()
    pelvis, front, back = T.pelvis_robot(), T.torso_front_robot(), T.torso_back_robot()
    dlo, dhi, shp, shb = T.deck_lower_robot(), T.deck_upper_robot(), T.shoulder_plate_robot(), T.shoulder_bracket_robot()
    head, uarm, farm, jaw = H.head_shell_robot(), A.upper_arm_robot(), A.forearm_robot(), A.jaw_robot()
    I = bd.Location()
    yb0, yb1 = TORSO_Y - SHELL_T + 0.1, TORSO_Y - 0.1
    yf0, yf1 = -TORSO_Y + 0.1, -TORSO_Y + SHELL_T - 0.1
    yi = -HEAD_D / 2 + HEAD_WALL
    f = [
        ("MG996R hip pocket (hip_mount)", hip, mg996r_pocket(L.F_HIP)),
        ("MG996R knee pocket (thigh)", thigh, mg996r_pocket(L.F_KNEE)),
        ("MG996R ankle pocket (shin)", shin, mg996r_pocket(L.F_ANK)),
        ("25 mm disc horn recess (horn_arm)", horn_arm(), disc_horn(I)),
        ("25 mm disc horn recess (foot)", foot, disc_horn(L.F_ANK)),
        ("8 mm sleeve hole (idler_arm)", idler_arm(), idler_sleeve_hole(I)),
        ("8 mm sleeve hole (foot_idler)", fidl,
         lambda g: cyly(SLEEVE_OD + 2 * g, Y_ANKLE0 - IDL_ZI + 0.1, Y_ANKLE0 - IDL_ZO - 0.1, x=X_ANKLE, z=Z_ANKLE)),
        ("arm key slot, hip idler end (thigh)", thigh, key_slot(L.F_HIP, IDL_ZI, +1)),
        ("arm key slot, hip horn end (thigh)", thigh, key_slot(L.F_HIP, HORN_ZI, -1)),
        ("arm key slot, knee idler end (shin)", shin, key_slot(L.F_KNEE, IDL_ZI, +1)),
        ("arm key slot, knee horn end (shin)", shin, key_slot(L.F_KNEE, HORN_ZI, -1)),
        ("MG90S neck cut-out (shoulder_plate)", shp, mg90s_cut(T.F_NECK, SHP_T)),
        ("MG90S shoulder cut-out (shoulder_bracket)", shb, mg90s_cut(T.F_SHL, S9_PLATE)),
        ("MG90S cross horn recess (head_shell)", head, mg90s_cross_horn(T.F_NECK)),
        ("MG90S cross horn recess (upper_arm)", uarm, mg90s_cross_horn(T.F_SHL * bd.Rot(0, 0, 45))),
        ("SG90 elbow pocket (upper_arm)", uarm, sg90_body_env(A.F_EL)),
        ("SG90 gripper pocket (forearm)", farm, sg90_body_env(A.F_GR)),
        ("SG90 double horn slot (forearm)", farm, sg90_horn_env(A.F_EL, (1, -1))),
        ("SG90 single horn slot (jaw)", jaw, sg90_horn_env(A.F_GR * bd.Rot(0, 0, 90), (1,))),
        ("8 mm elbow pin hole (upper_arm)", uarm,
         lambda g: A.F_EL * cyl(EPIN_D + 2 * g, -SG_DEPTH - UA_FLOOR + 0.1, -SG_DEPTH - 0.1)),
        ("4S battery pack tray (pelvis)", pelvis,
         lambda g: box(-PACK_X / 2 - g, PACK_X / 2 + g, -PACK_Y / 2 - g, PACK_Y / 2 + g, Z_PELVIS1 + 0.5, Z_PELVIS1 + 9.5)),
        ("40 mm speaker ring (head_shell)", head, lambda g: cyly(SPK_D + 2 * g, yi + 0.1, yi + 3.9, z=SPK_Z)),
        ("22 mm E-stop hole (torso_back)", back, wall_hole(ESTOP_D, 0, T.Z_ESTOP, yb0, yb1)),
        ("12 mm switch hole (torso_back)", back, wall_hole(SWITCH_D, -55, 232, yb0, yb1)),
        ("8 mm DC jack hole (torso_back)", back, wall_hole(JACK_D, 55, 232, yb0, yb1)),
    ]
    f += [(f"12 mm button hole x={x:+.0f} (torso_back)", back, wall_hole(BUTTON_D, x, T.Z_BTN, yb0, yb1))
          for x in (-30, 0, 30)]
    f += [(f"5 mm LED hole x={x:+.1f} (torso_front)", front, wall_hole(LED_D, x, T.Z_LED, yf0, yf1))
          for x in (-37.5, -22.5, -7.5, 7.5, 22.5, 37.5)]
    f += [(f"16 mm HC-SR04 can x={sx * SR_PITCH / 2:+.0f} (torso_front, slotted)", front,
           wall_hole(SR_CAN_D, sx * SR_PITCH / 2, T.Z_SR, yf0, yf1)) for sx in (-1, 1)]
    for name, part, z0, z1 in (("pelvis", pelvis, Z_PELVIS0, Z_PELVIS1),
                               ("deck_lower", dlo, Z_DECK_LO, Z_DECK_LO + DECK_T),
                               ("deck_upper", dhi, Z_DECK_HI, Z_DECK_HI + DECK_T),
                               ("shoulder_plate", shp, Z_SHP0, Z_SHP1)):
        f += [(f"M3 rod hole ({x:+.0f},{y:+.0f}) ({name})", part, rod_hole(x, y, z0, z1))
              for x, y in T.corners(ROD_X, ROD_Y)]
    return f


def judge(part, env):
    lo, hi = touch(part, env(LO)), touch(part, env(HI))
    if lo > EPS:
        return "TOO TIGHT", lo, hi
    if hi <= EPS:
        return "TOO LOOSE", lo, hi
    return "OK", lo, hi


if __name__ == "__main__":
    bad = 0
    for name, part, env in fits():
        v, lo, hi = judge(part, env)
        bad += v != "OK"
        print(f"{v:9s} {name}")
    # planted faults: pockets cut 0.30 and 0.20 mm per side must both be caught
    for side in (0.30, 0.20):
        planted = box(-20, 20, -15, 15, 0, 5) - box(-10 - side, 10 + side, -5 - side, 5 + side, 1, 6)
        v, _, _ = judge(planted, lambda g: box(-10 - g, 10 + g, -5 - g, 5 + g, 1.5, 4.5))
        print(f"planted {side:.2f} mm/side pocket -> {v} ({'caught' if v != 'OK' else 'NOT CAUGHT: the check is broken'})")
        bad += v == "OK"
    print("RESULT:", f"OK, every fit is nominal + {CLEARANCE} mm ({C2} +/- 0.01 per side)" if not bad else f"FAILED ({bad})")
    sys.exit(1 if bad else 0)
