"""Grade 5. The listed mistakes are ones seen on marked papers or common at this grade."""
from decimal import Decimal as D
from fractions import Fraction as F
from math import gcd, lcm

from templates import *
from templates import nb

dec, frac, mixed = lib.dec, lib.frac, lib.mixed


def big(n):
    return f"{n:,}"


def d_(n, places):
    """The whole number n moved `places` to the right of the point."""
    return D(n).scaleb(-places)


# ---- Coordinates
def _grid(r, n=3):
    pts = []
    while len(pts) < n:
        p = (r.randint(1, 9), r.randint(1, 9))
        if p[0] != p[1] and p not in pts and p[::-1] not in pts and all(abs(p[0] - q[0]) + abs(p[1] - q[1]) > 2 for q in pts):
            pts.append(p)
    return pts, {"kind": "grid", "size": 10, "points": {a: list(p) for a, p in zip("PQRS", pts)}}


@template("5.G.A.1", "7e59ad", "Know the origin")
def origin(r):
    if r.random() < .5:
        a, b = r.randint(2, 9), r.randint(2, 9)
        return ask(f"Start at the origin. Go {a} right and {b} up, then {a} left and {b} down. Write the coordinates of where you are.", "(0, 0)",
                   "You are back at the origin", wrong={f"({a}, {b})": "Stopped after the first two moves", f"({2 * a}, {2 * b})": "Added all the moves"})
    x = r.randint(2, 9)
    return ask(f"The point ({x}, 0) moves {x} units left. Write its new coordinates.", "(0, 0)", f"{x} – {x} = 0, so it is at the origin",
               wrong={f"({x}, {x})": "Changed the wrong coordinate", f"({2 * x}, 0)": "Moved right"})


@template("5.G.A.1", "9a9aba", "The x-coordinate is the distance across")
def x_distance(r):
    x, y = r.sample(range(1, 13), 2)
    return ask(f"How many units is the point ({x}, {y}) from the y-axis?", x, "Distance from the y-axis is how far across: the x-coordinate",
               wrong={y: "Gave the y-coordinate, which is the distance from the x-axis", x + y: "Added the coordinates"})


@template("5.G.A.1", "ccfcad", "The y-coordinate is the distance up")
def y_distance(r):
    x, y = r.sample(range(1, 13), 2)
    return ask(f"How many units is the point ({x}, {y}) from the x-axis?", y, "Distance from the x-axis is how far up: the y-coordinate",
               wrong={x: "Gave the x-coordinate, which is the distance from the y-axis", x + y: "Added the coordinates"})


@template("5.G.A.1", "cf895e", "Move from one point to another")
def travel(r):
    x, y, a = r.randint(1, 5), r.randint(5, 9), r.randint(1, 5)
    b = r.randint(1, y - 1)
    if (x + a, y - b) == (y, x):
        a += 1
    return ask(f"Start at ({x}, {y}). Move {a} right and {b} down. Where do you land? Write the coordinates.", f"({x + a}, {y - b})",
               f"{x} + {a} = {x + a}; {y} – {b} = {y - b}", wrong={f"({y - b}, {x + a})": "Wrote the coordinates the wrong way round",
                                                                  f"({x + a}, {y + b})": "Moved up instead of down", f"({x + a}, {y})": "Only made the first move"})


@template("5.G.A.1", "d94abe", "Name a point on a grid")
def name_point(r):
    pts, fig = _grid(r)
    k = r.randrange(3)
    x, y = pts[k]
    return ask(f"Write the coordinates of point {'PQR'[k]}.", f"({x}, {y})", f"{x} across, {y} up", wrong={f"({y}, {x})": "Wrote the coordinates the wrong way round"}, figure=fig)


@template("5.G.A.2", "d2cd81", "Distances on a town map")
def town(r):
    while True:
        pts, fig = _grid(r, 2)
        (a, b), (c, d) = pts
        if a != c and b != d:
            break
    return ask(f"Go {'right' if c > a else 'left'}, then {'up' if d > b else 'down'}, from P to Q. How many units is that?", abs(a - c) + abs(b - d), f"{abs(a - c)} across and {abs(b - d)} up or down",
               wrong={abs(a - c): "Only counted across", abs(b - d): "Only counted up or down", a + b + c + d: "Added the coordinates"}, figure=fig)


@template("5.G.A.2", "d2cd81", "Read a point in a story")
def story_point(r):
    x, y = r.sample(range(2, 10), 2)
    t, what, qx, qy = r.choice([("hours", "miles", "How many hours had gone by?", "How many miles had been walked?"), ("days", "pages read", "How many days had gone by?", "How many pages had been read?"),
                                ("weeks", "height in cm", "How many weeks old is the plant?", "How many cm tall is the plant?")])
    ax = r.random() < .5
    return ask(f"On a graph, x is {t} and y is {what}. One point is ({x}, {y}). {qx if ax else qy}", x if ax else y, f"x is {t}, y is {what}",
               wrong={y if ax else x: "Read the other coordinate", x + y: "Added the coordinates"})


# ---- Shapes
ALSO = {"square": ["rectangle", "rhombus", "parallelogram"], "rectangle": ["parallelogram"], "rhombus": ["parallelogram"]}


@template("5.G.B.3", "51e2d6", "What a shape gets from its family")
def inherit_quad(r):
    k, s = r.randrange(4), r.randint(4, 15)
    if k == 0:
        a = 5 * r.randint(8, 16)
        shape = "rhombus"
        return ask(f"In every parallelogram, opposite angles are equal. A {shape} has one angle of {a}°. How many degrees is the opposite angle?", a, f"A {shape} is a parallelogram", accept=[f"{a}°"],
                   wrong={180 - a: "Gave the angle next to it, not the one opposite", 360 - a: "Took it away from 360°", 90: "Thought every angle is a right angle"})
    if k == 1:
        return ask(f"In every rectangle, the two diagonals are the same length. One diagonal of a square is {s} cm. How many cm do its two diagonals measure together?", 2 * s, "A square is a rectangle", wrong={s: "Gave one diagonal", 4 * s: "Used four lengths"})
    if k == 2:
        return ask(f"Every rhombus has four equal sides. A square has one side of {s} cm. How many cm is its perimeter?", 4 * s, "A square is a rhombus", wrong={s * s: "Found the area", 2 * s: "Used only two sides"})
    a, b = r.sample(range(3, 15), 2)
    return ask(f"In every parallelogram, opposite sides are equal. Two sides of a rectangle that meet at a corner are {a} cm and {b} cm. How many cm is its perimeter?", 2 * (a + b), "A rectangle is a parallelogram", wrong={a + b: "Added only the two sides given", a * b: "Found the area"})


