# Theory

> This document grows with the project. Phase 1 covers detection; the pose math
> is filled in during Phase 2.

## What is an ArUco marker?

An ArUco marker is a square fiducial: a thick black border surrounding an inner
grid of black/white cells that encode a binary number — the marker's **ID**. A
"dictionary" is a predefined set of these patterns. We use **`4X4_50`**: a 4×4
inner grid (16 bits, with redundancy for error detection) giving 50 unique IDs
(0–49).

The black border + a white "quiet zone" around the marker make the four corners
easy to find with high contrast. The patterns are chosen to be far apart in
Hamming distance, so a few misread cells still decode to the correct ID (and
rotations are distinguishable, which is what lets us recover orientation later).

## Phase 1 — detection

Detection, done entirely by OpenCV's ArUco module, is roughly:

1. **Threshold** the grayscale image to black/white (adaptive thresholding, so
   uneven lighting is tolerated).
2. **Find contours** and keep the ones that look like convex quadrilaterals —
   candidate marker borders.
3. **Perspective-unwarp** each candidate to a flat square and read the inner
   grid of bits.
4. **Match** those bits against the dictionary. If it matches a known ID (within
   the allowed error), it's a real marker; otherwise it's rejected.

The output we care about per marker:

- **`id`** — which marker it is.
- **`corners`** — the four corner positions in **pixel** coordinates, ordered
  clockwise from the top-left.

Those four corners are the entire input to pose estimation.

## Phase 2 — pose estimation (planned)

The four corners give us 2D image points. We also know the marker's real-world
geometry: a square of known side length lying flat, whose four corners have fixed
3D coordinates in the marker's own frame (e.g. `(±s/2, ±s/2, 0)`).

Recovering the marker's position and orientation is the **Perspective-n-Point
(PnP)** problem: find the rotation `rvec` and translation `tvec` that project the
known 3D corner points onto the observed 2D image points, given the camera's
intrinsic parameters. We'll solve it with `cv2.solvePnP`.

This requires **camera calibration** (the intrinsic matrix and lens distortion)
— see [calibration.md](calibration.md). The full derivation (pinhole camera
model, the projection equation, why calibration matters) will be written here in
Phase 2.
