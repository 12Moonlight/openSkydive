"""Measures a recording of the bar: where it is in each frame, and whether it jumps or blinks.

Development only, run by scripts/record-overlay.sh as
  uv run --with pillow --with numpy python scripts/overlay_frames.py <frames-dir>
The bar is found as a solid block that differs from the first frame (taken before it shows);
sparse changes behind it, such as text in other windows, are ignored.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

MIN_ROWS = 18  # a column belongs to the bar when this many of its pixels changed
THRESHOLD = 28  # how much a pixel must change, 0-255


def bar_box(frame: np.ndarray, background: np.ndarray) -> tuple[int, int, int, int] | None:
    changed = np.abs(frame.astype(int) - background.astype(int)).max(axis=2) > THRESHOLD
    columns = np.where(changed.sum(axis=0) >= MIN_ROWS)[0]
    if columns.size == 0:
        return None
    rows = np.where(changed[:, columns].any(axis=1))[0]
    return int(columns[0]), int(columns[-1]), int(rows[0]), int(rows[-1])


def main(folder: Path) -> None:
    paths = sorted(folder.glob("f*.png"))
    frames = [np.asarray(Image.open(p).convert("RGB")) for p in paths]
    background = frames[0]
    boxes = [bar_box(f, background) for f in frames]
    shown = [i for i, b in enumerate(boxes) if b is not None]
    if not shown:
        print("the bar never showed")
        return
    first, last = shown[0], shown[-1]
    blinks = [i for i in range(first, last + 1) if boxes[i] is None]
    jumps, lefts, widths = 0, set(), set()
    previous = None
    for i in range(first, last + 1):
        box = boxes[i]
        if box is None:
            continue
        left, right, _, _ = box
        lefts.add(left)
        widths.add(right - left)
        if previous is not None and abs(previous - left) > 2:
            jumps += 1
        previous = left
    print(f"frames={len(frames)} bar_frames={len(shown)} blinks={len(blinks)} sideways_jumps={jumps}")
    print(f"distinct_left_edges={len(lefts)} distinct_widths={len(widths)} widths={sorted(widths)}")
    for i in range(first, last + 1):
        print(i, boxes[i])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
