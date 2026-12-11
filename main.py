#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

Writes the entry image to /output/entry.png.

The image: three pickles playing a secret late-night poker game on a jar
lid inside the fridge, lit by the fridge bulb - one bluffing smugly, one
sweating nervously, one clutching its cards. One frame, one joke, no words.

The program ships the finished image as fridge.png beside this file and
writes it out byte-identically, after checking it against the
competition gate (whole PNG, at most 1 MiB, at most 1024x1024 px).
No network, no randomness: every run produces the same file.
"""

import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "fridge.png")
OUTPUT = "/output/entry.png"

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

# sha256 of the shipped fridge.png, so a corrupted copy can never pass.
EXPECTED_SHA256 = "1ca13bf3b52cf773d9a2cdef80dac5113cdf24c39ea804ea4d339138c014e79c"


def read_png_size(data):
    """Return (width, height) from a PNG's IHDR chunk."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    with open(SOURCE, "rb") as f:
        data = f.read()

    if len(data) > MAX_BYTES:
        raise SystemExit("fridge.png is %d bytes, over the 1 MiB gate" % len(data))
    width, height = read_png_size(data)
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        raise SystemExit("fridge.png is %dx%d, over the 1024x1024 gate" % (width, height))
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit("fridge.png sha256 mismatch: %s" % digest)

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "wb") as f:
        f.write(data)

    # Read the file back: a partial or truncated write must never pass
    # silently, so the run fails unless the output is byte-identical.
    with open(OUTPUT, "rb") as f:
        written = f.read()
    if hashlib.sha256(written).hexdigest() != digest:
        raise SystemExit("output verification failed: /output/entry.png differs from fridge.png")

    print("wrote %s (%d bytes, %dx%d, sha256 %s)" % (OUTPUT, len(data), width, height, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
