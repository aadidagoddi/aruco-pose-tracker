"""Generate printable ArUco marker images.

You can't detect markers without markers to look at. This script writes a few
PNGs you can either print on paper or just display on a phone/second monitor and
point your webcam at.

Modern API note: the function is cv2.aruco.generateImageMarker(...). The OLD
name cv2.aruco.drawMarker(...) is gone in OpenCV 4.7+.

Run:

    py -3.14 markers/generate_markers.py

Output: marker_4X4_50_id00.png ... id03.png written next to this script.
"""

import os

import cv2

# Where to write the PNGs — the same folder this script lives in.
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

# Must match the dictionary you detect with (default in the app is 4X4_50).
DICTIONARY = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)

# Side length of the marker image, in pixels. Bigger = crisper when printed.
MARKER_PX = 600

# A white "quiet zone" border around the marker. ArUco detection REQUIRES some
# white space around the black border, or it can't find the marker edges.
BORDER_PX = 60

# Which marker IDs to generate (0..49 are valid for the 4X4_50 dictionary).
IDS_TO_GENERATE = [0, 1, 2, 3]


def generate():
    for marker_id in IDS_TO_GENERATE:
        # Draw the raw marker (black/white square, no border yet).
        marker = cv2.aruco.generateImageMarker(DICTIONARY, marker_id, MARKER_PX)

        # Add a white border (quiet zone) so detection works reliably.
        bordered = cv2.copyMakeBorder(
            marker,
            BORDER_PX, BORDER_PX, BORDER_PX, BORDER_PX,
            cv2.BORDER_CONSTANT, value=255,  # 255 = white (grayscale image)
        )

        filename = os.path.join(
            OUTPUT_DIR, f"marker_4X4_50_id{marker_id:02d}.png"
        )
        cv2.imwrite(filename, bordered)
        print(f"[ok] wrote {filename}")


if __name__ == "__main__":
    generate()
    print("\nDisplay or print one of these, then run:  py -3.14 main.py")
