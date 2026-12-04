"""Whole robot, printed parts + bought components (envelopes at their largest measured size),
posable at every joint. Each pose is its own model so `cad model interference` can check it.

Check: cad model interference "$ID"
"""
import build123d as bd
from cad import model

from lib import *  # noqa: F401,F403
import legs as L
import torso as T
import headarm as H
import armhand as A

SERVO = "#222222"
HORN = "#c8c8c8"
PCB = "#2e7d32"
CELL = "#5b3fa0"
METAL = "#9e9e9e"


def _p(shape, label, color):
    s = bd.Location() * shape  # copy
    s.label = label
    s.color = color
    return s


def _leg(hip, knee, ankle, side):
    """Posed left-leg parts (robot frame); side is the label suffix."""
    fixed = [_p(L.hip_mount_robot(), "hip_mount", L.LEG_COLOR),
             _p(L.F_HIP * mg996r_body(), "hip_servo", SERVO),
             _p(L.F_HIP * sleeve(), "hip_sleeve", L.JOINT_COLOR),
             _p(L.F_HIP * cap(), "hip_cap", L.JOINT_COLOR)]
    thigh = [_p(L.thigh_robot(), "thigh", L.LEG_COLOR),
             _p(L.F_HIP * horn_arm(), "hip_horn_arm", L.JOINT_COLOR),
             _p(L.F_HIP * idler_arm(), "hip_idler_arm", L.JOINT_COLOR),
             _p(L.F_HIP * mg996r_horn(), "hip_horn", HORN),
             _p(L.F_KNEE * mg996r_body(), "knee_servo", SERVO),
             _p(L.F_KNEE * sleeve(), "knee_sleeve", L.JOINT_COLOR),
             _p(L.F_KNEE * cap(), "knee_cap", L.JOINT_COLOR)]
    shin = [_p(L.shin_robot(), "shin", L.LEG_COLOR),
            _p(L.F_KNEE * horn_arm(), "knee_horn_arm", L.JOINT_COLOR),
            _p(L.F_KNEE * idler_arm(), "knee_idler_arm", L.JOINT_COLOR),
            _p(L.F_KNEE * mg996r_horn(), "knee_horn", HORN),
            _p(L.F_ANK * mg996r_body(), "ankle_servo", SERVO),
            _p(L.F_ANK * sleeve(), "ankle_sleeve", L.JOINT_COLOR),
            _p(L.F_ANK * cap(), "ankle_cap", L.JOINT_COLOR)]
    foot = [_p(L.foot_robot(), "foot", L.LEG_COLOR),
            _p(L.foot_idler_robot(), "foot_idler", L.LEG_COLOR),
            _p(L.F_ANK * mg996r_horn(), "ankle_horn", HORN)]
    ax_hip = bd.Axis((X_HIP0, 0, Z_HIP), (1, 0, 0))
    ax_knee = bd.Axis((X_KNEE0, 0, Z_KNEE), (1, 0, 0))
    ax_ank = bd.Axis((X_ANKLE, Y_ANKLE0, Z_ANKLE), (0, -1, 0))
    foot = [s.rotate(ax_ank, ankle) for s in foot]
    shin = [s.rotate(ax_knee, knee) for s in shin + foot]
    moving = [s.rotate(ax_hip, hip) for s in thigh + shin]
    out = []
    for s in fixed + moving:
        s.label = f"{s.label}_{side}"
        out.append(s)
    return out


