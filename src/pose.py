"""3D pose estimation from marker corners (Phase 2).

What "pose" means here: for each detected marker we recover where it is and how
it's oriented *relative to the camera*. That's expressed as two vectors:

* tvec - translation: the (x, y, z) position of the marker's center in the
  camera's coordinate frame, in the SAME units as `marker_length`. If you pass
  the marker side length in meters, tvec is in meters. z is "how far in front of
  the camera".
* rvec - rotation: the marker's orientation as a Rodrigues rotation vector
  (axis * angle). cv2.Rodrigues converts it to a 3x3 rotation matrix if needed.

How we get them: the Perspective-n-Point (PnP) problem. We know four things in
the marker's own coordinate frame (its corners, a flat square of known size) and
we observe where those four corners landed in the image (in pixels). Given the
camera intrinsics, cv2.solvePnP finds the rvec/tvec that makes the known 3D
corners project onto the observed 2D corners.

NOTE: the old one-liner cv2.aruco.estimatePoseSingleMarkers is deprecated/removed
in modern OpenCV, so we call solvePnP ourselves. For a flat square marker the
right solver flag is SOLVEPNP_IPPE_SQUARE, which is purpose-built for this and
expects the corner order ArUco already gives us.
"""

import cv2
import numpy as np


def marker_object_points(marker_length: float):
    """The marker's four corners in its OWN coordinate frame.

    The marker lies flat in its z=0 plane, centered at the origin, with x to the
    right and y up. The order MUST match the order ArUco returns image corners
    in: top-left, top-right, bottom-right, bottom-left (clockwise).

    Returns a (4, 3) float32 array.
    """
    h = marker_length / 2.0
    return np.array(
        [[-h,  h, 0.0],   # top-left
         [ h,  h, 0.0],   # top-right
         [ h, -h, 0.0],   # bottom-right
         [-h, -h, 0.0]],  # bottom-left
        dtype=np.float32,
    )


def estimate_pose(corners, marker_length, camera_matrix, dist_coeffs):
    """Estimate the pose of every detected marker.

    Args:
        corners: the list/tuple returned by ArucoDetector.detect — one entry per
            marker, each shaped (1, 4, 2) with the 4 image corners in pixels.
        marker_length: physical side length of the marker (e.g. meters).
        camera_matrix, dist_coeffs: camera intrinsics.

    Returns:
        A list with one (rvec, tvec) tuple per input marker, in the same order
        as `corners`. Empty list if there are no markers.
    """
    obj_points = marker_object_points(marker_length)
    poses = []
    for marker_corners in corners:
        # marker_corners is (1, 4, 2); solvePnP wants (4, 2) float32 points.
        image_points = marker_corners.reshape(4, 2).astype(np.float32)
        ok, rvec, tvec = cv2.solvePnP(
            obj_points, image_points,
            camera_matrix, dist_coeffs,
            flags=cv2.SOLVEPNP_IPPE_SQUARE,
        )
        if ok:
            poses.append((rvec, tvec))
        else:
            poses.append((None, None))
    return poses


def draw_axes(frame, camera_matrix, dist_coeffs, rvec, tvec, length):
    """Draw an X/Y/Z coordinate axis at the marker's pose.

    cv2.drawFrameAxes projects a little 3D axis tripod onto the image:
    red = X, green = Y, blue = Z (Z points out of the marker face). `length` is
    how long to draw each axis, in the same units as marker_length — half the
    marker size reads nicely.
    """
    if rvec is None or tvec is None:
        return frame
    cv2.drawFrameAxes(frame, camera_matrix, dist_coeffs, rvec, tvec, length)
    return frame
