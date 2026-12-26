#!/usr/bin/env python3
"""Dinner Is Served (The Skeleton Course).

Entry for "Caught Red-Pawed: The Guilty Dog Christmas Picture Contest"
on make.fun.

The picture: a golden retriever in a waiter's bow tie presents the
picked-clean turkey skeleton on a silver platter, shrugging with
wide innocent eyes while gravy drips from his muzzle and cranberry
paw prints cross the ruined Christmas tablecloth.

The program validates the artwork against the contest gate
(a whole PNG or JPEG, at most 1 MiB, 1024x1024) and writes it to
/output/entry.png.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARTWORK = os.path.join(HERE, "artwork.jpg")
OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def jpeg_size(data: bytes):
    """Return (width, height) from a JPEG's SOF marker, or None."""
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + length
    return None


def main() -> int:
    with open(ARTWORK, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        print(f"artwork too large: {len(data)} > {MAX_BYTES}", file=sys.stderr)
        return 1
    size = jpeg_size(data)
    if size != EXPECTED:
        print(f"artwork size {size} != {EXPECTED}", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "wb") as fh:
        fh.write(data)
    print(f"wrote {OUTPUT}: {size[0]}x{size[1]} JPEG, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
