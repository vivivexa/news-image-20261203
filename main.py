# main.py — news-image-20261203 entry program (Python 3.13, standard library only)
#
# Writes the entry image to /output/entry.png. The image itself (entry.png,
# held in this repository) is a 1024x1024 front page summing up Thursday
# 3 December 2026: 54 dated stories across 12 regions, 16 drawn scenes, a
# pin map, a numbers band and an explicit date-check strip.
#
# The program copies the repository image byte for byte, after checking the
# PNG signature and the IHDR dimensions, so both grading runs write exactly
# the same bytes. No network, no clock, no randomness.

import os
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
MAX_EDGE = 1024


def repo_dir():
    return os.path.dirname(os.path.abspath(__file__))


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.png")


def read_image():
    path = os.path.join(repo_dir(), "entry.png")
    with open(path, "rb") as fh:
        return fh.read()


def check_png(data):
    if len(data) == 0 or len(data) > MAX_BYTES:
        raise ValueError("image size out of range")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("not a PNG")
    if data[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width == 0 or height == 0 or width > MAX_EDGE or height > MAX_EDGE:
        raise ValueError("image dimensions out of range")
    # Walk the chunk list so a truncated file fails here, not at the gate:
    # every chunk must fit, and the walk must end exactly at IEND.
    pos = len(PNG_SIGNATURE)
    while pos + 12 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            raise ValueError("truncated PNG chunk")
        pos = end
        if kind == b"IEND":
            if pos != len(data):
                raise ValueError("trailing bytes after IEND")
            return width, height
    raise ValueError("missing IEND chunk")


def main():
    data = read_image()
    check_png(data)
    dest = output_path()
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "wb") as fh:
        fh.write(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
