# aruco-pose-tracker

Real-time 3D pose estimation of ArUco markers using a standard webcam, with 3D
visualization and a foundation for marker-based world tracking in AR systems.

> **Motivation.** Many AR systems use fiducial markers like ArUco tags for
> absolute position tracking in known environments. This project implements
> marker-based pose estimation (on top of OpenCV's ArUco module) to understand
> the math and limitations of the approach, as preparation for integrating it
> into larger spatial computing systems. It's honest groundwork, not a finished
> product.

## Status

- **Phase 1 — basic detection** ✅ — capture the webcam, detect ArUco markers,
  draw their outlines and IDs.
- **Phase 2 — pose estimation** ✅ — estimate each marker's 3D pose with
  `solvePnP` and draw an X/Y/Z axis + distance on it. Camera calibration via a
  chessboard (`calibrate_camera.py`), or an approximate default.
- **Phase 3 — 3D scene visualization** ⬜ — next.
- **Phase 4 — polish / recording** ⬜.

## Requirements

- Python 3.10+ (developed on 3.14)
- `opencv-contrib-python` (the ArUco module is in the *contrib* package — plain
  `opencv-python` will not work)
- NumPy

## Install

Global install (per this project's setup):

```powershell
py -3.14 -m pip install --user opencv-contrib-python numpy
```

Or from the pinned list:

```powershell
py -3.14 -m pip install --user -r requirements.txt
```

(`matplotlib` in `requirements.txt` is only used from Phase 3 onward.)

## Get some markers to look at

You need a marker in front of the camera. Generate a few printable PNGs:

```powershell
py -3.14 markers/generate_markers.py
```

This writes `markers/marker_4X4_50_id00.png` … `id03.png`. Print one, or just
open it on your phone / a second screen.

## Run

```powershell
py -3.14 main.py                          # default webcam, approximate calibration
py -3.14 main.py --camera 1               # use the second camera
py -3.14 main.py --dict 5X5_50            # different marker dictionary
py -3.14 main.py --marker-size 0.05       # real marker side length in METERS
py -3.14 main.py --calibration calibration.yaml   # use a proper calibration
```

Point the camera at a marker — you should see a green outline, the marker's ID,
an FPS readout, **plus a red/green/blue 3D axis on the marker and its distance in
meters**. Press **`q`** or **ESC** to quit.

> **Distances are only accurate if** (a) `--marker-size` matches your printed
> marker's real side length, and (b) you've calibrated the camera (otherwise an
> approximate calibration is used). See below.

## Calibrate the camera (optional, for accurate distances)

```powershell
py -3.14 calibrate_camera.py        # capture chessboard views -> calibration.yaml
```

Full instructions in [docs/calibration.md](docs/calibration.md).

> `--record` is accepted but not yet implemented (Phase 4).

## Project layout

```
main.py                 # entry point — capture -> detect -> pose -> draw loop
calibrate_camera.py     # chessboard calibration -> calibration.yaml
src/
  camera.py             # webcam capture + calibration load/save/default
  detection.py          # ArUco detection (modern OpenCV 4.7+ API)
  pose.py               # pose estimation (solvePnP) + axis drawing
  visualization.py      # 3D scene display        (Phase 3 stub)
markers/
  generate_markers.py   # writes printable marker PNGs
docs/
  theory.md             # how detection / pose estimation work (incl. the math)
  calibration.md        # why & how to calibrate the camera
tests/
  test_pose.py          # detection + pose self-tests (no webcam needed)
```

## Quick test without a webcam

Confirms the detection pipeline is wired up by generating a marker in memory and
re-detecting it:

```powershell
py -3.14 tests/test_pose.py
```
