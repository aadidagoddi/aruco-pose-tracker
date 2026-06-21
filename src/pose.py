"""3D pose estimation from marker corners.

STUB — implemented in Phase 2.

Plan for Phase 2:
  Given the 4 detected corners of a marker (in pixels), the marker's known
  physical side length, and the camera's intrinsic calibration (camera matrix +
  distortion coefficients), recover the marker's pose: a rotation (rvec) and
  translation (tvec) relative to the camera.

  We will use cv2.solvePnP for this. NOTE: the older convenience function
  cv2.aruco.estimatePoseSingleMarkers is deprecated/removed in modern OpenCV,
  so do not reach for it — build the object-point/image-point correspondence and
  call solvePnP directly. The math will be written up in docs/theory.md.
"""


def estimate_pose(*args, **kwargs):
    """Placeholder. Implemented in Phase 2."""
    raise NotImplementedError(
        "Pose estimation arrives in Phase 2. See docs/theory.md for the plan."
    )
