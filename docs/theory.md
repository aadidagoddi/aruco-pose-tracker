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

## Phase 2 — pose estimation

The four corners give us 2D image points. We also know the marker's real-world
geometry: a square of known side length lying flat, whose four corners have fixed
3D coordinates in the marker's own frame, centered at the origin:

```
top-left  (-s/2, +s/2, 0)     top-right (+s/2, +s/2, 0)
bot-left  (-s/2, -s/2, 0)     bot-right (+s/2, -s/2, 0)
```

(see `marker_object_points` in [../src/pose.py](../src/pose.py); the order must
match the clockwise corner order ArUco returns.)

### The pinhole camera model

A 3D point `X = (X, Y, Z)` in the camera frame projects to a pixel `(u, v)` by:

```
       [u]       [fx  0  cx] [X]
   s · [v]   =   [ 0 fy  cy] [Y]      i.e.   s·x = K · X
       [1]       [ 0  0   1] [Z]
```

`K` is the **camera (intrinsic) matrix**: `fx, fy` are focal lengths in pixels,
`(cx, cy)` is the principal point (≈ image center). `s` is the unknown depth
scale. Real lenses also bend rays (**distortion**), modeled by extra
coefficients that `K` alone doesn't capture.

### Perspective-n-Point (PnP)

A marker seen by the camera is first rotated/translated from its own frame into
the camera frame by an unknown pose `(R, t)`:

```
   X_camera = R · X_marker + t
```

So the full projection of a known marker corner is `s·x = K · (R·X_marker + t)`.
We know `K` (from calibration), `X_marker` (the template above), and the observed
`x` (detected pixels). **PnP** solves for the pose `(R, t)` that best reprojects
all four corners onto their observed pixels. We call `cv2.solvePnP` with the
`SOLVEPNP_IPPE_SQUARE` flag, which is purpose-built for a planar square.

Outputs:
- **`tvec`** = `t`, the marker center's position in the camera frame. `tvec[2]`
  is the depth (distance in front of the camera), in the same units as the
  marker side length you pass in.
- **`rvec`** = `R` as a compact Rodrigues axis-angle vector (`cv2.Rodrigues`
  turns it into a 3×3 matrix).

We then draw the pose with `cv2.drawFrameAxes` (red = X, green = Y, blue = Z out
of the marker face).

### Why calibration matters

The pose math assumes `K` and the distortion are correct. With a wrong `K` the
*shape* of the pose is still plausible but absolute **distances are off** — which
is exactly the trade-off between the approximate default and a real calibration.
See [calibration.md](calibration.md).

### Limitations to be aware of

- **Planar ambiguity:** a small, nearly fronto-parallel square has two poses that
  project almost identically, so orientation can "flip" frame to frame. Bigger
  markers / steeper viewing angles reduce this.
- **Scale = your input:** `tvec` is only metric if `--marker-size` matches the
  real printed size.
- **Depth is the least certain axis:** distance (z) is noisier than the in-image
  x/y position.
