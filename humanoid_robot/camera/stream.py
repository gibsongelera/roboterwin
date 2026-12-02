"""Raspberry Pi camera -> MJPEG stream for the phone dashboard.

Uses picamera2 with the Pi's hardware MJPEG encoder (light on the Pi 3 CPU).
If the hardware encoder gives no picture, it falls back to the software JPEG
encoder (simplejpeg) and remembers that choice. If neither gives a picture,
the camera is detected over I2C but its picture lanes are not connected
(loose ribbon cable), and the phone is told so instead of waiting forever.
The camera only runs while someone is watching, and stops 10 seconds after
the last viewer leaves, to save power and keep the Pi cool.
"""

import io
import logging
import threading

log = logging.getLogger(__name__)

IDLE_STOP_S = 10.0
FIRST_FRAME_TIMEOUT_S = 6.0
NO_PICTURE_MSG = ("camera is detected but sends no picture - power off, then reseat the ribbon "
                  "cable at both ends (and the small lens connector on the camera board)")


class FrameBuffer(io.BufferedIOBase):
    """picamera2 writes one complete JPEG per write() call."""

    def __init__(self):
        super().__init__()
        self.frame = None
        self.frame_id = 0
        self.cond = threading.Condition()

    def writable(self):
        return True

    def write(self, buf):
        with self.cond:
            self.frame = bytes(buf)
            self.frame_id += 1
            self.cond.notify_all()
        return len(buf)

    def wait_frame(self, last_id, timeout=1.0):
        """Block until a frame newer than last_id exists. Returns (frame, id) or (None, last_id)."""
        with self.cond:
            self.cond.wait_for(lambda: self.frame_id != last_id, timeout)
            if self.frame_id == last_id:
                return None, last_id
            return self.frame, self.frame_id


class Camera:
    def __init__(self, cfg, sim=False):
        self.cfg = cfg
        self.sim = sim
        self.buffer = FrameBuffer()
        self.available = False
        self.message = "not checked"
        self.model = "camera"
        self.encoder = None          # "hardware" or "software" once streaming worked
        self._prefer_software = False
        self._lock = threading.Lock()
        self._viewers = 0
        self._cam = None
        self._stop_timer = None

    def check(self):
        """Detect the camera without starting it. Returns (ok, message)."""
        if not self.cfg.get("enabled", True):
            self.available, self.message = False, "disabled in settings"
        elif self.sim:
            self.available, self.message = False, "no camera in simulator"
        else:
            try:
                from picamera2 import Picamera2
                cameras = Picamera2.global_camera_info()
                if cameras:
                    self.model = cameras[0].get("Model", "camera")
                    self.available, self.message = True, self.model
                else:
                    self.available, self.message = False, "no camera detected (check ribbon cable)"
            except Exception as exc:  # noqa: BLE001
                self.available, self.message = False, "picamera2 error: %s" % exc
        return self.available, self.message

    @property
    def viewers(self):
        return self._viewers

    def acquire(self):
        """A viewer connected. Starts the camera if needed. Returns True if streaming."""
        with self._lock:
            if not self.available:
                return False
            self._viewers += 1
            if self._stop_timer:
                self._stop_timer.cancel()
                self._stop_timer = None
            if self._cam is None:
                try:
                    self._start()
                except Exception as exc:  # noqa: BLE001
                    log.error("Camera start failed: %s", exc)
                    self.message = str(exc)
                    self._viewers -= 1
                    self._close()
                    return False
            return True

    def release(self):
        with self._lock:
            self._viewers = max(0, self._viewers - 1)
            if self._viewers == 0 and self._cam is not None and self._stop_timer is None:
                self._stop_timer = threading.Timer(IDLE_STOP_S, self._idle_stop)
                self._stop_timer.daemon = True
                self._stop_timer.start()

    def _idle_stop(self):
        with self._lock:
            self._stop_timer = None
            if self._viewers == 0:
                self._close()

    @staticmethod
    def _make_encoder(kind):
        if kind == "hardware":
            from picamera2.encoders import MJPEGEncoder
            return MJPEGEncoder()
        from picamera2.encoders import JpegEncoder
        return JpegEncoder(q=70)

    def _start(self):
        """Start streaming; returns only once the first JPEG has arrived (else raises)."""
        from picamera2 import Picamera2
        from picamera2.outputs import FileOutput
        kinds = ["software"] if self._prefer_software else ["hardware", "software"]
        for kind in kinds:
            try:
                encoder = self._make_encoder(kind)
            except Exception as exc:  # noqa: BLE001  (e.g. missing hardware encoder module)
                log.warning("Camera: %s JPEG encoder not available: %s", kind, exc)
                continue
            cam = Picamera2()
            self._cam = cam
            config = cam.create_video_configuration(
                main={"size": (int(self.cfg["width"]), int(self.cfg["height"]))},
                controls={"FrameRate": float(self.cfg["fps"])})
            cam.configure(config)
            start_id = self.buffer.frame_id
            try:
                cam.start_recording(encoder, FileOutput(self.buffer))
            except Exception as exc:  # noqa: BLE001
                log.warning("Camera: could not start the %s JPEG encoder: %s", kind, exc)
                self._close()
                continue
            frame, _ = self.buffer.wait_frame(start_id, FIRST_FRAME_TIMEOUT_S)
            if frame is not None:
                self.encoder = kind
                self.message = "%s (%s JPEG)" % (self.model, kind)
                if kind == "software":
                    self._prefer_software = True
                log.info("Camera streaming started (%s JPEG encoder, first frame %d bytes)", kind, len(frame))
                return
            log.warning("Camera: no picture from the %s JPEG encoder within %.0f s", kind,
                        FIRST_FRAME_TIMEOUT_S)
            self._close()
        raise RuntimeError(NO_PICTURE_MSG)

    def _close(self):
        if self._cam is None:
            return
        try:
            self._cam.stop_recording()
        except Exception:  # noqa: BLE001
            pass
        try:
            self._cam.close()
        except Exception:  # noqa: BLE001
            pass
        self._cam = None
        log.info("Camera stopped")

    def stop(self):
        with self._lock:
            if self._stop_timer:
                self._stop_timer.cancel()
            self._close()
