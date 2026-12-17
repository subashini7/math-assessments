"""More pictures for question boxes, by the level that first needs them.

Each is data, {"kind": ..., ...}, drawn by the function registered for its kind. As in
sheetlib.py, a question's answer is computed from that data, never from looking at the
drawing, so most kinds have a helper beside them that gives the answer. A drawing
function refuses data it cannot show clearly rather than printing something unreadable.

sheetlib.draw_figure calls these; sheets get them through `from sheetlib import *`.
"""
import math
import random
import re
from fractions import Fraction as F

from reportlab.lib import colors
from reportlab.pdfbase.pdfmetrics import stringWidth

PALE, MID, RULE = (colors.HexColor(h) for h in ("#E8EDF4", "#8FA3BF", "#B0B6BE"))
DRAW = {}


def picture(kind):
    def register(fn):
        DRAW[kind] = fn
        return fn
    return register


def _path(c, pts, fill=PALE, close=True, stroke=1):
    p = c.beginPath(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    if fill is not None:
        c.setFillColor(fill)
    c.drawPath(p, stroke=stroke, fill=int(fill is not None))
    c.setFillColor(colors.black)


def _text(c, x, y, s, size=7.5, bold=True, align="c"):
    c.setFillColor(colors.black); c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    {"c": c.drawCentredString, "l": c.drawString, "r": c.drawRightString}[align](x, y - size * 0.35, str(s))


def _at(cx, cy, r, deg):
    return cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg))


# ------------------------------------------------------------------ Kindergarten

# Flat shapes as points in a 1 x 1 box centred on 0, so they can be turned and sized.
def _regular(n, start=90):
    return [_at(0, 0, 0.5, start + 360 * k / n) for k in range(n)]


FLAT = {
    "triangle": _regular(3), "square": [(-.42, -.42), (.42, -.42), (.42, .42), (-.42, .42)],
    "rectangle": [(-.5, -.27), (.5, -.27), (.5, .27), (-.5, .27)],
    "rhombus": [(0, -.5), (.32, 0), (0, .5), (-.32, 0)],
    "trapezoid": [(-.5, -.3), (.5, -.3), (.25, .3), (-.25, .3)],
    "parallelogram": [(-.5, -.28), (.28, -.28), (.5, .28), (-.28, .28)],
    "kite": [(0, .5), (.34, .2), (0, -.5), (-.34, .2)],
    "right triangle": [(-.45, -.35), (.45, -.35), (-.45, .35)],
    "pentagon": _regular(5), "hexagon": _regular(6, 0), "octagon": _regular(8, 22.5),
    "star": [_at(0, 0, 0.5 if k % 2 == 0 else 0.21, 90 + 36 * k) for k in range(10)],
    "half-circle": [_at(0, -.2, .5, 6 * k) for k in range(31)],
    "quarter-circle": [(-.4, -.4)] + [_at(-.4, -.4, .85, 5 * k) for k in range(19)],
}


def corners(shape):
    """How many corners (and sides) a straight-sided flat shape has."""
    assert shape not in ("half-circle", "quarter-circle", "circle"), shape
    return len(FLAT[shape])


def _flat(c, shape, x, y, size, turn=0, fill=MID):
    if shape == "circle":
        c.setFillColor(fill); c.circle(x, y, size * .46, stroke=1, fill=1); c.setFillColor(colors.black)
        return
    t = math.radians(turn)
    _path(c, [(x + size * (a * math.cos(t) - b * math.sin(t)), y + size * (a * math.sin(t) + b * math.cos(t)))
              for a, b in FLAT[shape]], fill)


def _turned(shape, turn):
    """How much smaller to draw a shape so that its corners stay inside its box when turned."""
    t = math.radians(turn)
    reach = max((max(abs(a * math.cos(t) - b * math.sin(t)), abs(a * math.sin(t) + b * math.cos(t))) for a, b in FLAT.get(shape, [])), default=0)
    return min(1, .5 / reach) if turn and reach else 1


