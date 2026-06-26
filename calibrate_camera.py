"""Camera calibration via a printed chessboard.

WHY: pose estimation needs your camera's true focal length and lens distortion.
main.py works without this (it guesses), but distances will be approximate. Run
this once to produce a calibration file, then pass it with
`py -3.14 main.py --calibration calibration.yaml`.

HOW IT WORKS: you show a flat printed chessboard to the camera at many angles.
For each good view, OpenCV finds the grid's inner corners. Because we know the
chessboard's real geometry, cv2.calibrateCamera can back out the intrinsics from
how the grid appears distorted across all the views.

PRINT A CHESSBOARD: search "OpenCV chessboard 9x6 pattern" (the classic one has
9x6 = 54 INNER corners, i.e. 10x7 squares). Print it, tape it to something flat.
Measure one square's side in meters and set SQUARE_SIZE below.

USAGE:
    py -3.14 calibrate_camera.py
        Press SPACE to capture the current view when corners are highlighted.
        Capture ~15-20 views from different angles/distances.
        Press 'c' to run calibration and save, or 'q' to quit without saving.
"""

import argparse

import cv2
import numpy as np

from src.camera import Camera, save_calibration

# Inner-corner counts of your chessboard (columns, rows). 9x6 is the standard.
CHESSBOARD = (9, 6)
# Side length of one chessboard square, in meters. MEASURE YOUR PRINTOUT.
SQUARE_SIZE = 0.025  # 25 mm


def main():
    parser = argparse.ArgumentParser(description="Chessboard camera calibration.")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--output", default="calibration.yaml")
    args = parser.parse_args()

    # One "object point" grid: the 3D coordinates of the inner corners in the
    # chessboard's own frame (z=0), scaled to real-world size.
    objp = np.zeros((CHESSBOARD[0] * CHESSBOARD[1], 3), np.float32)
    objp[:, :2] = np.mgrid[0:CHESSBOARD[0], 0:CHESSBOARD[1]].T.reshape(-1, 2)
    objp *= SQUARE_SIZE

    obj_points = []  # 3D points (one copy of objp per captured view)
    img_points = []  # matching 2D corner pixels per view
    image_size = None

    print(f"[info] Looking for a {CHESSBOARD[0]}x{CHESSBOARD[1]} chessboard. "
          "SPACE = capture, 'c' = calibrate+save, 'q' = quit.")

    with Camera(args.camera) as cam:
        while True:
            frame = cam.read()
            if frame is None:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            image_size = gray.shape[::-1]  # (width, height)

            found, corners = cv2.findChessboardCorners(gray, CHESSBOARD, None)
            display = frame.copy()
            if found:
                cv2.drawChessboardCorners(display, CHESSBOARD, corners, found)

            cv2.putText(display, f"captured: {len(obj_points)}",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                        (0, 255, 0), 2)
            cv2.imshow("calibration (SPACE=capture, c=save, q=quit)", display)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord(" ") and found:
                # Refine corners to sub-pixel accuracy before storing them.
                criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER,
                            30, 0.001)
                corners = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1),
                                           criteria)
                obj_points.append(objp)
                img_points.append(corners)
                print(f"[ok] captured view {len(obj_points)}")
            if key == ord("c"):
                break

    cv2.destroyAllWindows()

    if len(obj_points) < 5:
        print(f"[error] Only {len(obj_points)} views captured; need ~15+. "
              "Nothing saved.")
        return

    print(f"[info] Calibrating from {len(obj_points)} views...")
    rms, camera_matrix, dist_coeffs, _rvecs, _tvecs = cv2.calibrateCamera(
        obj_points, img_points, image_size, None, None
    )
    print(f"[ok] RMS reprojection error: {rms:.3f} px (lower is better; <1 good)")
    save_calibration(args.output, camera_matrix, dist_coeffs)
    print(f"[ok] saved calibration to {args.output}")
    print(f"     run:  py -3.14 main.py --calibration {args.output}")


if __name__ == "__main__":
    main()
