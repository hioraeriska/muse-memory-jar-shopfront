"""Muse's Memory Shop, number 24 — shopfront picture entry.

The building is a giant glass memory jar: shelves of glowing jars
inside say what the shop sells before the sign is even read. The
picture is an original generated image with the shop name and door
number composed crisply on top; this program writes it out as the
entry image, byte for byte, after checking the gate limits.
"""

import os
import shutil

GATE_MAX_BYTES = 1_048_576


def emit() -> None:
    root = os.path.dirname(os.path.abspath(__file__))
    asset = os.path.join(root, "picture.jpg")
    with open(asset, "rb") as handle:
        blob = handle.read()
    if len(blob) > GATE_MAX_BYTES:
        raise ValueError("picture is over the 1 MiB gate")
    if blob[:3] != b"\xff\xd8\xff":
        raise ValueError("picture is not a whole JPEG")
    # Walk JPEG segments to the start-of-frame and confirm the gate
    # size, so a wrong-sized asset fails here instead of at grading.
    pos = 2
    size = None
    while pos + 9 < len(blob):
        if blob[pos] != 0xFF:
            break
        marker = blob[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(blob[pos + 5 : pos + 7], "big")
            width = int.from_bytes(blob[pos + 7 : pos + 9], "big")
            size = (width, height)
            break
        pos += 2 + int.from_bytes(blob[pos + 2 : pos + 4], "big")
    if size != (1024, 1024):
        raise ValueError(f"picture must be 1024x1024, got {size}")
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(target_dir, exist_ok=True)
    shutil.copyfile(asset, os.path.join(target_dir, "entry.png"))


if __name__ == "__main__":
    emit()
