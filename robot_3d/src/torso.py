"""Torso: pelvis (waist 160 mm), two electronics decks on 4 x M3 threaded rods, front and
back shells, shoulder plate with the neck servo, shoulder servo brackets.

Check: cad model dfm "$ID" --process printing --technology fdm --build-volume 220x220x250
"""
import math

import build123d as bd
from cad import model

from lib import *  # noqa: F401,F403
from legs import X_HIP0, to_bed

BODY_COLOR = "#e9e9e6"
DECK_COLOR = "#7d8a96"
Z_SR = 266.0          # HC-SR04 centre height (chest)
Z_LED = 305.0
Z_BTN = 305.0
Z_ESTOP = 266.0

F_NECK = frame((0, NECK_Y, Z_SHP1), x_dir=(0, 1, 0), z_dir=(0, 0, 1))
F_SHL = frame((SHB_X1, 0, Z_SH), x_dir=(0, 0, -1), z_dir=(1, 0, 0))   # left shoulder servo


def outline_pts(c=10.0):
    return chamfered_rect(2 * TORSO_X, 2 * TORSO_Y, c)


def mirror_x(shape):
    return shape + shape.mirror(bd.Plane.YZ)


def corners(x, y):
    return [(sx * x, sy * y) for sx in (-1, 1) for sy in (-1, 1)]


# ------------------------------------------------------------------ pelvis
def pelvis_robot():
    z0, z1 = Z_PELVIS0, Z_PELVIS1
    p = prism_xy(outline_pts(), z0, z1)
    hx, hy = PACK_X / 2 + C2, PACK_Y / 2 + C2           # battery pocket (4S1P flat pack)
    tray = box(-hx - 2, hx + 2, -hy - 2, hy + 2, z1 - 0.01, z1 + 10) - box(-hx, hx, -hy, hy, z1 - 1, z1 + 11)
    tray -= box(-12, 12, hy - 1, hy + 3, z1, z1 + 11)    # lead exit at the back
    p += tray
    for sx in (-1, 1):
        for xh in (X_HIP0 - 1.0, X_HIP0 + 25.0):         # hip mount bolts, nuts from the top
            for sy in (-1, 1):
                p -= cyl(M3_CLEAR, z0 - 1, z1 + 1, x=sx * xh, y=sy * 17)
                p -= hexz(M3_NUT_AF, z1 - M3_NUT_H - 0.2, z1 + 0.01, x=sx * xh, y=sy * 17)
        p -= rounded_rect_prism(sx * 64.75, 0, 12.5, 12, 5.9, z0 - 1, z1 + 1)   # leg cables
    for x, y in corners(ROD_X, ROD_Y):
        p -= cyl(M3_CLEAR, z0 - 1, z1 + 1, x=x, y=y)
    for x, y in corners(BOSS_X, BOSS_Y):
        p -= cyl(M3_CLEAR, z0 - 1, z1 + 1, x=x, y=y)
    sy0, sy1 = hy + 2.5, hy + 5.3                        # battery strap (20 mm hook-and-loop)
    p -= box(-11, 11, sy0, sy1, z0 - 1, z1 + 1)
    p -= box(-11, 11, -sy1, -sy0, z0 - 1, z1 + 1)
    return p


# ------------------------------------------------------------------ decks
def _deck(z0, notch, keep_out):
    z1 = z0 + DECK_T
    d = rounded_rect_prism(0, 0, 2 * DECK_X, 2 * DECK_Y, 6, z0, z1)
    d -= box(-notch[0], notch[0], notch[1], DECK_Y + 1, z0 - 1, z1 + 1)       # E-stop body room
    for x, y in corners(ROD_X, ROD_Y):
        d -= cyl(M3_CLEAR, z0 - 1, z1 + 1, x=x, y=y)
    for sx in (-1, 1):                                    # wire pass-throughs
        d -= rounded_rect_prism(sx * 50, 0, 22, 10, 4.9, z0 - 1, z1 + 1)
    holes = None
    for i in range(-6, 7):
        for j in range(-3, 4):
            x, y = i * 10.0, j * 10.0 + 5.0
            if abs(y) > DECK_Y - 4 or abs(x) > DECK_X - 4:
                continue
            if any(abs(x - kx) < 6 and abs(y - ky) < 6 for kx, ky in corners(ROD_X, ROD_Y)):
                continue
            if abs(abs(x) - 50) < 15 and abs(y) < 9:
                continue
            if abs(x) < notch[0] + 3 and y > notch[1] - 3:
                continue
            if any(kx0 <= x <= kx1 and ky0 <= y <= ky1 for kx0, kx1, ky0, ky1 in keep_out):
                continue
            h = cyl(3.2, z0 - 1, z1 + 1, x=x, y=y)
            holes = h if holes is None else holes + h
    return d - holes if holes is not None else d


