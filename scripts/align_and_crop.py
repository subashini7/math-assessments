"""Straighten a photo of a sheet and write its answer and working crops.

    python3 scripts/align_and_crop.py <photo> <out dir> <spec dir> [--source NAME]
    python3 scripts/align_and_crop.py <photo> <out dir> <spec dir> <spec.json> <x,y>

The work is done by crop.py; this reads the photo and spec and writes the files:
straightened.jpg, <id>.png and <id>_working.png for every question, and
answer_boxes.png. It exits with the reason, ending "-> ask for retake", when the
photo cannot be cropped reliably.

--source NAME: the photo's original file name, when the image passed is a working
copy. A camera-page name carries the QR payload (see qr_read.decode).

The second form is a manual fallback for a QR that is printed but unreadable
(steep angle, written over): name the spec and say where the QR sits in this
image, as fractions "x,y" of width and height. Position is all the QR contributes
to geometry - which way is up, and which column is right.
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent.parent))   # the library is in the repository root
import json
import sys

import cv2
import numpy as np

import crop
import qr_read


def main(argv):
    source = None
    if "--source" in argv:
        i = argv.index("--source"); source = argv[i + 1]; del argv[i:i + 2]
    img = cv2.imread(argv[1]); out = argv[2]; specdir = argv[3]
    val, qpts = qr_read.decode(img, name=source)
    manual = len(argv) > 5
    if val:
        qc = qpts.mean(0)
        spec = json.load(open(f"{specdir}/Math_Practice_Test_{val.split('test=')[1].split('&')[0]}.json"))
        print("QR:", val)
    elif manual:
        fx, fy = (float(v) for v in argv[5].split(","))
        qc = np.array([fx * img.shape[1], fy * img.shape[0]], dtype=np.float32)
        spec = json.load(open(argv[4]))
        print(f"QR not decoded; using {argv[4]} with the QR stated at ({fx}, {fy})")
    else:
        sys.exit("QR not found -> ask for retake")
    try:
        got = crop.crop(img, spec, qc, decoded=bool(val), log=print)
    except crop.CannotCrop as e:
        sys.exit(str(e))
    cv2.imwrite(f"{out}/straightened.jpg", got["straightened"])
    for q in spec["questions"]:
        cv2.imwrite(f"{out}/{q['id']}.png", got["answers"][q["id"]])
        cv2.imwrite(f"{out}/{q['id']}_working.png", got["working"][q["id"]])
    cv2.imwrite(f"{out}/answer_boxes.png", got["sheet"])


if __name__ == "__main__":
    main(sys.argv)
