"""Head (MG90S yaw, camera behind the LEFT eye, speaker behind the mouth grille) and arms
(MG90S pitch, 130 mm long).

Check: cad model dfm "$ID" --process printing --technology fdm --build-volume 220x220x250
"""
import build123d as bd
from cad import model

from lib import *  # noqa: F401,F403
from legs import to_bed
from torso import F_NECK, F_SHL, BODY_COLOR

HEAD_COLOR = "#e9e9e6"
ARM_COLOR = "#3b6ea8"
HZ0, HZ1 = HEAD_Z0, HEIGHT
HY0, HY1 = -HEAD_D / 2, HEAD_D / 2 - HEAD_WALL         # shell; the lid closes the back
HR = 12.0
CAM_X = EYE_X                                          # robot's left eye is +X
CAM_Y = HY0 + HEAD_WALL + 4.75                         # board front face (lens block clears wall)
BOSS_PTS = [(sx * 38.5, z) for sx in (-1, 1) for z in (HZ0 + HEAD_BOTTOM_T + 4.7, HZ1 - HEAD_WALL - 5.0)]


def _xz_prism(w, h, r, cx, cz, y0, y1):
    sk = bd.Plane.XZ * (bd.Pos(cx, cz) * bd.RectangleRounded(w, h, r))
    return bd.Pos(0, y0, 0) * bd.extrude(sk, y1 - y0, dir=(0, 1, 0))


