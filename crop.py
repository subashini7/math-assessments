"""Straighten a photo of a sheet and cut out its answer and working boxes.

Data in, data out: an image and the sheet's spec go in, images come out. Nothing is
read from or written to disk; `align_and_crop.py` is the command that does that.

The ten printed answer boxes are the alignment targets. Which way is up, and which
column is right, come from where the QR sits (top right).
"""
import cv2
import numpy as np

PW, PH = 595.28, 841.89
MX0, MY0, MW, MH = 26, 26, PW - 52, PH - 52
YQR = 0.0468                                # QR centre y, in the regions' frame
# On 66 sheets cropped correctly the QR, mapped back onto the page, lands within 25
# points of (515, 76); one row is about 134.
QR_PAGE, QR_TOLERANCE = np.array([515.3, 75.6]), 40
S = 2.0                                     # straightened pixels per point
# Children write past the box: a denominator below it, a word off the right end,
# an exponent above. A crop of the box alone cut those off, and the reader then
# saw "3/1" for 3/100 or "24(2+3" for 24(2+3). A box is about 263 x 60 here;
# there are about 36 pixels below it before the next question's frame, and 44 to
# its right before the next column or the page edge. The "Answer" label is on
# its left.
ANSWER_PAD = (20, 40, 34, 8)                # top, right, bottom, left


class CannotCrop(Exception):
    """The photo cannot be cropped reliably; the message says why, and ends with
    what to do ("-> ask for retake")."""


