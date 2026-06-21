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
