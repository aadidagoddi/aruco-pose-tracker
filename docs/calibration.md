# Camera calibration

## Why calibration is needed

Detection finds marker corners in pixels. To turn pixels into a real 3D pose we
need to know how *this specific camera* maps the 3D world onto its 2D sensor.
That mapping is captured by two things:

- **Camera matrix (intrinsics):** focal lengths `fx, fy` and the principal point
  `cx, cy`. Roughly, "how zoomed in is the lens and where is the image center."
- **Distortion coefficients:** real lenses bend straight lines (barrel/pincushion
  distortion). These coefficients model and undo that bending.

Without these, `solvePnP` can't produce a metrically correct pose — distances and
angles would be wrong.

## Two ways to get intrinsics

1. **Quick start (default):** if you run `main.py` without `--calibration`, it
   derives an approximate matrix from the frame size (`default_camera_matrix` in
   [../src/camera.py](../src/camera.py)) with zero distortion. Pose axes appear
   and move sensibly, but absolute distances may be off by tens of percent.
2. **Proper calibration:** run the included chessboard procedure once, then pass
   the saved file with `--calibration`.

## Proper calibration — step by step

1. **Print a chessboard.** Search "OpenCV chessboard 9x6" (9×6 *inner* corners =
   a 10×7-square board). Print it and tape it to something rigid and flat.
2. **Measure one square** with a ruler, in meters, and set `SQUARE_SIZE` near the
   top of [../calibrate_camera.py](../calibrate_camera.py). (If your board isn't
   9×6 inner corners, also update `CHESSBOARD`.)
3. **Capture views:**
   ```powershell
   py -3.14 calibrate_camera.py
   ```
   Hold the board so the whole grid is visible; when its corners light up press
   **SPACE** to capture. Grab ~15–20 views from varied angles, tilts, and
   distances (corners, edges, near, far). Press **`c`** to calibrate + save.
4. **Result:** writes `calibration.yaml` and prints an **RMS reprojection error**
   in pixels — under ~1.0 is good. Then run:
   ```powershell
   py -3.14 main.py --calibration calibration.yaml --marker-size 0.05
   ```

The file stores `camera_matrix` and `dist_coeffs` via OpenCV's `FileStorage`
(see `save_calibration` / `load_calibration` in
[../src/camera.py](../src/camera.py)).