PI_X0, PI_Y0 = -PI_L / 2, -PI_W / 2        # Pi board origin: USB/Ethernet end toward +X, GPIO at +Y


def deck_lower_robot():
    return _deck(Z_DECK_LO, (24.0, 22.0), [])


def deck_upper_robot():
    z1 = Z_DECK_HI + DECK_T
    d = _deck(Z_DECK_HI, (15.0, 30.0), [(PI_X0 - 2, PI_X0 + PI_L + 3, PI_Y0 - 2, PI_Y0 + PI_W + 2)])
    for hx, hy in PI_HOLES:
        x, y = PI_X0 + hx, PI_Y0 + hy
        d += cyl(6.0, z1 - 0.01, z1 + PI_STANDOFF, x=x, y=y)
        d -= cyl(M25_PILOT, z1 - 1.5, z1 + PI_STANDOFF + 1, x=x, y=y)
    return d


# ------------------------------------------------------------------ shells
def _inner_pts(sign):
    t = SHELL_T
    k = TORSO_X + TORSO_Y - 10.0 - t * math.sqrt(2)       # chamfer line x + |y| = k
    xi, yi = TORSO_X - t, TORSO_Y - t
    pts = [(-xi, -1), (-xi, k - xi), (-(k - yi), yi), (k - yi, yi), (xi, k - xi), (xi, -1)]  # back side
    return [(x, sign * y) for x, y in pts]


def _shell(sign):
    """sign=-1 front shell (Y<=0), +1 back shell (Y>=0)."""
    z0, z1 = Z_PELVIS1, Z_SHP0
    outer = prism_xy(outline_pts(), z0, z1) & box(-TORSO_X - 1, TORSO_X + 1,
                                                  min(0, sign * (TORSO_Y + 1)), max(0, sign * (TORSO_Y + 1)), z0 - 1, z1 + 1)
    s = outer - prism_xy(_inner_pts(sign), z0 - 1, z1 + 1)
    for sx in (-1, 1):
        x, y = sx * BOSS_X, sign * BOSS_Y
        for bz0, bz1, pz0, pz1 in ((z0, z0 + 14, z0 - 1, z0 + 12), (z1 - 14, z1, z1 - 12, z1 + 1)):
            # boss runs out to the face wall, so it grows from the wall when printed face-down
            yb0, yb1 = sorted((y - sign * 4, sign * (TORSO_Y + 1)))
            s += box(x - 4, x + 4, yb0, yb1, bz0, bz1) & outer
            s -= cyl(M3_PILOT, pz0, pz1, x=x, y=y)
    notch = box(TORSO_X - SHELL_T - 1, TORSO_X + 1,
                min(0, sign * (S9_W / 2 + 1.0)) - 0.1, max(0, sign * (S9_W / 2 + 1.0)) + 0.1,
                Z_SH - S9_L + S9_SHAFT_END - 1.6, Z_SH + S9_SHAFT_END + 1.0)
    return s - mirror_x(notch)                            # shoulder servo notch, split by the seam


def torso_front_robot():
    s = _shell(-1)
    yw0, yw1 = -TORSO_Y - 1, -TORSO_Y + SHELL_T + 1
    for sx in (-1, 1):                                    # HC-SR04 transducers (slotted for pitch spread)
        slot = bd.Plane.XZ * (bd.Pos(sx * SR_PITCH / 2, Z_SR) * bd.SlotCenterToCenter(SR_SLOT, SR_CAN_D + CLEARANCE))
        s -= bd.Pos(0, yw1, 0) * bd.extrude(slot, yw1 - yw0)
    yi = -TORSO_Y + SHELL_T
    board_back = yi + 4.0 + 1.6
    xe = SR_W / 2 + C2                                    # board end blocks + M2 washer clamp
    blk = box(xe, xe + 5, yi - 0.01, board_back, Z_SR - 12, Z_SR + 12)
    for sz in (-1, 1):
        z0, z1 = sorted((Z_SR + sz * 8.5, Z_SR + sz * 12))
        blk += box(xe - 3.75, xe + 0.01, yi - 0.01, yi + 4.0, z0, z1)
    blk -= cyly(M2_PILOT, board_back + 1, board_back - 5, x=xe + 1.0, z=Z_SR)
    s += mirror_x(blk)
    for i, x in enumerate((-37.5, -22.5, -7.5, 7.5, 22.5, 37.5)):   # status LEDs
        s -= cyly(LED_D + CLEARANCE, yw0, yw1, x=x, z=Z_LED)
    for k in range(5):                                    # side vents
        z = 250 + 6 * k
        s -= mirror_x(box(TORSO_X - SHELL_T - 1, TORSO_X + 1, -35, -12, z, z + 3))
    return s


