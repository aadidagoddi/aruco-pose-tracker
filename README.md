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

**Phase 1 — basic detection.** Capture the webcam, detect ArUco markers, draw
their outlines and IDs on the live feed. Pose estimation (Phase 2), 3D scene
visualization (Phase 3), and polish/recording (Phase 4) come later.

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

## Run (Phase 1)

```powershell
py -3.14 main.py                 # default webcam (index 0)
py -3.14 main.py --camera 1      # use the second camera
py -3.14 main.py --dict 5X5_50   # use a different marker dictionary
```

Point the camera at a marker — you should see a green outline and the marker's ID
number, plus an FPS readout. Press **`q`** or **ESC** to quit.

> `--calibration` and `--record` are accepted but not yet implemented (Phase 2 /
> Phase 4).

## Project layout

```
main.py                 # entry point — Phase 1 capture -> detect -> draw loop
src/
  camera.py             # webcam capture wrapper
  detection.py          # ArUco detection (modern OpenCV 4.7+ API)
  pose.py               # pose estimation        (Phase 2 stub)
  visualization.py      # 3D scene display        (Phase 3 stub)
markers/
  generate_markers.py   # writes printable marker PNGs
docs/
  theory.md             # how detection / pose estimation work
  calibration.md        # why & how to calibrate the camera (Phase 2)
tests/
  test_pose.py          # Phase 1: detection self-test (no webcam needed)
```

## Quick test without a webcam

Confirms the detection pipeline is wired up by generating a marker in memory and
re-detecting it:

```powershell
py -3.14 tests/test_pose.py
```
