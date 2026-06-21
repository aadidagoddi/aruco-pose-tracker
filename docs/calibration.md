# Camera calibration

> Placeholder — fleshed out in Phase 2. Phase 1 (detection only) does **not**
> need calibration.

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

## Planned approach (Phase 2)

1. **Quick start:** use a reasonable default/approximate intrinsic matrix derived
   from the frame resolution and an assumed field of view, with zero distortion.
   Good enough to see pose axes appear and move sensibly.
2. **Proper calibration:** print an OpenCV chessboard, capture ~15–20 photos at
   varied angles, and run `cv2.calibrateCamera` to estimate intrinsics +
   distortion. Save the result to a YAML file and load it via `--calibration`.

Step-by-step instructions and the calibration script will be added here in Phase 2.
