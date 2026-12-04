"""Arms and hands: lift, bend, grip. They must hold an object through walking, gestures and E-stop."""
import pytest

from config.settings import Settings
from control.web_server import handle_command
from core import Robot
from hal.sim import SimOutput, SimPWM
from motion.gait import MANUAL_DEG_PER_S, MotionEngine, load_library
from motion.servos import ServoController

DT = 0.02


@pytest.fixture
def eng(tmp_path):
    s = Settings(str(tmp_path)).snapshot()
    servos = ServoController(SimPWM(), SimOutput(), s["servos"], s["servo_types"], 240)
    e = MotionEngine(servos, load_library(set(servos.joints)), s["motion"])
    e.t = 0.0
    return e


def run(e, seconds):
    for _ in range(round(seconds / DT)):
        e.t += DT
        pose = e.tick(e.t)
    return pose


@pytest.fixture
def robot(tmp_path):
    r = Robot(Settings(str(tmp_path)), sim=True)
    r.ready = True
    return r


def test_default_table_has_13_servos_on_their_own_channels(tmp_path):
    s = Settings(str(tmp_path)).snapshot()["servos"]
    assert len(s) == 13
    assert {n: s[n]["channel"] for n in ("R_ELBOW", "L_ELBOW", "R_GRIP", "L_GRIP")} == \
        {"R_ELBOW": 9, "L_ELBOW": 10, "R_GRIP": 11, "L_GRIP": 12}
    assert len({j["channel"] for j in s.values()}) == 13
    assert all(s[n]["type"] == "SG90" for n in ("R_ELBOW", "L_ELBOW", "R_GRIP", "L_GRIP"))


def test_saved_settings_from_before_the_hands_get_the_new_servos(tmp_path):
    (tmp_path / "settings.json").write_text('{"servos": {"R_ARM": {"trim": 7}}}')
    s = Settings(str(tmp_path)).snapshot()["servos"]
    assert s["R_ARM"]["trim"] == 7 and s["L_GRIP"]["channel"] == 12


def test_left_and_right_arms_mirror_and_stay_inside_the_printed_range(eng):
    j = eng.servos.joints
    for left, right, low, high in (("L_ARM", "R_ARM", -80, 80), ("L_ELBOW", "R_ELBOW", -20, 85), ("L_GRIP", "R_GRIP", -35, 35)):
        for offset in (low, 0, high):
            a, b = j[left].servo_angle(offset), j[right].servo_angle(offset)
            assert a + b == 180, "mirrored"
            assert abs(a - 90) == abs(offset), "range not cut short"
        for offset in (-200, 200):        # far outside: clamped to what the parts can do
            assert low <= (j[left].servo_angle(offset) - 90) * (-1 if j[left].invert else 1) <= high


def test_arm_moves_smoothly_and_stays(eng):
    eng.set_manual({"L_ARM": 60, "L_GRIP": -35})
    pose = run(eng, 0.1)
    assert 0 < pose["L_ARM"] <= MANUAL_DEG_PER_S * 0.1 + 0.01
    pose = run(eng, 3)
    assert pose["L_ARM"] == pytest.approx(60) and pose["L_GRIP"] == pytest.approx(-35)
    assert pose["R_ARM"] == 0


def test_walking_keeps_hold_of_the_object(eng):
    eng.set_manual({"L_ARM": 50, "L_ELBOW": 60, "L_GRIP": -20})
    run(eng, 2)
    eng.request("forward", 1.0)
    for _ in range(200):
        pose = run(eng, DT)
        assert pose["L_GRIP"] == pytest.approx(-20) and pose["L_ELBOW"] == pytest.approx(60)
        assert pose["L_ARM"] == pytest.approx(50), "the walking arm swing must not shake a raised arm"
        assert abs(pose["R_ARM"]) <= 10.01, "the idle arm still swings"


def test_gesture_uses_its_own_arm_only_and_gives_it_back(eng):
    eng.set_manual({"L_ARM": 40, "L_GRIP": -30, "R_ARM": 20})
    run(eng, 2)
    assert eng.gesture("wave")                         # moves R_ARM only
    pose = run(eng, 0.5)
    assert pose["R_ARM"] > 60
    assert pose["L_ARM"] == pytest.approx(40) and pose["L_GRIP"] == pytest.approx(-30)
    pose = run(eng, 5)
    assert pose["R_ARM"] == pytest.approx(20)


def test_estop_holds_head_arm_and_grip_exactly(eng):
    eng.set_head(1.0)
    eng.set_manual({"L_ARM": 50, "L_GRIP": -35})
    before = run(eng, 2)
    eng.freeze()
    assert run(eng, 1) == before
    eng.set_manual({"L_GRIP": 35})
    assert run(eng, 1) == before, "nothing moves during an emergency stop"


def test_estop_in_the_middle_of_a_move_does_not_finish_it_later(eng):
    eng.set_manual({"L_ARM": 80})
    half = run(eng, 0.3)["L_ARM"]
    assert 0 < half < 80
    eng.freeze()
    eng.unfreeze()
    assert run(eng, 2)["L_ARM"] == pytest.approx(half)


def test_arm_command_from_the_phone(robot):
    assert handle_command(robot, 1, {"t": "arm", "side": "L", "lift": 45, "bend": 30, "grip": 100}) is None
    assert robot.status()["arms"]["L"] == {"lift": 45, "bend": 30, "grip": 100}
    assert robot.status()["arms"]["R"] == {"lift": 0, "bend": 0, "grip": 50}
    assert robot.motion.manual()["L_GRIP"] == -35
    assert handle_command(robot, 1, {"t": "arm", "side": "L", "grip": 0}) is None    # only the grip changes
    assert robot.status()["arms"]["L"] == {"lift": 45, "bend": 30, "grip": 0}
    assert robot.motion.manual()["L_GRIP"] == 35


def test_bad_arm_commands_are_safe(robot):
    assert handle_command(robot, 1, {"t": "arm", "side": "X", "lift": 10}) == "Unknown arm"
    handle_command(robot, 1, {"t": "arm", "side": "R", "lift": 9999, "bend": -9999, "grip": "nan"})
    assert robot.status()["arms"]["R"] == {"lift": 80, "bend": 0, "grip": 50}
    for i in range(200):
        robot.motion.tick(i * DT)
    robot.estop("test")
    assert handle_command(robot, 1, {"t": "arm", "side": "R", "lift": 0}) == "Emergency stop is on"
    assert robot.status()["arms"]["R"]["lift"] == 80


def test_relaxing_the_servos_forgets_the_arm_pose(robot):
    handle_command(robot, 1, {"t": "arm", "side": "L", "lift": 70, "grip": 100})
    robot.servos_power(False)
    robot.servos_power(True)
    assert robot.status()["arms"]["L"] == {"lift": 0, "bend": 0, "grip": 50}
