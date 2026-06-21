"""aruco-pose-tracker — entry point.

PHASE 1: open the webcam, detect ArUco markers in every frame, and draw their
outlines + IDs on the live video. No pose estimation or 3D scene yet — those
arrive in later phases.

Run it:

    py -3.14 main.py                 # default webcam (index 0), 4X4_50 markers
    py -3.14 main.py --camera 1      # use the second camera
    py -3.14 main.py --dict 5X5_50   # use a different marker dictionary

Press 'q' or ESC in the video window to quit.

You need something to point the camera at — generate test markers first:

    py -3.14 markers/generate_markers.py

then display one of the PNGs on your phone screen or print it.
"""

import argparse
import time

import cv2

from src.camera import Camera
from src.detection import ArucoDetector


def parse_args():
    parser = argparse.ArgumentParser(
        description="ArUco pose tracker — Phase 1 (detection only)."
    )
    parser.add_argument(
        "--camera", type=int, default=0,
        help="Camera index (0 = default/built-in webcam, 1 = next camera, ...).",
    )
    parser.add_argument(
        "--dict", default="4X4_50", dest="dictionary",
        help="ArUco dictionary name (e.g. 4X4_50, 5X5_50). Default: 4X4_50.",
    )
    # The following flags from the project spec belong to later phases. They are
    # accepted-but-ignored placeholders so the CLI shape is stable; wiring comes
    # in Phase 2 (--calibration) and Phase 4 (--record).
    parser.add_argument(
        "--calibration", default=None,
        help="(Phase 2) Path to a camera calibration YAML. Ignored in Phase 1.",
    )
    parser.add_argument(
        "--record", default=None,
        help="(Phase 4) Path to save an output video. Ignored in Phase 1.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if args.calibration or args.record:
        print("[note] --calibration/--record are not implemented yet "
              "(Phase 2/4). Continuing with detection only.")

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

        while True:
            frame = cam.read()
            if frame is None:
                print("[warn] Failed to read a frame; stopping.")
                break

            # --- the actual Phase 1 work ---
            corners, ids = detector.detect(frame)
            detector.draw(frame, corners, ids)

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

            cv2.imshow("aruco-pose-tracker (Phase 1)", frame)

            # waitKey(1) waits 1ms for a keypress AND is what actually lets the
            # window repaint — without a waitKey the window stays blank/frozen.
            # The & 0xFF masks off extra bits some platforms add to the keycode.
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q") or key == 27:  # 'q' or ESC
                break

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