@picture("flat")
def _draw_flat(c, fig, fx, fy, fw, fh):
    """Flat shapes to name or compare. `items`: shape, and optionally label, turn
    (degrees), size (0-1) and a place x, y (0-1, for "above", "beside" questions)."""
    items = fig["items"]
    assert 1 <= len(items) <= 6, fig
    cols = len(items) if len(items) <= 3 else math.ceil(len(items) / 2)
    rows = math.ceil(len(items) / cols)
    cw, ch = fw / cols, fh / rows
    for i, it in enumerate(items):
        lab = 10 if it.get("label") else 0
        if "x" in it:
            size, x, y = 26 * it.get("size", 1), fx + 14 + it["x"] * (fw - 28), fy + 16 + it["y"] * (fh - 30)
        else:
            size = min(cw - 8, ch - 4 - lab) * it.get("size", 1) * _turned(it["shape"], it.get("turn", 0))
            x, y = fx + (i % cols + .5) * cw, fy + fh - (i // cols + .5) * ch + lab / 2
        _flat(c, it["shape"], x, y, size, it.get("turn", 0), PALE)
        if lab:
            _text(c, x, (y - size / 2 - 5) if "x" in it else fy + fh - (i // cols + 1) * ch + 5, it["label"], 8.5)


@picture("objects")
def _draw_objects(c, fig, fx, fy, fw, fh):
    """Things to count. `groups`: n, shape, arrange ("line", "array" with cols, "circle"
    or "scatter") and label. With mixed=True all groups are scattered together."""
    gs = fig["groups"]
    if fig.get("mixed"):
        todo = [g["shape"] for g in gs for _ in range(g["n"])]
        random.Random(len(todo) * 7 + gs[0]["n"]).shuffle(todo)
        _scatter(c, todo, fx, fy, fw, fh)
        return
    assert 1 <= len(gs) <= 3 and all(0 <= g["n"] <= 30 for g in gs), fig
    stack = all(g["arrange"] == "line" for g in gs)
    for i, g in enumerate(gs):
        lab = 12 if g.get("label") else 0
        if stack:
            w, h, x0, y0 = fw - lab, fh / len(gs), fx + lab, fy + fh - (i + 1) * fh / len(gs)
            if lab:
                _text(c, fx + 5, y0 + h / 2, g["label"], 8.5)
        else:
            w, h, x0, y0 = fw / len(gs) - 4, fh - lab, fx + i * fw / len(gs) + 2, fy + lab
            if lab:
                _text(c, x0 + w / 2, fy + 5, g["label"], 8.5)
            if len(gs) > 1:
                c.setStrokeColor(RULE); c.roundRect(x0, y0, w, h, 4, stroke=1, fill=0); c.setStrokeColor(colors.black)
        n, shape = g["n"], g["shape"]
        if not n:
            continue
        if g["arrange"] == "line":
            per = n if n <= 10 else 10                           # two rows keep 11-20 readable
            s = min(w / per, h / math.ceil(n / per), 16)
            rows = math.ceil(n / per)
            for k in range(n):
                _flat(c, shape, x0 + (k % per + .5) * s, y0 + h / 2 + ((rows - 1) / 2 - k // per) * s, s * .82)
        elif g["arrange"] == "array":
            cols = g["cols"]; rows = F(n, cols)
            assert rows.denominator == 1, f"{n} does not fill rows of {cols}"
            s = min(w / cols, h / int(rows), 18)
            for k in range(n):
                _flat(c, shape, x0 + w / 2 + (k % cols - (cols - 1) / 2) * s,
                      y0 + h / 2 + ((int(rows) - 1) / 2 - k // cols) * s, s * .8)
        elif g["arrange"] == "circle":
            r = min(w, h) / 2 - 7
            s = min(2 * r * math.sin(math.pi / max(n, 3)) * .85, 13)
            for k in range(n):
                _flat(c, shape, *_at(x0 + w / 2, y0 + h / 2, r, 90 - 360 * k / n), s)
        else:
            _scatter(c, [shape] * n, x0, y0, w, h)


def _scatter(c, shapes, x0, y0, w, h):
    """Loose but never touching: one per cell of a grid, nudged off centre."""
    n = len(shapes)
    cols = max(1, round(math.sqrt(n * w / h) + .3))
    rows = math.ceil(n / cols)
    cw, ch = w / cols, h / rows
    s = min(cw, ch, 17) * .68
    rng = random.Random(n * 31 + cols)
    cells = sorted(rng.sample(range(cols * rows), n))
    for k, shape in zip(cells, shapes):
        jx, jy = (rng.uniform(-.5, .5) * (d - s) * .8 for d in (cw, ch))
        _flat(c, shape, x0 + (k % cols + .5) * cw + jx, y0 + h - (k // cols + .5) * ch + jy, s)


def object_count(fig, shape=None):
    return sum(g["n"] for g in fig["groups"] if shape in (None, g["shape"]))


@picture("tenframe")
def _draw_tenframe(c, fig, fx, fy, fw, fh):
    """One or two ten-frames. `n`: how many counters in each, such as [10, 4]."""
    ns = fig["n"]
    assert 1 <= len(ns) <= 2 and all(0 <= n <= 10 for n in ns), fig
    s = min((fw - 4) / 5, (fh - 8) / (2 * len(ns)), 17)
    x0 = fx + (fw - 5 * s) / 2
    for i, n in enumerate(ns):
        y0 = fy + fh - 2 - (i + 1) * 2 * s - i * 5
        for k in range(10):
            x, y = x0 + (k % 5) * s, y0 + (1 - k // 5) * s
            c.rect(x, y, s, s, stroke=1, fill=0)
            if k < n:
                c.setFillColor(MID); c.circle(x + s / 2, y + s / 2, s * .34, stroke=1, fill=1)
    c.setFillColor(colors.black)


@picture("tape")
def _draw_tape(c, fig, fx, fy, fw, fh):
    """Tape diagrams. `bars`: one to three bars, each a list of parts {"label", "w"}
    (w sets the part's length; "dashed" draws a part still to find). `names` labels
    the bars on the left; `total` is shown with a bracket over the first bar."""
    bars, names, total = fig["bars"], fig.get("names"), fig.get("total")
    assert 1 <= len(bars) <= 3 and all(bars), fig
    left = max(24, 6 + 4.5 * max(map(len, names))) if names else 2
    longest = max(sum(p["w"] for p in b) for b in bars)
    unit = (fw - left - 4) / longest
    h = min(16, (fh - (14 if total else 4)) / len(bars) - 6)
    y = fy + fh - (16 if total else 4) - h
    c.setLineWidth(.8)
    for i, b in enumerate(bars):
        x = fx + left
        if names:
            _text(c, fx + 1, y + h / 2, names[i], 7.5, align="l")
        for part in b:
            w = part["w"] * unit
            c.setDash(*((2, 2),) if part.get("dashed") else ())
            c.setFillColor(colors.white if part.get("dashed") else PALE)
            c.rect(x, y, w, h, stroke=1, fill=1)
            c.setDash()
            _text(c, x + w / 2, y + h / 2, part["label"], 8)
            x += w
        if i == 0 and total is not None:
            x0, x1, yb = fx + left, x, y + h + 3
            c.line(x0, yb, x0, yb + 4); c.line(x1, yb, x1, yb + 4); c.line(x0, yb + 4, x1, yb + 4)
            _text(c, (x0 + x1) / 2, yb + 10, total, 8)
        y -= h + 8
    c.setFillColor(colors.black)


@picture("area")
def _draw_area(c, fig, fx, fy, fw, fh):
    """An area model of a product: `cols` and `rows` are the parts of the two
    factors (written along the top and left), `cells` the part products, row by row,
    "" for the one to find (left empty, and white)."""
    cols, rows, cells = fig["cols"], fig["rows"], fig["cells"]
    assert len(cells) == len(rows) and all(len(r) == len(cols) for r in cells), fig
    left, top = 16, 11
    W, H = fw - left - 2, fh - top - 2
    # Wider for the bigger part, but never so thin a number will not fit
    share = lambda vs, room: [room * (0.5 + 0.5 * v / sum(vs)) / (0.5 * len(vs) + 0.5) for v in vs]
    ws, hs = share(cols, W), share(rows, H)
    x0, y0 = fx + left, fy + fh - top
    c.setLineWidth(.8)
    x = x0
    for j, w in enumerate(ws):
        _text(c, x + w / 2, y0 + 5, cols[j], 7.5)
        x += w
    y = y0
    for i, h in enumerate(hs):
        _text(c, fx + left / 2, y - h / 2, rows[i], 7.5)
        x = x0
        for j, w in enumerate(ws):
            v = cells[i][j]
            c.setFillColor(colors.white if v in ("?", "") else PALE); c.rect(x, y - h, w, h, stroke=1, fill=1)
            _text(c, x + w / 2, y - h / 2, v, 8)
            x += w
        y -= h
    c.setFillColor(colors.black)


@picture("dnl")
def _draw_dnl(c, fig, fx, fy, fw, fh):
    """A double number line: `top` and `bottom` labels at the same equally spaced
    ticks ("?" for the one to find), with `top_name` and `bottom_name` at the right."""
    top, bottom = fig["top"], fig["bottom"]
    assert len(top) == len(bottom) >= 2, fig
    named = fig.get("top_name") or fig.get("bottom_name")
    x0, x1 = fx + 9, fx + fw - (22 if named else 9)
    ya, yb = fy + fh * .68, fy + fh * .30
    size = 7.5 if (x1 - x0) / (len(top) - 1) >= 20 else 6.5
    c.setLineWidth(.8)
    for y in (ya, yb):
        c.line(x0 - 3, y, x1 + 3, y)
    for k, (a, b) in enumerate(zip(top, bottom)):
        x = x0 + (x1 - x0) * k / (len(top) - 1)
        c.line(x, ya - 3, x, ya + 3); c.line(x, yb - 3, x, yb + 3)
        _text(c, x, ya + 9, a, size); _text(c, x, yb - 10, b, size)
    _text(c, x1 + 7, ya, fig.get("top_name", ""), 7.5, align="l")
    _text(c, x1 + 7, yb, fig.get("bottom_name", ""), 7.5, align="l")
    c.setFillColor(colors.black)


@picture("bond")
def _draw_bond(c, fig, fx, fy, fw, fh):
    """A number bond: the whole in a circle at the top, joined to its two parts below.
    `whole`, and `parts` [a, b] with None for the one to find (drawn empty)."""
    whole, parts = fig["whole"], fig["parts"]
    assert len(parts) == 2 and sum(p is None for p in parts) <= 1, fig
    r = min(fh / 4.6, fw / 6, 13)
    top = (fx + fw / 2, fy + fh - r - 2)
    low = [(fx + fw / 2 - 2.4 * r, fy + r + 2), (fx + fw / 2 + 2.4 * r, fy + r + 2)]
    c.setLineWidth(1)
    for x, y in low:
        c.line(top[0], top[1] - r, x, y + r)
    for (x, y), v in [(top, whole), *zip(low, parts)]:
        c.setFillColor(colors.white if v is None else PALE)
        c.circle(x, y, r, stroke=1, fill=1)
        if v is not None:
            _text(c, x, y, v, 10)
    c.setFillColor(colors.black)


@picture("cuts")
def _draw_cuts(c, fig, fx, fy, fw, fh):
    """Two squares the same size, each cut into equal parts a different way, with a
    name under each. `items`: [{"label", "cut"}], cut one of "down", "across",
    "diagonal" (2 parts) or "grid", "strips", "x" (4 parts)."""
    items = fig["items"]
    assert len(items) == 2 and all(it["cut"] in ("down", "across", "diagonal", "grid", "strips", "x") for it in items), fig
    s = min((fw - 16) / 2, fh - 13)
    gap = fw - 2 * s
    y0 = fy + 11 + (fh - 11 - s) / 2
    c.setFont("Helvetica-Bold", 8)
    for i, it in enumerate(items):
        x0 = fx + gap / 3 + i * (s + gap / 3)
        c.setFillColor(PALE); c.rect(x0, y0, s, s, stroke=1, fill=1)
        cut, x1, y1, xm, ym = it["cut"], x0 + s, y0 + s, x0 + s / 2, y0 + s / 2
        lines = {"down": [(xm, y0, xm, y1)], "across": [(x0, ym, x1, ym)], "diagonal": [(x0, y0, x1, y1)],
                 "grid": [(xm, y0, xm, y1), (x0, ym, x1, ym)],
                 "strips": [(x0 + k * s / 4, y0, x0 + k * s / 4, y1) for k in (1, 2, 3)],
                 "x": [(x0, y0, x1, y1), (x0, y1, x1, y0)]}[cut]
        for ln in lines:
            c.line(*ln)
        c.setFillColor(colors.black)
        c.drawCentredString(xm, y0 - 9, it["label"])


@picture("lengths")
def _draw_lengths(c, fig, fx, fy, fw, fh):
    """Strips to compare or order. `items`: label and length; `units`: True also lays
    unit blocks end to end under each one, so its length can be counted."""
    items = fig["items"]
    top = max(it["length"] for it in items)
    assert 1 <= len(items) <= (2 if fig.get("units") else 4), fig
    s, h = (fw - 16) / top, fh / len(items)
    for i, it in enumerate(items):
        y = fy + fh - (i + .5) * h
        b = min(h * .34, 11)
        up = b * .6 if fig.get("units") else 0
        _text(c, fx + 5, y + up, it.get("label", ""), 8.5)
        c.setFillColor(MID); c.rect(fx + 13, y + up - b / 2, it["length"] * s, b, stroke=1, fill=1)
        if fig.get("units"):
            assert it["length"] == int(it["length"]), "counted in whole units"
            for k in range(int(it["length"])):
                c.setFillColor(colors.white); c.rect(fx + 13 + k * s, y - b * 1.1, s, b * .8, stroke=1, fill=1)
    c.setFillColor(colors.black)


@picture("balance")
def _draw_balance(c, fig, fx, fy, fw, fh):
    """A balance: `left` and `right` are labels, `heavier` is "left", "right" or "same"."""
    tilt = {"left": 9, "right": -9, "same": 0}[fig["heavier"]]
    cx, top = fx + fw / 2, fy + fh - 22
    _path(c, [(cx - 12, fy + 4), (cx + 12, fy + 4), (cx, top)], PALE)
    c.setLineWidth(1.6); c.line(cx - 38, top - tilt, cx + 38, top + tilt); c.setLineWidth(.7)
    for side, dy, label in ((-1, -tilt, fig["left"]), (1, tilt, fig["right"])):
        x, y = cx + side * 38, top + dy
        c.line(x - 14, y, x + 14, y)
        c.setFillColor(MID); c.rect(x - 8, y, 16, 15, stroke=1, fill=1)
        _text(c, x, y + 7.5, label, 8.5)


# Solid shapes: kindergarten names them, grade 7 slices them, grade 8 finds volumes.
SOLIDS = ("cube", "box", "cylinder", "cone", "sphere", "pyramid", "wedge")


@picture("solids")
def _draw_solids(c, fig, fx, fy, fw, fh):
    """Solid shapes. `items`: solid (see SOLIDS), and optionally label, `dims` (text for
    the marked lengths) and `slice` ("across", parallel to the base, or "down").

    dims: box l, w, h; cube s; cylinder and cone r, h; sphere r; pyramid s, h; wedge (a
    prism on a right triangle) a, b, length. A box given numbers l, w, h in the item
    itself is drawn in proportion. An item with `shape` instead is a flat shape (see FLAT).
    """
    items = fig["items"]
    assert 1 <= len(items) <= 4 and not (len(items) > 2 and any("dims" in i for i in items)), fig
    cols = len(items) if len(items) < 4 else 2
    rows = math.ceil(len(items) / cols)
    for i, it in enumerate(items):
        w, h = fw / cols, fh / rows
        lab = 10 if it.get("label") else 0
        if "shape" in it:                                # a flat shape among the solids
            _flat(c, it["shape"], fx + (i % cols + .5) * w, fy + fh - (i // cols + .5) * h + lab / 2, min(w, h - lab) * .8, it.get("turn", 0), PALE)
        else:
            _solid(c, it, fx + (i % cols) * w, fy + fh - (i // cols + 1) * h + lab, w, h - lab)
        if lab:
            _text(c, fx + (i % cols + .5) * w, fy + fh - (i // cols + 1) * h + 5, it["label"], 8.5)


def _dash(c, *pts):
    c.setDash(2, 1.5); c.line(*pts); c.setDash()


def _on_line(c, x, y, s):
    """A length printed on the line it measures, with the line cleared behind it."""
    w = stringWidth(str(s), "Helvetica-Bold", 7.5) + 2
    c.setFillColor(colors.white); c.rect(x - w / 2, y - 4, w, 8, stroke=0, fill=1)
    _text(c, x, y, s)


def _ellipse(c, cx, cy, a, b, back=True, fill=None):
    """An ellipse seen from above: the far half dashed unless it is a visible top."""
    if fill is not None:
        c.setFillColor(fill); c.ellipse(cx - a, cy - b, cx + a, cy + b, stroke=0, fill=1); c.setFillColor(colors.black)
    c.arc(cx - a, cy - b, cx + a, cy + b, 180, 180)
    if back:
        c.setDash(2, 1.5)
    c.arc(cx - a, cy - b, cx + a, cy + b, 0, 180); c.setDash()


def _solid(c, it, x0, y0, w, h):
    kind, dims, cut = it["solid"], it.get("dims", {}), it.get("slice")
    assert kind in SOLIDS, kind
    m = 13 if dims else 4                                        # room for the lengths
    W, H, cx, y = w - 2 * m, h - m - 4, x0 + w / 2, y0 + m
    cutfill = colors.HexColor("#C2CEDF")
    c.setLineWidth(.8)
    if kind in ("cube", "box"):
        l, d, t = (1, 1, 1) if kind == "cube" else (it.get("l", 5), it.get("w", 3), it.get("h", 3))
        side = max((stringWidth(str(v), "Helvetica-Bold", 7.5) for k, v in dims.items() if k in "wh"), default=0)
        W -= max(0, side - 6); cx -= max(0, side - 6) / 2          # room for the labels on the right
        s = min(W / (l + .5 * d), H / (t + .38 * d))
        L, dx, dy, T = l * s, .5 * d * s, .38 * d * s, t * s
        x = cx - (L + dx) / 2
        y += (H - T - dy) / 2
        _path(c, [(x, y), (x + L, y), (x + L, y + T), (x, y + T)], PALE)
        _path(c, [(x, y + T), (x + L, y + T), (x + L + dx, y + T + dy), (x + dx, y + T + dy)], colors.white)
        _path(c, [(x + L, y), (x + L + dx, y + dy), (x + L + dx, y + T + dy), (x + L, y + T)], colors.HexColor("#D5DDE8"))
        if cut == "across":
            _path(c, [(x, y + T / 2), (x + L, y + T / 2), (x + L + dx, y + T / 2 + dy), (x + dx, y + T / 2 + dy)], cutfill)
        elif cut == "down":
            _path(c, [(x + L / 2, y), (x + L / 2, y + T), (x + L / 2 + dx, y + T + dy), (x + L / 2 + dx, y + dy)], cutfill)
        if dims:
            s_ = dims.get("s")
            _text(c, x + L / 2, y - 6, dims.get("l", s_ or ""))
            _text(c, x + L + dx / 2 + 3, y + dy / 2 - 4, dims.get("w", ""), align="l")
            _text(c, x + L + dx + 3, y + dy + T / 2, dims.get("h", ""), align="l")
    elif kind in ("cylinder", "cone"):
        if kind == "cone":
            W = w - 8
        else:
            wide = stringWidth(str(dims.get("h", "")), "Helvetica-Bold", 7.5)
            W, cx = w - 10 - wide, cx - wide / 2
        a = min(W / 2, H * (.5 if kind == "cone" else .42)); b = a * .3
        y += b; T = H - (2 * b if kind == "cylinder" else b) - (5 if kind == "cylinder" and "r" in dims else 0)
        _ellipse(c, cx, y, a, b)
        if kind == "cylinder":
            c.line(cx - a, y, cx - a, y + T); c.line(cx + a, y, cx + a, y + T)
            _ellipse(c, cx, y + T, a, b, back=False, fill=PALE)
            if cut == "across":
                _ellipse(c, cx, y + T / 2, a, b, fill=cutfill)
            elif cut == "down":
                _path(c, [(cx - a, y), (cx + a, y), (cx + a, y + T), (cx - a, y + T)], cutfill)
                _ellipse(c, cx, y + T, a, b, back=False)
        else:
            c.line(cx - a, y, cx, y + T); c.line(cx + a, y, cx, y + T)
            if cut == "across":
                _ellipse(c, cx, y + T / 2, a / 2, b / 2, fill=cutfill)
            elif cut == "down":
                _path(c, [(cx - a, y), (cx + a, y), (cx, y + T)], cutfill)
        if "r" in dims:
            ry = y + T if kind == "cylinder" else y
            c.line(cx, ry, cx + a, ry); c.circle(cx, ry, 1, stroke=0, fill=1)
            _text(c, cx + a / 2, ry + b + 5 if kind == "cylinder" else ry - b - 6, dims["r"])
        if "h" in dims:
            if kind == "cylinder":
                _text(c, cx + a + 3, y + T / 2, dims["h"], align="l")
            else:
                _dash(c, cx, y, cx, y + T); _on_line(c, cx, y + T * .3, dims["h"])
    elif kind == "sphere":
        r = min(W, H) / 2; cy = y + H / 2
        c.setFillColor(PALE); c.circle(cx, cy, r, stroke=1, fill=1); c.setFillColor(colors.black)
        _ellipse(c, cx, cy, r, r * .28, fill=cutfill if cut else None)
        if "r" in dims:
            c.line(cx, cy, cx, cy + r); c.circle(cx, cy, 1, stroke=0, fill=1)
            _on_line(c, cx, cy + r * .55, dims["r"])
    elif kind == "pyramid":
        s = min(W / 1.45, H / 1.15)
        dx, dy, x = .45 * s, .3 * s, cx - .725 * s
        A, B, C_, D_ = (x, y), (x + s, y), (x + s + dx, y + dy), (x + dx, y + dy)
        top = (x + (s + dx) / 2, y + dy / 2 + s)
        _path(c, [A, B, top], PALE); _path(c, [B, C_, top], colors.HexColor("#D5DDE8"))
        if cut == "across":
            _path(c, [((p[0] + top[0]) / 2, (p[1] + top[1]) / 2) for p in (A, B, C_, D_)], cutfill)
        elif cut == "down":
            _path(c, [(x + dx / 2, y + dy / 2), (x + s + dx / 2, y + dy / 2), top], cutfill)
        _dash(c, *A, *D_); _dash(c, *D_, *C_); _dash(c, *D_, *top)
        if "s" in dims:
            _text(c, x + s / 2, y - 6, dims["s"])
        if "h" in dims:
            _dash(c, top[0], y + dy / 2, *top); _on_line(c, top[0], y + dy / 2 + s * .28, dims["h"])
    elif kind == "wedge":
        s = min(W / 1.8, H / 1.05)
        dx, dy, x = .8 * s, .35 * s, cx - .9 * s
        A, B, C_ = (x, y), (x + s, y), (x, y + .7 * s)
        sh = lambda p: (p[0] + dx, p[1] + dy)
        _path(c, [C_, B, sh(B), sh(C_)], colors.HexColor("#D5DDE8")); _path(c, [A, B, C_], PALE)
        _dash(c, *A, *sh(A)); _dash(c, *sh(A), *sh(B)); _dash(c, *sh(A), *sh(C_))
        c.rect(x, y, 4, 4, stroke=1, fill=0)
        for key, (px, py), al in (("b", (x + s / 2, y - 6), "c"), ("a", (x - 3, y + .35 * s), "r"),
                                  ("length", (x + s + dx / 2 + 4, y + dy / 2 - 3), "l")):
            _text(c, px, py, dims.get(key, ""), align=al)


def slice_shape(solid, cut):
    """The flat shape a `slice` through a solid shows."""
    return {"cube": ("square", "rectangle"), "box": ("rectangle", "rectangle"), "cylinder": ("circle", "rectangle"),
            "cone": ("circle", "triangle"), "sphere": ("circle", "circle"),
            "pyramid": ("square", "triangle")}[solid][("across", "down").index(cut)]


# ------------------------------------------------------------------ Grades 1 and 2

@picture("digital")
def _draw_digital(c, fig, fx, fy, fw, fh):
    """A digital clock: hour, minute, and optionally half "a.m." or "p.m."."""
    assert 1 <= fig["hour"] <= 12 and 0 <= fig["minute"] < 60, fig
    c.setLineWidth(1.2); c.roundRect(fx + 14, fy + fh / 2 - 19, fw - 28, 38, 6, stroke=1, fill=0)
    half = fig.get("half")
    # "12:30 p.m." only fits inside the frame in smaller figures.
    c.setFont("Courier-Bold", 19 if half and fig["hour"] > 9 else 25); c.setFillColor(colors.black)
    c.drawCentredString(fx + fw / 2 - (9 if half else 0), fy + fh / 2 - 8, f"{fig['hour']}:{fig['minute']:02d}")
    if half:
        _text(c, fx + fw - 18, fy + fh / 2 - 8, half, 7, align="r")


@picture("blocks")
def _draw_blocks(c, fig, fx, fy, fw, fh):
    """Base-ten blocks: hundreds (0-4), tens (0-10) and ones (0-15). flat=True lays
    up to 3 tens down across the picture, large, when there is nothing else to show."""
    hu, te, on = fig.get("hundreds", 0), fig.get("tens", 0), fig.get("ones", 0)
    assert hu <= 4 and te <= 10 and on <= 15 and hu + te + on, fig
    if fig.get("flat"):
        # Tens lying down, one above the other, wide enough to count each square
        assert not hu and not on and te <= 3, fig
        u = min((fw - 4) / 10, (fh - 4) / (te * 1.6), 10)
        c.setLineWidth(.5)
        for k in range(te):
            x0, y0 = fx + (fw - 10 * u) / 2, fy + fh / 2 + (te / 2 - k - .8) * u * 1.6
            c.setFillColor(PALE); c.rect(x0, y0, 10 * u, u, stroke=1, fill=1)
            for j in range(1, 10):
                c.line(x0 + j * u, y0, x0 + j * u, y0 + u)
        c.setFillColor(colors.black)
        return
    u = 2.6 if hu else 4.6
    y = fy + fh - 2 - 10 * u
    c.setLineWidth(.35)

    def cells(x, y, cols, rows):
        c.setFillColor(PALE); c.rect(x, y, cols * u, rows * u, stroke=1, fill=1)
        for k in range(1, cols):
            c.line(x + k * u, y, x + k * u, y + rows * u)
        for k in range(1, rows):
            c.line(x, y + k * u, x + cols * u, y + k * u)
    for k in range(hu):
        cells(fx + k * (10 * u + 2), y, 10, 10)
    if hu:
        y -= 10 * u + 8
    for k in range(te):
        cells(fx + k * (u + 2), y, 1, 10)
    x = fx + te * (u + 2) + (5 if te else 0)
    for k in range(on):
        cells(x + (k // 5) * (u + 2.2), y + (9 - 2 * (k % 5)) * u - u * .5, 1, 1)
    c.setFillColor(colors.black)


def blocks_value(fig):
    return 100 * fig.get("hundreds", 0) + 10 * fig.get("tens", 0) + fig.get("ones", 0)


COINS = {25: ("quarter", 11.5), 10: ("dime", 8.5), 5: ("nickel", 10), 1: ("penny", 9)}


@picture("coins")
def _draw_coins(c, fig, fx, fy, fw, fh):
    """Money: `coins` in cents (25, 10, 5, 1) and `bills` in dollars (1, 5, 10, 20).
    names=True prints the coin's name instead of its value, for "know its value"."""
    bills, coins = fig.get("bills", []), fig.get("coins", [])
    assert len(bills) <= 3 and len(coins) <= 8 and bills + coins, fig
    for k, b in enumerate(bills):
        c.setFillColor(PALE); c.rect(fx + k * 37, fy + fh - 20, 34, 18, stroke=1, fill=1)
        _text(c, fx + k * 37 + 17, fy + fh - 11, f"${b}", 9)
    top = fy + fh - (24 if bills else 0)
    rows = 1 if len(coins) <= 4 else 2
    for k, v in enumerate(coins):
        name, r = COINS[v]
        x, y = fx + 14 + (k % 4) * 27.5, top - (top - fy) * (k // 4 + .5) / rows
        c.setFillColor(PALE); c.circle(x, y, r, stroke=1, fill=1)
        _text(c, x, y, name if fig.get("names") else f"{v}¢", min(5.2, 5.2 * (2 * r - 3.5) / stringWidth(name, "Helvetica-Bold", 5.2)) if fig.get("names") else 7)


def coins_total(fig):
    """Value in cents."""
    return sum(fig.get("coins", [])) + 100 * sum(fig.get("bills", []))


@picture("table")
def _draw_table(c, fig, fx, fy, fw, fh):
    """A small table. `rows`: lists of text, the first row a heading. tally=True draws
    whole numbers as tally marks."""
    rows = [[str(v) for v in r] for r in fig["rows"]]
    n = len(rows[0])
    assert len(rows) <= 6 and all(len(r) == n for r in rows), fig
    tally = fig.get("tally")
    wide = lambda s, f: (len(s) and int(s) * 3.4 + 4) if tally and s.isdigit() else stringWidth(s, "Helvetica-Bold", f)
    for size in (8, 7.5, 7, 6.5, 6, 5.6):
        cols = [max(wide(r[k], size) for r in rows) + 6 for k in range(n)]
        if sum(cols) <= fw:
            break
    else:
        raise ValueError(f"table too wide for the question box: {rows}")
    extra = min((fw - sum(cols)) / n, 10)
    cols = [w + extra for w in cols]
    rh = min(fh / len(rows), 14)
    y = fy + fh - (fh - rh * len(rows)) / 2
    x0 = fx + (fw - sum(cols)) / 2
    c.setLineWidth(.6)
    for i, r in enumerate(rows):
        x = x0
        for k, s in enumerate(r):
            c.setFillColor(PALE if i == 0 else colors.white)
            c.rect(x, y - (i + 1) * rh, cols[k], rh, stroke=1, fill=1)
            mid = y - (i + .5) * rh
            if tally and s.isdigit():
                for j in range(int(s)):
                    tx = x + 4 + j * 3.4
                    if j % 5 == 4:
                        c.line(tx - 4 * 3.4 - 1.5, mid - 3, tx - 2, mid + 3)
                    else:
                        c.line(tx, mid - 4, tx, mid + 4)
            else:
                _text(c, x + cols[k] / 2, mid, s, size, bold=i == 0 or k == 0)
            x += cols[k]


# ------------------------------------------------------------------ Grade 4 and up: diagrams
#
# A "diagram" is a list of parts in its own units, fitted to the box at one scale, so
# angles and proportions are true. Write one with the builders below (angles, crossing,
# parallels, polygon, circle), which also keep the numbers a question is about.

_SIDE = {"above": (0, 7), "below": (0, -7), "left": (-4, 0), "right": (4, 0), "on": (0, 0)}


def _arrow(c, x0, y0, x1, y1, size=5):
    a = math.degrees(math.atan2(y1 - y0, x1 - x0))
    _path(c, [(x1, y1), _at(x1, y1, size, a + 155), _at(x1, y1, size, a - 155)], colors.black)


def _unit_with_a_length(fig):
    """A note that is only a unit ("cm") goes beside one length, "8 cm", the one
    under the shape if there is one: on a line of its own under the shape it
    read as a stray word. The figure as stored is not changed."""
    if not re.fullmatch(r"mm|cm|m|km|in|ft|yd|mi", str(fig.get("note", ""))):
        return fig
    nums = [i for i, p in enumerate(fig["parts"])
            if "text" in p and re.fullmatch(r"[0-9.,/ ]+", str(p.get("label", "")).strip())]
    if not nums:
        return fig
    i = next((i for i in nums if fig["parts"][i].get("at") == -90), nums[0])
    parts = [dict(p) for p in fig["parts"]]
    parts[i]["label"] = f"{parts[i]['label']} {fig['note']}"
    return {**{k: v for k, v in fig.items() if k != "note"}, "parts": parts}


@picture("diagram")
def _draw_diagram(c, fig, fx, fy, fw, fh):
    fig = _unit_with_a_length(fig)
    parts, m = fig["parts"], fig.get("margin", 11)
    foot = 9 if fig.get("note") else 0
    xs, ys = [], []
    for p in parts:
        pts = p.get("poly") or p.get("seg") or ([p["dot"]] if "dot" in p else [p["text"]] if "text" in p else [])
        if "circle" in p:
            x, y, r = p["circle"]; pts = [(x - r, y - r), (x + r, y + r)]
        xs += [q[0] for q in pts]; ys += [q[1] for q in pts]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    s = min((fw - 2 * m) / max(w, 1e-9), (fh - 2 * m - foot) / max(h, 1e-9))
    ox = fx + (fw - s * w) / 2 - s * min(xs)
    oy = fy + foot + (fh - foot - s * h) / 2 - s * min(ys)
    at = lambda q: (ox + s * q[0], oy + s * q[1])
    for _ in range(40):                                 # move or shrink it until no label is cut off at the sides
        ends = [fx, fx + fw]
        for p in parts:
            if ("dot" in p or "text" in p) and p.get("label"):
                x, side = at(p.get("dot") or p["text"])[0], p.get("at", "on")
                wide = stringWidth(str(p["label"]), "Helvetica-Bold", 7.5)
                if isinstance(side, (int, float)):
                    mid = x + math.cos(math.radians(side)) * (4 + wide / 2)
                else:
                    mid = x + _SIDE[side][0] + {"left": -wide / 2, "right": wide / 2}.get(side, 0)
                ends += [mid - wide / 2, mid + wide / 2]
        left, right = fx - min(ends), max(ends) - fx - fw
        if left < .01 and right < .01:
            break
        if left > .01 and right > .01 or max(left, right) > m:
            s *= .96
            ox = fx + (fw - s * w) / 2 - s * min(xs); oy = fy + foot + (fh - foot - s * h) / 2 - s * min(ys)
        else:
            ox += left - right
    c.setLineWidth(.9)
    for p in parts:
        if "poly" in p:
            _path(c, [at(q) for q in p["poly"]], PALE if p.get("fill", True) else None)
        elif "circle" in p:
            x, y = at(p["circle"][:2])
            c.setFillColor(PALE); c.circle(x, y, s * p["circle"][2], stroke=1, fill=int(p.get("fill", True)))
        elif "wedge" in p:                              # a sector: centre, radius, from, to
            x, y = at(p["wedge"][:2]); r, a0, a1 = p["wedge"][2:]
            c.setFillColor(MID); c.wedge(x - s * r, y - s * r, x + s * r, y + s * r, a0, a1 - a0, stroke=1, fill=1)
        elif "seg" in p:
            (xa, ya), (xb, yb) = at(p["seg"][0]), at(p["seg"][1])
            if p.get("dash"):
                c.setDash(2.5, 2)
            c.line(xa, ya, xb, yb); c.setDash()
            if p.get("arrow", 0) >= 1:
                _arrow(c, xa, ya, xb, yb)
            if p.get("arrow", 0) == 2:
                _arrow(c, xb, yb, xa, ya)
            for k in range(p.get("ticks", 0)):           # equal-length marks
                a = math.atan2(yb - ya, xb - xa)
                d = (k - (p["ticks"] - 1) / 2) * 2.5
                mx, my = (xa + xb) / 2 + d * math.cos(a), (ya + yb) / 2 + d * math.sin(a)
                c.line(mx - 3 * math.sin(a), my + 3 * math.cos(a), mx + 3 * math.sin(a), my - 3 * math.cos(a))
        elif "arc" in p:                                # vertex, from, to (degrees)
            (vx, vy), a0, a1 = at(p["arc"][0]), p["arc"][1], p["arc"][2]
            r = p.get("r", 11)
            if p.get("square"):
                q = [_at(vx, vy, 6, a0), _at(vx, vy, 6 * math.sqrt(2), a0 + 45), _at(vx, vy, 6, a0 + 90)]
                _path(c, q, None, close=False)
            else:
                c.arc(vx - r, vy - r, vx + r, vy + r, a0, a1 - a0)
            if p.get("label"):
                half = math.radians(min(a1 - a0, 180) / 2)
                wide = stringWidth(str(p["label"]), "Helvetica-Bold", 7.5) / 2
                # far enough out that the label clears both sides of a narrow angle
                d = max(r + 4 + wide * abs(math.cos(math.radians((a0 + a1) / 2))) + 2, min((wide + 2) / max(math.sin(half), .12), 34))
                _text(c, *_at(vx, vy, d, (a0 + a1) / 2), p["label"])
        if "dot" in p:
            x, y = at(p["dot"]); c.setFillColor(colors.black); c.circle(x, y, 1.7, stroke=0, fill=1)
        if ("dot" in p or "text" in p) and p.get("label"):
            x, y = at(p.get("dot") or p["text"]); side = p.get("at", "on")
            if isinstance(side, (int, float)):           # a direction in degrees
                wide = stringWidth(str(p["label"]), "Helvetica-Bold", 7.5) / 2
                _text(c, *[a + b for a, b in zip((x, y), (math.cos(math.radians(side)) * (4 + wide),
                                                          math.sin(math.radians(side)) * 7))], p["label"])
            else:
                dx, dy = _SIDE[side]
                _text(c, x + dx, y + dy, p["label"], align={"left": "r", "right": "l"}.get(side, "c"))
    if fig.get("protractor"):
        (vx, vy), R = at((0, 0)), fig["protractor"] * s
        c.setLineWidth(.5); c.arc(vx - R, vy - R, vx + R, vy + R, 0, 180); c.line(vx - R, vy, vx + R, vy)
        for d in range(0, 181, 5):
            q = 4 if d % 10 else 7
            c.line(*_at(vx, vy, R, d), *_at(vx, vy, R - q, d))
            if d % 30 == 0:
                _text(c, *_at(vx, vy, R + (7 if 0 < d < 180 else 8), min(max(d, 3), 177)), d, 6.5)
    if foot:
        _text(c, fx + fw / 2, fy + 4, fig["note"], 6.5, bold=False)


def angles(rays, labels=(), names=(), protractor=False, note=None):
    """Rays from one point, at these directions in degrees, anticlockwise. labels[k] is
    printed between ray k and the next ("right" draws a square corner, None nothing).
    With a protractor the rays are read against a scale marked every 5 degrees."""
    assert all(a < b for a, b in zip(rays, rays[1:])) and rays[-1] - rays[0] <= 360, rays
    assert not protractor or (rays[0] == 0 and rays[-1] <= 180 and all(r % 5 == 0 for r in rays)), rays
    parts = [{"seg": [(0, 0), _at(0, 0, 1, a)], "arrow": int(not protractor)} for a in rays]
    for (a0, a1), lab in zip(zip(rays, rays[1:]), labels):
        if lab == "right":
            assert a1 - a0 == 90, (a0, a1)
            parts.append({"arc": [(0, 0), a0, a1], "square": True})
        elif lab:
            parts.append({"arc": [(0, 0), a0, a1], "label": lab})
    for a, name in zip(rays, names):
        parts.append({"text": _at(0, 0, 1, a), "label": name, "at": a})
    fig = {"kind": "diagram", "parts": parts, "rays": list(rays)}
    if protractor:
        fig["protractor"], fig["margin"] = 1, 15
        parts += [{"text": (-1, 0)}, {"text": (0, 1)}]      # room for the whole half circle
        if len(rays) == 2:
            parts.append({"arc": [(0, 0), *rays], "r": 13})  # which side of the ray is meant
    if note:
        fig["note"] = note
    return fig


def angle_size(fig, k=0, to=None):
    """Degrees from ray k to the next one (or to ray `to`)."""
    return fig["rays"][k + 1 if to is None else to] - fig["rays"][k]


def angle_kind(deg):
    return "acute" if deg < 90 else "right" if deg == 90 else "obtuse" if deg < 180 else "straight"


def lines_figure(items):
    """Lines to name. items: {"type": "line", "ray" or "segment", "from", "to", "label"}."""
    parts = []
    for it in items:
        a, b = it["from"], it["to"]
        parts.append({"seg": [a, b], "arrow": {"segment": 0, "ray": 1, "line": 2}[it["type"]]})
        if it["type"] != "line":
            parts.append({"dot": a})
        if it["type"] == "segment":
            parts.append({"dot": b})
        if it.get("label"):
            d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            parts.append({"text": a, "label": it["label"], "at": d + 180})
    return {"kind": "diagram", "parts": parts, "lines": items}


def polygon(pts, sides=(), angles=(), right=(), corners=(), ticks=(), extra=(), note=None, fill=True):
    """A polygon, true to scale, corners given anticlockwise. sides[k] labels the side from
    corner k to k+1 on the outside; angles[k] and corners[k] label corner k inside and
    outside; `right` lists corners to mark square; ticks[k] marks equal sides; `extra`
    adds diagram parts such as a dashed height or a line of symmetry."""
    n = len(pts)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    assert area > 0, "give the corners anticlockwise"
    parts = [{"poly": [tuple(p) for p in pts], "fill": fill}]
    way = lambda a, b: math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for k in range(n):
        a, b, z = pts[k], pts[(k + 1) % n], pts[k - 1]
        if k < len(ticks) and ticks[k]:
            parts.append({"seg": [a, b], "ticks": ticks[k]})
        if k < len(sides) and sides[k] not in (None, ""):
            parts.append({"text": ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), "label": sides[k], "at": way(a, b) - 90})
        a0 = way(a, b); a1 = a0 + (way(a, z) - a0) % 360
        known90 = k < len(angles) and angles[k] == "90°"            # a right angle is marked with a square, not an arc
        if k in right or known90:
            assert abs(a1 - a0 - 90) < 1e-6, f"corner {k} is {a1 - a0:.1f} degrees, not 90"
            parts.append({"arc": [a, a0, a1], "square": True})
        if k < len(angles) and angles[k] and not known90:
            parts.append({"arc": [a, a0, a1], "label": angles[k], "r": 9})
        if k < len(corners) and corners[k]:
            parts.append({"text": a, "label": corners[k], "at": (a0 + a1) / 2 + 180})
    fig = {"kind": "diagram", "parts": parts + list(extra), "corners": [list(p) for p in pts]}
    if note:
        fig["note"] = note
    return fig


def prism(front, depth, sides=(), length=None, extra=(), note=None):
    """A prism seen from its front end. `front` is that end, corners anticlockwise and to
    scale; `depth` (x, y), both positive, is how far back the other end is drawn. sides[k]
    labels the side from corner k to k+1, and `length` the edge going back at the lower right."""
    n, (dx, dy) = len(front), depth
    move = lambda p: (p[0] + dx, p[1] + dy)
    parts = [{"poly": [move(p) for p in front]}]
    for a, b in zip(front, front[1:] + front[:1]):
        if (b[1] - a[1]) * dx - (b[0] - a[0]) * dy > 1e-9:          # this face can be seen
            parts.append({"poly": [a, b, move(b), move(a)]})
    parts += polygon(front, sides=sides)["parts"] + list(extra)
    if length:
        x, y = max(front, key=lambda p: (p[0] - p[1], p[0]))
        parts.append({"text": (x + dx / 2, y + dy / 2), "label": length, "at": math.degrees(math.atan2(dy, dx)) - 90})
    fig = {"kind": "diagram", "parts": parts, "corners": [list(p) for p in front]}
    if note:
        fig["note"] = note
    return fig


def triangle(a, b, c):
    """Corners of the triangle with sides a (the base), b and c, going round anticlockwise."""
    assert a + b > c and b + c > a and a + c > b, f"no triangle has sides {a}, {b}, {c}"
    x = (a * a + c * c - b * b) / (2 * a)
    return [(0, 0), (a, 0), (x, math.sqrt(c * c - x * x))]


def polygon_area(fig):
    p = fig["corners"]
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


SYMMETRY = {"square": 4, "rectangle": 2, "rhombus": 2, "triangle": 3, "pentagon": 5, "hexagon": 6,
            "octagon": 8, "star": 5, "parallelogram": 0, "trapezoid": 1, "right triangle": 0}


def symmetry_figure(shape, lines):
    """A flat shape with dashed lines across it, each {"turn": degrees, "label": ...}."""
    pts = FLAT[shape]
    parts = [{"poly": pts}]
    for ln in lines:
        a, b = _at(0, 0, .66, ln["turn"]), _at(0, 0, .66, ln["turn"] + 180)
        parts += [{"seg": [a, b], "dash": True}, {"text": a, "label": ln.get("label"), "at": ln["turn"]}]
    return {"kind": "diagram", "parts": parts, "shape": shape, "symmetry": lines}


def is_symmetry_line(shape, turn):
    """Whether folding the shape along a line at `turn` degrees through its centre matches."""
    t = math.radians(2 * turn)
    flip = [(x * math.cos(t) + y * math.sin(t), x * math.sin(t) - y * math.cos(t)) for x, y in FLAT[shape]]
    return all(min(math.dist(p, q) for q in FLAT[shape]) < 1e-6 for p in flip)


@picture("hundredths")
def _draw_hundredths(c, fig, fx, fy, fw, fh):
    """One or two 10 x 10 squares, each one whole. `shaded`: how many hundredths of each."""
    ns = fig["shaded"]
    assert 1 <= len(ns) <= 2 and all(0 <= n <= 100 for n in ns), fig
    u = min((fw - 6 * (len(ns) - 1)) / (10 * len(ns)), fh / 10, 7)
    x = fx + (fw - 10 * u * len(ns) - 6 * (len(ns) - 1)) / 2
    y = fy + (fh - 10 * u) / 2
    for n in ns:
        for k in range(100):                              # whole columns first: tenths show
            c.setFillColor(MID if k < n else colors.white); c.setLineWidth(.35)
            c.rect(x + (k // 10) * u, y + (9 - k % 10) * u, u, u, stroke=1, fill=1)
        c.setLineWidth(1); c.rect(x, y, 10 * u, 10 * u, stroke=1, fill=0)
        x += 10 * u + 6
    c.setFillColor(colors.black)


# ------------------------------------------------------------------ Grades 6 and 7

def _scale(c, low, high, step, x0, x1, y):
    at = lambda v: x0 + (x1 - x0) * float((F(str(v)) - low) / (high - low))
    c.setLineWidth(.8); c.line(x0 - 3, y, x1 + 3, y)
    v = low
    while v <= high:
        c.line(at(v), y - 2.5, at(v), y + 2.5); _text(c, at(v), y - 8, str(v).replace("-", "–"), 6.5, bold=False)
        v += step
    return at


@picture("dotplots")
def _draw_dotplots(c, fig, fx, fy, fw, fh):
    """One or two dot plots on the same scale. `data`: {name: [values]}, min, max, step."""
    n = len(fig["data"])
    assert 1 <= n <= 2 and (fig["max"] - fig["min"]) / fig.get("step", 1) <= 12, fig
    h = (fh - 2) / n
    most = max(vals.count(v) for vals in fig["data"].values() for v in vals)
    d = min((h - 24) / most, 6)
    for i, (name, vals) in enumerate(fig["data"].items()):
        y = fy + fh - (i + 1) * h + 13
        at = _scale(c, fig["min"], fig["max"], fig.get("step", 1), fx + 8, fx + fw - 8, y)
        for v in set(vals):
            assert fig["min"] <= v <= fig["max"], v
            for k in range(vals.count(v)):
                c.setFillColor(MID); c.circle(at(v), y + 5 + k * d, d * .4, stroke=1, fill=1)
        _text(c, fx + 2, y + h - 17, name, 6.8, align="l")


@picture("boxplots")
def _draw_boxplots(c, fig, fx, fy, fw, fh):
    """One or two box plots. `data`: {name: [least, Q1, median, Q3, greatest]}, min, max, step.
    With `median` the middle line of each is labelled."""
    n = len(fig["data"])
    assert 1 <= n <= 2, fig
    at = _scale(c, fig["min"], fig["max"], fig["step"], fx + 8, fx + fw - 8, fy + 13)
    h = (fh - 20) / n
    for i, (name, five) in enumerate(fig["data"].items()):
        assert len(five) == 5 and sorted(five) == list(five) and fig["min"] <= five[0] and five[4] <= fig["max"], five
        y = fy + fh - (i + .62) * h
        a, q1, m, q3, b = map(at, five)
        bh = min(h * .42, 14)
        c.line(a, y, q1, y); c.line(q3, y, b, y)
        for x in (a, b):
            c.line(x, y - bh / 3, x, y + bh / 3)
        c.setFillColor(PALE); c.rect(q1, y - bh / 2, q3 - q1, bh, stroke=1, fill=1)
        c.setLineWidth(1.5); c.line(m, y - bh / 2, m, y + bh / 2); c.setLineWidth(.8)
        _text(c, fx + 2, y + bh / 2 + 5, name, 6.8, align="l")
        if fig.get("median"):
            _text(c, m, y + bh / 2 + 5, "median", 6.5, bold=False)
    c.setFillColor(colors.black)


def five_numbers(values):
    """Least, Q1, median, Q3, greatest; the median is left out of both halves."""
    v = sorted(F(str(x)) for x in values)
    mid = lambda w: (w[(len(w) - 1) // 2] + w[len(w) // 2]) / 2
    out = [v[0], mid(v[:len(v) // 2]), mid(v), mid(v[(len(v) + 1) // 2:]), v[-1]]
    return [int(x) if x.denominator == 1 else float(x) for x in out]


@picture("histogram")
def _draw_histogram(c, fig, fx, fy, fw, fh):
    """`edges` of the bars (one more than `counts`), `step` up the side, and a caption."""
    e, n, step = fig["edges"], fig["counts"], fig["step"]
    assert len(e) == len(n) + 1 and 2 <= len(n) <= 8, fig
    top = math.ceil(max(n) / step) * step
    x0, x1, y0, y1 = fx + 14, fx + fw - 6, fy + 18, fy + fh - 4
    for v in range(0, top + 1, step):
        y = y0 + (y1 - y0) * v / top
        c.setStrokeColor(RULE); c.setLineWidth(.4); c.line(x0, y, x1, y); c.setStrokeColor(colors.black)
        _text(c, x0 - 2, y, v, 6, bold=False, align="r")
    c.setLineWidth(.8)
    w = (x1 - x0) / len(n)
    for k, v in enumerate(n):
        c.setFillColor(MID); c.rect(x0 + k * w, y0, w, (y1 - y0) * v / top, stroke=1, fill=1)
    for k, v in enumerate(e):
        _text(c, x0 + k * w, y0 - 6, v, 6, bold=False)
    _text(c, (x0 + x1) / 2, fy + 4, fig["caption"], 6.5)


@picture("spinner")
def _draw_spinner(c, fig, fx, fy, fw, fh):
    """A spinner of equal parts. `parts`: the label on each."""
    n, r = len(fig["parts"]), fh / 2 - 2
    assert 2 <= n <= 12, fig
    cx, cy = fx + fw / 2, fy + fh / 2
    for k, lab in enumerate(fig["parts"]):
        a = 90 - 360 * (k + 1) / n
        c.setFillColor(colors.white if k % 2 else PALE); c.wedge(cx - r, cy - r, cx + r, cy + r, a, 360 / n, stroke=1, fill=1)
        _text(c, *_at(cx, cy, r * .72, a + 180 / n), lab, 8)
    tip = _at(cx, cy, r * .5, 90 - 360 * .3 / n)
    c.setLineWidth(1.5); c.line(cx, cy, *tip); _arrow(c, cx, cy, *tip); c.circle(cx, cy, 2, stroke=0, fill=1)


def spinner_chance(fig, *labels):
    return F(sum(p in labels for p in fig["parts"]), len(fig["parts"]))


def crossing(angle, labels, tilt=0):
    """Two straight lines crossing. labels: {position: text}; position 0 is the angle of
    `angle` degrees on the right, then 1, 2, 3 going round anticlockwise."""
    assert 20 <= angle <= 160, angle
    edge = [tilt, tilt + angle, tilt + 180, tilt + 180 + angle, tilt + 360]
    parts = [{"seg": [_at(0, 0, 1, a), _at(0, 0, 1, a + 180)], "arrow": 2} for a in (tilt, tilt + angle)]
    parts += [{"arc": [(0, 0), edge[k], edge[k + 1]], "label": t, "r": 9 + 2 * (k % 2)} for k, t in labels.items()]
    return {"kind": "diagram", "parts": parts, "angle": angle}


def crossing_angle(fig, position):
    return fig["angle"] if position % 2 == 0 else 180 - fig["angle"]


def circle(radius=None, diameter=None, sector=None, sector_label=None, chords=(), points=(), angles=(), note=None):
    """A circle with a marked length or angles. radius and diameter are labels; sector is a
    central angle in degrees, shaded. points: {name: degrees round the circle} or "O" for
    the centre (use None); chords: pairs of names; angles: (from, corner, to, label)."""
    parts = [{"circle": (0, 0, 1)}]
    place = {"O": (0, 0), **{n: _at(0, 0, 1, d) for n, d in dict(points).items() if d is not None}}
    if sector is not None:
        assert 15 <= sector < 360, sector
        parts.append({"wedge": (0, 0, 1, 0, sector)})
        if sector_label:
            parts.append({"arc": [(0, 0), 0, sector], "label": sector_label, "square": sector_label == "90°", "r": 7})
    if radius is not None:
        at = -90 if sector is None else 0
        parts += [{"seg": [(0, 0), (1, 0)]}, {"text": (.5, 0), "label": radius, "at": "below" if sector is not None else "above"}]
    if diameter is not None:
        parts += [{"seg": [(-1, 0), (1, 0)]}, {"text": (0, 0), "label": diameter, "at": "above"}]
    for a, b in chords:
        parts.append({"seg": [place[a], place[b]]})
    way = lambda p, q: math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    centre = -90
    for a, v, b, lab in angles:
        a0, a1 = way(place[v], place[a]), way(place[v], place[b])
        if (a1 - a0) % 360 > 180:
            a0, a1 = a1, a0
        if place[v] == (0, 0):
            centre = a0 + (a1 - a0) % 360 / 2 + 120          # its name goes outside the angle
        parts.append({"arc": [place[v], a0, a0 + (a1 - a0) % 360], "label": lab, "r": 8})
    for n, d in dict(points).items():
        parts.append({"dot": place[n], "label": n, "at": centre if d is None else d})
    if radius is not None or diameter is not None:
        parts.append({"dot": (0, 0)})
    fig = {"kind": "diagram", "parts": parts, "points": dict(points), "sector": sector}
    if note:
        fig["note"] = note
    return fig


def inscribed_angle(fig, a, corner, b):
    """Degrees of angle a-corner-b when all three are on the circle: half the arc it cuts."""
    p = fig["points"]
    arc = (p[b] - p[a]) % 360
    if (p[corner] - p[a]) % 360 < arc:
        arc = 360 - arc
    return F(arc, 2)


# ------------------------------------------------------------------ Grade 6 and up: graphs

_MATH = {k: getattr(math, k) for k in ("sin", "cos", "tan", "sqrt", "log", "exp", "pi", "e")} | {"abs": abs}


def curve(expr, x):
    """Value at x of a curve written as Python, such as "2*x - 3"; None where undefined."""
    try:
        v = eval(expr, {"__builtins__": {}}, {**_MATH, "x": x})
    except (ValueError, ZeroDivisionError, OverflowError):
        return None
    return v if isinstance(v, (int, float, F)) else None


@picture("graph")
def _draw_graph(c, fig, fx, fy, fw, fh):
    """A coordinate grid: x and y are [low, high]; xstep, ystep the grid, and
    label_every how many grid lines apart the printed numbers are. On it, any of

      points   {"A": [x, y]}        lettered points
      dots     [[x, y], ...]        a scatter plot
      curves   ["2*x + 1", ...]     or {"y": expr, "dash": True, "label": "f"}
      uprights [3, ...]             vertical lines
      poly     [[x, y], ...]        a shape, or several: polys [[...], ...]
      circles  [[h, k, r], ...]
      vectors  [{"from", "to", "label"}]
      shade    {"under": expr, "from": a, "to": b} or {"above"/"below": expr}

    on_line=True prints each curve's label in a circle on the curve, for "which line" questions.
    names ["x", "y"] label the axes. square=True keeps circles and angles true. blank=True
    prints no numbers (for sketches whose shape is the question)."""
    (xa, xb), (ya, yb) = fig["x"], fig["y"]
    xs, ys = fig.get("xstep", 1), fig.get("ystep", 1)
    nx, ny = (xb - xa) / xs, (yb - ya) / ys
    assert nx <= 24 and ny <= 20 and nx == int(nx) and ny == int(ny), "too many grid lines, or steps that do not fit"
    names = fig.get("names", ["x", "y"])
    ml, mb = (10 if xa >= 0 else 3), (9 if ya >= 0 else 3)
    mr, mt = 4 + stringWidth(names[0], "Helvetica-Oblique", 7), 9
    W, H = fw - ml - mr, fh - mb - mt
    if fig.get("square"):
        s = min(W / (xb - xa), H / (yb - ya)); W, H = s * (xb - xa), s * (yb - ya)
    x0, y0 = fx + ml + (fw - ml - mr - W) / 2, fy + mb
    X = lambda v: x0 + W * (float(v) - xa) / (xb - xa)
    Y = lambda v: y0 + H * (float(v) - ya) / (yb - ya)
    c.setStrokeColor(RULE); c.setLineWidth(.35)
    for k in range(int(nx) + 1):
        c.line(X(xa + k * xs), y0, X(xa + k * xs), y0 + H)
    for k in range(int(ny) + 1):
        c.line(x0, Y(ya + k * ys), x0 + W, Y(ya + k * ys))
    c.setStrokeColor(colors.black)

    ax, ay = Y(min(max(0, ya), yb)), X(min(max(0, xa), xb))
    taken = []                                            # what a label should not sit on

    def along(a, b):
        taken.extend((a[0] + (b[0] - a[0]) * k / 30, a[1] + (b[1] - a[1]) * k / 30) for k in range(31))

    def label(x, y, s, size=7.5, gap=5.5):
        """Print s beside (x, y), on whichever side is clearest."""
        w = stringWidth(str(s), "Helvetica-Bold", size)
        def cost(d):
            lx, ly = x + d[0] * (gap + w / 2 - 1), y + d[1] * gap
            if not (fx - 1 <= lx - w / 2 and lx + w / 2 <= fx + fw + 4 and fy <= ly - 3 and ly + 3 <= fy + fh + 2):
                return 999
            return sum(abs(q[0] - lx) < w / 2 + 1 and abs(q[1] - ly) < 4 for q in taken)
        near = ((1, 1), (-1, 1), (1, -1), (-1, -1), (0, 1.3), (0, -1.3), (1.2, 0), (-1.2, 0))
        dx, dy = min(near + tuple((1.5 * a, 1.5 * b) for a, b in near), key=cost)
        lx, ly = x + dx * (gap + w / 2 - 1), y + dy * gap
        c.setFillColor(colors.white); c.setFillAlpha(.7); c.rect(lx - w / 2, ly - 3, w, 6, stroke=0, fill=1); c.setFillAlpha(1)
        _text(c, lx, ly, s, size)
        taken.extend((lx + a * w / 2, ly + b) for a in (-1, 0, 1) for b in (-3, 0, 3))
    along((x0, ax), (x0 + W, ax)); along((ay, y0), (ay, y0 + H))
    for q in fig.get("polys", []) + ([fig["poly"]] if "poly" in fig else []):
        for a, b in zip(q, q[1:] + q[:1]):
            along((X(a[0]), Y(a[1])), (X(b[0]), Y(b[1])))
    for cv in fig.get("curves", []):
        for k in range(121):
            v = xa + (xb - xa) * k / 120; w = curve(cv if isinstance(cv, str) else cv["y"], v)
            if w is not None and ya <= w <= yb:
                taken.append((X(v), Y(w)))
    for h, k, rad in fig.get("circles", []):
        taken.extend((X(h + rad * math.cos(q / 10)), Y(k + rad * math.sin(q / 10))) for q in range(63))
    taken.extend((X(a), Y(b)) for a, b in list(fig.get("dots", [])) + list(fig.get("points", {}).values()))
    for v in fig.get("vectors", []):
        along((X(v["from"][0]), Y(v["from"][1])), (X(v["to"][0]), Y(v["to"][1])))
    clip = c.beginPath(); clip.rect(x0 - .5, y0 - .5, W + 1, H + 1)
    c.saveState(); c.clipPath(clip, stroke=0, fill=0)
    if "shade" in fig:
        sh = fig["shade"]
        expr = sh.get("under") or sh.get("above") or sh.get("below")
        a, b = sh.get("from", xa), sh.get("to", xb)
        grid = [a + (b - a) * k / 80 for k in range(81)]
        edge = 0 if "under" in sh else yb if "above" in sh else ya
        c.setFillAlpha(.55)
        _path(c, [(X(a), Y(edge))] + [(X(v), Y(curve(expr, v))) for v in grid] + [(X(b), Y(edge))], MID, stroke=0)
        c.setFillAlpha(1)
    for p in fig.get("polys", []) + ([fig["poly"]] if "poly" in fig else []):
        c.setFillAlpha(.75); _path(c, [(X(a), Y(b)) for a, b in p], colors.HexColor("#C9D7EA")); c.setFillAlpha(1)
    c.restoreState()

    c.setLineWidth(.9)
    c.line(x0, ax, x0 + W + 3, ax); c.line(ay, y0, ay, y0 + H + 3)
    _arrow(c, x0, ax, x0 + W + 4, ax, 4); _arrow(c, ay, y0, ay, y0 + H + 4, 4)
    c.setFont("Helvetica-Oblique", 7); c.setFillColor(colors.black)
    c.drawString(x0 + W + 5, ax - 2, names[0]); c.drawString(ay + 4, y0 + H + 3, names[1])
    c.saveState(); c.clipPath(clip, stroke=0, fill=0)
    c.setLineWidth(1.2)
    for cv in fig.get("curves", []):
        cv = {"y": cv} if isinstance(cv, str) else cv
        if cv.get("dash"):
            c.setDash(3, 2)
        run, last = [], None
        for k in range(401):
            x = xa + (xb - xa) * k / 400
            v = curve(cv["y"], x)
            out = v is None or abs(v - (ya + yb) / 2) > 2 * (yb - ya)
            jump = not out and last is not None and abs(v - last) > (yb - ya)      # across an asymptote
            if (out or jump) and len(run) > 1:
                _path(c, run, None, close=False)
            if out or jump:
                run = []
            if not out:
                run.append((X(x), Y(v)))
            last = None if out else v
        if len(run) > 1:
            _path(c, run, None, close=False)
        c.setDash()
    for v in fig.get("uprights", []):
        c.line(X(v), y0, X(v), y0 + H)
    for h, k, r in fig.get("circles", []):
        assert fig.get("square"), "a circle needs square=True"
        c.circle(X(h), Y(k), W * r / (xb - xa), stroke=1, fill=0)
    c.restoreState()

    # After the curves, so that none of them is drawn through a number.
    if not fig.get("blank"):
        size, every = 5.6, fig.get("label_every")
        need = lambda n, span, room: next(k for k in (1, 2, 4, 5, 10) if span / n * k >= room)
        ex = every or need(nx, W, max(stringWidth(str(v), "Helvetica", size) for v in (xa, xb)) + 3)
        ey = every or need(ny, H, 7)
        show = lambda v: str(round(v, 6)).replace("-", "–")
        # Along each axis, numbers go on the side with less of the curves in the way.
        dots = [(X(a), Y(b)) for a, b in list(fig.get("dots", [])) + list(fig.get("points", {}).values())]
        blockers = taken + 8 * dots
        inway = lambda at: sum(abs(q[0] - a) < 5 and abs(q[1] - b) < 3.5 for a, b in at for q in blockers)
        xv = [v for k in range(int(nx) + 1) if (v := xa + k * xs) and round(v / xs) % ex == 0]
        yv = [v for k in range(int(ny) + 1) if (v := ya + k * ys) and round(v / ys) % ey == 0
              and (v < yb or xa >= 0)]                     # the axis name is beside the top one
        # The negative and the positive half of an axis each choose for themselves.
        def choose(values, one, other):
            side = {v: other if sum(inway([other(w)]) for w in half) < sum(inway([one(w)]) for w in half) else one
                    for half in ([w for w in values if w < 0], [w for w in values if w > 0]) for v in half}
            # One that is still in the way of a curve moves by itself.
            return {v: min((f, other, one), key=lambda g: inway([g(v)])) for v, f in side.items()}
        xat = choose(xv, lambda v: (X(v), ax - 5), (lambda v: (X(v), ax - 5)) if ya >= 0 else lambda v: (X(v), ax + 5))
        yat = choose(yv, lambda v: (ay - 5, Y(v)), (lambda v: (ay - 5, Y(v))) if xa >= 0 else lambda v: (ay + 5, Y(v)))

        def halo(x, y, s, align):                        # printed over the grid, so clear behind it
            s = show(s); w = stringWidth(s, "Helvetica", size)
            left = x - w / 2 if align == "c" else x - w if align == "r" else x
            c.setFillColor(colors.white); c.setFillAlpha(.85); c.rect(left - .4, y - 2.4, w + .8, 4.9, stroke=0, fill=1); c.setFillAlpha(1)
            _text(c, x, y, s, size, bold=False, align=align)
            taken.extend((left + w * k / 2, y + d) for k in (0, 1, 2) for d in (-2, 2) for _ in range(3))
        for v in xv:
            halo(X(v), xat[v](v)[1], v, "c")
        if xa == 0 and ya >= 0:
            halo(X(0), ax - 5, 0, "c")
        for v in yv:
            left = yat[v](v)[0] < ay
            halo(ay + (-2 if left else 2), Y(v), v, "r" if left else "l")
    if fig.get("on_line"):                               # each letter in a circle on its own line
        def spots(cv):
            for k in range(6, 115):
                v = xa + (xb - xa) * k / 120; w = curve(cv["y"], v)
                if w is not None and Y(w) - y0 > 8 and y0 + H - Y(w) > 8:
                    yield X(v), Y(w)
        lines = [list(spots(cv)) for cv in fig["curves"]]
        for k, cv in enumerate(fig["curves"]):
            others = [q for j, l in enumerate(lines) if j != k for q in l] + [(X(a), Y(b)) for a, b in fig.get("dots", [])]
            x, y = max(lines[k], key=lambda p: min([math.dist(p, q) for q in others] + [p[0] - ay, abs(p[1] - ax), 16]))
            c.setLineWidth(.8); c.setFillColor(colors.white); c.circle(x, y, 5, stroke=1, fill=1)
            _text(c, x, y, cv["label"], 7)
    for cv in [] if fig.get("on_line") else fig.get("curves", []):
        if isinstance(cv, dict) and cv.get("label"):
            spots = [xa + (xb - xa) * k / 60 for k in range(57, 2, -1)]
            x = next(v for v in spots if (w := curve(cv["y"], v)) is not None and ya + .12 * (yb - ya) < w < yb - .12 * (yb - ya))
            label(X(x), Y(curve(cv["y"], x)), cv["label"], gap=6)
    for v in fig.get("vectors", []):
        (a, b), (p, q) = v["from"], v["to"]
        c.setLineWidth(1.3); c.line(X(a), Y(b), X(p), Y(q)); _arrow(c, X(a), Y(b), X(p), Y(q), 6)
        if v.get("label"):
            label((X(a) + X(p)) / 2, (Y(b) + Y(q)) / 2, v["label"])
    c.setFillColor(colors.black)
    for a, b in fig.get("dots", []):
        assert xa <= a <= xb and ya <= b <= yb, (a, b)
        c.circle(X(a), Y(b), 1.5, stroke=0, fill=1)
    for name, (a, b) in fig.get("points", {}).items():
        assert xa <= a <= xb and ya <= b <= yb, (a, b)
        c.setFillColor(colors.black); c.circle(X(a), Y(b), 1.9, stroke=0, fill=1)
        label(X(a), Y(b), name)


# ------------------------------------------------------------------ Grade 8 and high school

def parallels(angle, labels):
    """Two parallel lines cut by a third. labels: {position: text}. Positions 0-3 are at the
    upper crossing and 4-7 at the lower one, each starting on the right above the line and
    going round anticlockwise; position 0 is `angle` degrees."""
    assert 35 <= angle <= 145, angle
    h = 1.0
    dx = h / math.tan(math.radians(angle))
    up, low = (dx / 2, h / 2), (-dx / 2, -h / 2)
    parts = []
    for x, y in (up, low):
        parts.append({"seg": [(-1.5, y), (1.5, y)], "arrow": 2})
        parts.append({"seg": [(1.05, y - .07), (1.15, y)]}); parts.append({"seg": [(1.05, y + .07), (1.15, y)]})
    far = lambda p, d: (p[0] + d * math.cos(math.radians(angle)), p[1] + d * math.sin(math.radians(angle)))
    parts.append({"seg": [far(low, -.55), far(up, .55)], "arrow": 2})
    edge = [0, angle, 180, 180 + angle, 360]
    for k, t in labels.items():
        parts.append({"arc": [up if k < 4 else low, edge[k % 4], edge[k % 4 + 1]], "label": t, "r": 7})
    return {"kind": "diagram", "parts": parts, "angle": angle, "margin": 7}


def parallels_angle(fig, position):
    return fig["angle"] if position % 2 == 0 else 180 - fig["angle"]


def right_triangle(base, height, labels, angle=None, note=None):
    """A right triangle: labels are (base, height, long side), angle the label at the far
    end of the base. Drawn to scale, so do not give it a shape too thin to label."""
    assert F(1, 4) <= F(str(base)) / F(str(height)) <= 4, (base, height)
    return polygon([(0, 0), (base, 0), (0, height)], sides=[labels[0], labels[2], labels[1]], right=[0],
                   angles=[None, angle, None], note=note)


def similar_pair(pts, factor, sides_a, sides_b, gap=None, corners_a=(), corners_b=(), **more):
    """Two similar polygons side by side, the second `factor` times the size of the first."""
    w = max(p[0] for p in pts) - min(p[0] for p in pts)
    shift = w + (gap if gap is not None else .45 * w * max(1, factor)) - min(p[0] for p in pts) * (factor - 1)
    a = polygon(pts, sides=sides_a, corners=corners_a, **more)
    b = polygon([(x * factor + shift, y * factor) for x, y in pts], sides=sides_b, corners=corners_b, **more)
    return {"kind": "diagram", "parts": a["parts"] + b["parts"], "factor": factor, "margin": 9}


def move(pts, *steps):
    """Corners after transformations, in order: ("translate", dx, dy), ("reflect", "x" or
    "y" for that axis, "y=x", ("x", 2) for the line x = 2), ("rotate", degrees
    anticlockwise about the origin, in quarter turns) or ("dilate", k)."""
    for kind, *a in steps:
        if kind == "translate":
            f = lambda x, y: (x + a[0], y + a[1])
        elif kind == "dilate":
            f = lambda x, y: (x * a[0], y * a[0])
        elif kind == "rotate":
            f = {90: lambda x, y: (-y, x), 180: lambda x, y: (-x, -y), 270: lambda x, y: (y, -x)}[a[0] % 360]
        elif kind == "reflect":
            m = a[0]
            f = {"x": lambda x, y: (x, -y), "y": lambda x, y: (-x, y), "y=x": lambda x, y: (y, x)}.get(m) if isinstance(m, str) \
                else (lambda x, y: (2 * m[1] - x, y)) if m[0] == "x" else (lambda x, y: (x, 2 * m[1] - y))
        else:
            raise ValueError(kind)
        pts = [f(x, y) for x, y in pts]
    return [list(p) for p in pts]


def normal_curve(mean, sd, below=None, above=None, between=None, name="x"):
    """A normal curve marked at the mean and each standard deviation, part of it shaded."""
    f = f"exp(-((x - {mean}) / {sd})**2 / 2)"
    a, b = between or (above, mean + 3.5 * sd) if above is None else (above, mean + 3.5 * sd)
    if below is not None:
        a, b = mean - 3.5 * sd, below
    return {"kind": "normal", "mean": mean, "sd": sd, "curve": f, "from": a, "to": b, "name": name}


@picture("normal")
def _draw_normal(c, fig, fx, fy, fw, fh):
    m, sd = fig["mean"], fig["sd"]
    X = lambda v: fx + 6 + (fw - 12) * (v - m + 3.5 * sd) / (7 * sd)
    Y = lambda v: fy + 22 + (fh - 28) * v
    xs = [m + sd * (k / 20 - 3.5) for k in range(141)]
    inside = [fig["from"]] + [x for x in xs if fig["from"] < x < fig["to"]] + [fig["to"]]
    _path(c, [(X(inside[0]), Y(0))] + [(X(x), Y(curve(fig["curve"], x))) for x in inside] + [(X(inside[-1]), Y(0))], MID)
    c.setLineWidth(1.1); _path(c, [(X(x), Y(curve(fig["curve"], x))) for x in xs], None, close=False)
    c.setLineWidth(.8); c.line(fx + 2, Y(0), fx + fw - 2, Y(0))
    for k in range(-3, 4):
        v = m + k * sd
        c.line(X(v), Y(0), X(v), Y(0) - 3); _text(c, X(v), Y(0) - 8, f"{v:g}".replace("-", "–"), 5.8, bold=False)
    _text(c, fx + fw / 2, fy + 5, fig["name"], 6.5)


def unit_circle(deg, label=None, point=None):
    """The unit circle with a radius at `deg` degrees; `point` labels where it meets it."""
    end = _at(0, 0, 1, deg)
    parts = [{"circle": (0, 0, 1), "fill": False}, {"seg": [(-1.3, 0), (1.3, 0)], "arrow": 1},
             {"seg": [(0, -1.3), (0, 1.3)], "arrow": 1}, {"seg": [(0, 0), end]},
             {"dot": end, "label": point, "at": deg}, {"text": (1.17, -.36), "label": "1"}]
    if label:
        turn = deg % 360 or 360
        parts.append({"arc": [(0, 0), 0, turn], "r": 8})
        a = math.radians(turn / 2)                        # kept off the axes
        x, y = (math.copysign(max(abs(f(a)), m), f(a)) * .52 for f, m in ((math.cos, .75), (math.sin, .5)))
        parts.append({"text": (x, y), "label": label})
    return {"kind": "diagram", "parts": parts, "deg": deg, "margin": 6}


def venn(only_a, both, only_b, neither, names=("A", "B")):
    """Two overlapping events with a count in each region."""
    parts = [{"poly": [(-2.1, -1.35), (2.1, -1.35), (2.1, 1.35), (-2.1, 1.35)], "fill": False},
             {"circle": (-.55, 0, 1)}, {"circle": (.55, 0, 1), "fill": False}]
    for x, y, v in ((-1, 0, only_a), (0, 0, both), (1, 0, only_b), (1.8, -1.05, neither), (-1.6, 1.0, names[0]), (1.6, 1.0, names[1])):
        parts.append({"text": (x, y), "label": str(v)})
    return {"kind": "diagram", "parts": parts, "margin": 2, "counts": [only_a, both, only_b, neither]}


# The helpers that give answers, checked against cases worked by hand.
assert [sum(is_symmetry_line(s, k / 2) for k in range(360)) for s in SYMMETRY] == list(SYMMETRY.values())
assert angle_size(angles([0, 35, 90]), 1) == 55 and crossing_angle(crossing(65, {}), 3) == 115
assert parallels_angle(parallels(62, {}), 4) == 62 and parallels_angle(parallels(62, {}), 7) == 118
assert inscribed_angle({"points": {"A": 200, "B": 80, "C": 320}}, "A", "B", "C") == 60
assert inscribed_angle({"points": {"A": 200, "B": 260, "C": 320}}, "A", "B", "C") == 120
assert five_numbers([5, 12, 20, 25, 28, 35, 48]) == [5, 12, 25, 35, 48] and five_numbers([1, 2, 3, 4]) == [1, 1.5, 2.5, 3.5, 4]
assert move([[4, 3]], ("rotate", 90), ("reflect", "x"), ("translate", 1, 0)) == [[-2, -4]]
assert move([[4, 3]], ("reflect", ("x", 2)), ("dilate", 2)) == [[0, 6]]
assert abs(polygon_area(polygon(triangle(14, 15, 13))) - 84) < 1e-9
assert coins_total({"bills": [1], "coins": [25, 10, 1]}) == 136 and blocks_value({"hundreds": 3, "tens": 5, "ones": 12}) == 362
assert spinner_chance({"parts": ["1", "3", "2", "3"]}, "3") == F(1, 2) and curve("3/(x-1)", 1) is None
