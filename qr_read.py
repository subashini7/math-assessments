"""Decode the sheet's QR, trying progressively harder before giving up.

Shared by `prepare_inbox.py` and `align_and_crop.py` so they cannot disagree
about whether a sheet has a readable code - they did, and the stricter one sent
a perfectly good sheet down the whole-page path.

A failed decode is expensive: the page is then read whole rather than as cropped
answer boxes, which is measurably worse. The printed QR is only 62pt, so in a
photo taken from any distance it lands on too few pixels for the detector;
upscaling alone recovers it.

Decoding is orientation-invariant - OpenCV reads a mirrored, rotated or
upside-down QR happily - so this works on the raw photo, before any rotation.

What it cannot fix, both seen on real sheets: a code the child has written over
(the margin beside it invites scratch working), and one too far out of focus to
resolve its modules.
"""
import re
from pathlib import Path

import cv2
import numpy as np


def _candidates(bgr):
    # Each harder version is made only when the ones before it have failed. Making
    # them all up front cost more than the decode itself on most photos, which read
    # as they are - and on a phone's browser, everything costs several times more.
    yield "as-is", bgr
    grey = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    made = {}

    def version(label):
        if label not in made:
            made[label] = bgr if label == "plain" else cv2.cvtColor(
                cv2.createCLAHE(3.0, (8, 8)).apply(grey) if label == "contrast" else
                cv2.addWeighted(grey, 1.8, cv2.GaussianBlur(grey, (0, 0), 3), -0.8, 0),
                cv2.COLOR_GRAY2BGR)
        return made[label]

    for scale in (2, 3):
        for label in ("plain", "contrast", "sharpened"):
            yield (f"{label} x{scale}",
                   cv2.resize(version(label), None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC))
    # Coloured marker over the code's white margin hides it from the detector (seen
    # on Test CC). The print is near-black in every channel and marker is not, so
    # take the brightest channel, close thin streaks, and keep only what is dark.
    ink = cv2.morphologyEx(bgr.max(axis=2), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    for cut in (120, 140, 100):
        yield (f"black print only (<{cut})",
               cv2.cvtColor(((ink > cut) * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR))


# The camera page (math-sheet-camera) saves a photo only after reading its QR, and
# names it after the payload: Test_BI_h0cbd864d_20261110-175830.jpg is
# mpt:test=BI&h=0cbd864d.
CAMERA_NAME = re.compile(r"Test_([A-Za-z]+)_h([0-9a-f]{8})_")


def decode(bgr, verbose=True, name=None):
    """(payload, points) in the ORIGINAL image's coordinates, or (None, None).

    `name` is the photo's file name. If no candidate decodes but OpenCV can still
    find the code, and the name is one the camera page wrote, the payload is taken
    from the name and the position from the photo. OpenCV located but would not
    decode the clear, sharp QR on Test BI that the camera page had just read."""
    det = cv2.QRCodeDetector()
    for label, img in _candidates(bgr):
        try:
            val, pts, _ = det.detectAndDecode(img)
        except cv2.error:
            continue
        if val and pts is not None:
            scale = img.shape[1] / float(bgr.shape[1])
            if verbose and label != "as-is":
                print(f"    QR needed {label} to decode", flush=True)
            return val, pts.reshape(-1, 2).astype(np.float32) / scale
    m = CAMERA_NAME.match(Path(name).name) if name else None
    if m:
        for label, img in _candidates(bgr):
            try:
                found, pts = det.detect(img)
            except cv2.error:
                continue
            if found and pts is not None:
                scale = img.shape[1] / float(bgr.shape[1])
                if verbose:
                    print("    QR found but not decoded; using the payload in the file name", flush=True)
                return f"mpt:test={m[1]}&h={m[2]}", pts.reshape(-1, 2).astype(np.float32) / scale
    return None, None


def payload(bgr, verbose=True, name=None):
    return decode(bgr, verbose, name)[0]
