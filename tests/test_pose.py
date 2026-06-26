"""Tests.

Phase 1 has no pose math to test yet (that's Phase 2). To still get *some*
automated confidence that the detection pipeline is wired correctly, we generate
a marker image in memory and assert that the detector finds it with the right ID.
This needs no webcam, so it runs anywhere.

Run with either:
    py -3.14 -m pytest            (if pytest is installed)
    py -3.14 tests/test_pose.py   (runs the self-test below directly)
"""

import os
import sys

import cv2
import numpy as np

# Make `import src...` work whether run via pytest or directly.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.detection import ArucoDetector


def test_detects_generated_marker():
    """A synthetically generated marker should be detected with its own ID."""
    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    marker_id = 7
    marker = cv2.aruco.generateImageMarker(dictionary, marker_id, 400)

    # Add a white border (quiet zone) — detection fails without it.
    marker = cv2.copyMakeBorder(marker, 50, 50, 50, 50,
                                cv2.BORDER_CONSTANT, value=255)
    # Detector expects a 3-channel (BGR) image; convert from grayscale.
    frame = cv2.cvtColor(marker, cv2.COLOR_GRAY2BGR)

    detector = ArucoDetector("4X4_50")
    corners, ids = detector.detect(frame)

    assert ids is not None, "Expected to detect a marker, got none."
    assert marker_id in ids.flatten(), f"Expected ID {marker_id} in {ids.flatten()}"


def test_object_points_shape_and_centering():
    """The marker's 3D corner template should be 4x3, centered, in the z=0 plane."""
    from src.pose import marker_object_points
    pts = marker_object_points(0.1)
    assert pts.shape == (4, 3)
    assert np.allclose(pts[:, 2], 0.0), "Marker must lie in its z=0 plane."
    # Centered at origin -> corner coordinates sum to zero.
    assert np.allclose(pts.sum(axis=0), [0, 0, 0])


def test_estimate_pose_on_generated_marker():
    """A fronto-parallel synthetic marker should give a positive depth (z>0)."""
    from src.camera import default_camera_matrix
    from src.pose import estimate_pose

    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    marker = cv2.aruco.generateImageMarker(dictionary, 3, 400)
    marker = cv2.copyMakeBorder(marker, 50, 50, 50, 50,
                                cv2.BORDER_CONSTANT, value=255)
    frame = cv2.cvtColor(marker, cv2.COLOR_GRAY2BGR)

    detector = ArucoDetector("4X4_50")
    corners, ids = detector.detect(frame)
    assert ids is not None

    h, w = frame.shape[:2]
    camera_matrix, dist_coeffs = default_camera_matrix(w, h)
    poses = estimate_pose(corners, 0.05, camera_matrix, dist_coeffs)

    assert len(poses) == len(corners)
    rvec, tvec = poses[0]
    assert rvec is not None and tvec is not None
    assert float(tvec.ravel()[2]) > 0, "Marker should be in front of the camera (z>0)."


if __name__ == "__main__":
    test_detects_generated_marker()
    test_object_points_shape_and_centering()
    test_estimate_pose_on_generated_marker()
    print("[ok] all Phase 1+2 self-tests passed.")
