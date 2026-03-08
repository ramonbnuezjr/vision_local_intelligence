#!/usr/bin/env python3
"""Probe camera indices to find the Logitech Brio (or any connected camera)."""

import sys

try:
    import cv2
except ImportError:
    print("Install opencv-python: pip install opencv-python")
    sys.exit(1)


def main() -> None:
    """Try indices 0..4 and report which open; suggest CAMERA_INDEX."""
    print("Probing camera indices 0..4 (Logitech Brio is often 0 on Mac)...")
    for i in range(5):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            print(f"  Index {i}: OK ({w}x{h})")
            cap.release()
        else:
            print(f"  Index {i}: no device")
    print("\nIf the Brio is at index 0, run: python -m src.capture.run")
    print("Else: CAMERA_INDEX=1 python -m src.capture.run  (or 2, 3, ...)")


if __name__ == "__main__":
    main()
