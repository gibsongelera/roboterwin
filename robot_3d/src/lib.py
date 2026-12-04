"""Geometry helpers shared by every part.

Servo frame ("SV") for an MG996R: the output shaft is the +z axis through x=y=0, the case
bottom is z=0 and the body runs along +x from the shaft. Servo frame for an MG90S ("S9"):
same axes, but z=0 is the face the mounting wings rest on.
"""
import math

import build123d as bd

from spec import *  # noqa: F401,F403


# ------------------------------------------------------------------ primitives
def box(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(x1 - x0, y1 - y0, z1 - z0)


def cyl(d, z0, z1, x=0.0, y=0.0):
    """Cylinder of diameter d along Z."""
    return bd.Pos(x, y, (z0 + z1) / 2) * bd.Cylinder(d / 2, abs(z1 - z0))


def cylx(d, x0, x1, y=0.0, z=0.0):
    return bd.Pos((x0 + x1) / 2, y, z) * bd.Rot(0, 90, 0) * bd.Cylinder(d / 2, abs(x1 - x0))


def cyly(d, y0, y1, x=0.0, z=0.0):
    return bd.Pos(x, (y0 + y1) / 2, z) * bd.Rot(90, 0, 0) * bd.Cylinder(d / 2, abs(y1 - y0))


def hexz(af, z0, z1, x=0.0, y=0.0):
    """Hex prism (nut trap) along Z, af = across flats."""
    return bd.Pos(x, y, z0) * bd.extrude(bd.RegularPolygon(af / math.sqrt(3), 6), z1 - z0)


def prism_xy(points, z0, z1):
    """Extrude a closed XY polygon from z0 to z1 (any winding)."""
    pts = list(points)
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    if area < 0:
        pts.reverse()
    return bd.Pos(0, 0, z0) * bd.extrude(bd.Polygon(*pts), z1 - z0)


def hull_plate(z0, z1, circles, rects):
    """Plate between z0..z1 whose outline is the convex hull of circles (x, y, r)
    and rectangles (x0, x1, y0, y1)."""
    sk = None
    for x, y, r in circles:
        s = bd.Pos(x, y) * bd.Circle(r)
        sk = s if sk is None else sk + s
    for x0, x1, y0, y1 in rects:
        s = bd.Pos((x0 + x1) / 2, (y0 + y1) / 2) * bd.Rectangle(x1 - x0, y1 - y0)
        sk = s if sk is None else sk + s
    face = bd.make_hull(sk.edges())
    return bd.Pos(0, 0, z0) * bd.extrude(face, z1 - z0)


def peaked_window_yz(half_w, z0, z1, x0, x1):
    """Window through a wall along X: |y|<=half_w, z0..z1, with a 45-degree roof on top
    so it prints without support when +z is up."""
    pts = [(-half_w, z0), (half_w, z0), (half_w, z1), (0, z1 + half_w), (-half_w, z1)]
    face = bd.Polygon(*pts)
    face = bd.Plane.YZ * face  # polygon drawn in the YZ plane (local x->Y, local y->Z)
    return bd.Pos(x0, 0, 0) * bd.extrude(face, x1 - x0)


def frame(origin, x_dir, z_dir):
    return bd.Location(bd.Plane(origin=origin, x_dir=x_dir, z_dir=z_dir))


def rounded_rect_prism(cx, cy, w, h, r, z0, z1):
    sk = bd.Pos(cx, cy) * bd.RectangleRounded(w, h, r)
    return bd.Pos(0, 0, z0) * bd.extrude(sk, z1 - z0)


def chamfered_rect(w, h, c):
    """Points of a w x h rectangle (centred) with 45-degree corner chamfers c."""
    x, y = w / 2, h / 2
    return [(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y),
            (-x, y - c), (-x, -y + c)]


# ------------------------------------------------------------------ MG996R
def cradle():
    """MG996R holder in the SV frame. Prints floor-down (+z up)."""
    body = box(CR_XO0, CR_XO1, -CR_YO, CR_YO, CR_ZB, S6_EAR_Z)
    pocket = box(CR_X0, CR_X1, -CR_Y, CR_Y, -CR_FLOOR_GAP, S6_EAR_Z + 1)
    body = body - pocket
    # ear screws: M3 self-tapping, 12 deep, at the mid of the measured hole pitch
    cx = S6_L / 2 - S6_SHAFT_END
    for sx in (-1, 1):
        for sy in (-1, 1):
            body -= cyl(M3_PILOT, S6_EAR_Z - 12, S6_EAR_Z + 1,
                        x=cx + sx * S6_EAR_HOLE_PITCH / 2, y=sy * S6_EAR_HOLE_Y / 2)
    # servo cable slots through BOTH end walls (the cable side is not assumed)
    for x0, x1 in ((CR_XO0 - 1, CR_X0 + 0.5), (CR_X1 - 0.5, CR_XO1 + 1)):
        body -= peaked_window_yz(CR_CABLE_W / 2, -CR_FLOOR_GAP, CR_CABLE_TOP, x0, x1)
    # idler bolt: M3 through the floor on the shaft axis, nut trapped under the servo
    body -= cyl(M3_CLEAR, CR_ZB - 1, 0)
    body -= hexz(M3_NUT_AF, -CR_FLOOR_GAP - 3.0, -CR_FLOOR_GAP + 0.01)
    return body


def bracket_base(z0, z1, key_ends=(True, True)):
    """U-bracket base block in the SV frame, below the shaft (at -x), z0..z1 along the
    axis. Arm screw pilots and key slots are cut into the end faces."""
    b = box(-BR_ROUT, -BR_RIN, -BR_HALF, BR_HALF, z0, z1)
    rm = -(BR_RIN + BR_ROUT) / 2
    for end, zf, sgn in ((key_ends[0], z0, 1), (key_ends[1], z1, -1)):
        if not end:
            continue
        for sy in (-1, 1):
            b -= cyl(M3_PILOT, zf, zf + sgn * 12, x=rm, y=sy * ARM_SCREW_T)
        kz0, kz1 = sorted((zf, zf + sgn * (KEY_H + C2)))
        b -= box(rm - KEY_D / 2 - C2, rm + KEY_D / 2 + C2, -KEY_W / 2 - C2, KEY_W / 2 + C2, kz0, kz1)
    return b


def _arm_plate(z0, z1, r_round):
    rects = [(-BR_ROUT, -BR_RIN, -BR_HALF, BR_HALF)]
    return hull_plate(z0, z1, [(0, 0, r_round)], rects)


def _arm_screws_and_key(p, z_inner, z_outer, toward):
    rm = -(BR_RIN + BR_ROUT) / 2
    for sy in (-1, 1):
        p -= cyl(M3_CLEAR, min(z_inner, z_outer) - 1, max(z_inner, z_outer) + 1, x=rm, y=sy * ARM_SCREW_T)
    k0, k1 = sorted((z_inner, z_inner + toward * KEY_H))
    p += box(rm - KEY_D / 2, rm + KEY_D / 2, -KEY_W / 2, KEY_W / 2, k0, k1)
    return p


def horn_arm():
    """Horn-side bracket arm in the SV frame (z from HORN_ZI to HORN_ZO)."""
    p = _arm_plate(HORN_ZI, HORN_ZO, HORN_ARM_R)
    p -= cyl(S6_HORN_D + CLEARANCE, HORN_ZI - 0.01, HORN_ZI + HORN_RECESS)
    p -= cyl(8.0, HORN_ZI - 1, HORN_ZO + 1)          # horn screw + screwdriver access
    return _arm_screws_and_key(p, HORN_ZI, HORN_ZO, -1)


def idler_arm():
    """Idler-side bracket arm in the SV frame, rides on the printed sleeve."""
    p = _arm_plate(IDL_ZO, IDL_ZI, IDLER_ARM_R)
    p -= cyl(SLEEVE_HOLE, IDL_ZO - 1, IDL_ZI + 1)
    return _arm_screws_and_key(p, IDL_ZI, IDL_ZO, +1)


def sleeve():
    s = cyl(SLEEVE_OD, CR_ZB - SLEEVE_LEN, CR_ZB) - cyl(M3_CLEAR, CR_ZB - SLEEVE_LEN - 1, CR_ZB + 1)
    return s


def cap():
    z1 = CR_ZB - SLEEVE_LEN
    return cyl(CAP_D, z1 - CAP_T, z1) - cyl(M3_CLEAR, z1 - CAP_T - 1, z1 + 1)


def mg996r_body():
    """Envelope of an MG996R (largest measured values) in the SV frame, without horn."""
    cx = S6_L / 2 - S6_SHAFT_END
    b = box(-S6_SHAFT_END, S6_L - S6_SHAFT_END, -S6_W / 2, S6_W / 2, 0, S6_H)
    b += box(cx - S6_EAR_SPAN / 2, cx + S6_EAR_SPAN / 2, -S6_EAR_W / 2, S6_EAR_W / 2,
             S6_EAR_Z, S6_EAR_Z + S6_EAR_T)
    b += cyl(S6_TURRET_D, S6_H - 0.01, S6_H + 1.5)
    b += cyl(5.8, S6_H, S6_SPLINE_TOP)
    return b


def mg996r_horn():
    h = cyl(S6_HORN_D, S6_HORN_FACE - 4.0, S6_HORN_FACE)
    return h - cyl(6.0, S6_HORN_FACE - 5.0, S6_SPLINE_TOP + 0.05)   # spline sits inside


# ------------------------------------------------------------------ MG90S
def mg90s_body():
    """MG90S envelope in the S9 frame (wing seat at z=0, shaft +z)."""
    cx = S9_L / 2 - S9_SHAFT_END
    z0 = -S9_WING_Z
    b = box(-S9_SHAFT_END, S9_L - S9_SHAFT_END, -S9_W / 2, S9_W / 2, z0, z0 + S9_H)
    b += box(cx - S9_WING_SPAN / 2, cx + S9_WING_SPAN / 2, -S9_W / 2, S9_W / 2, 0, S9_WING_T)
    b += cyl(11.8, z0 + S9_H - 0.01, z0 + S9_H + S9_TURRET_H)
    b += cyl(4.8, z0 + S9_H + S9_TURRET_H - 0.01, z0 + S9_H + S9_TURRET_H + S9_SPLINE_H)
    return b


def mg90s_horn():
    z1 = S9_HORN_ABOVE
    h = box(-S9_HORN_L / 2, S9_HORN_L / 2, -S9_HORN_W / 2, S9_HORN_W / 2, z1 - 1.8, z1)
    h += box(-S9_HORN_W / 2, S9_HORN_W / 2, -S9_HORN_L / 2, S9_HORN_L / 2, z1 - 1.8, z1)
    h += cyl(7.0, z1 - 3.6, z1)
    return h - cyl(5.0, z1 - 4.0, z1 - S9_HORN_ABOVE + S9_H - S9_WING_Z + S9_TURRET_H + S9_SPLINE_H + 0.05)


def mg90s_mount_cut(z_bottom):
    """Through cut-out + wing pilots for an MG90S hanging through a plate whose top
    face (where the wings rest) is z=0 and bottom is z_bottom (negative)."""
    c = box(S9_CUT_X0, S9_CUT_X1, -S9_CUT_Y, S9_CUT_Y, z_bottom - 1, 1)
    for hx in S9_HOLE_X:
        c += cyl(M2_PILOT, z_bottom - 1, 1, x=hx)
    return c


def mg90s_horn_recess(z_face, depth_dir):
    """Cross recess for the MG90S double-arm/cross horn plus the central screw access.
    z_face is the outer face; depth_dir=+1 cuts toward +z."""
    L, W = S9_HORN_L + CLEARANCE, S9_HORN_W + CLEARANCE
    z0, z1 = sorted((z_face - depth_dir * 0.01, z_face + depth_dir * S9_HORN_RECESS))
    r = box(-L / 2, L / 2, -W / 2, W / 2, z0, z1) + box(-W / 2, W / 2, -L / 2, L / 2, z0, z1)
    r += cyl(8.0, z_face - 20, z_face + 20)
    return r


# ------------------------------------------------------------------ SG90
def xz_poly(points, y0, y1):
    """Prism along Y from a polygon given as (x, z) points."""
    f = bd.Plane.XZ * bd.Polygon(*points)
    return bd.Pos(0, y0, 0) * bd.extrude(f, y1 - y0, dir=(0, 1, 0))


def sg90_pocket():
    """Pocket for an SG90 in the S9-style frame (wing seat z=0, shaft +z): body, wing pilots and a
    cable chamber at both ends (the cable end is not assumed). Opens toward +z, prints that way up."""
    d = SG_DEPTH
    c = box(SG_CUT_X0, SG_CUT_X1, -SG_CUT_Y, SG_CUT_Y, -d, 1)
    for xa, xb in ((SG_CUT_X0 + 0.1, SG_CUT_X0 - 3.5), (SG_CUT_X1 - 0.1, SG_CUT_X1 + 4.0)):
        run = abs(xb - xa)
        c += xz_poly([(xa, -d), (xb, -d), (xb, -d + 5.5), (xa, -d + 5.5 + run)], -5.0, 5.0)
    for hx in SG_HOLE_X:
        c += cyl(M2_PILOT, -7.5, 1, x=hx)
    return c


def sg90_horn_slot(z_face, depth_dir, arms=(1, -1)):
    """Tapered recess for an SG90 single (arms=(1,)) or double horn lying along x."""
    z0, z1 = sorted((z_face - depth_dir * 0.01, z_face + depth_dir * SG_HORN_RECESS))
    hub, tip = SG_HORN_HUB + CLEARANCE, SG_HORN_TIP + CLEARANCE
    xt = (SG_HORN_L + CLEARANCE) / 2 - tip / 2
    r = None
    for s in arms:
        h = hull_plate(z0, z1, [(0, 0, hub / 2), (s * xt, 0, tip / 2)], [])
        r = h if r is None else r + h
    return r


def sg90_body():
    """SG90 envelope (largest measured values), wing seat at z=0."""
    cx = SG_L / 2 - SG_SHAFT_END
    z0 = -SG_WING_Z
    b = box(-SG_SHAFT_END, SG_L - SG_SHAFT_END, -SG_W / 2, SG_W / 2, z0, z0 + SG_H)
    b += box(cx - SG_WING_SPAN / 2, cx + SG_WING_SPAN / 2, -SG_W / 2, SG_W / 2, 0, SG_WING_T)
    b += cyl(SG_BOSS_D, z0 + SG_H - 0.01, z0 + SG_H + SG_BOSS_H) & \
        box(-SG_SHAFT_END, 20, -SG_W / 2, SG_W / 2, 0, 20)
    b += cyl(4.9, z0 + SG_H + SG_BOSS_H - 0.01, z0 + SG_H + SG_BOSS_H + SG_SPLINE_H)
    return b


def sg90_horn(arms=(1, -1)):
    z1 = SG_HORN_FACE
    h = cyl(SG_HORN_HUB, z1 - 3.4, z1)
    xt = SG_HORN_L / 2 - SG_HORN_TIP / 2
    for s in arms:
        h += hull_plate(z1 - 1.5, z1, [(0, 0, SG_HORN_HUB / 2), (s * xt, 0, SG_HORN_TIP / 2)], [])
    return h - cyl(5.0, z1 - 4, SG_H - SG_WING_Z + SG_BOSS_H + SG_SPLINE_H + 0.05)


def tag(part, label, color):
    part.label = label
    part.color = color
    return part
