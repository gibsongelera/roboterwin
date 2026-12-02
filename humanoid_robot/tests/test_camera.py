"""Camera start-up: hardware MJPEG -> software JPEG fallback, and a clear error when no picture arrives."""
import sys
import threading
import types

import pytest

import camera.stream as stream

CFG = {"enabled": True, "width": 640, "height": 480, "fps": 15}


def install_fake_picamera2(monkeypatch, working):
    """Fake picamera2 package. `working` = set of encoder kinds that deliver frames."""
    started = []

    class FakeEncoder:
        kind = None

    class MJPEGEncoder(FakeEncoder):
        kind = "hardware"

    class JpegEncoder(FakeEncoder):
        kind = "software"

        def __init__(self, q=None):
            self.q = q

    class FileOutput:
        def __init__(self, buf):
            self.buf = buf

    class Picamera2:
        @staticmethod
        def global_camera_info():
            return [{"Model": "ov5647"}]

        def create_video_configuration(self, **kw):
            return kw

        def configure(self, config):
            pass

        def start_recording(self, encoder, output):
            started.append(encoder.kind)
            if encoder.kind in working:
                threading.Timer(0.05, output.buf.write, args=(b"\xff\xd8jpeg\xff\xd9",)).start()

        def stop_recording(self):
            pass

        def close(self):
            pass

    pkg = types.ModuleType("picamera2")
    pkg.Picamera2 = Picamera2
    enc = types.ModuleType("picamera2.encoders")
    enc.MJPEGEncoder, enc.JpegEncoder = MJPEGEncoder, JpegEncoder
    out = types.ModuleType("picamera2.outputs")
    out.FileOutput = FileOutput
    monkeypatch.setitem(sys.modules, "picamera2", pkg)
    monkeypatch.setitem(sys.modules, "picamera2.encoders", enc)
    monkeypatch.setitem(sys.modules, "picamera2.outputs", out)
    monkeypatch.setattr(stream, "FIRST_FRAME_TIMEOUT_S", 0.5)
    return started


def make_camera():
    cam = stream.Camera(CFG)
    assert cam.check() == (True, "ov5647")
    return cam


def test_hardware_encoder_used_when_it_works(monkeypatch):
    started = install_fake_picamera2(monkeypatch, working={"hardware", "software"})
    cam = make_camera()
    assert cam.acquire() is True
    assert started == ["hardware"]
    assert cam.encoder == "hardware"
    cam.stop()


def test_falls_back_to_software_and_remembers(monkeypatch):
    started = install_fake_picamera2(monkeypatch, working={"software"})
    cam = make_camera()
    assert cam.acquire() is True
    assert started == ["hardware", "software"]
    assert cam.encoder == "software"
    assert "software" in cam.message
    cam.release()
    cam.stop()
    # next start goes straight to software
    assert cam.acquire() is True
    assert started == ["hardware", "software", "software"]
    cam.stop()


def test_no_picture_gives_clear_message(monkeypatch):
    started = install_fake_picamera2(monkeypatch, working=set())
    cam = make_camera()
    assert cam.acquire() is False
    assert started == ["hardware", "software"]
    assert cam.message == stream.NO_PICTURE_MSG
    assert cam.viewers == 0
    assert cam.available is True   # the user can fix the cable and try again