def head_shell_robot():
    zc = (HZ0 + HZ1) / 2
    outer = _xz_prism(HEAD_W, HZ1 - HZ0, HR, 0, zc, HY0, HY1)
    izl, izh = HZ0 + HEAD_BOTTOM_T, HZ1 - HEAD_WALL
    inner = _xz_prism(HEAD_W - 2 * HEAD_WALL, izh - izl, HR - HEAD_WALL, 0, (izl + izh) / 2, HY0 + HEAD_WALL, HY1 + 1)
    h = outer - inner
    yi = HY0 + HEAD_WALL
    for sx in (-1, 1):
        ex = sx * EYE_X
        h -= cyly(EYE_SOCKET, HY0 - 1, HY0 + 1.5, x=ex, z=Z_EYE)           # eye socket
        h -= cyly(EYE_HOLE, HY0 - 1, yi + 1, x=ex, z=Z_EYE)                 # eye hole (owner's note)
        ear = bd.Pos(sx * HEAD_W / 2, 0, Z_EYE - 12) * bd.Rot(0, 90 * sx, 0) * \
            bd.Cone(12, 9, 3, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        h += ear
    # camera: 4 M2 posts, lens on the lower hole line, ribbon toward the neck
    for dx in (-CAM_HOLE_DX / 2, CAM_HOLE_DX / 2):
        for dz in (0.0, CAM_HOLE_DY):
            h += cyly(4.5, yi - 0.01, CAM_Y, x=CAM_X + dx, z=Z_EYE + dz)
            h -= cyly(M2_PILOT, CAM_Y + 1, CAM_Y - 5, x=CAM_X + dx, z=Z_EYE + dz)
    # speaker ring + mouth grille
    ring = cyly(SPK_D + CLEARANCE + 4, yi - 0.01, yi + 4, z=SPK_Z) - cyly(SPK_D + CLEARANCE, yi - 1, yi + 5, z=SPK_Z)
    # two clamp lugs outside the ring: pilot edge stays 1.2 mm clear of the bore (M2 + 7 mm washer)
    spk_px = SPK_D / 2 + 2.5
    for sx in (-1, 1):
        ring += cyly(6.5, yi - 0.01, yi + 4, x=sx * spk_px, z=SPK_Z)
    ring -= cyly(SPK_D + CLEARANCE, yi - 1, yi + 5, z=SPK_Z)
    for sx in (-1, 1):
        ring -= cyly(M2_PILOT, yi + 5, yi + 0.5, x=sx * spk_px, z=SPK_Z)
    h += ring
    for dz in (-9.0, -3.0, 3.0, 9.0):
        h -= box(-14, 14, HY0 - 1, yi + 1, SPK_Z + dz - 1.25, SPK_Z + dz + 1.25)
    # lid screw bosses (run front-to-back, fused to the side walls)
    for x, z in BOSS_PTS:
        h += cyly(8.0, yi - 0.01, HY1, x=x, z=z) & outer
        h -= cyly(M3_PILOT, HY1 + 1, HY1 - 12, x=x, z=z)
    # neck: horn recess under the bottom wall, ribbon slot beside it
    h -= F_NECK * mg90s_horn_recess(S9_HORN_ABOVE - S9_HORN_RECESS, +1)
    h -= box(-16.5, -11.5, -11, 11, HZ0 - 1, HZ0 + HEAD_BOTTOM_T + 1)
    return h


def head_back_robot():
    zc = (HZ0 + HZ1) / 2
    lid = _xz_prism(HEAD_W, HZ1 - HZ0, HR, 0, zc, HY1, HY1 + HEAD_WALL)
    izl, izh = HZ0 + HEAD_BOTTOM_T, HZ1 - HEAD_WALL
    w, hh = HEAD_W - 2 * HEAD_WALL - CLEARANCE, izh - izl - CLEARANCE
    lip = _xz_prism(w, hh, HR - HEAD_WALL - C2, 0, (izl + izh) / 2, HY1 - 1.5, HY1 + 0.01) - \
        _xz_prism(w - 3, hh - 3, HR - HEAD_WALL - 1.75, 0, (izl + izh) / 2, HY1 - 2, HY1 + 1)
    for x, z in BOSS_PTS:
        lip -= cyly(8.0 + CLEARANCE, HY1 - 3, HY1 + 1, x=x, z=z)
        lid -= cyly(M3_CLEAR, HY1 - 1, HY1 + HEAD_WALL + 1, x=x, z=z)
    return lid + lip


def arm_robot():
    """Left arm; the right arm is the same part turned 180 degrees about Z."""
    z_top, z_bot = ARM_TOP, ARM_TOP - ARM_LEN
    ze = Z_SH - 54.0
    up = bd.make_hull((bd.Pos(0, Z_SH) * bd.Circle(14) + bd.Pos(0, ze) * bd.Circle(10)).edges())
    lo = bd.make_hull((bd.Pos(0, ze) * bd.Circle(10.5) + bd.Pos(0, z_bot + (11.5 ** 2 - 2.0 ** 2) ** 0.5) * bd.Circle(11.5)).edges())
    prof = bd.Plane.YZ * (up + lo)
    a = bd.Pos(ARM_XI, 0, 0) * bd.extrude(prof, ARM_TH)
    a -= box(ARM_XI - 1, ARM_XI + ARM_TH + 1, -2.0, 2.0, z_bot - 1, z_bot + 12)   # gripper slot
    a -= F_SHL * mg90s_horn_recess(S9_HORN_ABOVE - S9_HORN_RECESS, +1)
    assert abs((z_top - z_bot) - ARM_LEN) < 1e-6
    return a


@model
def head_shell():
    """Print 1, face down. Two eye holes; camera behind the left eye; speaker grille."""
    return tag(to_bed(bd.Rot(90, 0, 0) * head_shell_robot()), "head_shell", HEAD_COLOR)


@model
def head_back():
    """Print 1, back face down. Lid with alignment lip, 4 x M3 screws."""
    return tag(to_bed(bd.Rot(-90, 0, 0) * head_back_robot()), "head_back", HEAD_COLOR)


@model
def arm():
    """Print 2, outer face down. 130 mm arm on an MG90S horn."""
    return tag(to_bed(bd.Rot(0, 90, 0) * arm_robot()), "arm", ARM_COLOR)


if __name__ == "__main__":
    for m in (head_shell, head_back, arm):
        h = m()
        print(m.__name__, [round(v, 1) for v in h.shape.bounding_box().size], round(h.shape.volume / 1000, 1), "cm3")
