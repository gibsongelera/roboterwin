"""Working arm and hand, 130 mm long: lift (shoulder MG90S), bend (elbow SG90), pick (gripper SG90).

  upper_arm   on the shoulder horn, holds the elbow SG90 (shaft pointing to the body)
  forearm     plate on the elbow horn, holds the gripper SG90, palm and the fixed finger
  elbow_cap   outer side of the elbow: its pin turns in the upper arm, so both sides carry the load
  jaw         moving finger on the gripper horn, opens outward

Everything is drawn for the LEFT arm in the robot frame, hanging straight down. The upper arm and
the elbow cap are symmetric front/back, so the same print serves both arms; the forearm and the
jaw have a left and a right (mirrored) file. Nothing here needs print support.

Check: cad model dfm "$ID" --process printing --technology fdm --build-volume 220x220x250
"""
import math

import build123d as bd
from cad import model

from lib import *  # noqa: F401,F403
from legs import to_bed
from torso import F_SHL

ARM_COLOR = "#3b6ea8"
HAND_COLOR = "#e9e9e6"
JAW_COLOR = "#f0a020"

F_EL = frame((X_EW, 0, Z_EL), x_dir=(0, 0, 1), z_dir=(-1, 0, 0))        # elbow servo, body up the arm
F_GR = frame((X_GR, Y_GW, Z_GR), x_dir=(-1, 0, 0), z_dir=(0, -1, 0))    # gripper servo, body inward
AX_SH = bd.Axis((0, 0, Z_SH), (-1, 0, 0))       # + = arm raises forward
AX_EL = bd.Axis((0, 0, Z_EL), (-1, 0, 0))       # + = forearm bends forward / up
AX_JAW = bd.Axis((X_GR, 0, Z_GR), (0, -1, 0))   # + = jaw opens outward


def _yz_prism(face, x0, x1):
    """Extrude a sketch drawn as (y, z) from x0 to x1."""
    return bd.Pos(x0, 0, 0) * bd.extrude(bd.Plane.YZ * face, x1 - x0)


def _jaw_xz(points, y0, y1):
    """Prism along Y from points (a, b): a = X from the jaw axis, b = distance below it."""
    return xz_poly([(X_GR + a, Z_GR - b) for a, b in points], y0, y1)


# ------------------------------------------------------------------ upper arm
def upper_arm_robot():
    z_head = Z_EL + SG_HOLE_X[1] + 2.9                # 291.3 shoulder end starts above the servo wing
    # side view (X, Z): shoulder end at the body side, 45 degrees out and down to the elbow block
    side = xz_poly([(ARM_XI, z_head), (ARM_XI, ARM_TOP), (ARM_XI + 4, ARM_TOP),
                    (X_UA1, ARM_TOP - (X_UA1 - ARM_XI - 4)), (X_UA1, Z_EL - UA_R), (X_EW, Z_EL - UA_R),
                    (X_EW, z_head)], -HEAD_HALF, HEAD_HALF)
    # front view (X, Y): shoulder end narrows toward the elbow block
    h, n = HEAD_HALF, UA_HALF
    front = prism_xy([(ARM_XI, -h), (X_EW + 1, -h), (X_UA1 - 6, -n), (X_UA1, -n), (X_UA1, n),
                      (X_UA1 - 6, n), (X_EW + 1, h), (ARM_XI, h)],
                     z_head, ARM_TOP)
    head = side & front & _yz_prism(bd.Pos(0, (z_head - 10 + ARM_TOP) / 2) *
                                    bd.RectangleRounded(2 * h, ARM_TOP - z_head + 10, 8.0), ARM_XI, X_UA1)
    block = box(X_EW, X_UA1, -n, n, Z_EL, z_head + 0.01)
    block += box(X_EW, X_UA1, -n, n, Z_EL - UA_R, Z_EL) & cylx(2 * UA_R, X_EW, X_UA1, z=Z_EL)
    block -= box(X_EW - 1, X_UA1 + 1, -n - 1, n + 1, Z_EL - UA_R - 1, Z_EL - 11.5)
    a = head + block
    a -= F_EL * sg90_pocket()
    d = SG_DEPTH                                      # cable windows, front and back
    win = xz_poly([(12.5, -d), (21.5, -d), (21.5, -d + 3.4), (17.0, -d + 7.9), (12.5, -d + 3.4)], -20, 20)
    a -= F_EL * win
    a -= F_EL * cyl(EPIN_D + CLEARANCE, -d - UA_FLOOR - 1, -d + 0.01)      # elbow cap pin
    a -= F_SHL * bd.Rot(0, 0, 45) * mg90s_horn_recess(S9_HORN_ABOVE - S9_HORN_RECESS, +1)
    a -= cylx(8.0, ARM_XI - 1, X_UA1 + 1, z=Z_SH)     # horn screw, screwdriver from outside
    return a