def find_boxes(img, close=0, contrast=15):
    """Answer box candidates: thick-bordered rectangles 2.2 to 7 times as wide as
    tall, one per box, in the dominant size group. `close` > 0 first bridges gaps
    in the borders up to that many pixels wide. A lower `contrast` takes fainter
    lines for ink: what a soft, out-of-focus photo needs."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    th = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 31, contrast)
    if close:
        th = cv2.morphologyEx(th, cv2.MORPH_CLOSE, np.ones((close, close), np.uint8))
    cnts, _ = cv2.findContours(th, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    area_img = g.size
    cand = []
    for c in cnts:
        a = cv2.contourArea(c)
        if not (0.0008 * area_img < a < 0.03 * area_img):
            continue
        ap = cv2.approxPolyDP(c, 0.03 * cv2.arcLength(c, True), True)
        if len(ap) != 4 or not cv2.isContourConvex(ap):
            continue
        (w, h) = cv2.minAreaRect(ap)[1]
        if 2.2 < max(w, h) / max(1, min(w, h)) < 7:
            cand.append((ap.reshape(-1, 2).astype(np.float32), a))
    boxes = []
    for q, a in sorted(cand, key=lambda t: -t[1]):            # keep outer contour per box
        if all(np.linalg.norm(q.mean(0) - b.mean(0)) > 30 for b in boxes):
            boxes.append(q)
    # Keep the dominant similar-size group (drop stray rectangles)
    areas = np.array([cv2.contourArea(b) for b in boxes])
    med = np.median(areas)
    return [boxes[i] for i in range(len(boxes)) if 0.5 * med < areas[i] < 2.5 * med]


def _long_edge_angle(b):
    e = max((b[(k + 1) % 4] - b[k] for k in range(4)), key=np.linalg.norm)
    return np.arctan2(e[1], e[0])


# A box border is a printed line about 3 pixels wide at 2000 px. In a soft photo
# (a phone's live camera frame, shrunk) it can fade for a pixel or two, and a box
# with a gap is not a closed rectangle: a sheet a newer phone photographed showed 4
# of its 10 boxes. Closing the gaps found 9 or 10. Tried only after the photo has
# failed as it is, so a photo that crops is never changed by it.
#
# An out-of-focus photo blurs the borders into the paper instead: one showed 3
# boxes, and taking fainter lines for ink found 9. Tried last.
#
# Each later look is (gaps closed up to, contrast). Every one goes through every
# check, so a look that finds the wrong boxes is refused, not cropped.
LOOKS = ((3, 15), (5, 15), (0, 10), (5, 10), (0, 7), (5, 7))


def crop(img, spec, qr_centre, decoded=True, log=lambda *a: None):
    """Straighten `img` (BGR) onto the page of `spec`, and cut out every question's
    answer and working region. See _crop. If the boxes as found cannot be used, they
    are found again with small gaps in their borders closed, and tried once more
    with every check."""
    try:
        return _crop(img, spec, qr_centre, decoded, log, find_boxes(img))
    except CannotCrop as first:
        for k, c in LOOKS:
            boxes = find_boxes(img, close=k, contrast=c)
            log(f"{first}; looking again" + (f" with gaps of up to {k} pixels in the box borders closed" if k else "")
                + (f"{' and' if k else ''} fainter lines taken for ink (contrast {c})" if c != 15 else ""))
            try:
                return _crop(img, spec, qr_centre, decoded, log, boxes)
            except CannotCrop:
                continue
        raise first


def _crop(img, spec, qr_centre, decoded, log, boxes):
    """Straighten `img` (BGR) onto the page of `spec`, and cut out every question's
    answer and working region.

    `qr_centre` is where the QR is in `img`, in pixels. `decoded` is False when
    nobody read it and the position was stated by hand: then all ten boxes must be
    found, and the QR position check is skipped. `log` receives the progress lines
    the command prints.

    Returns {"straightened", "answers": {id: image}, "working": {id: image},
    "sheet": all ten answers in one image}. Raises CannotCrop.
    """
    qc = np.asarray(qr_centre, dtype=np.float32)
    if not boxes:
        raise CannotCrop("no answer boxes found -> ask for retake")
    C = np.array([b.mean(0) for b in boxes])

    # Axes from the boxes themselves. Every answer box is a wide rectangle printed
    # horizontally, so their long edges give the page's horizontal direction even
    # when only a few boxes are found. (The spread of the box centres, used before,
    # is skewed by an uneven set: six boxes under a shadow put it 30 degrees off,
    # the QR then sat almost level with the middle, and the columns were swapped -
    # every answer filed under the other column's question, with no error.)
    ang = np.array([_long_edge_angle(b) for b in boxes])
    th = 0.5 * np.arctan2(np.sin(2 * ang).mean(), np.cos(2 * ang).mean())   # edges have no sign
    h_ax = np.array([np.cos(th), np.sin(th)]); v_ax = np.array([-h_ax[1], h_ax[0]])
    mu = C.mean(0)
    up = v_ax * np.sign(np.dot(qc - mu, v_ax))                       # toward the QR = page top

    # Columns: split the box centres along the horizontal at the widest gap. The
    # two columns sit about two box-widths apart; boxes within one barely differ.
    bw_px = float(np.median([max(np.linalg.norm(b[(k + 1) % 4] - b[k]) for k in range(4)) for b in boxes]))
    x = (C - mu) @ h_ax
    order_x = np.argsort(x); gaps = np.diff(x[order_x])
    if len(gaps) == 0 or gaps.max() < bw_px:
        raise CannotCrop("answer boxes found in one column only -> ask for retake")
    k = int(np.argmax(gaps))
    lo, hi = order_x[:k + 1], order_x[k + 1:]
    mid = (x[lo].mean() + x[hi].mean()) / 2
    # The QR sits above the right column, so it lies clearly on the right half.
    # If it does not, the frame is unreliable and a swap would be silent.
    qx = float((qc - mu) @ h_ax) - mid
    if abs(qx) < 0.25 * (x[hi].mean() - x[lo].mean()):
        raise CannotCrop("cannot tell which column is right from the QR position -> ask for retake")
    right = h_ax * np.sign(qx)
    pu = (C - mu) @ up
    col = np.zeros(len(C), int); col[hi if qx > 0 else lo] = 1      # 1 = right column
    log(f"boxes found: {len(boxes)}  (left col {sum(col==0)}, right col {sum(col==1)})")
    # A stated QR position is only approximate, and with a box missing the rows are
    # anchored on it - so a slightly wrong position could file every answer one row
    # off without any error. Full columns need no anchor; insist on them.
    if not decoded and not (sum(col == 0) == 5 and sum(col == 1) == 5):
        raise CannotCrop("QR not decoded: the manual fallback needs all ten answer boxes -> ask for retake")
    # Row pitch, measured across both columns and robust to gaps in either.
    Y = [spec["questions"][r * 2]["regions"]["answer"][1]
         + spec["questions"][r * 2]["regions"]["answer"][3] / 2 for r in range(5)]
    SPN = float(np.median(np.diff(Y)))                               # row pitch, normalised
    # Box widths: every answer box is printed the same size, and in a photo the size
    # changes only gradually from row to row.
    widths = np.array([max(np.linalg.norm(b[(k + 1) % 4] - b[k]) for k in range(4)) for b in boxes])
    # Anchor rows on the QR, not on the topmost box found. If the top box of a column
    # is missed, "first box = row 0" shifts every crop in that column by one row and
    # silently files each answer under the wrong question.
    puq = float((qc - mu) @ up)

    def assign(use):
        """Rows for the boxes in `use`: ({column: (box indices, rows)}, None), or
        (None, why not)."""
        steps_all = []                      # row pitch, across both columns, robust to gaps
        for ci in (0, 1):
            idx = np.where((col == ci) & use)[0]
            if len(idx) >= 2:
                steps_all += list(-np.diff(pu[idx[np.argsort(-pu[idx])]]))
        if not steps_all:
            return None, "too few answer boxes to find the row pitch -> ask for retake"
        sp0 = np.median(steps_all)
        mult = np.round(np.array(steps_all) / sp0); mult[mult == 0] = 1
        sp = float(np.median(np.array(steps_all) / mult))            # one row, in pixels
        plan = {}
        for ci in (0, 1):
            idx = np.where((col == ci) & use)[0]
            if len(idx) < 2:
                continue
            order = idx[np.argsort(-pu[idx])]                        # top to bottom
            if len(order) == 5:
                # A full column needs no anchor: five boxes top-to-bottom are rows 0-4.
                # The QR formula assumes a uniform row pitch, which a steeply angled
                # photo breaks - near rows are taller than far ones, so the median pitch
                # mis-rounds the top row and two boxes collide. Seen on a real sheet.
                rows = np.arange(5)
            else:
                rows = np.round((puq - pu[order]) / sp - (Y[0] - YQR) / SPN).astype(int)
            if len(set(rows)) != len(rows) or rows.min() < 0 or rows.max() > 4:
                return None, f"column {ci}: rows {[int(r) for r in rows]} are not a sane 0-4 -> ask for retake"
            plan[ci] = (order, rows)
        return plan, None

    use = np.ones(len(boxes), bool)
    plan, problem = assign(use)
    if problem:
        # Something that is not an answer box got in: half of a box a stroke has split,
        # a rectangle the child drew, a picture. It is unlike the column's real boxes,
        # which are all the same printed size. Drop what is far from the column's usual
        # width and try once more. Only a sheet that has already failed gets here, and
        # the QR check below still has to pass.
        for ci in (0, 1):
            idx = np.where(col == ci)[0]
            if len(idx) >= 3:
                use[idx] = np.abs(widths[idx] / np.median(widths[idx]) - 1) <= 0.2
        if not use.all():
            plan2, _ = assign(use)
            if plan2 is not None:
                log(f"dropped {int((~use).sum())} box(es) unlike the others in their column")
                plan, problem = plan2, None
    if problem:
        raise CannotCrop(problem)
    src, dst, used_rows = [], [], []
    for ci, (order, rows) in plan.items():
        for i, r in zip(order, rows):
            q = spec["questions"][r * 2 + ci] if r * 2 + ci < 10 else None
            if q is None:
                continue
            x, y, w, h = q["regions"]["answer"]
            page = np.float32([[x, y], [x + w, y], [x + w, y + h], [x, y + h]])
            page = page * [MW, MH] + [MX0, MY0]
            b = boxes[i]; d = b - b.mean(0)
            u, r_ = d @ up, d @ right
            tl = b[np.argmax(u - r_)]; tr = b[np.argmax(u + r_)]; br = b[np.argmax(-u + r_)]; bl = b[np.argmax(-u - r_)]
            src += list(page); dst += [tl, tr, br, bl]
            used_rows.append(int(r))
    Hm, inl = cv2.findHomography(np.float32(src), np.float32(dst), cv2.RANSAC, 10)
    log("alignment points:", len(src), "inliers:", int(inl.sum()))
    # Check the result against the QR. With boxes missing, rows are worked out from
    # the QR and the row pitch, and on a photo at an angle that can come out one row
    # off: every answer then lands under the wrong question, with no other error
    # (Test AT). Mapped back onto the page, the QR then sits a row away from where it
    # is printed.
    if decoded:
        at = cv2.perspectiveTransform(np.float32([[qc]]), np.linalg.inv(Hm))[0, 0]
        off = float(np.linalg.norm(at - QR_PAGE))
        log(f"QR lands {off:.0f} points from where it is printed")
        if off > QR_TOLERANCE:
            raise CannotCrop("answer boxes do not line up with the QR: rows may be off by one -> ask for retake")
    quality = measure(Hm, inl, src, dst, used_rows, spec, img.shape)
    log("fit: " + ", ".join(f"{k} {v}" for k, v in quality.items()))
    # The QR check above only shows the top of the page lines up. A photo can pass it
    # and still be straightened wrongly lower down: on a phone, one sheet's last four
    # answers drifted into the next question's space, and a blurred, angled photo
    # gave crops of the wrong boxes and of the table under the sheet. On the 84 photos
    # that crop correctly, at least 4 boxes always land within 12 points of where they
    # are printed, reaching row 1 or higher and row 3 or lower, and no answer falls
    # outside the photo.
    if quality["outside_pt"] > 2:
        raise CannotCrop("part of the sheet is outside the photo -> ask for retake")
    fits = quality["rows_fit"]
    if quality["boxes_fit"] < 4 or not fits or fits[0] > 1 or fits[1] < 3:
        raise CannotCrop("too few answer boxes line up from the top of the page to the bottom -> ask for retake")
    warp = cv2.warpPerspective(img, Hm @ np.diag([1 / S, 1 / S, 1]), (int(PW * S), int(PH * S)),
                               flags=cv2.WARP_INVERSE_MAP)

    def cut(region, pad=8):
        """`pad` in straightened pixels: one number, or (top, right, bottom, left)."""
        t, r, b, l = (pad,) * 4 if isinstance(pad, int) else pad
        x, y, w, h = region
        X, Y, Wd, Hd = (MX0 + x * MW) * S, (MY0 + y * MH) * S, w * MW * S, h * MH * S
        return warp[max(0, int(Y) - t):int(Y + Hd) + b, max(0, int(X) - l):int(X + Wd) + r]

    answers = {q["id"]: cut(q["regions"]["answer"], ANSWER_PAD) for q in spec["questions"]}
    # The working is what the diagnosis step reads, so crop it in the same pass.
    working = {q["id"]: cut(q["regions"]["working"], pad=4) for q in spec["questions"]}
    return {"straightened": warp, "answers": answers, "working": working, "quality": quality,
            "sheet": answer_sheet(spec, answers)}


BOX_FITS_PT = 12          # a box this close to where it is printed fits


def measure(Hm, inl, src, dst, used_rows, spec, shape):
    """How well the straightening fits: the share of alignment points that agree,
    how far the worst box used lands from where it is printed (points, on the
    page), the rows the boxes used cover, and how far any answer region falls
    outside the photo (points; 0 = all inside)."""
    src = np.float32(src).reshape(-1, 4, 2)
    back = cv2.perspectiveTransform(np.float32(dst).reshape(-1, 1, 2), np.linalg.inv(Hm)).reshape(-1, 4, 2)
    err = np.max(np.linalg.norm(back - src, axis=2), axis=1) if len(src) else np.zeros(0)
    worst = float(err.max()) if len(err) else 0.0
    # Boxes that land where they are printed: how many, and which rows they cover
    fit = [r for r, e in zip(used_rows, err) if e <= BOX_FITS_PT]
    h, w = shape[:2]
    out = 0.0
    for q in spec["questions"]:
        x, y, bw, bh = q["regions"]["answer"]
        corners = (np.float32([[x, y], [x + bw, y], [x + bw, y + bh], [x, y + bh]]) * [MW, MH] + [MX0, MY0])
        px = cv2.perspectiveTransform(corners.reshape(-1, 1, 2), Hm).reshape(-1, 2)
        over = np.maximum(np.maximum(-px[:, 0], px[:, 0] - w), np.maximum(-px[:, 1], px[:, 1] - h))
        # back to points: pixels per point near that corner, from the box's own size
        ppt = np.linalg.norm(px[1] - px[0]) / (bw * MW)
        out = max(out, float(over.max()) / max(ppt, 1e-6))
    return {"agree": round(float(inl.sum()) / max(1, len(inl)), 2), "worst_box_pt": round(worst, 1),
            "boxes_fit": len(fit), "rows_fit": [min(fit), max(fit)] if fit else [],
            "outside_pt": round(max(out, 0.0), 1)}


def answer_sheet(spec, answers):
    """All ten answer crops in one image, two columns, each labelled with its id."""
    crops = [answers[q["id"]] for q in spec["questions"]]
    hm = max(c.shape[0] for c in crops); wm = max(c.shape[1] for c in crops)
    sheet = np.full(((hm + 26) * 5, (wm + 10) * 2, 3), 255, np.uint8)
    for i, c in enumerate(crops):
        r, k = divmod(i, 2); y0 = r * (hm + 26) + 20; x0 = k * (wm + 10)
        sheet[y0:y0 + c.shape[0], x0:x0 + c.shape[1]] = c
        cv2.putText(sheet, spec["questions"][i]["id"], (x0 + 2, y0 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
    return sheet