def _components():
    c = []
    hx, hy = PACK_X / 2, PACK_Y / 2
    c.append(_p(box(-hx, hx, -hy, hy, Z_PELVIS1, Z_PELVIS1 + PACK_Z), "battery_4s", CELL))
    z = Z_DECK_HI + DECK_T + PI_STANDOFF
    x0, y0 = T.PI_X0, T.PI_Y0
    pi = box(x0, x0 + PI_L, y0, y0 + PI_W, z, z + PI_T)
    pi += box(x0 + 66, x0 + PI_L + 2.5, y0 + 2, y0 + 54, z + PI_T - 0.01, z + PI_T + PI_TALL)
    pi += box(x0 + 7, x0 + 58, y0 + 50, y0 + 55, z + PI_T - 0.01, z + PI_T + 20)   # GPIO + plugs
    c.append(_p(pi, "raspberry_pi3", PCB))
    for x, y in [(sx * ROD_X, sy * ROD_Y) for sx in (-1, 1) for sy in (-1, 1)]:
        c.append(_p(cyl(3.0, Z_PELVIS0 - 4, Z_SHP1 + 4, x=x, y=y), f"rod_{x:+.0f}_{y:+.0f}", METAL))
    yi = -TORSO_Y + SHELL_T
    sr = box(-SR_W / 2, SR_W / 2, yi + 4.0, yi + 5.6, T.Z_SR - SR_H / 2, T.Z_SR + SR_H / 2)
    for sx in (-1, 1):
        sr += cyly(SR_CAN_D, yi + 4.01, yi + 4.0 - 12, x=sx * SR_PITCH / 2, z=T.Z_SR)
    c.append(_p(sr, "hc_sr04", "#1565c0"))
    c.append(_p(T.F_NECK * mg90s_body(), "neck_servo", SERVO))
    c.append(_p(T.F_SHL * mg90s_body(), "shoulder_servo_L", SERVO))
    c.append(_p((T.F_SHL * mg90s_body()).rotate(bd.Axis.Z, 180), "shoulder_servo_R", SERVO))
    return c


def _head(yaw):
    yi = -HEAD_D / 2 + HEAD_WALL
    cam = box(H.CAM_X - CAM_W / 2, H.CAM_X + CAM_W / 2, H.CAM_Y, H.CAM_Y + 1.0,
              Z_EYE - CAM_LENS_UP, Z_EYE - CAM_LENS_UP + CAM_H)
    cam += box(H.CAM_X - CAM_BLOCK / 2, H.CAM_X + CAM_BLOCK / 2, H.CAM_Y - CAM_BLOCK_T, H.CAM_Y + 0.01,
               Z_EYE - CAM_BLOCK / 2, Z_EYE + CAM_BLOCK / 2)
    cam += cyly(CAM_LENS_D, H.CAM_Y - CAM_BLOCK_T + 0.01, H.CAM_Y - CAM_BLOCK_T - 1.0, x=H.CAM_X, z=Z_EYE)
    spk = cyly(SPK_D, yi, yi + 4, z=SPK_Z) + cyly(24, yi + 3.99, yi + 16, z=SPK_Z)
    parts = [_p(H.head_shell_robot(), "head_shell", H.HEAD_COLOR),
             _p(H.head_back_robot(), "head_back", H.HEAD_COLOR),
             _p(cam, "camera_ov5647", PCB), _p(spk, "speaker_40mm", METAL),
             _p(T.F_NECK * mg90s_horn(), "neck_horn", HORN)]
    return [s.rotate(bd.Axis((0, NECK_Y, 0), (0, 0, 1)), yaw) for s in parts]


def arm_groups():
    """Left arm at home angles, closed jaw: (upper, fore, jaw) groups of labelled parts."""
    upper = [_p(A.upper_arm_robot(), "upper_arm", A.ARM_COLOR),
             _p(T.F_SHL * bd.Rot(0, 0, 45) * mg90s_horn(), "shoulder_horn", HORN),
             _p(A.F_EL * sg90_body(), "elbow_servo", SERVO)]
    fore = [_p(A.forearm_robot(), "forearm", A.ARM_COLOR),
            _p(A.elbow_cap_robot(), "elbow_cap", A.JAW_COLOR),
            _p(A.F_EL * sg90_horn(), "elbow_horn", HORN),
            _p(A.F_GR * sg90_body(), "gripper_servo", SERVO)]
    jaw = [_p(A.jaw_robot(), "jaw", A.JAW_COLOR),
           _p(A.F_GR * bd.Rot(0, 0, 90) * sg90_horn(arms=(1,)), "gripper_horn", HORN)]
    return upper, fore, jaw