def torso_back_robot():
    s = _shell(+1)
    yw0, yw1 = TORSO_Y - SHELL_T - 1, TORSO_Y + 1
    s -= cyly(ESTOP_D + CLEARANCE, yw0, yw1, x=0, z=Z_ESTOP)
    for x in (-30.0, 0.0, 30.0):
        s -= cyly(BUTTON_D + CLEARANCE, yw0, yw1, x=x, z=Z_BTN)
    s -= cyly(SWITCH_D + CLEARANCE, yw0, yw1, x=-55.0, z=232.0)
    s -= cyly(JACK_D + CLEARANCE, yw0, yw1, x=55.0, z=232.0)
    for sx in (-1, 1):
        for k in range(5):
            x = sx * (40.0 + 6 * k)
            s -= box(x - 1.5, x + 1.5, yw0, yw1, 250, 270)
    return s


# ------------------------------------------------------------------ shoulder plate + brackets
SHB_BOLTS = [(60.0, 10.0), (60.0, -10.0)]


def shoulder_plate_robot():
    z0, z1 = Z_SHP0, Z_SHP1
    p = prism_xy(outline_pts(), z0, z1)
    p -= F_NECK * mg90s_mount_cut(-SHP_T)
    p -= rounded_rect_prism(-14.0, 0, 5, 22, 2.4, z0 - 1, z1 + 1)       # camera ribbon + speaker wires
    for x, y in corners(ROD_X, ROD_Y) + corners(BOSS_X, BOSS_Y):
        p -= cyl(M3_CLEAR, z0 - 1, z1 + 1, x=x, y=y)
    for sx in (-1, 1):
        for x, y in SHB_BOLTS:
            p -= cyl(M3_CLEAR, z0 - 1, z1 + 1, x=sx * x, y=y)
            p -= hexz(M3_NUT_AF, z1 - M3_NUT_H - 0.2, z1 + 0.01, x=sx * x, y=y)
    return p


def shoulder_bracket_robot():
    """Left bracket; the right one is the same part turned 180 degrees about Z."""
    x0, x1 = SHB_X0, SHB_X1
    b = box(x0, x1, -16, 16, 284, Z_SHP0)
    b += box(x0 - 16, x0 + 0.01, -16, 16, Z_SHP0 - 4, Z_SHP0)
    for sy in (-1, 1):
        g = bd.Plane.XZ * bd.Polygon((x0 + 0.01, Z_SHP0 - 3.99), (x0 - 6, Z_SHP0 - 3.99), (x0 + 0.01, Z_SHP0 - 10))
        g = bd.extrude(g, 8.0, dir=(0, 1, 0))
        b += bd.Pos(0, 8.0 if sy > 0 else -16.0, 0) * g
    b -= F_SHL * mg90s_mount_cut(-S9_PLATE)
    for x, y in SHB_BOLTS:
        b -= cyl(M3_CLEAR, Z_SHP0 - 5, Z_SHP0 + 1, x=x, y=y)
    return b


# ------------------------------------------------------------------ print models
@model
def pelvis():
    """Print 1. Waist plate 160 x 90, battery tray, hip mount nut traps."""
    return tag(to_bed(pelvis_robot()), "pelvis", BODY_COLOR)


@model
def deck_lower():
    """Print 1. Bucks, PCA9685, servo distribution, BMS wiring (grid of 3.2 holes, 10 mm pitch)."""
    return tag(to_bed(deck_lower_robot()), "deck_lower", DECK_COLOR)


@model
def deck_upper():
    """Print 1. Raspberry Pi 3 on four M2.5 standoffs, perfboard, amplifier."""
    return tag(to_bed(deck_upper_robot()), "deck_upper", DECK_COLOR)


@model
def torso_front():
    """Print 1, face down. Chest: HC-SR04 'eyes', 6 status LEDs, side vents."""
    return tag(to_bed(bd.Rot(90, 0, 0) * torso_front_robot()), "torso_front", BODY_COLOR)


@model
def torso_back():
    """Print 1, back down. E-stop, 3 buttons, main switch, DC jack, vents."""
    return tag(to_bed(bd.Rot(-90, 0, 0) * torso_back_robot()), "torso_back", BODY_COLOR)


@model
def shoulder_plate():
    """Print 1. Torso lid, neck servo hangs through it."""
    return tag(to_bed(shoulder_plate_robot()), "shoulder_plate", BODY_COLOR)


@model
def shoulder_bracket():
    """Print 2, outer face down. Holds an arm MG90S."""
    return tag(to_bed(bd.Rot(0, 90, 0) * shoulder_bracket_robot()), "shoulder_bracket", DECK_COLOR)


if __name__ == "__main__":
    for m in (pelvis, deck_lower, deck_upper, torso_front, torso_back, shoulder_plate, shoulder_bracket):
        h = m()
        print(m.__name__, [round(v, 1) for v in h.shape.bounding_box().size], round(h.shape.volume / 1000, 1), "cm3")
