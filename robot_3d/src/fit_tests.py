"""Print these small parts FIRST. If your servos, horns and panel parts fit them, every
robot part will fit, because the same code cuts the same features in the real parts.

Check: cad model dfm "$ID" --process printing --technology fdm --build-volume 220x220x250
"""
import build123d as bd
from cad import model

from lib import *  # noqa: F401,F403
from legs import to_bed

TEST_COLOR = "#d24b4b"


@model
def fit_test_servo():
    """MG996R cradle + coupons: MG90S panel cut, disc-horn recess, MG90S cross-horn recess,
    idler bearing hole (test it with a printed idler_sleeve)."""
    c = cradle()                                           # real cradle, floor down
    t = 4.0
    z0 = CR_ZB
    a = box(-16, 16, 20, 40, z0, z0 + t)                   # MG90S panel coupon
    a -= bd.Pos(-5.5, 30, z0 + t) * mg90s_mount_cut(-t)
    b = box(-16, 16, 46, 78, z0, z0 + t)                   # 25 mm disc horn recess
    b -= cyl(S6_HORN_D + CLEARANCE, z0 + t - HORN_RECESS, z0 + t + 1, y=62)
    b -= cyl(8.0, z0 - 1, z0 + t + 1, y=62)
    d = box(20, 60, 20, 60, z0, z0 + t)                    # MG90S cross horn recess
    d -= bd.Pos(40, 40, z0 + t) * mg90s_horn_recess(0, -1)
    e = box(20, 42, 66, 88, z0, z0 + t)                    # idler bearing hole
    e -= cyl(SLEEVE_HOLE, z0 - 1, z0 + t + 1, x=31, y=77)
    # 2 mm tie bars on the bed join the coupons into one print (none touches a test feature)
    ties = [box(-2, 2, CR_YO - 0.1, 20.1, z0, z0 + 2),       # cradle - MG90S coupon
            box(-2, 2, 39.9, 46.1, z0, z0 + 2),              # MG90S coupon - disc horn
            box(15.9, 20.1, 22, 26, z0, z0 + 2),             # MG90S coupon - cross horn
            box(24, 28, 59.9, 66.1, z0, z0 + 2)]             # cross horn - idler hole
    part = c + a + b + d + e
    for t_ in ties:
        part += t_
    return tag(to_bed(part), "fit_test_servo", TEST_COLOR)


@model
def fit_test_panel():
    """2.5 mm panel like the torso shell: E-stop, button/switch, DC jack, LED, HC-SR04 pair with
    its end blocks, eye hole with the camera posts, speaker ring."""
    T = SHELL_T
    p = rounded_rect_prism(0, 0, 150, 90, 6, 0, T)
    p -= cyl(ESTOP_D + CLEARANCE, -1, T + 1, x=50, y=22)
    p -= cyl(BUTTON_D + CLEARANCE, -1, T + 1, x=-58, y=-25)
    p -= cyl(JACK_D + CLEARANCE, -1, T + 1, x=-40, y=-25)
    p -= cyl(LED_D + CLEARANCE, -1, T + 1, x=-27, y=-25)
    for sx in (-1, 1):
        sl = bd.Pos(sx * SR_PITCH / 2 - 10, 22) * bd.SlotCenterToCenter(SR_SLOT, SR_CAN_D + CLEARANCE)
        p -= bd.Pos(0, 0, -1) * bd.extrude(sl, T + 2)
        xe = sx * (SR_W / 2 + C2) - 10
        p += box(min(xe, xe + sx * 5), max(xe, xe + sx * 5), 10, 34, T - 0.01, T + 5.6)
    p -= cyl(EYE_HOLE, -1, T + 1, x=0, y=-25)
    for dx in (-CAM_HOLE_DX / 2, CAM_HOLE_DX / 2):
        for dy in (0.0, CAM_HOLE_DY):
            p += cyl(4.5, T - 0.01, T + 4.75, x=dx, y=-25 + dy)
            p -= cyl(M2_PILOT, T, T + 5, x=dx, y=-25 + dy)
    ring = cyl(SPK_D + CLEARANCE + 4, T - 0.01, T + 4, x=45, y=-22) - cyl(SPK_D + CLEARANCE, T - 1, T + 5, x=45, y=-22)
    p += ring & box(20, 75, -45, 45, 0, 10)
    return tag(p, "fit_test_panel", TEST_COLOR)


@model
def fit_test_arm():
    """Real cuts of the new arm: SG90 pocket, double horn slot, single horn slot, elbow pin hole
    (try it with a printed elbow_cap)."""
    d = SG_DEPTH
    c = box(-12.5, 24, -9.5, 9.5, -d - 2, 0) - sg90_pocket()
    plate = box(-16, 27.5, 9.4, 42, -d - 2, -d + 2)
    plate -= bd.Pos(5.75, 17.5, -d + 2) * sg90_horn_slot(0, -1)
    plate -= bd.Pos(-9, 32, -d + 2) * sg90_horn_slot(0, -1, arms=(1,))
    plate -= cyl(EPIN_D + CLEARANCE, -d - 3, -d + 3, x=18.5, y=32)
    return tag(to_bed(c + plate), "fit_test_arm", TEST_COLOR)


if __name__ == "__main__":
    for m in (fit_test_servo, fit_test_panel, fit_test_arm):
        h = m()
        print(m.__name__, [round(v, 1) for v in h.shape.bounding_box().size])
