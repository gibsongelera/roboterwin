"""Legs: 3 x MG996R per leg (hip pitch, knee pitch, ankle roll).

Every part is built in the robot frame for the assembly, then turned into its print
orientation (no supports) by its @model. Left and right legs use the SAME printed parts:
each right part is the left part turned 180 degrees about Z.

Check: cad model dfm "$ID" --process printing --technology fdm --build-volume 220x220x250
"""
import build123d as bd
from cad import model

from lib import *  # noqa: F401,F403

LEG_COLOR = "#3b6ea8"
JOINT_COLOR = "#f0a020"

F_HIP = frame((X_HIP0, 0, Z_HIP), x_dir=(0, 0, 1), z_dir=(1, 0, 0))
F_KNEE = frame((X_KNEE0, 0, Z_KNEE), x_dir=(0, 0, 1), z_dir=(1, 0, 0))
F_ANK = frame((X_ANKLE, Y_ANKLE0, Z_ANKLE), x_dir=(0, 0, 1), z_dir=(0, -1, 0))


def to_bed(shape):
    """Drop a print-oriented shape onto z=0, centred on the bed."""
    bb = shape.bounding_box()
    return bd.Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * shape


def side_exit(c):
    """Cable exit through the side wall at the far end, for cradles whose far end is
    fused to the next bracket (the end-wall slot is then blocked)."""
    xa, xb = CR_X1 - 6.0, CR_XO1 - 1.5
    pts = [(xa, -CR_FLOOR_GAP), (xb, -CR_FLOOR_GAP), (xb, CR_CABLE_TOP),
           ((xa + xb) / 2, CR_CABLE_TOP + (xb - xa) / 2), (xa, CR_CABLE_TOP)]
    win = bd.Plane.XZ * bd.Polygon(*pts)               # local x->X, local y->Z, normal -Y
    win = bd.extrude(win, CR_YO + 1, dir=(0, 1, 0))
    win = bd.Pos(0, -0.5, 0) * win
    return c - win


# ------------------------------------------------------------------ SV-frame bodies
def hip_mount_sv():
    c = cradle()
    fl = box(CR_XO1 - 0.01, CR_XO1 + HIPFL_T, -21, 21, CR_ZB, 30)
    c = c + fl
    for sy in (-1, 1):
        for zc in (-1.0, 25.0):
            c -= cylx(M3_CLEAR, CR_XO1 - 1, CR_XO1 + HIPFL_T + 1, y=sy * 17, z=zc)
    # cable: end-wall slot continues through the flange, then a groove under the pelvis
    c -= peaked_window_yz(CR_CABLE_W / 2, -CR_FLOOR_GAP, CR_CABLE_TOP, CR_X1 - 0.5, CR_XO1 + HIPFL_T + 1)
    c -= box(CR_XO1 + HIPFL_T - 3, CR_XO1 + HIPFL_T + 1, -CR_CABLE_W / 2, CR_CABLE_W / 2, -CR_FLOOR_GAP, 31)
    return c


def thigh_sv():
    """In the hip servo frame: hip bracket base + knee cradle fused below it."""
    base = bracket_base(IDL_ZI, HORN_ZI)
    d = (Z_KNEE - Z_HIP, 0, X_KNEE0 - X_HIP0)          # knee frame inside the hip frame
    knee = bd.Pos(*d) * side_exit(cradle())
    return base + knee


def shin_sv():
    """In the ankle servo frame: knee bracket base + ankle cradle."""
    # knee frame (x=+Z, z=+X, y=-Y) expressed in the ankle frame (x=+Z, z=-Y, y=-X)
    kb = bracket_base(IDL_ZI, HORN_ZI)
    kb = bd.Rot(90, 0, 0) * kb  # maps knee z(+X robot) -> ankle -y (+X robot), knee y(-Y) -> ankle z(-Y)
    # origin offset: knee axis point in ankle coords
    ox = Z_KNEE - Z_ANKLE
    oy = -(X_KNEE0 - X_ANKLE)
    oz = -(0 - Y_ANKLE0)
    kb = bd.Pos(ox, oy, oz) * kb
    return kb + side_exit(cradle())


# ------------------------------------------------------------------ robot-frame parts (left)
def hip_mount_robot():
    return F_HIP * hip_mount_sv()


def thigh_robot():
    return F_HIP * thigh_sv()


def shin_robot():
    return F_ANK * shin_sv()