@template("5.G.B.3", "e3e2af", "What triangles and polygons get from their family")
def inherit_other(r):
    k = r.randrange(4)
    if k == 0:
        a = r.randint(15, 75)
        return ask(f"The angles of every triangle add to 180°. A right triangle has an angle of {a}°. How many degrees is its third angle?", 90 - a, f"180 – 90 – {a}", accept=[f"{90 - a}°"], wrong={180 - a: "Left out the right angle", 180 - 2 * a: "Took the angle away twice"})
    if k == 1:
        a = 2 * r.randint(10, 70)
        return ask(f"Every isosceles triangle has two equal angles. The angles of a triangle add to 180°. An isosceles triangle has one angle of {a}° and two equal angles. How many degrees is each equal angle?", 90 - a // 2, f"(180 – {a}) ÷ 2", wrong={180 - a: "Gave both angles together", a: "Took it as equal to the angle given"})
    n, name = r.choice([(5, "pentagon"), (6, "hexagon"), (8, "octagon"), (3, "triangle")]); s = r.randint(4, 15)
    if k == 2:
        return ask(f"All the sides of every regular polygon are equal. A regular {name} has one side of {s} cm. How many cm is its perimeter?", n * s, f"{n} × {s}", wrong={(n + 1) * s: f"Used {n + 1} sides", (n - 1) * s: f"Used {n - 1} sides", n + s: "Added instead of multiplying"})
    return ask(f"All the sides of every regular polygon are equal. A regular {name} has a perimeter of {n * s} cm. How many cm is each side?", s, f"{n * s} ÷ {n}", wrong={n * s - n: "Subtracted the number of sides", n * n * s: "Multiplied instead of dividing"})


@template("5.G.B.4", "175a45", "Sort quadrilaterals")
def sort_quads(r):
    shapes = ["square", "rectangle", "rhombus", "trapezoid"]
    r.shuffle(shapes)
    want = r.choice(["rectangle", "rhombus", "parallelogram"])
    good = [a for a, s in zip("ABCD", shapes) if s == want or want in ALSO.get(s, [])]
    only = [a for a, s in zip("ABCD", shapes) if s == want]
    wrong = {"ABCD": "Chose every quadrilateral"}
    if only:
        wrong[", ".join(only)] = f"Left out the square, which is also a {want}"
    elif want == "parallelogram":
        wrong[", ".join(a for a in good if shapes["ABCD".index(a)] != "square")] = "Left out the square, which is also a parallelogram"
    return ask(f"Which of these are {'rhombuses' if want == 'rhombus' else want + 's'}? Write all the letters.", ", ".join(good), ", ".join(shapes["ABCD".index(a)] for a in good), wrong=wrong,
               figure={"kind": "flat", "items": [{"shape": s, "label": a} for a, s in zip("ABCD", shapes)]})


@template("5.G.B.4", "8bd3a0", "Sort triangles")
def sort_triangles(r):
    k = r.randrange(3)
    if k == 0:
        a, b, c = r.randint(4, 12), r.randint(5, 9), r.randint(3, 8)
        tri = [(f"{a}, {a}, {a}", True, True), (f"{b}, {b}, {b + 2}", True, False), (f"{c}, {c + 1}, {c + 2}", False, False)]
        r.shuffle(tri)
        good = [x for x, t in zip("ABC", tri) if t[1]]
        return ask("These are the sides of three triangles. Which are isosceles? Write all the letters. " + nb("  ").join(nb(f"{x}: {t[0]}") for x, t in zip("ABC", tri)), ", ".join(good), "Isosceles means at least two equal sides",
                   wrong={[x for x, t in zip("ABC", tri) if t[1] and not t[2]][0]: "Left out the equilateral triangle, which is also isosceles", [x for x, t in zip("ABC", tri) if t[2]][0]: "Thought isosceles means all sides equal", "ABC": "Chose every triangle"})
    if k == 1:
        x = r.choice([20, 25, 30, 35, 40, 50])
        return choose(r, f"Two angles of a triangle are {x}° and {90 - x}°. Which kind is it? (The angles add to 180°.)", "right and scalene",
                      {"acute and scalene": "Did not find the third angle", "right and isosceles": "Did not check for equal angles"}, "The third angle is 90°, and all are different")
    x = r.choice([100, 110, 120, 130, 140])
    return choose(r, f"Two angles of a triangle are {(180 - x) // 2}° and {(180 - x) // 2}°. Which kind is it? (The angles add to 180°.)", "obtuse and isosceles",
                  {"acute and isosceles": "Did not find the third angle", "obtuse and scalene": "Did not use the equal angles"}, f"The third angle is {x}°")


# ---- Measurement
CUST = [("feet", "inches", 12), ("yards", "feet", 3), ("pounds", "ounces", 16), ("gallons", "quarts", 4), ("quarts", "pints", 2), ("pints", "cups", 2), ("tons", "pounds", 2000), ("gallons", "cups", 16)]
METRIC = [("m", "cm", 100), ("km", "m", 1000), ("kg", "g", 1000), ("L", "mL", 1000), ("cm", "mm", 10), ("g", "mg", 1000)]


@template("5.MD.A.1", "783e04", "Change to a smaller unit")
def to_smaller(r):
    if r.random() < .5:
        b, s, k = r.choice(METRIC); v = d_(r.randint(12, 985), 2 if k >= 100 else 1)
        return ask(f"How many {s} are in {dec(v)} {b}?", dec(v * k), f"{dec(v)} × {big(k)}", wrong={dec(v / k): "Divided instead of multiplying", dec(v * k / 10): "Moved the point one place too few", dec(v * k * 10): "Moved the point one place too many"})
    b, s, k = r.choice([c for c in CUST if c[2] in (3, 12, 16, 4) and c[0] != "gallons" or c[1] == "quarts"]); n, e = r.randint(2, 9), r.randint(2, k - 1)
    return ask(f"How many {s} are in {n} {b} {e} {s}?", n * k + e, f"{n} × {k} + {e}", wrong={n * k: f"Left out the extra {s}", 10 * n + e: f"Used 10 instead of {k}", n + e: "Added the two numbers"})


@template("5.MD.A.1", "0c81b7", "Change to a larger unit")
def to_larger(r):
    if r.random() < .5:
        b, s, k = r.choice(METRIC); v = r.randint(3, 99) * r.choice([1, 10]) * (k // 100 or 1)
        return ask(f"How many {b} are in {big(v)} {s}?", dec(D(v) / k), f"{big(v)} ÷ {big(k)}", wrong={v * k: "Multiplied instead of dividing", dec(D(v) / k * 10): "Moved the point one place too few", dec(D(v) / k / 10): "Moved the point one place too many"})
    b, s, k = r.choice([c for c in CUST if c[2] in (3, 4, 12, 16)]); v = k * r.randint(2, 9) + r.choice([0, k // 2 if k % 2 == 0 else 1, k // 4 or 1])
    return ask(f"How many {b} are in {v} {s}? Use a mixed number if you need one.", mixed(F(v, k)), f"{v} ÷ {k}",
               wrong={v * k: "Multiplied instead of dividing", **({v // k: "Left off the part that was left over", dec(D(v // k) + D(v % k) / 10 ** len(str(v % k))): f"Wrote the {v % k} left over as a decimal"} if v % k else {})})


@template("5.MD.A.1", "0013fb", "Unit problems with more than one step")
def unit_story(r):
    who, k = r.choice(KIDS), r.randrange(4)
    if k == 0:
        n, g = r.randint(3, 8), 25 * r.randint(5, 19); t = n * g
        return ask(f"A cook uses {g} g of rice for each of {n} meals. How many kilograms is that?", dec(D(t) / 1000), f"{n} × {g} = {t} g, then ÷ 1,000",
                   wrong={t: "Did not change grams to kilograms", dec(D(t) / 100): "Divided by 100, not 1,000"})
    if k == 1:
        f, i, n = r.randint(2, 6), r.randint(2, 11), r.randint(2, 5); t = n * (12 * f + i)
        return ask(f"{who} cuts {n} boards, each {f} feet {i} inches long. How many inches is that in all?", t, f"{n} × {12 * f + i}",
                   wrong={12 * f + i: "Found only one board", n * (10 * f + i): "Used 10 inches in a foot", n * 12 * f + i: "Counted the extra inches only once"})
    if k == 2:
        L, n = r.randint(2, 5), r.choice([4, 5, 8, 10]); ml = r.choice([125, 150, 200, 250]); left = 1000 * L - n * ml
        if left <= 0:
            L, left = L + 2, left + 2000
        return ask(f"A jug holds {L} L. {who} fills {n} cups with {ml} mL each. How many milliliters are left?", left, f"{1000 * L} – {n * ml}",
                   wrong={n * ml: "Gave the amount poured out", 1000 * L - ml: "Took away only one cup", abs(100 * L - n * ml): "Used 100 mL in a liter"})
    n, c = r.randint(3, 7), r.randint(3, 8)
    return ask(f"{who} makes {n} gallons of juice and sells it by the cup. A gallon is 16 cups and a cup costs ${c}. How many dollars is all the juice worth?", n * 16 * c, f"{n} × 16 × {c}",
               wrong={n * c: "Did not change gallons to cups", n * 16: "Gave the number of cups"})


@template("5.MD.B.2", "fcae5c", "Work with a line plot of fractions")
def line_plot(r):
    d = r.choice([4, 8])
    ks = r.sample(range(1, d + 1), r.choice([3, 4])); counts = {k: r.randint(1, 4) for k in sorted(ks)}
    vals = {frac(F(k, d)): n for k, n in counts.items()}
    what, u = r.choice([("ropes", "m"), ("jugs", "cups"), ("bags", "kg")])
    tot = sum(F(k, d) * n for k, n in counts.items()); once = sum(F(x, d) for x in counts)
    fig = {"kind": "lineplot", "denominator": d, "max": 1, "values": vals, "caption": f"{what} ({u})"}
    k = r.randrange(3)
    if k == 0:
        return ask(f"What do all the {what} add up to?", f"{mixed(tot)} {u}", " + ".join(f"{n} × {v}" for v, n in vals.items()), unit=u, need_unit=True,
                   wrong={f"{mixed(once)} {u}": "Counted each value once, not once for each x", f"{sum(counts.values())} {u}": "Counted the x marks"}, figure=fig)
    if k == 1:
        have = int(tot) + r.randint(1, 3)
        return ask(f"How much more is needed to make {have} {u}?", f"{mixed(have - tot)} {u}", f"{have} – {mixed(tot)}", unit=u, need_unit=True,
                   wrong={f"{mixed(tot)} {u}": "Gave the total, not how much more is needed", f"{mixed(abs(have - once))} {u}": "Counted each value once, not once for each x"}, figure=fig)
    n = sum(counts.values())
    return ask(f"{n} people share it all. How much does each get?", f"{mixed(tot / n)} {u}", f"{mixed(tot)} ÷ {n}", unit=u, need_unit=True,
               wrong={f"{mixed(tot)} {u}": "Gave the total, not one share", f"{mixed(once / n)} {u}": "Counted each value once, not once for each x"}, figure=fig)


# ---- Volume
def _prism(r, lo=2, hi=12):
    return r.randint(lo + 1, hi), r.randint(lo, max(lo + 1, hi - 3)), r.randint(lo, max(lo + 1, hi - 2))


def _vol_wrong(l, w, h, u):
    v = l * w * h
    return {f"{l + w + h} {u}³": "Added the edges instead of multiplying", f"{l * w} {u}³": "Found the area of the base and left out the height",
            f"{2 * (l * w + l * h + w * h)} {u}³": "Found the surface area", f"{v} {u}²": "Right number, but square units are for area", f"{v} {u}": "Right number, but volume needs cubic units"}


@template("5.MD.C.3.a", "7cc9fb", "Know the unit cube")
def unit_cube(r):
    u = r.choice(["cm", "in", "m"])
    if r.random() < .5:
        return ask(f"A cube has edges of 1 {u}. What is its volume?", f"1 {u}³", "1 × 1 × 1", unit=f"{u}³", need_unit=True,
                   wrong={f"3 {u}³": "Added the edges", f"6 {u}³": "Counted the faces", f"1 {u}": "Right number, but volume needs cubic units"})
    n = r.randint(2, 5)
    return ask(f"A cube has edges of {n} {u}. How many cubes with edges of 1 {u} have the same volume?", n ** 3, f"{n} × {n} × {n}", wrong={n: "Counted along one edge only", n * n: "Filled only one layer", 3 * n: "Added the edges", 6 * n * n: "Found the surface area"})


@template("5.MD.C.3.b", "fd96dd", "Volume is the number of cubes that fit")
def packed(r):
    n, g = r.randint(18, 96), r.randint(2, 9)
    if r.random() < .5:
        return ask(f"A box is packed with {n} cubes, each 1 cm³, with no gaps. What is the volume of the box?", f"{n} cm³", f"{n} cubes of 1 cm³", unit="cm³", need_unit=True,
                   wrong={f"{n} cm²": "Right number, but square units are for area", f"{n} cm": "Right number, but volume needs cubic units"})
    return ask(f"A box is filled with {n} unit cubes. {g} more would fit in the gaps. What is the volume of the box in cubic units?", n + g, f"{n} + {g}", wrong={n: "Did not count the gaps", n - g: "Took the gaps away"})


@template("5.MD.C.4", "7f339f", "Count cubes, including hidden ones")
def count_cubes(r):
    l, w, h = r.randint(3, 5), r.randint(2, 3), r.randint(2, 4)
    return ask("This solid block is made of unit cubes. How many cubes are in it?", l * w * h, f"{l * w} in each layer, {h} layers",
               wrong={lib.cubes_visible(l, w, h): "Counted only the cubes you can see", l * h: "Counted only the front", l * h + l * w + w * h: "Counted the squares you can see"},
               figure={"kind": "cubes", "l": l, "w": w, "h": h})


@template("5.MD.C.5.a", "653ba7", "Pack a box in layers")
def layers(r):
    l, w, h = r.randint(3, 8), r.randint(2, 6), r.randint(3, 7)
    if r.random() < .5:
        return ask(f"One layer of unit cubes covers the bottom of a box in {w} rows of {l}. The box holds {h} layers. How many cubes fit?", l * w * h, f"{w} × {l} × {h}",
                   wrong={l * w: "Found only one layer", l * w + h: "Added the layers instead of multiplying", l + w + h: "Added the numbers"})
    return ask(f"{l * w * h} unit cubes fill a box in {h} equal layers. How many cubes are in each layer?", l * w, f"{l * w * h} ÷ {h}", wrong={l * w * h * h: "Multiplied instead of dividing", l * w * h - h: "Subtracted"})


@template("5.MD.C.5.a", "2a6c57", "A product of three numbers as a volume")
def threefold(r):
    l, w, h = r.sample(range(2, 10), 3)
    return choose(r, f"Which box has a volume of {nb(f'({l} × {w}) × {h}')} cubic units?", f"base {l} by {w}, height {h}",
                  {f"base {l + w} by {h}, height 1": "Added two of the edges", f"base {l} by {w}, height {h + 1}": "Counted one layer too many"}, "Base times height")


@template("5.MD.C.5.b", "a3ef0b", "Volume from three edges")
def vol_lwh(r):
    l, w, h = _prism(r); u = r.choice(["cm", "in", "m"])
    return ask("What is the volume of this box?", f"{l * w * h} {u}³", f"{l} × {w} × {h}", unit=f"{u}³", need_unit=True, wrong=_vol_wrong(l, w, h, u),
               figure={"kind": "solids", "items": [{"solid": "box", "l": min(l, 8), "w": min(w, 6), "h": min(h, 7), "dims": {"l": f"{l} {u}", "w": f"{w} {u}", "h": f"{h} {u}"}}]})


@template("5.MD.C.5.b", "a3ef0b", "Find a missing edge from the volume")
def missing_edge(r):
    l, w, h = _prism(r, 3, 9); u = r.choice(["cm", "in", "m"]); v = l * w * h
    return ask(f"A box has a volume of {v} {u}³. It is {l} {u} long and {w} {u} wide. How tall is it?", f"{h} {u}", f"{v} ÷ {l * w}", unit=u, need_unit=True,
               wrong={f"{v // l} {u}": "Divided by the length but not the width", f"{v - l - w} {u}": "Subtracted the edges", f"{v - l * w} {u}": "Subtracted the base instead of dividing", f"{h} {u}³": "Right number, but a height is not in cubic units"})


@template("5.MD.C.5.b", "083e4a", "Volume in a story")
def vol_story(r):
    thing, u, (l, w, h) = r.choice([("fish tank", "cm", (10 * r.randint(3, 7), 5 * r.randint(4, 8), 5 * r.randint(4, 7))), ("sandbox", "in", (r.randint(40, 60), r.randint(30, 40), r.randint(5, 10))),
                                    ("pool", "m", (r.randint(10, 25), r.randint(5, 12), r.randint(2, 3))), ("toy chest", "in", (r.randint(24, 36), r.randint(12, 18), r.randint(12, 18)))])
    return ask(f"A {thing} is {l} {u} long, {w} {u} wide and {h} {u} deep. What is its volume?", f"{l * w * h} {u}³", f"{l} × {w} × {h}", unit=f"{u}³", need_unit=True, wrong=_vol_wrong(l, w, h, u))


@template("5.MD.C.5.b", "81d8e8", "Volume from the base area")
def vol_bh(r):
    b, h, u = r.randint(12, 60), r.randint(3, 12), r.choice(["cm", "in", "m"])
    if r.random() < .5:
        return ask(f"The base of a box has an area of {b} {u}². The box is {h} {u} tall. What is its volume?", f"{b * h} {u}³", f"{b} × {h}", unit=f"{u}³", need_unit=True,
                   wrong={f"{b + h} {u}³": "Added instead of multiplying", f"{b * h} {u}²": "Right number, but square units are for area", f"{b * b * h} {u}³": "Squared the base area"})
    return ask(f"A box has a volume of {b * h} {u}³ and is {h} {u} tall. What is the area of its base?", f"{b} {u}²", f"{b * h} ÷ {h}", unit=f"{u}²", need_unit=True, wrong={f"{b * h * h} {u}²": "Multiplied instead of dividing", f"{b * h - h} {u}²": "Subtracted", f"{b} {u}": "Right number, but area needs square units"})


@template("5.MD.C.5.b", "b553c9", "Volume from the base area in a story")
def vol_bh_story(r):
    b, h = r.randint(15, 60), r.randint(3, 9); thing = r.choice(["shed", "garage", "storage room", "truck"])
    return ask(f"The floor of a {thing} has an area of {b} m². Boxes fill it to a height of {h} m. What volume do the boxes fill?", f"{b * h} m³", f"{b} × {h}", unit="m³", need_unit=True,
               wrong={f"{b + h} m³": "Added instead of multiplying", f"{b * h} m²": "Right number, but square units are for area", f"{b * h} m": "Right number, but volume needs cubic units"})


@template("5.MD.C.5.c", "b1240a", "Volumes add")
def vol_additive(r):
    a, b = r.randint(24, 90), r.randint(18, 80)
    if r.random() < .5:
        return ask(f"Two boxes of {a} cm³ and {b} cm³ are glued together. What is the volume of the new solid?", f"{a + b} cm³", f"{a} + {b}", unit="cm³", need_unit=True,
                   wrong={f"{a * b} cm³": "Multiplied the volumes", f"{abs(a - b)} cm³": "Subtracted the volumes"})
    return ask(f"A solid of {a + b} cm³ is cut into two boxes. One is {a} cm³. How many cm³ is the other?", b, f"{a + b} – {a}", wrong={2 * a + b: "Added", F(a + b, 2) if (a + b) % 2 == 0 else a: "Took the two boxes as equal"})


@template("5.MD.C.5.c", "978d5e", "Volume of an L-shaped solid")
def vol_l(r):
    w, h1, h2, z = r.randint(6, 9), r.randint(2, 4), r.randint(3, 4), r.randint(2, 6)
    w2 = r.randint(2, w - 3)                                        # a notch big enough for its two labels
    v = (w * h1 + w2 * h2) * z
    return ask(f"This is the front of a solid. It goes back {z} cm. What is its volume?", f"{v} cm³", f"({w} × {h1} + {w2} × {h2}) × {z}", unit="cm³", need_unit=True,
               wrong={f"{w * (h1 + h2) * z} cm³": "Used the whole outside rectangle", f"{w * h1 + w2 * h2} cm³": "Found the front area and left out how far back it goes", f"{w * h1 * z} cm³": "Found only the lower box", f"{v} cm²": "Right number, but square units are for area"},
               figure={"kind": "tiles", "rects": [[0, 0, w, h1], [0, h1, w2, h2]], "unit": "cm"})


@template("5.MD.C.5.c", "d13762", "Two boxes in a story")
def vol_two_story(r):
    a, b = _prism(r, 2, 8), _prism(r, 2, 6); va, vb = a[0] * a[1] * a[2], b[0] * b[1] * b[2]
    thing = r.choice(["A step stool", "A stage", "A cake", "A planter"])
    return ask(f"{thing} is made of two boxes: {a[0]} by {a[1]} by {a[2]} inches and {b[0]} by {b[1]} by {b[2]} inches. What is its volume?", f"{va + vb} in³", f"{va} + {vb}", unit="in³", need_unit=True,
               wrong={f"{va} in³": "Found only the first box", f"{vb} in³": "Found only the second box", f"{sum(a) + sum(b)} in³": "Added the edges", f"{(a[0] + b[0]) * (a[1] + b[1]) * (a[2] + b[2])} in³": "Added the edges first, then multiplied"})


# ---- Place value
@template("5.NBT.A.1", "ba0b5d", "A digit is worth more to the left")
def times_as_much(r):
    d, k = r.randint(2, 9), r.choice([1, 1, 2, 3]); lo = r.randint(-3, 3 - k + 1)
    a, b = D(d).scaleb(lo + k), D(d).scaleb(lo)
    show = lambda x: f"{x:,f}" if x == x.to_integral() else dec(x)
    a, b = (D(int(x)) if x == x.to_integral() else x for x in (a, b))
    return ask(f"{show(a)} is how many times as much as {show(b)}?", 10 ** k, f"{k} place{'s' * (k > 1)} to the left",
               wrong={10 ** (k + 1): "Counted one place too many", 10 ** (k - 1) if k > 1 else k: "Counted one place too few", 10 * k if k > 1 else 100: "Added tens instead of multiplying"})


@template("5.NBT.A.1", "ba0b5d", "Compare the same digit in two numbers")
def same_digit(r):
    d = r.randint(2, 9); oth = [x for x in range(1, 10) if x != d]
    n = [r.choice(oth) for _ in range(5)]; i = r.randint(0, 2); j = i + r.choice([1, 2])
    m = [r.choice(oth) for _ in range(5)]
    n[i] = d; m[j] = d
    w = lambda x: dec(D("".join(map(str, x))).scaleb(-3))
    k = j - i
    return ask(f"The {d} in {w(n)} is worth how many times as much as the {d} in {w(m)}?", 10 ** k, f"{k} place{'s' * (k > 1)} apart", wrong={1: "Compared the digits, not what they are worth", 10 ** (k + 1): "Counted one place too many", 10 ** (3 - k): "Miscounted the places"})


@template("5.NBT.A.1", "051034", "A digit is worth a tenth as much to the right")
def tenth_as_much(r):
    d, e = r.randint(2, 9), r.randint(-2, 4)
    a, b = D(d).scaleb(e), D(d).scaleb(e - 1)
    show = lambda x: f"{int(x):,}" if x == x.to_integral() else dec(x)
    if r.random() < .5:
        return ask(f"What fraction of {show(a)} is {show(b)}?", "1/10", "One place to the right", wrong={10: "Gave how many times as much, not the fraction", "1/100": "Counted two places"})
    return ask(f"What is 1/10 of {show(a)}?", dec(b), f"{show(a)} ÷ 10", wrong={dec(a * 10): "Multiplied by 10", dec(b / 10): "Moved two places"})


@template("5.NBT.A.2", "14c956", "Powers of ten")
def powers(r):
    sup = "⁰¹²³⁴⁵⁶"
    k = r.randint(2, 6); p = f"10<super>{k}</super>"
    t = r.randrange(4)
    if t == 0:
        return ask(f"Write {p} as an ordinary number.", 10 ** k, " × ".join(["10"] * k), wrong={10 * k: "Multiplied 10 by the exponent", 10 ** (k + 1): "One zero too many", 10 ** (k - 1): "One zero too few"})
    if t == 1:
        return ask(f"What is the missing exponent? {big(10 ** k)} = 10<super>?</super>", k, f"{k} zeros", wrong={k + 1: "Counted the digits, not the zeros", 10 * k: "Wrote a multiple of 10"})
    k = r.randint(2, 3); p = f"10<super>{k}</super>"
    v = d_(r.randint(102, 9875), r.choice([1, 2, 3]))
    if t == 2:
        return ask(f"Work out {nb(f'{dec(v)} × {p}')}", dec(v * 10 ** k), f"{dec(v)} × {big(10 ** k)}", wrong={dec(v * 10 ** (k - 1)): "Moved the point one place too few", dec(v * 10 ** (k + 1)): "Moved the point one place too many", dec(v / 10 ** k): "Moved the point the wrong way", dec(v * 10 * k): f"Took 10 to the power {k} as {10 * k}"})
    v = D(r.randint(12, 9875)) / r.choice([1, 10])
    return ask(f"Work out {nb(f'{dec(v)} ÷ {p}')}", dec(v / 10 ** k), f"{dec(v)} ÷ {big(10 ** k)}", wrong={dec(v / 10 ** (k - 1)): "Moved the point one place too few", dec(v / 10 ** (k + 1)): "Moved the point one place too many", dec(v * 10 ** k): "Moved the point the wrong way"})


def _parts(r, places):
    """A decimal with a zero somewhere, as often as not, and its nonzero parts."""
    while True:
        digits = [r.randint(1, 9)] + [r.choice([0, r.randint(1, 9), r.randint(1, 9)]) for _ in range(places)]
        if digits[-1] and len(str(digits)) and sum(x > 0 for x in digits) >= 2:
            break
    tens = r.choice([0, r.randint(1, 9)])
    v = D(10 * tens + digits[0]) + sum(D(x).scaleb(-k) for k, x in enumerate(digits[1:], 1))
    parts = ([D(10 * tens)] if tens else []) + [D(digits[0])] + [D(x).scaleb(-k) for k, x in enumerate(digits[1:], 1) if x]
    return v, parts


def _squash(v, parts):
    """The parts written with no zeros holding places."""
    whole = sum(int(p) for p in parts if p >= 1)
    return f"{whole}." + "".join(str(int(p.scaleb(-p.adjusted()))) for p in parts if p < 1)


def _words(v, places):
    n = int(v); f = int((v - n).scaleb(places))
    return f"{words(n)} and {words(f)} {'hundredths' if places == 2 else 'thousandths'}"


def _expanded(r, parts):
    if r.random() < .5:
        return nb(" + ").join(dec(p) if p < 1 else str(int(p)) for p in parts)
    name = {-1: "1/10", -2: "1/100", -3: "1/1000"}
    return nb(" + ").join(str(int(p)) if p >= 1 else nb(f"({int(p.scaleb(-p.adjusted()))} × {name[p.adjusted()]})") for p in parts)


def _from_words(r, places):
    v, parts = _parts(r, places); f = int((v - int(v)).scaleb(places))
    if r.random() < .5 and places == 2 and v < 20:
        n, w = int(v), words(int(v))
        bad = {f"{w} and {words(f)} {'tenths' if f % 10 else 'thousandths'}": "Named the wrong place", f"{w} and {words(int(str(f).zfill(2)[::-1]) if f % 11 and f % 10 else 10 * f if f < 10 else f + 1)} hundredths": "Read the digits after the point wrongly"}
        return choose(r, f"How do you read {dec(v)}?", _words(v, places), bad, "The last digit is in the hundredths place")
    return ask(f"Write as a decimal: {_words(v, places)}.", dec(v), f"The last digit is in the {'hundredths' if places == 2 else 'thousandths'} place",
               wrong={f"{int(v)}.{f}": "Left out the zeros that hold the places", dec(int(v) + D(f).scaleb(-(places - 1))): "One place too few", dec(int(v) + D(f).scaleb(-(places + 1))): "One place too many"})


def _from_expanded(r, places):
    v, parts = _parts(r, places)
    return ask(f"Write as one number: {_expanded(r, parts)}", dec(v), "Put a zero in any empty place", wrong={_squash(v, parts): "Left out the zeros that hold the places"})


def _words_expanded(r, places):
    v, parts = _parts(r, places)
    while len(parts) < 3 or parts[-2] >= 1:
        v, parts = _parts(r, places)
    e = lambda ps: " + ".join(dec(p) if p < 1 else str(int(p)) for p in ps)
    return choose(r, f"Which is {_words(v, places)}?", e(parts), {e(parts[:-1] + [parts[-1] * 10]): "Last part ten times too big", e([p for p in parts if p >= 1] + [p / 10 for p in parts if p < 1]): "Every decimal part one place too small"}, dec(v))


@template("5.NBT.A.3.a", "2f4e3b", "Hundredths from words")
def words2(r):
    return _from_words(r, 2)


@template("5.NBT.A.3.a", "b6add9", "Thousandths from words")
def words3(r):
    return _from_words(r, 3)


@template("5.NBT.A.3.a", "364bf4", "Hundredths from expanded form")
def expanded2(r):
    return _from_expanded(r, 2)


@template("5.NBT.A.3.a", "8c0e0d", "Thousandths from expanded form")
def expanded3(r):
    return _from_expanded(r, 3)


@template("5.NBT.A.3.a", "a96daa", "Hundredths: words and expanded form")
def both2(r):
    return _words_expanded(r, 2)


@template("5.NBT.A.3.a", "a8282e", "Thousandths: words and expanded form")
def both3(r):
    return _words_expanded(r, 3)


def _near(r):
    w = r.randint(0, 48); t = r.randint(1, 8); h = r.randint(1, 8); th = r.randint(1, 9)
    a = D(f"{w}.{t}{h}{th}")
    s = r.choice([f"{w}.{t}{h + 1}", f"{w}.{t + 1}", f"{w}.{t}{h}", f"{w}.{t}{th}{h}", f"{w}.0{t}{h}"])
    return f"{w}.{t}{h}{th}", s


@template("5.NBT.A.3.b", "25797f 7497ce", "Compare decimals with a sign")
def compare_dec(r):
    a, b = _near(r)
    if r.random() < .2:
        b = a[:-1]; a = b + "0"
    if r.random() < .5:
        a, b = b, a
    s = ">" if D(a) > D(b) else "<" if D(a) < D(b) else "="
    longer = ">" if len(a) > len(b) else "<"
    return ask(f"Write &gt;, &lt; or = in the gap. {nb(f'{a} __ {b}')}", s, "Compare from the left, one place at a time",
               wrong={x: ("Thought the longer decimal is bigger" if x == longer and len(a) != len(b) else "Sign the wrong way round") for x in "><" if x != s})


@template("5.NBT.A.3.b", "7497ce", "Put decimals in order")
def order_dec(r):
    w, t = r.randint(0, 60), r.randint(2, 8)
    vals = [f"{w}.{t}", f"{w}.{t - 1}{r.randint(1, 9)}{r.randint(1, 9)}", f"{w}.0{r.randint(1, 9)}", f"{w}.{t}{r.randint(1, 9)}"]
    vals = r.sample(vals, 3)
    o = [x for _, x in sorted(zip(map(D, vals), "PQR"))]; by_len = [x for _, x in sorted(zip([int(v.split('.')[1]) for v in vals], "PQR"))]
    return ask("Order these from least to greatest. Write the letters. " + nb(" ").join(nb(f"{a}: {v}  ") for a, v in zip("PQR", vals)), ", ".join(o), " < ".join(sorted(vals, key=D)),
               accept=["".join(o), " < ".join(o)], wrong={", ".join(by_len): "Read the digits after the point as a whole number", ", ".join(o[::-1]): "Ordered from greatest to least"})


@template("5.NBT.A.4", "6a3040", "Round decimals")
def round_dec(r):
    place, k = r.choice([("whole number", 0), ("tenth", 1), ("hundredth", 2)])
    n = r.randint(1, 89) * 10 ** 3 + r.randint(0, 999)
    if r.random() < .4 and k:                                        # a 9 that carries
        s = list(f"{n:05d}"); s[1 + k] = "9"; s[2 + k] = str(r.randint(5, 9)) if 2 + k < 5 else "7"; n = int("".join(s))
    v = d_(n, 3)
    if n % 10 == 0:
        v = d_(n + r.randint(1, 4), 3)
    q = D(1).scaleb(-k); up = v.quantize(q, rounding="ROUND_HALF_UP"); cut = v.quantize(q, rounding="ROUND_DOWN")
    other = cut + q if up == cut else cut
    return ask(f"Round {v} to the nearest {place}.", str(up), f"Look at the next digit to the right",
               wrong={str(other): "Rounded the wrong way" if up == cut else "Cut the number off instead of rounding up", **({str(v.quantize(D(1).scaleb(-(k - 1)), rounding='ROUND_HALF_UP')): "Rounded to the place before"} if k else {str(v.quantize(D("0.1"), rounding="ROUND_HALF_UP")): "Rounded to the nearest tenth"})})


# ---- Whole numbers
def mul_wrong(a, b):
    rows = [a * int(x) * 10 ** i for i, x in enumerate(reversed(str(b))) if x != "0"]
    flat = sum(a * int(x) for x in str(b)); lost = 0
    for x in rows:
        lost = no_carry(lost, x)
    return {lost: "Partial products are right but a carry was lost when adding them", flat: "Did not shift the rows for tens and hundreds",
            rows[0]: "Multiplied by the ones digit only", a + b: "Added instead of multiplying"}


def _mul(r, da, db):
    a, b = r.randint(10 ** (da - 1) + 2, 10 ** da - 1), r.randint(10 ** (db - 1) + 2, 10 ** db - 1)
    if b % 10 == 0:
        b += r.randint(2, 9)
    return ask(f"Work out {nb(f'{big(a)} × {big(b)}')}", a * b, " + ".join(str(a * int(x) * 10 ** i) for i, x in enumerate(reversed(str(b)))), wrong=mul_wrong(a, b))


@template("5.NBT.B.5", "c944c4", "Multiply by a two-digit number")
def mul32(r):
    if r.random() < .6:
        return _mul(r, r.choice([2, 3]), 2)
    a, b = r.randint(112, 875), r.randint(12, 48)
    t = r.choice([f"A theater has {b} rows of {a} seats. How many seats is that?", f"A machine makes {a} bolts a minute. How many does it make in {b} minutes?", f"{b} trucks each carry {a} boxes. How many boxes is that?"])
    return ask(t, a * b, f"{a} × {b}", wrong=mul_wrong(a, b))


@template("5.NBT.B.5", "39c350", "Multiply a four-digit number by two digits")
def mul42(r):
    return _mul(r, 4, 2)


@template("5.NBT.B.5", "f71f68", "Multiply three digits by three digits")
def mul33(r):
    return _mul(r, 3, 3)


@template("5.NBT.B.5", "39865e", "Multiply four digits by three digits")
def mul43(r):
    return _mul(r, 4, 3)


def _div(r, lo, hi):
    while True:
        b = r.randint(12, 89); q = r.randint(6, 400); rem = r.randint(1, b - 1)
        if lo <= b * q + rem <= hi and b * q >= lo:
            break
    k = r.randrange(5)
    n = b * q + rem
    zero = int(str(q).replace("0", "")) if "0" in str(q) else None
    qw = {**({zero: "Left out a zero in the answer"} if zero else {}), q + 1: "One too many: the last group does not fit", q - 1: "One too few: another group fits", b * q * b: "Multiplied"}
    if k == 0:
        return ask(f"Work out {nb(f'{big(b * q)} ÷ {b}')}", q, f"{b} × {q} = {b * q}", wrong=qw)
    if k == 1:
        return ask(f"What is the remainder when {big(n)} is divided by {b}?", rem, f"{b} × {q} = {b * q}, and {n} – {b * q} = {rem}", wrong={q: "Gave the quotient, not the remainder", b - rem: "Gave how many more would make another group", rem + b: "The remainder is bigger than the divisor: one more group fits"})
    if k == 2:
        return ask(f"{big(n)} people go on a trip. Each bus holds {b}. How many buses are needed?", q + 1, f"{q} full buses and {rem} people left", wrong={q: "Left the last people without a bus", rem: "Gave the people left over"})
    if k == 3:
        thing = r.choice(THINGS)
        return ask(f"{big(n)} {thing} are packed in boxes of {b}. How many full boxes is that?", q, f"{rem} are left over", wrong={q + 1: "Counted the box that is not full", rem: f"Gave the {thing} left over"})
    thing = r.choice(THINGS)
    return ask(f"A shop has {big(n)} {thing} to share equally between {b} shelves. What is the smallest number more it needs so none are left over?", b - rem, f"{rem} {'is' if rem == 1 else 'are'} left over, and {b} – {rem} = {b - rem}", wrong={rem: "Gave how many are left over, not how many more are needed", q: "Gave the number on each shelf"})


@template("5.NBT.B.6", "e8d8c4", "Divide a three-digit number")
def div3(r):
    return _div(r, 120, 999)


@template("5.NBT.B.6", "05283a", "Divide a four-digit number")
def div4(r):
    return _div(r, 1100, 9999)


# ---- Decimals
def _uneven(r):
    """Two decimals, often with different numbers of places."""
    p, q = r.choice([(1, 2), (2, 1), (0, 2), (2, 2), (2, 0), (2, 2)])
    mk = lambda k: d_(r.randint(2 * 10 ** k, 49 * 10 ** k) // 10 * 10 + r.randint(1, 9) if k else r.randint(3, 40), k)
    return mk(p), mk(q), p, q


def _scaled(a, b):
    return int(a * 100), int(b * 100)


def _end_aligned(a, b, p, q, sign):
    x, y, k = int(a.scaleb(p)), int(b.scaleb(q)), max(p, q)
    return dec(abs(D(x + sign * y)).scaleb(-k))


@template("5.NBT.B.7", "425dce", "Add decimals")
def add_dec(r):
    a, b, p, q = _uneven(r); x, y = _scaled(a, b)
    wrong = {dec(d_(no_carry(x, y), 2)): "Added each column but did not carry", **({_end_aligned(a, b, p, q, 1): "Lined up the last digits instead of the decimal points"} if p != q else {})}
    if r.random() < .4:
        a, b = d_(r.randint(215, 2895), 2), d_(r.randint(125, 1875), 2); c = d_(5 * r.randint(21, 99), 2); t = a + b + c
        return ask(f"{r.choice(KIDS)} buys three things for ${a}, ${b} and ${c}. How much is that in all?", f"${t}", "Line up the decimal points", unit="$",
                   wrong={f"${a + b}": "Left out the last price", f"${d_(no_carry(no_carry(int(a * 100), int(b * 100)), int(c * 100)), 2)}": "Added each column but did not carry"})
    return ask(f"Work out {nb(f'{dec(a)} + {dec(b)}')}", dec(a + b), f"{a + D('0.00')} + {b + D('0.00')}", wrong=wrong)


@template("5.NBT.B.7", "445dd0", "Subtract decimals")
def sub_dec(r):
    while True:
        a, b, p, q = _uneven(r)
        if a - b > 1:
            break
    x, y = _scaled(a, b)
    wrong = {dec(d_(small_from_large(x, y), 2)): "Took the smaller digit from the larger in each column instead of regrouping", dec(a + b): "Added instead of subtracting",
             **({_end_aligned(a, b, p, q, -1): "Lined up the last digits instead of the decimal points"} if p != q else {})}
    if r.random() < .35:
        return ask(f"{r.choice(KIDS)} has ${a + D('0.00')} and wants something that costs ${a + b + D('0.00')}. How much more is needed?", f"${b + D('0.00')}", f"{a + b} – {a}", unit="$",
                   wrong={f"${2 * a + b}": "Added instead of subtracting", f"${d_(small_from_large(int((a + b) * 100), int(a * 100)), 2)}": "Took the smaller digit from the larger in each column instead of regrouping"})
    return ask(f"Work out {nb(f'{dec(a)} – {dec(b)}')}", dec(a - b), f"{a + D('0.00')} – {b + D('0.00')}", wrong=wrong)


@template("5.NBT.B.7", "486045", "Multiply decimals")
def mul_dec(r):
    p, q = r.choice([(1, 1), (1, 1), (2, 0), (1, 0)])
    x, y = r.randint(12, 98), r.randint(2, 9) if q == 0 else r.randint(3, 69)
    x += (x % 10 == 0); y += (y % 10 == 0)
    a, b, v = d_(x, p), d_(y, q), d_(x * y, p + q)
    return ask(f"Work out {nb(f'{dec(a)} × {dec(b)}')}", dec(v), f"{x} × {y} = {x * y}, then {p + q} decimal place{'s' * (p + q > 1)}",
               wrong={dec(v * 10): "Decimal point one place too far right", dec(v / 10): "Decimal point one place too far left", str(x * y): "Left out the decimal point",
                      **{dec(d_(w, p + q)): why for w, why in mul_wrong(x, y).items() if y > 9 and "Added" not in why}})


@template("5.NBT.B.7", "90b36e", "Divide decimals")
def div_dec(r):
    if r.random() < .3:
        n, c = r.randint(3, 8), r.randint(125, 1495)
        return ask(f"{n} friends share a bill of ${d_(n * c, 2)} equally. How much does each pay?", f"${d_(c, 2)}", f"{d_(n * c, 2)} ÷ {n}", unit="$", wrong={f"${dec(d_(c, 1))}": "Decimal point one place too far right", f"${d_(n * c, 2) - n}": "Subtracted instead of dividing"})
    q = r.choice([1, 1, 2]); b = d_(r.choice([2, 3, 4, 5, 6, 7, 8, 9] if q == 1 else [5, 12, 15, 25]), q); v = r.choice([D(r.randint(4, 60)), d_(r.randint(12, 95), 1)]) if q == 1 else D(r.randint(4, 40))
    a = b * v
    return ask(f"Work out {nb(f'{dec(a)} ÷ {dec(b)}')}", dec(v), f"Multiply both by {10 ** q}: {dec(a * 10 ** q)} ÷ {dec(b * 10 ** q)}",
               wrong={dec(v / 10): "Decimal point one place too far left", dec(v * 10): "Decimal point one place too far right", dec(v / 10 ** q): "Made only the divisor a whole number", dec(a * b): "Multiplied instead of dividing"})


# ---- Adding and subtracting fractions
def _unlike(r, big_first=False, most=40):
    while True:
        b, d = r.sample([2, 3, 4, 5, 6, 8, 9, 10, 12], 2)
        x, y = F(r.randint(1, b - 1), b), F(r.randint(1, d - 1), d)
        if x.denominator == b and y.denominator == d and lcm(b, d) <= most and (not big_first or x - y >= F(1, 12)):
            return x, y


def _fadd_wrong(x, y):
    m = lcm(x.denominator, y.denominator)
    return {frac(F(x.numerator + y.numerator, x.denominator + y.denominator)): "Added the tops and added the bottoms", frac(F(x.numerator + y.numerator, m)): "Found a common denominator but did not change the tops"}


def _fsub_wrong(x, y):
    a, b, m = x.numerator - y.numerator, x.denominator - y.denominator, lcm(x.denominator, y.denominator)
    return {**({frac(F(abs(a), abs(b))): "Subtracted the tops and subtracted the bottoms"} if a else {}), **({frac(F(a, m)): "Found a common denominator but did not change the tops"} if a > 0 else {}), frac(x + y): "Added instead of subtracting"}


@template("5.NF.A.1", "d022d8", "Add fractions")
def fadd(r):
    x, y = _unlike(r); m = lcm(x.denominator, y.denominator)
    if r.random() < .25:
        z = F(x.numerator + y.numerator, x.denominator + y.denominator)
        return ask(f"{r.choice(KIDS)} says {nb(f'{frac(x)} + {frac(y)} = {x.numerator + y.numerator}/{x.denominator + y.denominator}')}. That is wrong. What is the right answer?", mixed(x + y), f"{x * m}/{m} + {y * m}/{m}",
                   wrong={frac(z): "Agreed with the wrong answer", **_fadd_wrong(x, y)})
    return ask(f"Work out {nb(f'{frac(x)} + {frac(y)}')}", mixed(x + y), f"{x * m}/{m} + {y * m}/{m}", wrong=_fadd_wrong(x, y))


@template("5.NF.A.1", "089c55", "Subtract fractions")
def fsub(r):
    x, y = _unlike(r, True); m = lcm(x.denominator, y.denominator)
    return ask(f"Work out {nb(f'{frac(x)} – {frac(y)}')}", mixed(x - y), f"{x * m}/{m} – {y * m}/{m}", wrong=_fsub_wrong(x, y))


@template("5.NF.A.1", "d2565c", "Add mixed numbers")
def madd(r):
    x, y = _unlike(r, most=30); a, b = r.randint(1, 8), r.randint(1, 7)
    return ask(f"Work out {nb(f'{mixed(a + x)} + {mixed(b + y)}')}", mixed(a + b + x + y), f"{a + b} + {mixed(x + y)}",
               wrong={mixed(a + b + F(x.numerator + y.numerator, x.denominator + y.denominator)): "Added the tops and added the bottoms", **({mixed(a + b + x + y - 1): "Did not add the extra whole from the fractions"} if x + y > 1 else {})})


@template("5.NF.A.1", "3f8f80", "Subtract mixed numbers")
def msub(r):
    b, a = r.randint(1, 5), 0; a = b + r.randint(1, 4)
    if r.random() < .25:
        _, y = _unlike(r); x = F(0)
    else:
        x, y = _unlike(r, most=30)
        if x > y and r.random() < .6:
            x, y = y, x
    return ask(f"Work out {nb(f'{mixed(a + x)} – {mixed(b + y)}')}", mixed(a + x - b - y), f"Regroup: {a} is {a - 1} and 1 whole" if x < y else f"Wholes: {a} – {b} = {a - b}. Fractions: {frac(x)} – {frac(y)} = {frac(x - y)}",
               wrong={**({mixed(a - b + y - x): "Took the smaller fraction from the larger instead of regrouping", mixed(a - b + 1 + x - y): "Regrouped but did not take 1 from the whole number"} if x < y else {}), mixed(a + b + x + y): "Added instead of subtracting"})


FSTORY = [("cups", "milk"), ("cups", "flour"), ("miles", "trail"), ("hours", "practice"), ("yards", "ribbon")]


@template("5.NF.A.2", "4b7490", "Adding stories with fractions")
def fadd_story(r):
    x, y = _unlike(r); u, what = r.choice(FSTORY); who = r.choice(KIDS); w = r.choice([0, 0, r.randint(1, 4)])
    do = {"cups": "uses", "yards": "uses", "miles": "hikes", "hours": "does"}[u]
    return ask(f"{who} {do} {mixed(w + x)} {u if w + x > 1 else u[:-1]} of {what} in the morning and {mixed(y)} {u if y > 1 else u[:-1]} in the afternoon. How many {u} is that in all?",
               mixed(w + x + y), f"{mixed(w + x)} + {frac(y)}", wrong={**{mixed(w + F(k)): v for k, v in _fadd_wrong(x, y).items()}, mixed(abs(w + x - y)): "Subtracted instead of adding"})


@template("5.NF.A.2", "ed662f", "Subtracting stories with fractions")
def fsub_story(r):
    u, what = r.choice([("cups", "flour"), ("yards", "ribbon"), ("liters", "juice"), ("pounds", "clay")]); who = r.choice(KIDS)
    if r.random() < .35:
        x, y = _unlike(r); left = 1 - x
        used = F(1, r.choice([n for n in (2, 3, 4, 6, 8) if F(1, n) < left] or [12]))
        if used >= left:
            used = left / 2
        return ask(f"{who} paints {frac(x)} of a wall on Monday and {frac(used)} of the wall on Tuesday. What fraction of the wall is left?", frac(1 - x - used), f"1 – {frac(x)} – {frac(used)}",
                   wrong={frac(x + used): "Gave the part that is painted", frac(1 - x): "Took away only Monday", frac(1 - used): "Took away only Tuesday"})
    x, y = _unlike(r, True); a = r.randint(1, 4)
    if r.random() < .5:
        return ask(f"{who} has {a + 1} {u} of {what} and uses {mixed(a - 1 + y) if a > 1 else frac(y)} {u if a > 1 else u[:-1]}. How many {u} are left?", mixed(a + 1 - (a - 1 + y)), f"{a + 1} – {mixed(a - 1 + y)}",
                   wrong={mixed(2 + y): "Subtracted the whole numbers and kept the fraction", mixed(2 * a + y): "Added instead of subtracting"})
    return ask(f"{who} needs {mixed(a + x)} {u} of {what} and has {frac(y)} {u[:-1]}. How many more {u} are needed?", mixed(a + x - y), f"{mixed(a + x)} – {frac(y)}",
               wrong={mixed(a + x + y): "Added instead of subtracting", **{mixed(a + F(k)): v for k, v in _fsub_wrong(x, y).items() if "Added" not in v}})


def _estimate(r, sign):
    near = {0: [F(1, 12), F(1, 10), F(1, 15)], 1: [F(5, 9), F(4, 9), F(6, 11), F(7, 12)], 2: [F(11, 12), F(9, 10), F(14, 15), F(19, 20)]}
    while True:
        i, j = r.choice([0, 1, 2]), r.choice([0, 1, 2])
        if (i, j) != (0, 0) and (sign > 0 or i > j):
            break
    x, y = r.choice(near[i]), r.choice(near[j])
    if x == y:
        y = [z for z in near[j] if z != x][0]
    half = lambda n: mixed(F(n, 2)); v = i + sign * j
    opts = [k for k in (v - 1, v + 1, v + 2) if k >= 0][:2]
    why = "Did not round each fraction to 0, 1/2 or 1 first"
    op = "+" if sign > 0 else "–"
    return choose(r, f"Which is closest to {nb(f'{frac(x)} {op} {frac(y)}')}?", half(v), {half(k): why for k in opts}, f"About {half(i)} {op} {half(j)}")


@template("5.NF.A.2", "1f6b0f", "Estimate a fraction sum")
def fest_add(r):
    return _estimate(r, 1)


@template("5.NF.A.2", "109ac5", "Estimate a fraction difference")
def fest_sub(r):
    return _estimate(r, -1)


# ---- Fractions as division
@template("5.NF.B.3", "35bc1e", "A fraction is a division")
def as_division(r):
    b = r.randint(3, 12); a = r.choice([n for n in range(1, 20) if gcd(n, b) == 1])
    if r.random() < .5:
        return ask(f"Write {nb(f'{a} ÷ {b}')} as a fraction.", f"{a}/{b}", "The first number goes on top", wrong={f"{b}/{a}": "Put the fraction upside down"})
    return choose(r, f"Which division is the same as {a}/{b}?", f"{a} ÷ {b}", {f"{b} ÷ {a}": "Divided the bottom by the top", f"{a} × {b}": "Multiplied"}, "")


def _share(r, dens):
    b = r.choice(dens); a = r.choice([n for n in range(2, 30) if n % b])
    things, each = r.choice([("pizzas", "pizza"), ("sandwiches", "sandwich"), ("pounds of clay", "pounds"), ("yards of rope", "yards"), ("liters of juice", "liters")])
    ask_ = f"How much {each} does each one get?" if each in ("pizza", "sandwich") else f"How many {each} does each one get?"
    return ask(f"{b} people share {a} {things} equally. {ask_} Write a fraction or mixed number.", mixed(F(a, b)), f"{a} ÷ {b}",
               wrong={frac(F(b, a)): "Divided the people by what they share", **({a // b: "Left off the part that was left over"} if a > b else {}), f"1/{b}": "Gave the share of one, not of all"})


@template("5.NF.B.3", "266455", "Share equally")
def share(r):
    return _share(r, [2, 3, 4, 5, 6, 8, 10, 12])


@template("5.NF.B.3", "46b4aa", "Share equally, less common fractions")
def share_any(r):
    return _share(r, [7, 9, 11, 15])


@template("5.NF.B.3", "677ac9", "Find the whole numbers on each side")
def between(r):
    b = r.randint(3, 9); w = r.randint(2, 9); a = w * b + r.randint(1, b - 1)
    if r.random() < .5:
        return ask(f"{a}/{b} is between two whole numbers that are next to each other. What is the smaller one?", w, f"{a}/{b} = {mixed(F(a, b))}", wrong={w + 1: "Gave the larger one", a - b: "Subtracted instead of dividing"})
    things = r.choice(["pounds of rice", "yards of cloth", "gallons of paint"])
    return choose(r, f"{b} people share {a} {things} equally. Each share is between", f"{w} and {w + 1}", {f"{w + 1} and {w + 2}": "One too many", f"{w - 1} and {w}": "One too few"}, f"{a} ÷ {b} = {mixed(F(a, b))}")


# ---- Multiplying fractions
def _proper(r, lo=2, hi=9):
    b = r.randint(max(lo, 3), hi); a = r.choice([n for n in range(2 if b > 2 else 1, b) if gcd(n, b) == 1] or [1])
    return F(a, b)


@template("5.NF.B.4.a", "027af5", "Parts of a number")
def parts_of(r):
    x = _proper(r)
    if r.random() < .6:
        n = x.denominator * r.randint(2, 9)
        return ask(f"What is {frac(x)} of {n}?", mixed(x * n), f"{n} ÷ {x.denominator} × {x.numerator}", wrong={n // x.denominator: "Found one part, not all of them", n * x.denominator // x.numerator if n * x.denominator % x.numerator == 0 else n * x.numerator: "Multiplied and divided the wrong way round"})
    y = _proper(r)
    return ask(f"What is {frac(x)} of {frac(y)}?", frac(x * y), "Multiply the tops, multiply the bottoms", wrong={frac(F(x.numerator * y.numerator, lcm(x.denominator, y.denominator))): "Multiplied the tops over a common denominator", frac(x / y): "Divided instead of multiplying", frac(x + y): "Added"})


@template("5.NF.B.4.a", "61ddb8", "Multiply, then divide")
def mult_then_div(r):
    x = _proper(r)
    if r.random() < .5:
        n = r.randint(2, 11)
        return ask(f"Work out {nb(f'{frac(x)} × {n}')}", mixed(x * n), f"{x.numerator} × {n} ÷ {x.denominator}", wrong={frac(F(x.numerator, x.denominator * n)): "Multiplied the bottom, not the top", frac(F(x.numerator * n, x.denominator * n)): "Multiplied the top and the bottom", mixed(x + n): "Added"})
    n = r.randint(3, 12)
    while n % x.denominator == 0:
        n += 1
    return choose(r, f"Which is the same as {nb(f'{frac(x)} × {n}')}?", f"{x.numerator} × {n} ÷ {x.denominator}", {f"{x.denominator} × {n} ÷ {x.numerator}": "Swapped the top and the bottom", f"{n} ÷ {x.numerator} × {x.denominator}": "Divided by the top"}, "")


@template("5.NF.B.4.b", "fe7e28", "Area with fraction sides")
def farea(r):
    x, y = _proper(r), _proper(r)
    if r.random() < .5:
        x += r.randint(1, 4)
    p = 2 * (x + y)
    return ask(f"A rectangle is {mixed(x)} m long and {mixed(y)} m wide. What is its area in square meters?", mixed(x * y), f"{frac(x)} × {frac(y)}",
               wrong={mixed(p): "Found the perimeter", mixed(x + y): "Added the sides", **({mixed(int(x) + (x - int(x)) * y): "Multiplied only the fraction part"} if x > 1 else {})})


@template("5.NF.B.4.b", "9e161f", "A fraction product as an area")
def farea_model(r):
    b, d = r.randint(2, 6), r.randint(2, 6); a, c = r.randint(1, b - 1), r.randint(1, d - 1)
    return ask(f"A 1 by 1 square is cut into {b} equal columns and {d} equal rows. A rectangle covers {a} column{'s' * (a > 1)} and {c} row{'s' * (c > 1)}. What fraction of the square is it?", frac(F(a * c, b * d)), f"{a * c} of {b * d} small parts",
               wrong={frac(F(a + c, b + d)): "Added the parts", frac(F(a, b)): "Used only the columns", frac(F(c, d)): "Used only the rows"})


@template("5.NF.B.5.a", "029248", "Compare without multiplying")
def scaling(r):
    n = r.randint(112, 985)
    if r.random() < .6:
        b = r.choice([3, 4, 5, 8]); fs = [F(b - 1, b), F(b + r.randint(1, b - 1), b), F(r.randint(1, b - 2), b)]
        r.shuffle(fs)
        o = [x for _, x in sorted(zip(fs, "PQR"))]
        return ask(f"Do not multiply. Order these from least to greatest. Write the letters. " + nb("  ").join(nb(f"{x}: {n} × {frac(f)}") for x, f in zip("PQR", fs)), ", ".join(o), "The bigger the fraction, the bigger the product",
                   accept=["".join(o), " < ".join(o)], wrong={", ".join(o[::-1]): "Ordered from greatest to least"})
    k, m = r.randint(2, 9), r.randint(13, 89)
    return ask(f"How many times as big as {nb(f'{n} + {m}')} is {nb(f'{k} × ({n} + {m})')}?", k, f"It is {k} of them", wrong={k * (n + m): "Worked out the product", n + m: "Worked out the sum"})


def _which_scale(r, up):
    """Pick every fraction that makes a number bigger (or smaller) when multiplied."""
    n, b = r.randint(12, 95), r.randint(3, 8)
    hi = [F(b + r.randint(1, b - 1), b), 1 + F(1, r.randint(3, 9))]
    lo = [F(b - 1, b), F(1, r.randint(2, 9))]
    opts = r.sample([(frac(hi[0]), 1), (mixed(hi[1]), 1), (frac(lo[0]), -1), (frac(lo[1]), -1)], 3)
    opts.append((f"{b}/{b}", 0)); r.shuffle(opts)
    want = 1 if up else -1
    if len(good := [a for a, o in zip("ABCD", opts) if o[1] == want]) == 0:
        return _which_scale(r, up)
    one = [a for a, o in zip("ABCD", opts) if o[1] == 0][0]
    other = [a for a, o in zip("ABCD", opts) if o[1] == -want]
    return ask(f"Which of these make {nb(f'{n} × __')} {'greater' if up else 'less'} than {n}? Write all the letters. " + nb("  ").join(nb(f"{a}: {o[0]}") for a, o in zip("ABCD", opts)), ", ".join(good),
               f"Only numbers {'more' if up else 'less'} than 1", wrong={", ".join(sorted(good + [one])): "Included a fraction equal to 1, which does not change the number", ", ".join(sorted(other)): "Chose the ones that do the opposite",
                                                                        "ABCD": "Chose all of them"})


@template("5.NF.B.5.b", "a60d00", "Multiplying by more than 1")
def scale_up(r):
    return _which_scale(r, True)


@template("5.NF.B.5.b", "5b65ff", "Multiplying by less than 1")
def scale_down(r):
    return _which_scale(r, False)


@template("5.NF.B.5.b", "2b2dc2", "Multiplying by a fraction equal to 1")
def scale_one(r):
    x = _proper(r); k = r.randint(2, 9)
    if r.random() < .5:
        return ask(f"What is the missing number? {nb(f'{frac(x)} × ?/{k} = {x.numerator * k}/{x.denominator * k}')}", k, f"{k}/{k} is 1, so the size does not change", wrong={1: "Multiplied only the bottom", x.numerator * k: "Gave the new top"})
    return ask(f"What is the missing number? {nb(f'{frac(x)} = ?/{x.denominator * k}')}", x.numerator * k, f"Multiply by {k}/{k}", wrong={x.numerator: "Changed only the bottom", x.numerator + x.denominator * (k - 1): "Added the same number to the top and bottom"})


def _fmul_story(r):
    who = r.choice(KIDS); x = _proper(r); w = r.randint(1, 4); y = _proper(r, hi=6)
    k = r.randrange(4)
    if k == 0:
        return f"A jug holds {mixed(w + y)} liters. It is {frac(x)} full. How many liters are in it?", x, w + y
    if k == 1:
        return f"{who} runs {mixed(w + y)} miles a day for {w + 3} days. How many miles is that?", F(w + 3), w + y
    if k == 2:
        return f"{who} has {frac(y)} of a pizza and eats {frac(x)} of it. What fraction of a whole pizza is that?", x, y
    return f"One batch of bread needs {mixed(w + y)} cups of flour. How many cups are needed for {mixed(1 + F(1, 2))} batches?", F(3, 2), w + y


@template("5.NF.B.6", "354638", "Multiplying stories with fractions")
def fmul_story(r):
    t, x, y = _fmul_story(r)
    return ask(t, mixed(x * y), f"{mixed(x)} × {mixed(y)}", wrong={mixed(x + y): "Added instead of multiplying", **({mixed(abs(x - y)): "Subtracted instead of multiplying"} if x != y else {}), mixed(y / x): "Divided instead of multiplying",
                                                                  **({mixed(int(x) * int(y) + (x - int(x)) * (y - int(y))): "Multiplied the whole numbers and the fractions separately"} if x > 1 and y > 1 and x.denominator > 1 else {}),
                                                                  **({mixed(int(y) * x + (y - int(y))): "Multiplied only the whole number part"} if y > 1 else {})})


@template("5.NF.B.6", "ea8945", "Choose the multiplication for a story")
def fmul_eq(r):
    t, x, y = _fmul_story(r)
    return choose(r, t.rsplit(". ", 1)[0] + ". Which finds " + {"H": "it", "W": "it"}[t.rsplit(". ", 1)[1][0]] + "?", f"{mixed(x)} × {mixed(y)}", {f"{mixed(y)} ÷ {mixed(x)}": "Divided where the story multiplies", f"{mixed(y)} + {mixed(x)}": "Added where the story multiplies"}, "") \
        if "batches" not in t else choose(r, f"One batch of bread needs {mixed(y)} cups of flour. Which finds the cups for {mixed(x)} batches?", f"{mixed(x)} × {mixed(y)}", {f"{mixed(y)} ÷ {mixed(x)}": "Divided where the story multiplies", f"{mixed(y)} + {mixed(x)}": "Added where the story multiplies"}, "")


# ---- Dividing with unit fractions
def _ud_wrong(b, n):                                                  # 1/b ÷ n
    return {frac(F(n, b)): "Multiplied instead of dividing", b * n: "Turned the first fraction over instead of the second number", frac(F(b, n)): "Divided the numbers and lost the fraction"}


def _du_wrong(n, b):                                                  # n ÷ 1/b
    return {frac(F(n, b)): "Multiplied instead of dividing", frac(F(1, n * b)): "Turned the answer upside down", n + b: "Added"}


@template("5.NF.B.7.a", "137f8c", "Divide a unit fraction")
def unit_by_whole(r):
    b, n = r.randint(2, 10), r.randint(2, 12)
    return ask(f"Work out {nb(f'1/{b} ÷ {n}')}", f"1/{b * n}", f"1/{b} × 1/{n}", wrong=_ud_wrong(b, n))


@template("5.NF.B.7.a", "ab93d7", "What dividing a unit fraction means")
def unit_by_whole_mean(r):
    b, n = r.randint(2, 8), r.randint(2, 9)
    return choose(r, f"Which story fits {nb(f'1/{b} ÷ {n}')}?", f"1/{b} of a cake shared by {n} people", {f"{n} cakes cut into pieces of 1/{b}": "That is the whole number divided by the fraction", f"{n} bags of 1/{b} pound each": "That is multiplying"}, "")


@template("5.NF.B.7.b", "abaff4", "Divide by a unit fraction")
def whole_by_unit(r):
    n, b = r.randint(2, 19), r.randint(2, 10)
    return ask(f"Work out {nb(f'{n} ÷ 1/{b}')}", n * b, f"{n} × {b}", wrong=_du_wrong(n, b))


@template("5.NF.B.7.b", "4a1b41", "What dividing by a unit fraction means")
def whole_by_unit_mean(r):
    n, b = r.randint(2, 9), r.randint(2, 8)
    if r.random() < .5:
        return ask(f"How many {'halves' if b == 2 else f'pieces of 1/{b}'} are in {n} wholes?", n * b, f"{b} in each whole", wrong={b: "Counted one whole only", n + b: "Added", frac(F(n, b)): "Multiplied by the fraction"})
    return choose(r, f"{nb(f'{n} ÷ 1/{b} = {n * b}')} because", f"{n * b} × 1/{b} = {n}", {f"{n} × 1/{b} = {n * b}": "That product is not right", f"{n * b} ÷ 1/{b} = {n}": "Dividing again makes it bigger"}, "Multiplying undoes dividing")


@template("5.NF.B.7.c", "b21ec4", "Share a unit fraction in a story")
def unit_story_a(r):
    b, n = r.randint(2, 8), r.randint(2, 9); thing = r.choice(["pound of seed", "gallon of paint", "pound of chocolate", "liter of juice"])
    return ask(f"{n} people share 1/{b} {thing} equally. What fraction of a {thing.split()[0]} does each one get?", f"1/{b * n}", f"1/{b} ÷ {n}", wrong=_ud_wrong(b, n))


@template("5.NF.B.7.c", "c13bce", "How many unit fractions fit, in a story")
def unit_story_b(r):
    n, b = r.randint(2, 12), r.randint(2, 8); t = r.choice([f"A ribbon is {n} yards long. Each bow takes 1/{b} yard. How many bows can be made?", f"{r.choice(KIDS)} has {n} cups of rice. One serving is 1/{b} cup. How many servings is that?", f"A path is {n} miles long, with a sign at the end of every 1/{b} mile. How many signs are there?"])
    return ask(t, n * b, f"{n} ÷ 1/{b}", wrong=_du_wrong(n, b))


@template("5.NF.B.7.c", "2365e5", "Choose the division for a story")
def unit_eq(r):
    n, b = r.randint(2, 9), r.randint(2, 8)
    if r.random() < .5:
        return choose(r, f"{n} friends share 1/{b} of a pie equally. Which finds each share?", f"1/{b} ÷ {n}", {f"{n} ÷ 1/{b}": "Put the numbers the wrong way round", f"{n} × 1/{b}": "Multiplied where the story divides"}, "")
    return choose(r, f"A {n}-foot board is cut into pieces of 1/{b} foot. Which finds the number of pieces?", f"{n} ÷ 1/{b}", {f"1/{b} ÷ {n}": "Put the numbers the wrong way round", f"{n} × 1/{b}": "Multiplied where the story divides"}, "")


# ---- Expressions and patterns
@template("5.OA.A.1", "9355ee", "Order of operations")
def order_ops(r):
    a, b, c, d = (r.randint(2, 9) for _ in range(4)); k = r.randrange(5)
    if k == 0:
        return ask(f"Work out {nb(f'{a} × ({b} + {c})')}", a * (b + c), f"{b + c} first", wrong={a * b + c: "Ignored the parentheses"})
    if k == 1:
        n = a * b + r.randint(5, 40)
        return ask(f"Work out {nb(f'{n} – {a} × {b}')}", n - a * b, f"{a} × {b} first", wrong={(n - a) * b: "Worked from left to right instead of multiplying first"})
    if k == 2:
        x, y, z = r.randint(20, 60), r.randint(5, 18), r.randint(2, 15)
        return ask(f"Work out {nb(f'{x} – {y} + {z}')}", x - y + z, "Adding and subtracting go left to right", wrong={x - y - z: "Added first, before subtracting"})
    if k == 3:
        return ask(f"Work out {nb(f'{a} + {b * c} ÷ {b} × {d}')}", a + c * d, "Multiply and divide from left to right, then add", wrong={(a + c) * d: "Added before multiplying", **({mixed(a + F(b * c, b * d)): "Multiplied before dividing"})})
    return ask(f"Work out {nb(f'({a + b} – {b}) × ({c} + {d})')}", a * (c + d), f"{a} × {c + d}", wrong={a * c + d: "Ignored the second parentheses", a + b - b * c + d: "Ignored all the parentheses"})


@template("5.OA.A.1", "795068", "Brackets inside brackets")
def nested(r):
    a, b, c, d, e = r.randint(2, 6), r.randint(2, 9), r.randint(2, 9), r.randint(2, 12), r.randint(2, 5)
    if r.random() < .5:
        return ask(f"Work out {nb(f'{e} × [{d} + {a} × ({b} + {c})]')}", e * (d + a * (b + c)), "Start with the inside parentheses", wrong={e * (d + a) * (b + c): "Added before multiplying inside the brackets", e * d + a * (b + c): "Multiplied only the first part of the brackets", e * (d + a * b + c): "Ignored the inside parentheses"})
    x = a * (b + c) + r.randint(5, 30)
    return ask(f"Work out {nb(f'{{{x} – [{a} × ({b} + {c})]}} + {d}')}", x - a * (b + c) + d, "Start with the inside parentheses", wrong={x - a * (b + c) - d: "Subtracted the last number", x - a * b + c + d: "Ignored the inside parentheses", x - (a * b + c) + d: "Multiplied only the first number"})


def _pm(*forms):
    """Expression forms with the usual other ways to write them."""
    out = []
    for f in forms:
        out += [f, f.replace("÷", "/"), f.replace("(", "[").replace(")", "]")]
    return list(dict.fromkeys(out))


@template("5.OA.A.2", "4f2882", "Write an expression from words")
def write_expr(r):
    a, b, c = r.sample(range(2, 13), 3); k = r.randrange(4); tail = " Write the expression. Do not work it out."
    if k == 0:
        f = [f"{a} × ({b} + {c})", f"{a} × ({c} + {b})", f"({b} + {c}) × {a}", f"({c} + {b}) × {a}", f"{a}({b} + {c})", f"{a}({c} + {b})"]
        return ask(f"{a} times the sum of {b} and {c}.{tail}", f[0], "The sum goes in parentheses", accept=_pm(*f)[1:], wrong={f"{a} × {b} + {c}": "Left out the parentheses", a * (b + c): "Worked it out instead of writing the expression"})
    if k == 1:
        b, c = max(b, c), min(b, c)
        f = [f"{a} × ({b} – {c})", f"({b} – {c}) × {a}", f"{a}({b} – {c})"]
        return ask(f"Subtract {c} from {b}, then multiply by {a}.{tail}", f[0], "The subtraction goes in parentheses", accept=_pm(*f)[1:], wrong={f"{b} – {c} × {a}": "Left out the parentheses", f"({c} – {b}) × {a}": "Subtracted the wrong way round", a * (b - c): "Worked it out instead of writing the expression"})
    if k == 2:
        n = (b + c) * a
        f = [f"{n} ÷ ({b} + {c})", f"{n} ÷ ({c} + {b})"]
        return ask(f"{n} divided by the sum of {b} and {c}.{tail}", f[0], "The sum goes in parentheses", accept=_pm(*f)[1:], wrong={f"{n} ÷ {b} + {c}": "Left out the parentheses", f"({b} + {c}) ÷ {n}": "Divided the wrong way round", a: "Worked it out instead of writing the expression"})
    f = [f"{x}{o}{y}" for m in (f"{b} × {c}", f"{c} × {b}", f"({b} × {c})", f"({c} × {b})") for x, o, y in ((a, " + ", m), (m, " + ", a))]
    return ask(f"{a} more than the product of {b} and {c}.{tail}", f[0], f"Multiply, then add {a}", accept=_pm(*f)[1:], wrong={f"{a} × {b} + {c}": "Multiplied the wrong numbers", f"({a} + {b}) × {c}": "Added before multiplying", a + b * c: "Worked it out instead of writing the expression"})


@template("5.OA.A.2", "fe00d7", "Read an expression without working it out")
def read_expr(r):
    a, n, m = r.randint(3, 9), r.randint(1200, 9800), r.randint(112, 985)
    if r.random() < .5:
        return choose(r, f"How does {nb(f'{a} × ({big(n)} + {m})')} compare with {nb(f'{big(n)} + {m}')}?", f"{a} times as big", {f"{a} more": "Read times as more", f"1/{a} as big": "Turned it upside down"}, "")
    return choose(r, f"How does {nb(f'({big(n)} – {m}) ÷ {a}')} compare with {nb(f'{big(n)} – {m}')}?", f"1/{a} as big", {f"{a} less": "Read divided by as less", f"{a} times as big": "Turned it upside down"}, "")


@template("5.OA.A.2.1", "a82e53", "Write a number as a product of primes")
def primes(r):
    n = r.choice([12, 18, 20, 24, 28, 30, 32, 36, 40, 42, 44, 45, 48, 50, 27, 16])
    ps, m = [], n
    for p in (2, 3, 5, 7, 11):
        while m % p == 0:
            ps.append(p); m //= p
    import itertools
    allf = list(dict.fromkeys(" × ".join(map(str, x)) for x in itertools.permutations(ps)))
    from collections import Counter
    pw = " × ".join(f"{p}^{k}" if k > 1 else str(p) for p, k in Counter(ps).items())
    sq = pw.replace("^2", "²").replace("^3", "³").replace("^4", "⁴").replace("^5", "⁵")
    first = " × ".join(map(str, ps))
    return ask(f"Write {n} as a product of prime numbers.", first, "Keep splitting until every number is prime", accept=[f for f in allf if f != first] + [pw, sq],
               wrong={f"{ps[0]} × {n // ps[0]}": "Stopped too soon: one factor is not prime", " × ".join(map(str, sorted(set(ps)))): "Left out a repeated prime", f"1 × {first}": "1 is not a prime number"} if len(ps) > 2 else {})


@template("5.OA.B.3", "8a9af9", "Follow two rules")
def two_rules(r):
    a = r.randint(2, 6); b = a * r.randint(2, 4); s = r.choice([0, 0, r.randint(1, 5)]); n = r.randint(4, 6)
    return ask(f"Pattern B starts at {s} and adds {b} each time. {s} is the 1st number. What is the {n}th number?", s + b * (n - 1), ", ".join(str(s + b * k) for k in range(n)),
               wrong={s + b * n: "Added once too often: the starting number is the 1st", s + b * (n - 2): "Added once too few", b * n + 0 if s else b + n: "Left out the starting number"})


@template("5.OA.B.3", "3e8126", "Compare two patterns")
def compare_patterns(r):
    a = r.randint(2, 6); k = r.randint(2, 5)
    if r.random() < .6:
        return ask(f"Pattern A starts at 0 and adds {a}. Pattern B starts at 0 and adds {a * k}. Each number in B is how many times the number in the same place in A?", k, f"{a * k} ÷ {a}", wrong={a * k - a: "Subtracted the rules instead of dividing", a * k: "Gave the rule for B"})
    s = r.randint(2, 9)
    return ask(f"Pattern A starts at 0 and adds {a}. Pattern B starts at {s} and adds {a}. Each number in B is how much more than the number in the same place in A?", s, "Both grow by the same amount", wrong={a: "Gave the rule", s + a: "Added the rule", 0: "Looked only at the rules"})


@template("5.OA.B.3", "20eff4", "Make ordered pairs from two patterns")
def pattern_pairs(r):
    a, b = r.sample(range(2, 9), 2); s = r.choice([0, 0, r.randint(1, 4)]); n = r.randint(3, 5)
    x, y = a * (n - 1), s + b * (n - 1)
    if x == y:
        s += 1; y += 1
    return ask(f"x starts at 0 and adds {a} each time. y starts at {s} and adds {b} each time. The 1st pair is (0, {s}). What is the {n}{'rd' if n == 3 else 'th'} pair?", f"({x}, {y})", ", ".join(f"({a * k}, {s + b * k})" for k in range(n)),
               wrong={f"({a * n}, {s + b * n})": "Went one pair too far", f"({y}, {x})": "Wrote the pair the wrong way round", f"({x - a}, {y - b})": "Stopped one pair too soon"})


# ---- Kinds of question from Illustrative Mathematics and Eureka Math (written here)
@template("5.NBT.A.3.b", "25797f", "True or false: comparing decimals")
def tf_decimals(r):
    k = r.randrange(4)
    if k == 0:
        a = r.randint(2, 9); b = 10 * (a - 1) + r.randint(1, 9)
        return true_false(f"0.{a} > 0.{b}", True, f"0.{a} is {a}0 hundredths, more than {b}", "Thought more digits means a bigger number")
    if k == 1:
        a = r.randint(2, 8); b = 10 * (a - 1) + r.randint(1, 9)
        return true_false(f"0.{a} < 0.{b}", False, f"0.{a} is {a}0 hundredths, more than {b}", "Thought more digits means a bigger number")
    if k == 2:
        a = r.randint(1, 9)
        return true_false(f"0.{a} = 0.{a}0", True, "A zero on the end does not change the value", "Thought the zero makes it bigger")
    a = r.randint(1, 9)
    return true_false(f"0.0{a} > 0.1", False, f"0.0{a} is {a} hundredths; 0.1 is 10 hundredths", "Compared the digits, not their places")


@template("5.NBT.B.7", "486045", "The best estimate of a decimal product")
def estimate_dec_mul(r):
    x, y = r.randint(2, 9), r.randint(2, 9)
    a = D(x) + r.choice([D("-0.1"), D("-0.2"), D("0.1"), D("0.2")]); b = D(y) + r.choice([D("-0.1"), D("0.1"), D("0.2")])
    best = x * y
    return choose(r, f"Which is the best estimate of {a} × {b}?", str(best), {str(D(best) / 10): "Put the point in the wrong place",
                  str(best * 10): "Put the point in the wrong place"}, f"About {x} × {y}")


# ---- Place value, fractions and decimals, measures, remainders and kites
_PLACES = {6: "millions", 5: "hundred thousands", 4: "ten thousands", 3: "thousands", 2: "hundreds", 1: "tens",
           0: "ones", -1: "tenths", -2: "hundredths", -3: "thousandths"}


def _underlined(r, decimal):
    """A number with one digit underlined: (text, digit, power of ten of its place)."""
    top, low = r.choice([(3, -3), (2, -2), (1, -3)] if decimal else [(6, 0), (5, 0), (4, 0)])
    digits = {p: r.randint(1 if p == top else 0, 9) for p in range(top, low - 1, -1)}
    at = r.choice([p for p, d in digits.items() if d and p != top] or [top])
    show = lambda p, d: f"<u>{d}</u>" if p == at else str(d)
    whole = [p for p in digits if p >= 0]
    text = ""
    for p in whole:
        text += show(p, digits[p]) + ("," if p % 3 == 0 and p > 0 else "")
    if low < 0:
        text += "." + "".join(show(p, digits[p]) for p in digits if p < 0)
    return text, digits[at], at


def _worth(d, p):
    v = D(d).scaleb(p)
    return big(int(v)) if p >= 0 else dec(v)


def _digit_value(r, decimal):
    text, d, p = _underlined(r, decimal)
    return ask(f"What is the value of the underlined digit? {nb(text)}", _worth(d, p), f"{d} in the {_PLACES[p]} place",
               accept=[dec(D(d).scaleb(p))], wrong={_worth(d, p + 1): "Took it one place to the left",
                                                   **({_worth(d, p - 1): "Took it one place to the right"} if p > -3 else {}),
                                                   str(d): "Gave the digit, not what it is worth"})


@template("4.NBT.A.2", "66dbae", "Value of an underlined digit")
def digit_value(r):
    return _digit_value(r, False)


@template("5.NBT.A.3.a", "8c0e0d 364bf4", "Value of an underlined digit in a decimal")
def digit_value_dec(r):
    return _digit_value(r, True)


def _digit_place(r, decimal):
    text, d, p = _underlined(r, decimal)
    others = {_PLACES[q]: "One place off" for q in (p + 1, p - 1) if q in _PLACES}
    if p < 0 and -p in _PLACES:
        others[_PLACES[-p]] = f"Mixed up {_PLACES[p]} with {_PLACES[-p]}"
    others = dict(list(others.items())[:3])
    return choose(r, f"Which place is the underlined digit in? {nb(text)}", _PLACES[p], others, "")


@template("4.NBT.A.2", "66dbae", "Name the place of a digit")
def digit_place(r):
    return _digit_place(r, False)


@template("5.NBT.A.3.a", "8c0e0d 364bf4", "Name the place of a digit in a decimal")
def digit_place_dec(r):
    return _digit_place(r, True)


@template("4.NBT.A.2", "8b7a45", "Largest or smallest number from digits")
def from_digits(r):
    ds = r.sample(range(1, 10), 4); who = r.choice(KIDS); most = r.random() < .5
    right = "".join(map(str, sorted(ds, reverse=most)))
    return ask(f"{who} picks four number cards: {', '.join(map(str, ds))}. What is the {'largest' if most else 'smallest'} "
               f"four-digit number {HE[who]} can make with them?", big(int(right)), "Put the digits in order, " + ("greatest" if most else "least") + " first",
               accept=[right], wrong={big(int(right[::-1])): "Made the " + ("smallest" if most else "largest") + " number instead",
                                      big(int("".join(map(str, ds)))): "Kept the digits in the order rolled"})


@template("4.NF.C.6", "269378 86f60c", "Fraction to decimal")
def frac_to_dec(r):
    d = r.choice([2, 4, 5, 20, 25, 50])
    n = r.choice([k for k in range(1, d) if gcd(k, d) == 1])
    w = r.choice([0, 0, r.randint(1, 9)])
    v = w + F(n, d)
    shown = mixed(v)
    return ask(f"Write {shown} as a decimal.", dec(D(v.numerator) / D(v.denominator)), f"Make the denominator 10, 100 or 1,000 first",
               wrong={f"{w}.{n}": "Wrote the numerator after the point", f"{w}.{n}{d}": "Wrote the numerator and denominator as digits"})


@template("4.NF.C.6", "269378", "Decimal to a fraction in simplest form")
def dec_to_frac(r):
    while True:
        h = r.randint(2, 98)
        g = gcd(h, 100)
        if 1 < g < h:
            break
    w = r.choice([0, r.randint(1, 9)])
    num, den = h // g, 100 // g
    shown = dec(w + D(h) / 100)
    gap = f"{w} __/{den}" if w else f"__/{den}"
    return ask(f"Write {shown} as a fraction in simplest form. {nb(shown + ' = ' + gap)}", num, f"{h}/100 = {num}/{den}",
               wrong={str(h): "Wrote the hundredths without simplifying"})


@template("4.NF.A.1", "c3b684", "Write a fraction in simplest form")
def simplest(r):
    b = r.randint(3, 12); a = r.choice([k for k in range(1, b) if gcd(k, b) == 1]); k = r.randint(2, 6)
    w = r.choice([0, 0, r.randint(1, 6)])
    left = f"{w} {a * k}/{b * k}" if w else f"{a * k}/{b * k}"
    gap = f"{w} __/{b}" if w else f"__/{b}"
    return ask(f"Write it in simplest form. {nb(left + ' = ' + gap)}", a, f"Divide the top and bottom by {k}",
               wrong={str(a * k): "Kept the numerator the same"})


@template("4.NF.B.3.b", "144856", "Fraction greater than 1 to a mixed number")
def to_mixed(r):
    d = r.randint(3, 9); q = r.randint(2, 9); rem = r.choice([k for k in range(1, d) if gcd(k, d) == 1]); n = q * d + rem
    others = {f"{q} {rem}/{n}": "Put the remainder over the numerator", f"{q + 1} {rem}/{d}": "Counted one whole too many",
              **({f"{rem} {q}/{d}": "Swapped the whole number and the remainder"} if q < d else {})}
    others = {o: w for o, w in others.items() if o != mixed(F(n, d))}
    return choose(r, f"Which mixed number is {n}/{d}?", mixed(F(n, d)), others, f"{n} ÷ {d} = {q} R {rem}")


@template("4.NF.B.3.b", "8dc1a9", "Mixed number to a fraction greater than 1")
def to_improper(r):
    d = r.randint(3, 16); w = r.randint(2, 8); n = r.choice([k for k in range(1, d) if gcd(k, d) == 1])
    return ask(f"Write it as a fraction greater than 1. {nb(f'{w} {n}/{d} = __/{d}')}", w * d + n, f"{w} × {d} + {n}",
               wrong={w * (d + n): "Added before multiplying", w + n: "Added the whole number to the numerator", w * n + d: "Multiplied by the numerator"})


def _two_fracs(r):
    while True:
        a, b = r.sample([3, 4, 5, 6, 8, 9, 10, 12], 2)
        if lcm(a, b) < a * b and lcm(a, b) not in (a, b):
            break
    x = r.choice([k for k in range(1, a) if gcd(k, a) == 1]); y = r.choice([k for k in range(1, b) if gcd(k, b) == 1])
    return a, b, x, y, lcm(a, b)


@template("6.NS.B.4", "926bf4", "Least common denominator")
def common_denom(r):
    a, b, x, y, m = _two_fracs(r)
    return ask(f"What is the least common denominator of {x}/{a} and {y}/{b}?", m, f"The least common multiple of {a} and {b}",
               wrong={a * b: "Multiplied the denominators: common, but not the least", gcd(a, b): "Gave the greatest common factor"})


@template("4.NF.A.1", "c3b684", "Rename with a common denominator")
def rename_common(r):
    a, b, x, y, m = _two_fracs(r)
    return ask(f"Rename {x}/{a} and {y}/{b} with their least common denominator. {nb(f'{x}/{a} = __/{m}')}", x * m // a, f"{m} ÷ {a} = {m // a}, so multiply the top by {m // a}",
               wrong={x: "Kept the numerator the same", x * a: "Multiplied the top by the old denominator"})


def _two_units(r, back):
    big_u, small_u, k = r.choice([("lb", "oz", 16), ("ft", "in.", 12), ("yd", "ft", 3), ("gal", "qt", 4), ("qt", "pt", 2), ("m", "cm", 100), ("kg", "g", 1000)])
    a = r.randint(2, 12); b = r.randint(1, k - 1)
    if not back:
        return ask(f"Complete it. {nb(f'{a} {big_u} {b} {small_u} = __ {small_u}')}", a * k + b, f"{a} × {k} + {b}",
                   wrong={a + b: "Added without changing the units", a * k: "Left out the extra", a * 10 + b: f"Used 10 instead of {k}"})
    n = a * k + b
    word = {"lb": "pounds", "oz": "ounces", "ft": "feet", "in.": "inches", "yd": "yards", "gal": "gallons", "qt": "quarts",
            "pt": "pints", "m": "meters", "cm": "centimeters", "kg": "kilograms", "g": "grams"}
    return ask(f"{n} {word[small_u]} is {a} {word[big_u]} and how many {word[small_u]}?", b, f"{n} ÷ {k} = {a} R {b}",
               wrong={n - a: "Took away the whole number", **({n - a * 10: f"Used 10 instead of {k}"} if n > a * 10 else {})})


@template("4.OA.A.3", "e1589f", "What the remainder means")
def remainder_story(r):
    while True:
        k = r.randint(12, 48); n = r.randint(300, 1500); q, rem = divmod(n, k)
        if rem:
            break
    if r.random() < .5:
        return ask(f"A museum has {big(n)} paintings to split equally into {k} rooms. How many more paintings does it need so every room has the same number?",
                   k - rem, f"{big(n)} ÷ {k} = {q} R {rem}; {k} – {rem} = {k - rem}", wrong={rem: "Gave the remainder, not how many more", q: "Gave the number in each room"})
    return ask(f"{big(n)} children are put into {k} equal groups. The children left over join one of the groups. How many children are in that group?",
               q + rem, f"{big(n)} ÷ {k} = {q} R {rem}; {q} + {rem}", wrong={q: "Gave the size of an equal group", rem: "Gave the children left over"})


@template("5.G.B.4", "175a45", "Find the kite")
def find_kite(r):
    shapes = ["kite", "trapezoid", "parallelogram", "rectangle"]
    r.shuffle(shapes)
    fig = {"kind": "flat", "items": [{"shape": s, "label": a} for a, s in zip("ABCD", shapes)]}
    if r.random() < .5:
        right = "ABCD"[shapes.index("kite")]
        return ask("Which shape is a kite? Write its letter.", right, "Two pairs of equal sides that touch",
                   wrong={"ABCD"[shapes.index("parallelogram")]: "Took a parallelogram for a kite"}, figure=fig)
    good = ", ".join(a for a, s in zip("ABCD", shapes) if s in ("kite", "trapezoid"))
    return ask("Which of these are not parallelograms? Write all the letters.", good, "A kite and a trapezoid do not have two pairs of parallel sides",
               wrong={"ABCD"[shapes.index("kite")]: "Left out the trapezoid", "ABCD"[shapes.index("trapezoid")]: "Left out the kite"}, figure=fig)


@template("4.MD.A.1", "da70f5", "Measures in two units, in the smaller unit")
def two_units(r):
    return _two_units(r, False)


@template("5.MD.A.1", "0c81b7", "A measure in the larger unit and what is left")
def two_units_back(r):
    return _two_units(r, True)


@template("5.NBT.B.7", "425dce 445dd0", "The best estimate of a decimal sum or difference")
def estimate_dec_addsub(r):
    # Each number is within 0.13 of a whole number, so rounding both gives the nearest whole answer
    x, y = r.randint(4, 19), r.randint(2, 9)
    a = D(x) + D(r.choice([-12, -8, -3, 4, 9, 13])) / 100; b = D(y) + D(r.choice([-11, -6, 2, 7, 12])) / 100
    add = r.random() < .5 or x - y < 2
    best, sign = (x + y, "+") if add else (x - y, "–")
    return choose(r, f"Which is the best estimate of {nb(f'{a} {sign} {b}')}?", str(best),
                  {str(best + 1): "Rounded a number the wrong way", str(best - 1): "Rounded a number the wrong way"}, f"About {x} {sign} {y}")


# ---- Kinds of question from Math in Focus grade 5 (written here)
def _remainder_fracs(r):
    a = r.choice([2, 3, 4, 5]); first = F(1, a) if r.random() < .6 else F(r.randint(1, a - 1), a)
    q = r.choice([3, 4, 5, 6]); second = F(r.randint(1, q - 1), q)
    return first, second


@template("5.NF.B.6", "354638", "A fraction of what is left")
def frac_remainder(r):
    f1, f2 = _remainder_fracs(r); who = r.choice(KIDS); rest = 1 - f1; k = r.randrange(5)
    if k == 0:
        return ask(f"{who} saves {frac(f1)} of the money earned at a summer job and spends {frac(f2)} of what is left on a bike. What fraction of the money goes on the bike?",
                   frac(rest * f2), f"{frac(rest)} is left. {frac(f2)} × {frac(rest)}",
                   wrong={frac(f2): f"Took {frac(f2)} of all the money, not of what was left", frac(f1 * f2): f"Took {frac(f2)} of the part saved"})
    if k == 1:
        return ask(f"{who} picks some strawberries, uses {frac(f1)} of them for jam and gives {frac(f2)} of the rest to a neighbor. What fraction of the strawberries is left?",
                   frac(rest * (1 - f2)), f"{frac(rest)} × {frac(1 - f2)}",
                   wrong={**({frac(1 - f1 - f2): f"Took {frac(f2)} of all of them, not of the rest"} if f1 + f2 < 1 else {}),
                          frac(rest * f2): "Gave the part given away, not the part left", frac(rest): "Took away only the jam"})
    n = f1.denominator * f2.denominator * r.randint(2, 6) * (2 if k == 4 else 1); left = n * rest * (1 - f2)
    if k == 2:
        return ask(f"{who} has {n} stamps, gives {frac(f1)} of them to a cousin and then {frac(f2)} of the rest to a sister. How many stamps are left?", left,
                   f"{n} × {frac(rest)} = {n * rest}, then × {frac(1 - f2)}",
                   wrong={**({mixed(n * (1 - f1 - f2)): f"Took {frac(f2)} of all the stamps, not of the rest"} if f1 + f2 < 1 else {}),
                          n * rest * f2: "Gave the number given to the sister", n * rest: "Took away only the cousin's share"})
    if k == 3:
        return ask(f"{who} gives {frac(f1)} of a stamp collection to a cousin and then {frac(f2)} of the rest to a sister. {left} stamps are left. How many stamps were there at first?", n,
                   f"{frac(rest * (1 - f2))} of them is {left}", wrong={mixed(left / (1 - f2)): "Undid only the second step", mixed(left / (1 - f1)): "Undid only the first step",
                                                                         **({mixed(left / (1 - f1 - f2)): f"Took {frac(f2)} of all the stamps, not of the rest"} if f1 + f2 < 1 else {})})
    t = F(r.randint(1, 4), r.choice([2, 3, 5])) + r.choice([0, 1]); g = r.randint(2, 4)
    while (t * (1 - f1) / g).denominator > 40:
        f1 = F(1, r.choice([2, 4]))
    return ask(f"{who} makes {mixed(t)} gallons of lemonade, pours {frac(f1)} of it into a jug and shares the rest equally among {g} glasses. How many gallons are in each glass?",
               mixed(t * (1 - f1) / g), f"{mixed(t)} × {frac(1 - f1)} ÷ {g}",
               wrong={mixed(t * f1 / g): "Shared the part in the jug", mixed(t * (1 - f1)): "Did not share among the glasses", mixed(t / g): "Left out the jug"})


@template("5.NF.A.2", "4b7490 ed662f", "Two-step stories with fractions")
def frac_two_step(r):
    k = r.randrange(3)
    if k == 0:
        x, y = _unlike(r)
        return ask(f"A bottle holds {frac(x)} liter of water. A pail holds {frac(y)} liter more than the bottle. How many liters do the two hold together?", mixed(2 * x + y),
                   f"Pail: {frac(x)} + {frac(y)} = {mixed(x + y)}. Both: {frac(x)} + {mixed(x + y)}",
                   wrong={mixed(x + y): "Found the pail and stopped", **({mixed(2 * x - y): "Took the pail as less than the bottle"} if 2 * x > y else {})})
    if k == 1:
        p, d = _unlike(r); t = 2 * p + d
        return ask(f"A box and a parcel weigh {mixed(t)} kg together. The parcel weighs {frac(p)} kg. How much lighter is the parcel than the box?", mixed(d),
                   f"Box: {mixed(t)} – {frac(p)} = {mixed(p + d)}. Then {mixed(p + d)} – {frac(p)}",
                   wrong={mixed(p + d): "Found the box and stopped", mixed(t + p): "Added instead of subtracting"})
    x, y = _unlike(r); a, b = 1 + x, 1 + y
    return ask(f"A pole is cut into three pieces. The first is {mixed(a)} m long, the second is {mixed(b)} m, and the third is as long as the first two together. How long was the pole?",
               mixed(2 * (a + b)), f"Third: {mixed(a)} + {mixed(b)} = {mixed(a + b)}. Pole: {mixed(a + b)} × 2",
               wrong={mixed(a + b): "Found the third piece and stopped", mixed(2 * a + b): "Left out the second piece once"})


@template("5.OA.B.3", "8a9af9", "Find the rule of a pattern")
def pattern_rule(r):
    k = r.randrange(4); m = r.randint(2, 4); d = r.randint(3, 15)
    if k == 0:
        s = r.randint(2, 30); seq = [s + d * i for i in range(5)]
        right, others = f"Add {d}", {f"Subtract {d}": "Read the pattern backwards", f"Multiply by {d}": "Mixed up adding and multiplying"}
    elif k == 1:
        s = r.randint(60, 200); seq = [s - d * i for i in range(5)]
        right, others = f"Subtract {d}", {f"Add {d}": "Read the pattern backwards", f"Divide by {d}": "Mixed up subtracting and dividing"}
    elif k == 2:
        s = r.randint(2, 6); seq = [s * m ** i for i in range(4)]
        right, others = f"Multiply by {m}", {f"Add {seq[1] - seq[0]}": "Looked only at the first two numbers", f"Divide by {m}": "Read the pattern backwards"}
    else:
        s = r.randint(1, 3); seq = [s * m ** i for i in range(4)][::-1]
        right, others = f"Divide by {m}", {f"Subtract {seq[0] - seq[1]}": "Looked only at the first two numbers", f"Multiply by {m}": "Read the pattern backwards"}
    return choose(r, f"What is the rule? {nb(', '.join(map(str, seq)) + ', …')}", right, others, f"Each number from the one before: {seq[0]} to {seq[1]} to {seq[2]}")


@template("5.OA.B.3", "3e8126", "Compare two patterns with a fraction")
def compare_patterns_frac(r):
    a, b = r.sample(range(2, 10), 2)
    while gcd(a, b) > 1:
        a, b = r.sample(range(2, 10), 2)
    if r.random() < .5:
        return ask(f"Pattern A starts at 0 and adds {a}. Pattern B starts at 0 and adds {b}. Each number in A is what fraction of the number in the same place in B?", mixed(F(a, b)), f"{a} ÷ {b}",
                   wrong={mixed(F(b, a)): "Divided the wrong way round", abs(a - b): "Subtracted the rules instead of dividing"})
    a, b, n = 25 * a, 25 * b, r.randint(3, 8)
    return ask(f"Bottle A fills at {a} mL a second and bottle B at {b} mL a second. Both start empty. After {n} seconds, how many more milliliters are in the fuller bottle?", abs(a - b) * n,
               f"{max(a, b) * n} – {min(a, b) * n}", wrong={abs(a - b): "Found the difference for one second", max(a, b) * n: "Gave the fuller bottle", (a + b) * n: "Added the bottles"})


@template("5.MD.A.1", "783e04", "Liters and milliliters as cubic centimeters")
def to_cubic_cm(r):
    L, ml = r.randint(2, 15), r.choice([r.randint(5, 95), r.randint(105, 950)]); v = 1000 * L + ml
    wrong = {big(1000 * L): "Left out the milliliters"}
    if ml < 100:
        wrong |= {f"{L}{ml}": "Did not put zeros before the milliliters", big(100 * L + ml): "Used 100 mL in a liter"}
    return ask(f"1 L is 1,000 mL, and 1 mL is 1 cm³. Complete it. {nb(f'{L} L {ml} mL = __ cm³')}", big(v), f"{L} × 1,000 + {ml}", wrong=wrong)


@template("5.MD.A.1", "0c81b7", "Cubic centimeters as liters")
def from_cubic_cm(r):
    L, ml = r.randint(2, 15), r.choice([r.randint(5, 95), r.randint(105, 950)]); v = 1000 * L + ml
    wrong = {dec(D(v) / 100): "Divided by 100, not 1,000", big(v * 1000): "Multiplied instead of dividing"}
    if ml < 100:
        wrong[f"{L}.{ml}"] = "Did not put zeros before the milliliters"
    return ask(f"1 cm³ holds 1 mL, and 1 L is 1,000 mL. How many liters is {big(v)} cm³? Write it as a decimal.", dec(D(v) / 1000), f"{big(v)} ÷ 1,000", wrong=wrong)