# ------------------------------------------------------------------ forearm
def _fixed_finger():
    t = Z_GR - ARM_TIP                                # finger tip, measured from the jaw axis
    b = Z_GR - Z_PALM
    g = GRIP_A
    inner = ARM_XI - X_GR
    f = _jaw_xz([(inner, b - 0.5), (inner, 16), (g - 7.0, t), (g, t), (g, t - 10), (g - 5.5, 27.5),
                 (g - 5.5, 17), (g, b - 0.5)], Y_GW, Y_FB)
    for k in range(3):                                # grip grooves across the pad
        f -= _jaw_xz([(g + 1, t - 2.0 - 3 * k), (g + 1, t - 3.5 - 3 * k), (g - 0.8, t - 3.5 - 3 * k),
                      (g - 0.8, t - 2.0 - 3 * k)], Y_GW - 1, Y_FB + 1)
    return f


def forearm_robot():
    f = box(ARM_XI, X_FA1, Y_GW, Y_FB, Z_PALM, Z_FA1)
    # lower outer corner is round about the jaw axis so the jaw can swing out
    far = box(X_GR, X_FA1 + 1, Y_GW - 1, Y_FB + 1, Z_PALM - 1, Z_GR)
    f -= far - cyly(2 * UA_R, Y_GW - 2, Y_FB + 2, x=X_GR, z=Z_GR)
    f += _fixed_finger()
    # plate on the elbow horn; its back edge is 45 degrees so it prints without support
    z = Z_EL
    plate = bd.Polygon((Y_FB, Z_FA1 - 1), (Y_FB, z + 10.5), (4.0, z + 20), (-4.5, z + 20), (-9.0, z + 15.5),
                       (-9.0, Z_FA1 - 1), align=None)
    f += _yz_prism(plate, ARM_XI, X_HP1)
    slot = F_EL * sg90_horn_slot(SG_HORN_FACE - SG_HORN_RECESS, +1)
    f -= slot
    roof = F_EL * sg90_horn_slot(SG_HORN_FACE - SG_HORN_RECESS, +1)      # 45 degree roof over the slot
    face = roof.faces().sort_by(bd.Axis.X)[0]
    f -= bd.extrude(face, SG_HORN_RECESS * 2 ** 0.5 + 0.02, dir=(1, -1, 0))
    f -= cylx(8.0, ARM_XI - 1, X_HP1 + 1, z=z)        # horn screw access from the body side
    # gripper servo
    f -= F_GR * sg90_pocket()
    for xa, xb in ((SG_CUT_X0 - 3.5, SG_CUT_X0 + 5.5), (SG_CUT_X1 - 5.0, SG_CUT_X1 + 4.0)):
        f -= F_GR * box(xa, xb, -2.5, 2.5, -SG_DEPTH - FA_WALL - 1, -SG_DEPTH + 0.01)    # cable out the back
    for y in ECAP_SCREW_Y:
        f -= cylx(M3_PILOT, X_FA1 - 11, X_FA1 + 1, y=y, z=ECAP_SCREW_Z)
    return f


ECAP_SCREW_Y = (-4.5, 4.5)            # centred: the same cap fits the left and the right arm
ECAP_SCREW_Z = Z_FA1 - 3.6


def elbow_cap_robot():
    x0, x1 = X_FA1, X_FA1 + ECAP_T
    sk = bd.Pos(0, Z_EL) * bd.Circle(8.5) + bd.Pos(0, Z_FA1 - 4.5) * bd.Rectangle(17.0, 9.0)
    c = _yz_prism(bd.make_hull(sk.edges()), x0, x1)
    c += cylx(EPIN_D, x0 + 0.01, x0 - EPIN_L, z=Z_EL)
    for y in ECAP_SCREW_Y:
        c -= cylx(M3_CLEAR, x0 - 1, x1 + 1, y=y, z=ECAP_SCREW_Z)
    return c


