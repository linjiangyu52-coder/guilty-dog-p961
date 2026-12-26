#!/usr/bin/env python3
"""Santa's Belly Is New This Year.

Entry for make.fun's "Caught Red-Pawed: The Guilty Dog Christmas
Picture Contest": a corgi in a Santa suit sits at the head of the
ruined Christmas table, belly straining his coat buttons, a beard
of mashed potato on his chin with a drumstick bone poking out of
it, holding up the empty serving platter like a waiter. Gravy paw
prints lead across the tablecloth straight to him. He has never
seen this turkey before in his life.

Running this file validates the bundled picture against the contest
gate (a whole JPEG, 1024 by 1024, at most 1 MiB) and delivers it to
/output/entry.png, verifying the delivered copy byte for byte.
"""

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(HERE, "artwork.jpg")
TARGET = "/output/entry.png"
MAX_BYTES = 1048576
EDGE = 1024
FRAME_MARKERS = (0xC0, 0xC1, 0xC2)


def jpeg_size(blob):
    """Walk the JPEG segments and return the frame dimensions.

    Raises ValueError on anything that is not a well-formed JPEG
    stream: a bad opening, a lost segment trail, a segment length
    that runs past the end of the file, or no frame header at all.
    """
    if len(blob) < 4 or blob[:2] != b"\xff\xd8":
        raise ValueError("artwork.jpg does not open like a JPEG")
    if blob[-2:] != b"\xff\xd9":
        raise ValueError("artwork.jpg is truncated: no end-of-image marker")
    pos = 2
    while pos + 3 < len(blob):
        if blob[pos] != 0xFF:
            raise ValueError("JPEG segment trail lost at %d" % pos)
        marker = blob[pos + 1]
        if marker in FRAME_MARKERS:
            height = int.from_bytes(blob[pos + 5:pos + 7], "big")
            width = int.from_bytes(blob[pos + 7:pos + 9], "big")
            return width, height
        seg = int.from_bytes(blob[pos + 2:pos + 4], "big")
        if seg < 2 or pos + 2 + seg > len(blob):
            raise ValueError("JPEG segment at %d overruns the file" % pos)
        pos += 2 + seg
    raise ValueError("no frame header found in artwork.jpg")


def check_gate(blob):
    """Refuse anything the sealed scorer would call invalid."""
    if not blob:
        raise SystemExit("artwork.jpg is empty; Santa ate that too")
    if len(blob) > MAX_BYTES:
        raise SystemExit(
            "picture is %d bytes, gate allows %d" % (len(blob), MAX_BYTES))
    width, height = jpeg_size(blob)
    if (width, height) != (EDGE, EDGE):
        raise SystemExit(
            "picture is %dx%d, gate wants 1024x1024" % (width, height))
    return width, height


def deliver(blob):
    """Write the picture to the target atomically and read it back."""
    folder = os.path.dirname(TARGET)
    os.makedirs(folder, exist_ok=True)
    staging = TARGET + ".staging"
    with open(staging, "wb") as out:
        out.write(blob)
    os.replace(staging, TARGET)
    with open(TARGET, "rb") as fh:
        delivered = fh.read()
    digest = hashlib.sha256(blob).hexdigest()
    if hashlib.sha256(delivered).hexdigest() != digest:
        raise SystemExit("delivered copy does not match the picture")
    return digest


def main():
    with open(PICTURE, "rb") as fh:
        blob = fh.read()
    width, height = check_gate(blob)
    digest = deliver(blob)
    print("entry written to %s (%dx%d, %d bytes, sha256 %s)"
          % (TARGET, width, height, len(blob), digest[:16]))
    print("the turkey is gone; the belly remains")
    return 0


if __name__ == "__main__":
    sys.exit(main())