def _arm(lift, bend, jaw_open, side):
    """Posed arm: lift and bend in degrees (+ = forward/up), jaw_open = jaw angle (0 closed)."""
    upper, fore, jaw = arm_groups()
    fore = fore + [s.rotate(A.AX_JAW, jaw_open) for s in jaw]
    parts = [s.rotate(A.AX_SH, lift) for s in upper + [s.rotate(A.AX_EL, bend) for s in fore]]
    out = []
    for s in parts:
        m = s.mirror(bd.Plane.YZ) if side == "R" else s
        m.label, m.color = f"{s.label}_{side}", s.color
        out.append(m)
    return out


def robot(hip=0.0, knee=0.0, ankle=0.0, head=0.0, arm=0.0, right_sign=1.0, elbow=(0.0, 0.0),
          jaw=(JAW_HOME, JAW_HOME)):
    """arm = left shoulder lift (right = right_sign * arm); elbow and jaw are (left, right) angles."""
    parts = [_p(T.pelvis_robot(), "pelvis", T.BODY_COLOR),
             _p(T.deck_lower_robot(), "deck_lower", T.DECK_COLOR),
             _p(T.deck_upper_robot(), "deck_upper", T.DECK_COLOR),
             _p(T.torso_front_robot(), "torso_front", T.BODY_COLOR),
             _p(T.torso_back_robot(), "torso_back", T.BODY_COLOR),
             _p(T.shoulder_plate_robot(), "shoulder_plate", T.BODY_COLOR),
             _p(T.shoulder_bracket_robot(), "shoulder_bracket_L", T.DECK_COLOR),
             _p(T.shoulder_bracket_robot().rotate(bd.Axis.Z, 180), "shoulder_bracket_R", T.DECK_COLOR)]
    parts += _components()
    parts += _leg(hip, knee, ankle, "L")
    for s in _leg(right_sign * hip, right_sign * knee, right_sign * ankle, "R"):
        m = s.mirror(bd.Plane.YZ)
        m.label, m.color = s.label, s.color
        parts.append(m)
    parts += _head(head)
    parts += _arm(arm, elbow[0], jaw[0], "L") + _arm(right_sign * arm, elbow[1], jaw[1], "R")
    return bd.Compound(children=parts, label="erwin_robot")


@model
def robot_home():
    """Home pose: every servo at 90 degrees (all joints straight)."""
    r = robot()
    bb = r.bounding_box()
    assert abs(bb.max.Z - HEIGHT) < 0.01 and abs(bb.min.Z) < 0.01, bb
    return r


@model
def robot_limits_a():
    """Every joint at its +limit (left), -limit (right)."""
    return robot(RANGE["hip"], RANGE["knee"], RANGE["ankle"], RANGE["head"], RANGE["arm"], right_sign=-1,
                 elbow=ELBOW[::-1], jaw=JAW[::-1])


@model
def robot_limits_b():
    """Every joint at its -limit (left), +limit (right)."""
    return robot(-RANGE["hip"], -RANGE["knee"], -RANGE["ankle"], -RANGE["head"], -RANGE["arm"], right_sign=-1,
                 elbow=ELBOW, jaw=JAW)


@model
def robot_limits_c():
    """Hip and knee in opposite directions (crouch / kick), ankles opposite."""
    return robot(RANGE["hip"], -RANGE["knee"], RANGE["ankle"], RANGE["head"], -RANGE["arm"], right_sign=-1,
                 elbow=ELBOW[::-1], jaw=JAW)


@model
def robot_limits_d():
    return robot(-RANGE["hip"], RANGE["knee"], -RANGE["ankle"], -RANGE["head"], RANGE["arm"], right_sign=-1,
                 elbow=ELBOW, jaw=JAW[::-1])


@model
def robot_reach():
    """Showcase: left arm reaching forward with an open hand, right arm bent with a 30 mm ball held."""
    return robot(arm=45, right_sign=0.6, elbow=(40, 75), jaw=(45, 22))


if __name__ == "__main__":
    for m in (robot_home, robot_limits_a, robot_limits_b, robot_limits_c, robot_limits_d, robot_reach):
        h = m()
        bb = h.shape.bounding_box()
        print(m.__name__, "size", [round(v, 1) for v in bb.size], "z", round(bb.min.Z, 2), round(bb.max.Z, 2))