# ------------------------------------------------------------------ jaw
def jaw_robot():
    """Moving finger, closed (pads GRIP_GAP apart)."""
    t = Z_GR - ARM_TIP
    g = GRIP_A + GRIP_GAP
    finger = _jaw_xz([(g, t), (g, t - 10), (g + 5.5, 27.5), (g + 5.5, 19), (8.5, 19), (8.5, 25), (g + 6.5, t)],
                     Y_J0, Y_JB)
    # fingertip slopes back to the grip width at 45 degrees (front face is on the print bed)
    z0, y0 = ARM_TIP, Y_J0
    run = 15.0
    tip = bd.Plane.YZ * bd.Polygon((y0 - 1, z0 - 1), (y0 - 1, z0 + run + 1), (y0 + run + 1, z0 - 1), align=None)
    finger -= bd.Pos(X_GR - 30, 0, 0) * bd.extrude(tip, 60)
    plate = bd.make_hull((bd.Circle(8.5) + bd.Pos(1.0, 20.5) * bd.Rectangle(15.0, 5.0)).edges())
    plate = bd.Pos(X_GR, 0, Z_GR) * (bd.Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * plate)
    plate = bd.Pos(0, Y_J0, 0) * bd.extrude(plate, JAW_T)
    j = finger + plate
    # single-arm horn (or half a double horn) points down the finger
    j -= F_GR * bd.Rot(0, 0, 90) * sg90_horn_slot(SG_HORN_FACE - SG_HORN_RECESS, +1, arms=(1,))
    j -= cyly(6.0, Y_J0 - 1, Y_J1 + 1, x=X_GR, z=Z_GR)                     # horn screw access
    for k in range(3):
        j -= _jaw_xz([(g - 1, t - 2.0 - 3 * k), (g - 1, t - 3.5 - 3 * k), (g + 0.8, t - 3.5 - 3 * k),
                      (g + 0.8, t - 2.0 - 3 * k)], Y_J0 - 1, Y_JB + 1)
    return j


def mirrored(shape):
    return shape.mirror(bd.Plane.YZ)


# ------------------------------------------------------------------ print models
@model
def upper_arm():
    """Print 2 (same part left and right), outer face down. Holds the elbow SG90."""
    return tag(to_bed(bd.Rot(0, 90, 0) * upper_arm_robot()), "upper_arm", ARM_COLOR)


@model
def forearm_left():
    """Print 1, back down. Robot's LEFT arm: gripper SG90, palm, fixed finger."""
    return tag(to_bed(bd.Rot(-90, 0, 0) * forearm_robot()), "forearm_left", ARM_COLOR)


@model
def forearm_right():
    """Print 1, back down. Robot's RIGHT arm."""
    return tag(to_bed(bd.Rot(-90, 0, 0) * mirrored(forearm_robot())), "forearm_right", ARM_COLOR)


@model
def elbow_cap():
    """Print 2 (same part left and right), flat, pin up."""
    return tag(to_bed(bd.Rot(0, 90, 0) * elbow_cap_robot()), "elbow_cap", JAW_COLOR)


@model
def jaw_left():
    """Print 1, front down. Moving finger of the LEFT hand."""
    return tag(to_bed(bd.Rot(90, 0, 0) * jaw_robot()), "jaw_left", JAW_COLOR)


@model
def jaw_right():
    """Print 1, front down. Moving finger of the RIGHT hand."""
    return tag(to_bed(bd.Rot(90, 0, 0) * mirrored(jaw_robot())), "jaw_right", JAW_COLOR)


MODELS = (upper_arm, forearm_left, forearm_right, elbow_cap, jaw_left, jaw_right)

if __name__ == "__main__":
    for m in MODELS:
        h = m()
        s = h.shape
        print(m.__name__, [round(v, 1) for v in s.bounding_box().size], round(s.volume / 1000, 1), "cm3",
              len(s.solids()), "solid")
