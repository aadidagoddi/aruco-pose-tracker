"""aruco-pose-tracker — entry point.

PHASE 1: open the webcam and detect ArUco markers (outlines + IDs).
PHASE 2: estimate each marker's 3D pose and draw an X/Y/Z axis on it, plus its
distance from the camera. The 3D scene view is still Phase 3.

Run it:

    py -3.14 main.py                          # default webcam, approx calibration
    py -3.14 main.py --camera 1               # use the second camera
    py -3.14 main.py --dict 5X5_50            # different marker dictionary
    py -3.14 main.py --marker-size 0.05       # real marker side length in METERS
    py -3.14 main.py --calibration cal.yaml   # use a proper calibration file

Press 'q' or ESC in the video window to quit.

You need something to point the camera at — generate test markers first:

    py -3.14 markers/generate_markers.py

then display one of the PNGs on your phone screen or print it.
"""

import argparse
import time

import cv2

from src.camera import (
    Camera,
    default_camera_matrix,
    load_calibration,
)
from src.detection import ArucoDetector
from src.pose import estimate_pose, draw_axes


def parse_args():
    parser = argparse.ArgumentParser(
        description="ArUco pose tracker — detect markers and estimate 3D pose."
    )
    parser.add_argument(
        "--camera", type=int, default=0,
        help="Camera index (0 = default/built-in webcam, 1 = next camera, ...).",
    )
    parser.add_argument(
        "--dict", default="4X4_50", dest="dictionary",
        help="ArUco dictionary name (e.g. 4X4_50, 5X5_50). Default: 4X4_50.",
    )
    parser.add_argument(
        "--marker-size", type=float, default=0.05, dest="marker_size",
        help="Physical marker side length in METERS (default 0.05 = 5cm). "
             "Pose distances are reported in these units, so measure your "
             "printed marker for accurate numbers.",
    )
    parser.add_argument(
        "--calibration", default=None,
        help="Path to a camera calibration YAML (from calibrate_camera.py). "
             "If omitted, an approximate calibration is derived from the frame "
             "size — poses are roughly right but distances may be off.",
    )
    # Deferred to Phase 4; accepted but ignored for now.
    parser.add_argument(
        "--record", default=None,
        help="(Phase 4) Path to save an output video. Ignored for now.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if args.record:
        print("[note] --record is not implemented yet (Phase 4). Ignoring it.")

    detector = ArucoDetector(args.dictionary)

    # Simple FPS estimate using a smoothed frame time, just for an on-screen
    # readout so you can see how fast detection runs.
    prev_t = time.time()
    fps = 0.0

    # The Camera context manager guarantees the webcam is released even if an
    # error is thrown inside the loop.
    with Camera(args.camera) as cam:
        print(f"[ok] Camera {args.camera} opened "
              f"({cam.width}x{cam.height}). Press 'q' or ESC to quit.")

        # Decide which camera intrinsics to use. A real calibration file gives
        # accurate distances; the approximate default lets you run immediately.
        if args.calibration:
            camera_matrix, dist_coeffs = load_calibration(args.calibration)
            print(f"[ok] Loaded calibration from {args.calibration}.")
        else:
            camera_matrix, dist_coeffs = default_camera_matrix(
                cam.width, cam.height
            )
            print("[note] Using APPROXIMATE calibration (no --calibration "
                  "given). Pose shape is right; distances may be off.")

        # Axis length to draw on each marker — half the marker size reads well.
        axis_length = args.marker_size * 0.5

        while True:
            frame = cam.read()
            if frame is None:
                print("[warn] Failed to read a frame; stopping.")
                break

            # --- Phase 1: detect markers ---
            corners, ids = detector.detect(frame)
            detector.draw(frame, corners, ids)

            # --- Phase 2: estimate + draw pose for each marker ---
            if ids is not None and len(corners) > 0:
                poses = estimate_pose(
                    corners, args.marker_size, camera_matrix, dist_coeffs
                )
                for marker_corners, (rvec, tvec) in zip(corners, poses):
                    if rvec is None:
                        continue
                    draw_axes(frame, camera_matrix, dist_coeffs,
                              rvec, tvec, axis_length)
                    # Label the marker with its distance (z = depth in front of
                    # the camera). Place the text near the marker's first corner.
                    distance = float(tvec.ravel()[2])
                    x, y = marker_corners.reshape(4, 2)[0]
                    cv2.putText(
                        frame, f"{distance:.2f}m",
                        (int(x), int(y) - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2,
                    )

            # --- on-screen overlay (FPS + which IDs are visible) ---
            now = time.time()
            dt = now - prev_t
            prev_t = now
            if dt > 0:
                # Exponential smoothing so the number doesn't jitter wildly.
                fps = 0.9 * fps + 0.1 * (1.0 / dt)

            id_list = (
                ", ".join(str(int(i)) for i in ids.flatten())
                if ids is not None else "none"
            )
            cv2.putText(
                frame, f"FPS: {fps:4.1f}   IDs: {id_list}",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2,
            )

            cv2.imshow("aruco-pose-tracker", frame)

            # waitKey(1) waits 1ms for a keypress AND is what actually lets the
            # window repaint — without a waitKey the window stays blank/frozen.
            # The & 0xFF masks off extra bits some platforms add to the keycode.
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q") or key == 27:  # 'q' or ESC
                break

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
