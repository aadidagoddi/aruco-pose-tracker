"""Webcam capture wrapper.

This module hides the small annoyances of cv2.VideoCapture behind a tiny class
so the rest of the project can just say "give me the next frame".

Key OpenCV concepts introduced here:

* cv2.VideoCapture(index) opens a camera. `index` 0 is usually the built-in
  webcam; 1, 2, ... are additional cameras.
* A "frame" is just a NumPy array of shape (height, width, 3) in BGR order.
  Note: OpenCV uses **BGR**, not RGB. This bites everyone at least once.
* You must call .release() when done, or the camera can stay locked until the
  process exits. We use a context manager so that happens automatically.
"""

import cv2
import numpy as np


def default_camera_matrix(width: int, height: int):
    """Build an *approximate* camera matrix when you have no calibration file.

    Pose estimation needs the camera's intrinsics: focal length and where the
    optical center sits on the sensor. A proper value comes from calibration
    (see calibrate_camera.py), but to get pose working *right now* we guess:

    * Focal length fx = fy ~= image width in pixels. This corresponds to a
      ~53 degree horizontal field of view, typical-ish for a webcam.
    * Principal point (cx, cy) = image center.
    * Zero lens distortion.

    Returns (camera_matrix 3x3, dist_coeffs 1x5), both float64 NumPy arrays.

    The poses you get will be roughly right in shape/orientation but the
    absolute distance can be off by tens of percent until you calibrate.
    """
    fx = fy = float(width)
    cx = width / 2.0
    cy = height / 2.0
    camera_matrix = np.array(
        [[fx, 0, cx],
         [0, fy, cy],
         [0, 0, 1]],
        dtype=np.float64,
    )
    dist_coeffs = np.zeros((1, 5), dtype=np.float64)
    return camera_matrix, dist_coeffs


def save_calibration(path: str, camera_matrix, dist_coeffs):
    """Write intrinsics to a YAML file using OpenCV's own FileStorage.

    We use cv2.FileStorage (not PyYAML) so there's no extra dependency and the
    format matches what other OpenCV tools expect.
    """
    fs = cv2.FileStorage(path, cv2.FILE_STORAGE_WRITE)
    fs.write("camera_matrix", camera_matrix)
    fs.write("dist_coeffs", dist_coeffs)
    fs.release()


def load_calibration(path: str):
    """Read intrinsics previously written by save_calibration / calibrate_camera.

    Returns (camera_matrix, dist_coeffs).
    """
    fs = cv2.FileStorage(path, cv2.FILE_STORAGE_READ)
    if not fs.isOpened():
        raise FileNotFoundError(f"Could not open calibration file: {path}")
    camera_matrix = fs.getNode("camera_matrix").mat()
    dist_coeffs = fs.getNode("dist_coeffs").mat()
    fs.release()
    if camera_matrix is None or dist_coeffs is None:
        raise ValueError(
            f"Calibration file {path} is missing 'camera_matrix' / 'dist_coeffs'."
        )
    return camera_matrix, dist_coeffs


class Camera:
    """A thin, safe wrapper around cv2.VideoCapture.

    Usage (preferred — context manager guarantees the camera is released)::

        with Camera(0) as cam:
            frame = cam.read()
            ...
    """

    def __init__(self, index: int = 0):
        """Open the camera at the given index.

        On Windows we explicitly request the DirectShow backend
        (cv2.CAP_DSHOW). The default Media Foundation (MSMF) backend is often
        slow to open (multi-second hang) and sometimes fails to grab frames on
        Windows. DSHOW starts almost instantly. On other OSes this constant is
        simply ignored / harmless.
        """
        self.index = index
        self.cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)

        # .isOpened() tells us whether the camera was actually acquired. A
        # common failure is "camera index doesn't exist" or "another app is
        # using the webcam" — fail loudly here rather than confusingly later.
        if not self.cap.isOpened():
            raise RuntimeError(
                f"Could not open camera index {index}. "
                "Is the camera connected / not in use by another app? "
                "Try a different --camera index (0, 1, 2, ...)."
            )

    @property
    def width(self) -> int:
        """Frame width in pixels, as reported by the driver."""
        return int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))

    @property
    def height(self) -> int:
        """Frame height in pixels, as reported by the driver."""
        return int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    def read(self):
        """Grab the next frame.

        Returns the frame as a NumPy array (H, W, 3) in BGR order, or None if
        the grab failed (e.g. the camera was unplugged mid-stream).

        cv2's .read() returns a (success_flag, frame) tuple — we unpack it and
        translate a False flag into a clean None so callers only have one thing
        to check.
        """
        ok, frame = self.cap.read()
        if not ok:
            return None
        return frame

    def release(self):
        """Release the underlying capture device."""
        if self.cap is not None:
            self.cap.release()
            self.cap = None

    # --- context manager protocol ---------------------------------------
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        # Runs on normal exit AND on exceptions, so the camera is always freed.
        self.release()
        return False  # don't suppress exceptions