def foot_robot():
    sole = rounded_rect_prism(X_ANKLE, -11.0, 60.0, 110.0, 14.0, 0, SOLE_T)
    arm = F_ANK * hull_plate(HORN_ZI, HORN_ZO, [(0, 0, HORN_ARM_R)],
                             [(-BR_RIN - 2, -BR_RIN + 1, -HORN_ARM_R, HORN_ARM_R)])
    arm -= F_ANK * cyl(S6_HORN_D + CLEARANCE, HORN_ZI - 0.01, HORN_ZI + HORN_RECESS)
    # the recess axis is horizontal: a flat-topped teardrop over it (local +x = up) prints
    # without its crown sagging; the horn is still located by the round lower 3/4
    r = (S6_HORN_D + CLEARANCE) / 2
    k, x_cap = r / 2 ** 0.5, 14.0
    tip = r * 2 ** 0.5 - x_cap
    tear = prism_xy([(0, 0), (k, -k), (x_cap, -tip), (x_cap, tip), (k, k)],
                    HORN_ZI - 0.01, HORN_ZI + HORN_RECESS)
    arm -= F_ANK * tear
    arm -= F_ANK * cyl(8.0, HORN_ZI - 1, HORN_ZO + 1)
    f = sole + arm
    y_arm = Y_ANKLE0 - HORN_ZO                         # front face of the horn arm
    for sx in (-1, 1):                                  # 45-degree ribs, print without support
        rib = bd.Plane.YZ * bd.Polygon((y_arm + 0.01, SOLE_T - 0.01), (y_arm + 0.01, SOLE_T + 14),
                                       (y_arm - 14, SOLE_T - 0.01))
        rib = bd.extrude(rib, 3.0)
        f += bd.Pos(X_ANKLE + sx * 10 - 1.5, 0, 0) * rib
    # idler L-bracket bolts: nuts from below, pushed up into a 3 mm deep trap
    for sx in (-1, 1):
        f -= cyl(M3_CLEAR, -1, SOLE_T + 1, x=X_ANKLE + sx * 7, y=26)
        f -= hexz(M3_NUT_AF, -0.01, 3.0, x=X_ANKLE + sx * 7, y=26)
    return f


def foot_idler_robot():
    y0, y1 = Y_ANKLE0 - IDL_ZI, Y_ANKLE0 - IDL_ZO       # 14 .. 18
    prof = bd.make_hull((bd.Pos(X_ANKLE, Z_ANKLE) * bd.Circle(IDLER_ARM_R)
                         + bd.Pos(X_ANKLE, SOLE_T + 2) * bd.Rectangle(26, 4)).edges())
    plate = bd.Plane.XZ * prof                          # normal -Y
    plate = bd.Pos(0, y1, 0) * bd.extrude(plate, y1 - y0)
    fl = box(X_ANKLE - 13, X_ANKLE + 13, y0 + 0.01, 32, SOLE_T, SOLE_T + 4)
    p = plate + fl
    p -= cyly(SLEEVE_HOLE, y0 - 1, y1 + 1, x=X_ANKLE, z=Z_ANKLE)
    for sx in (-1, 1):
        p -= cyl(M3_CLEAR, SOLE_T - 1, SOLE_T + 5, x=X_ANKLE + sx * 7, y=26)
    return p


def mirror_leg(shape):
    return shape.mirror(bd.Plane.YZ)


# ------------------------------------------------------------------ print models
@model
def hip_mount():
    """Print 2. Hip servo cradle + flange that bolts under the pelvis."""
    return tag(to_bed(hip_mount_sv()), "hip_mount", LEG_COLOR)


@model
def thigh():
    """Print 2. Hip U-bracket base + knee servo cradle."""
    return tag(to_bed(thigh_sv()), "thigh", LEG_COLOR)


@model
def shin():
    """Print 2. Knee U-bracket base + ankle servo cradle."""
    return tag(to_bed(shin_sv()), "shin", LEG_COLOR)


@model
def foot():
    """Print 2. Sole + ankle horn arm."""
    return tag(to_bed(foot_robot()), "foot", LEG_COLOR)


@model
def foot_idler():
    """Print 2. Bolt-on idler side of the ankle bracket: plate flat on the bed, flange up."""
    return tag(to_bed(bd.Rot(90, 0, 0) * foot_idler_robot()), "foot_idler", LEG_COLOR)


@model
def horn_arm_mg996r():
    """Print 4 (hips + knees). Outer face down."""
    return tag(to_bed(bd.Rot(180, 0, 0) * horn_arm()), "horn_arm_mg996r", JOINT_COLOR)


@model
def idler_arm_mg996r():
    """Print 4 (hips + knees)."""
    return tag(to_bed(idler_arm()), "idler_arm_mg996r", JOINT_COLOR)


@model
def idler_sleeve():
    """Print 6. Bearing sleeve, M3 x 12 bolt through it."""
    return tag(to_bed(sleeve()), "idler_sleeve", JOINT_COLOR)


@model
def idler_cap():
    """Print 6. Retaining washer over the idler arm."""
    return tag(to_bed(cap()), "idler_cap", JOINT_COLOR)


if __name__ == "__main__":
    for m in (hip_mount, thigh, shin, foot, foot_idler, horn_arm_mg996r, idler_arm_mg996r,
              idler_sleeve, idler_cap):
        h = m()
        print(m.__name__, [round(v, 1) for v in h.shape.bounding_box().size], round(h.shape.volume / 1000, 1), "cm3")
