"""ArUco marker detection (modern OpenCV 4.7+ API).

IMPORTANT — there are TWO ArUco APIs in the wild and most tutorials show the OLD
one, which no longer exists in OpenCV 4.7+ (we are on 4.13). If you copy code
from a blog and it uses any of these, it's the dead API:

    cv2.aruco.Dictionary_get(...)          # OLD — gone
    cv2.aruco.DetectorParameters_create()  # OLD — gone
    cv2.aruco.detectMarkers(img, d, p)     # OLD signature — gone
    cv2.aruco.drawMarker(...)              # OLD — renamed

The CURRENT (object-oriented) API, which this file uses:

    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    params     = cv2.aruco.DetectorParameters()
    detector   = cv2.aruco.ArucoDetector(dictionary, params)
    corners, ids, rejected = detector.detectMarkers(frame)

What is an ArUco marker? A square black-and-white pattern (like a tiny QR code)
whose interior bits encode an integer ID. Detection finds the four CORNERS of
each marker in the image and decodes which ID it is. Those four corners are all
we need later (Phase 2) to recover the marker's 3D pose.
"""

import cv2

# Map friendly dictionary names -> OpenCV's integer constants. We default to
# 4X4_50: markers built from a 4x4 grid of bits, 50 distinct IDs (0..49).
# Fewer/smaller bits = easier to detect at distance, but fewer unique markers.
_DICTIONARIES = {
    "4X4_50": cv2.aruco.DICT_4X4_50,
    "4X4_100": cv2.aruco.DICT_4X4_100,
    "5X5_50": cv2.aruco.DICT_5X5_50,
    "6X6_250": cv2.aruco.DICT_6X6_250,
}


class ArucoDetector:
    """Wraps the OpenCV ArucoDetector for a chosen dictionary."""

    def __init__(self, dictionary_name: str = "4X4_50"):
        if dictionary_name not in _DICTIONARIES:
            raise ValueError(
                f"Unknown dictionary '{dictionary_name}'. "
                f"Choose one of: {', '.join(_DICTIONARIES)}"
            )

        # The dictionary defines the set of valid marker patterns/IDs.
        self.dictionary = cv2.aruco.getPredefinedDictionary(
            _DICTIONARIES[dictionary_name]
        )
        # DetectorParameters holds tuning knobs (thresholding, corner refinement,
        # etc.). Defaults are fine for Phase 1.
        self.params = cv2.aruco.DetectorParameters()
        # The detector object ties a dictionary + params together.
        self.detector = cv2.aruco.ArucoDetector(self.dictionary, self.params)

    def detect(self, frame):
        """Detect markers in a BGR frame.

        Returns (corners, ids):

        * corners: a tuple with one entry per detected marker. Each entry is a
          NumPy array of shape (1, 4, 2) — the 4 corner (x, y) pixel
          coordinates, ordered clockwise starting top-left.
        * ids: a NumPy array of shape (N, 1) of integer marker IDs, or None if
          nothing was detected.

        (detectMarkers also returns a third value, the "rejected" candidate
        shapes, which is useful for debugging detection but unused in Phase 1.)
        """
        corners, ids, _rejected = self.detector.detectMarkers(frame)
        return corners, ids

    def draw(self, frame, corners, ids):
        """Draw detected marker outlines + IDs onto the frame, in place.

        cv2.aruco.drawDetectedMarkers handles the drawing for us: it outlines
        each marker (green by default), marks the top-left corner, and prints
        the ID near the center. Returns the same frame for convenience/chaining.
        """
        if ids is not None and len(corners) > 0:
            cv2.aruco.drawDetectedMarkers(frame, corners, ids)
        return frame
