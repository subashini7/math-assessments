"""Grade 3. One idea to a question, and few words."""
from fractions import Fraction as F

from templates import *
from templates import nb

frac, mixed = lib.frac, lib.mixed
NAMES = {2: "halves", 3: "thirds", 4: "fourths", 6: "sixths", 8: "eighths"}


# ---- Shapes
QUADS, OTHERS = ["square", "rectangle", "rhombus", "trapezoid", "parallelogram"], ["triangle", "pentagon", "hexagon", "circle", "octagon"]


def _quads(r, must):
    """Find the quadrilaterals; `must` is one of them."""
    more = r.sample([q for q in QUADS if q != must], r.choice([0, 1, 1, 2]))
    shapes = [must, *more] + r.sample(OTHERS, 3 - len(more))
    r.shuffle(shapes)
    at = dict(zip(shapes, "ABCD"))
    good = sorted(at[s] for s in [must, *more])
    return ask("Which are quadrilaterals? Write all the letters.", ", ".join(good), "A quadrilateral has 4 straight sides",
               wrong={**({", ".join(x for x in good if x != at[must]): f"Left out the {must}", at[must]: f"Chose only the {must}"} if more else {}), "ABCD": "Chose every shape"},
               figure={"kind": "flat", "items": [{"shape": s, "label": a} for s, a in at.items()]})


@template("3.G.A.1", "1bc66a 99b171 c683d6 32da25", "Find the quadrilaterals")
def quads(r):
    return _quads(r, r.choice(QUADS))


@template("3.G.A.1", "1bc66a c683d6", "A square is a rectangle too")
def which_rectangles(r):
    # The square is always there: leaving it out is the mistake this is about
    more = r.sample(["rectangle", "rhombus", "trapezoid", "parallelogram"], 2)
    shapes = ["square", *more, r.choice(OTHERS)]
    r.shuffle(shapes)
    at = dict(zip(shapes, "ABCD"))
    good = sorted(at[x] for x in shapes if x in ("square", "rectangle"))
    without_square = [x for x in good if x != at["square"]]
    wrong = {"ABCD": "Chose every shape"}
    wrong[", ".join(without_square) if without_square else "none"] = "Thought a square is not a rectangle"
    return ask("Which are rectangles? Write all the letters.", ", ".join(good), "A rectangle has 4 right angles, and so does a square",
               wrong=wrong, figure={"kind": "flat", "items": [{"shape": x, "label": a} for x, a in at.items()]})


@template("3.G.A.1", "c683d6 99b171 32da25", "True or false: shapes and their groups")
def tf_quads(r):
    statement, true, why, believed = r.choice([
        ("Every square is a rectangle.", True, "A square has 4 right angles", "Thought a square is not a rectangle"),
        ("Every rectangle is a square.", False, "A rectangle's sides need not all be the same length", "Thought every rectangle has 4 equal sides"),
        ("Every square is a rhombus.", True, "A square has 4 sides the same length", "Thought a rhombus must be slanted"),
        ("Every rhombus is a square.", False, "A rhombus need not have right angles", "Thought 4 equal sides means a square"),
        ("A trapezoid is a quadrilateral.", True, "It has 4 straight sides", "Did not count the sides"),
        ("A triangle is a quadrilateral.", False, "It has 3 sides, not 4", "Did not count the sides"),
    ])
    return true_false(statement, true, why, believed)


@template("3.G.A.1", "99b171 32da25", "A quadrilateral that is not a rectangle")
def not_rectangle(r):
    right = r.choice(["rhombus", "trapezoid", "parallelogram"])
    shapes = [right, "square", "rectangle", r.choice(OTHERS)]
    r.shuffle(shapes)
    at = dict(zip(shapes, "ABCD"))
    wrong = {at["square"]: "Thought a square is not a rectangle", at["rectangle"]: "Chose a rectangle",
             at[shapes[[x in OTHERS for x in shapes].index(True)]]: "Chose a shape that is not a quadrilateral"}
    return ask("Which shape is a quadrilateral but not a rectangle? Write its letter.", at[right], f"The {right} has 4 sides but not 4 right angles",
               wrong=wrong, figure={"kind": "flat", "items": [{"shape": x, "label": a} for x, a in at.items()]})


@template("3.G.A.1", "7f057a", "What two shapes share")
def shared(r):
    a, b, right, bad = r.choice([("square", "rectangle", "4 right angles", ["4 equal sides", "3 sides"]), ("square", "rhombus", "4 equal sides", ["4 right angles", "5 sides"]),
                                 ("trapezoid", "square", "4 sides", ["4 equal sides", "4 right angles"]), ("rectangle", "rhombus", "4 sides", ["4 equal sides", "4 right angles"]),
                                 ("triangle", "square", "straight sides", ["4 sides", "right angles"]), ("parallelogram", "rectangle", "opposite sides equal", ["4 right angles", "4 equal sides"])])
    if r.random() < .5:
        a, b = b, a
    return choose(r, f"What do every {a} and every {b} have?", right, {x: "True of one of them at most" for x in bad}, "")


@template("3.G.A.1", "57e16c", "One name for a group of shapes")
def family(r):
    n, name = r.choice([(4, "quadrilateral"), (4, "quadrilateral"), (4, "quadrilateral"), (3, "triangle"), (5, "pentagon"), (6, "hexagon")])
    s = r.sample(QUADS, 3)
    t = f"A {s[0]}, a {s[1]} and a {s[2]} are all" if n == 4 else f"Any shape with {n} straight sides is a"
    bad = r.sample([x for x in ("quadrilateral", "triangle", "pentagon", "hexagon") if x != name], 2)
    plural = "s" if n == 4 else ""
    return choose(r, t, name + plural, {x + plural: "Wrong number of sides" for x in bad}, f"They have {n} sides")


@template("3.G.A.2", "1b707b", "One equal part as a fraction")
def unit_part(r):
    b = r.choice([2, 3, 4, 6, 8])
    return ask("The parts are equal. What fraction is shaded?", f"1/{b}", f"1 of {b} equal parts", wrong={**({f"1/{b - 1}": "Compared the shaded part with the white parts"} if b > 2 else {}), str(b): "Counted the parts"},
               figure={"kind": "fractions", "shape": r.choice(["bar", "circle"]), "models": [{"parts": b, "shaded": 1}]})


# ---- Time
def _clock(t):
    return f"{(t // 60 - 1) % 12 + 1}:{t % 60:02d}"


@template("3.MD.A.1", "befd33", "Tell the time to the minute")
def clock1(r):
    h, m = r.randint(1, 12), r.choice([x for x in range(1, 60) if x % 5])
    return ask("What time is it?", f"{h}:{m:02d}", f"Count by fives to {m // 5 * 5}, then by ones", wrong={f"{h % 12 + 1}:{m:02d}": "Used the next hour", f"{h}:{m // 5 * 5:02d}": "Stopped at the five-minute mark", f"{h}:{m - 1:02d}": "One minute too few", f"{h}:{m + 1:02d}" if m < 59 else f"{h}:58": "One minute out"},
               figure={"kind": "clock", "hour": h, "minute": m})


EVENTS = ["Lunch", "Practice", "The show", "Art class", "The game", "Reading time"]


@template("3.MD.A.1", "3c3c56", "How many minutes went by")
def elapsed(r):
    s = 60 * r.randint(1, 11) + r.randint(5, 55); d = r.randint(12, 55)
    a, b = _clock(s), _clock(s + d)
    cross = (s % 60) + d >= 60
    return ask(f"{r.choice(EVENTS)} starts at {a} and ends at {b}. How many minutes is that?", d, f"Count on from {a} to {b}",
               wrong={**({d + 40: "Used 100 minutes in an hour"} if cross else {}), abs((s + d) % 60 - s % 60) if cross else s % 60 + d: "Subtracted the minutes without using the hours" if cross else "Gave the minutes on the clock at the end"})


@template("3.MD.A.1", "fa9c8a", "Adding minutes")
def add_minutes(r):
    if r.random() < .5:
        s = 60 * r.randint(1, 11) + 5 * r.randint(1, 11); d = 5 * r.randint(2, 10); m = s % 60 + d
        return ask(f"{r.choice(EVENTS)} starts at {_clock(s)} and lasts {d} minutes. What time does it end?", _clock(s + d), f"Count on {d} minutes",
                   wrong={f"{_clock(s).split(':')[0]}:{m % 60:02d}" if m >= 60 else _clock(s + d + 60): "Did not change the hour" if m >= 60 else "Added an hour too many", _clock(s - d): "Counted back", **({f"{_clock(s).split(':')[0]}:{m:02d}": "Went past 60 minutes"} if 60 <= m < 100 else {})})
    a, b = r.randint(12, 38), r.randint(11, 38); who = r.choice(KIDS)
    return ask(f"{who} reads for {a} minutes and draws for {b} minutes. How many minutes is that in all?", a + b, f"{a} + {b}", wrong=add_wrong(a, b))


@template("3.MD.A.1", "3e8461", "Taking away minutes")
def sub_minutes(r):
    if r.random() < .5:
        s = 60 * r.randint(2, 11) + 5 * r.randint(0, 11); d = 5 * r.randint(2, 10); e = s + d
        return ask(f"{r.choice(EVENTS)} lasts {d} minutes and ends at {_clock(e)}. What time did it start?", _clock(s), f"Count back {d} minutes", wrong={_clock(e + d): "Counted on instead of back", _clock(s + 60): "Did not change the hour"})
    a = r.randint(35, 60); b = r.randint(12, a - 8); who = r.choice(KIDS)
    return ask(f"{who} has {a} minutes to play and has used {b}. How many minutes are left?", a - b, f"{a} – {b}", wrong=sub_wrong(a, b))


# ---- Liters, grams and kilograms
def _about(r, rows, how):
    thing, right, bad = r.choice(rows)
    return choose(r, f"About how {how} {thing}?", right, {b: "Did not picture how big the unit is" for b in bad}, "")


@template("3.MD.A.2", "15d457", "Estimate liters")
def est_liters(r):
    return _about(r, [("does a bathtub hold", "150 liters", ["2 liters", "9,000 liters"]), ("does a bucket hold", "10 liters", ["1 liter", "900 liters"]), ("does a big water bottle hold", "1 liter", ["20 liters", "200 liters"]),
                      ("does a kitchen sink hold", "20 liters", ["1 liter", "2,000 liters"]), ("does a fish tank hold", "60 liters", ["1 liter", "8,000 liters"]), ("does a car's gas tank hold", "50 liters", ["1 liter", "5,000 liters"])], "much")


@template("3.MD.A.2", "bbb494", "Estimate kilograms")
def est_kg(r):
    return _about(r, [("is a cat", "4 kilograms", ["40 kilograms", "400 kilograms"]), ("is a bicycle", "12 kilograms", ["1 kilogram", "400 kilograms"]), ("is a third grader", "30 kilograms", ["3 kilograms", "300 kilograms"]),
                      ("is a big bag of rice", "10 kilograms", ["100 kilograms", "1,000 kilograms"]), ("is a car", "1,500 kilograms", ["15 kilograms", "90,000 kilograms"]), ("is a chair", "5 kilograms", ["50 kilograms", "500 kilograms"])], "heavy")


@template("3.MD.A.2", "a8d19c", "Grams or kilograms")
def est_g(r):
    return _about(r, [("is a paper clip", "1 gram", ["100 grams", "1 kilogram"]), ("is an apple", "150 grams", ["2 grams", "15 kilograms"]), ("is an egg", "50 grams", ["1 gram", "5 kilograms"]), ("is a pencil", "5 grams", ["500 grams", "5 kilograms"]),
                      ("is a dog", "20 kilograms", ["20 grams", "2,000 kilograms"]), ("is a full backpack", "4 kilograms", ["4 grams", "400 kilograms"])], "heavy")


@template("3.MD.A.2", "78c89c", "Read liters on a jug")
def read_jug(r):
    top, step, every = r.choice([(10, 1, 2), (20, 2, 10), (10, 1, 5), (50, 5, 10)])
    v = step * r.choice([k for k in range(1, top // step) if step * k % every])
    return ask("How many liters are in the jug?", v, f"Each mark is {step}", accept=[f"{v} L"], wrong={v + step: "One mark too high", v - step: "One mark too low", **({v // every * every + (v % every) // step: "Counted each mark as 1"} if step > 1 else {})},
               figure={"kind": "jug", "max": top, "step": step, "label_every": every, "level": v, "unit": "L"})


def _dial(r, unit, sizes):
    top, step, every = r.choice(sizes)
    v = step * r.choice([k for k in range(1, top // step) if step * k % every])
    return ask(f"How many {unit} does the scale show?", v, f"Each mark is {step}", wrong={v + step: "One mark too high", v - step: "One mark too low", **({v // every * every + (v % every) // step: "Counted each mark as 1"} if step > 1 else {})},
               figure={"kind": "scale", "max": top, "step": step, "label_every": every, "value": v, "unit": {"kilograms": "kg", "grams": "g"}[unit]})


@template("3.MD.A.2", "872ca9", "Read kilograms on a scale")
def read_kg(r):
    return _dial(r, "kilograms", [(10, 1, 2), (10, 1, 5), (20, 2, 10)])


@template("3.MD.A.2", "a8a8a7", "Read grams on a scale")
def read_g(r):
    return _dial(r, "grams", [(500, 50, 100), (100, 10, 50), (200, 20, 100)])


MASS = [("bag of sand", "kilograms"), ("box of nails", "grams"), ("sack of potatoes", "kilograms"), ("tub of water", "liters"), ("can of paint", "liters"), ("jar of rice", "grams")]


@template("3.MD.A.2", "d2882c", "Add masses or volumes")
def mass_add(r):
    thing, u = r.choice(MASS); a = r.randint(125, 480); b = r.randint(115, 480)
    if u != "grams":
        a, b = a // 10, b // 10
    return ask(f"One {thing} holds {a} {u}. Another holds {b} {u}. How many {u} is that in all?", a + b, f"{a} + {b}", wrong=add_wrong(a, b))


@template("3.MD.A.2", "a93d7d", "Subtract masses or volumes")
def mass_sub(r):
    thing, u = r.choice(MASS); a = r.randint(320, 900); b = r.randint(115, a - 60)
    if u != "grams":
        a, b = a // 10, b // 10
    return ask(f"A {thing} holds {a} {u}. {r.choice(KIDS)} takes out {b} {u}. How many {u} are left?", a - b, f"{a} – {b}", wrong=sub_wrong(a, b))


def times_wrong(a, b):
    return {a + b: "Added instead of multiplying", a * (b - 1): f"One group of {a} too few", a * (b + 1): f"One group of {a} too many"}


def over_wrong(n, b):
    return {n - b: "Subtracted instead of dividing", n // b + 1: "One too many", n // b - 1: "One too few", n + b: "Added"}


@template("3.MD.A.2", "f0a0bc", "Multiply masses or volumes")
def mass_mul(r):
    thing, u = r.choice(MASS); n, a = r.randint(3, 9), r.randint(3, 9)
    return ask(f"Each {thing} holds {a} {u}. How many {u} are in {n} of them?", n * a, f"{n} × {a}", wrong=times_wrong(a, n))


@template("3.MD.A.2", "e6c204", "Divide masses or volumes")
def mass_div(r):
    n, a = r.randint(3, 9), r.randint(3, 9); u, what, into = r.choice([("liters", "water", "buckets"), ("kilograms", "rice", "bags"), ("grams", "seeds", "packets"), ("liters", "juice", "jugs")])
    return ask(f"{n * a} {u} of {what} fill {n} {into} equally. How many {u} are in each?", a, f"{n * a} ÷ {n}", wrong=over_wrong(n * a, n))


# ---- Graphs and rulers
def _scaled_bars(r):
    step = r.choice([2, 5, 10]); names, cap = r.choice([(["Cat", "Dog", "Fish", "Bird"], "pets"), (["Mon", "Tue", "Wed", "Thu"], "books"), (["Red", "Blue", "Pink", "Green"], "votes")])
    half = [step // 2 * (2 * k + 1) for k in range(1, 5)] if step % 2 == 0 else []
    v = r.sample([step * k for k in range(1, 6)] + half, 4)
    return names, v, step, {"kind": "bars", "data": dict(zip(names, v)), "step": step, "max": 5 * step, "caption": cap}


@template("3.MD.B.3", "33be21", "One step with a bar graph")
def bars_one(r):
    n, v, step, fig = _scaled_bars(r); i, j = r.sample(range(4), 2)
    if v[i] < v[j]:
        i, j = j, i
    if r.random() < .6:
        return ask(f"How many more for {n[i]} than for {n[j]}?", v[i] - v[j], f"{v[i]} – {v[j]}", wrong={v[i] + v[j]: "Added the bars", v[i]: "Gave the taller bar", frac(F(v[i] - v[j], step)): "Counted the lines as ones"}, figure=fig)
    return ask(f"How many for {n[i]} and {n[j]} together?", v[i] + v[j], f"{v[i]} + {v[j]}", wrong={v[i] - v[j]: "Found the difference", frac(F(v[i] + v[j], step)): "Counted the lines as ones", sum(v): "Added all the bars"}, figure=fig)


@template("3.MD.B.3", "db9fc2", "Two steps with a bar graph")
def bars_two(r):
    while True:
        n, v, step, fig = _scaled_bars(r); i, j, k = r.sample(range(4), 3)
        if v[i] + v[j] > v[k]:
            break
    return ask(f"How many more for {n[i]} and {n[j]} together than for {n[k]}?", v[i] + v[j] - v[k], f"{v[i]} + {v[j]} – {v[k]}", wrong={v[i] + v[j]: "Stopped after adding", v[i] + v[j] + v[k]: "Added all three", abs(v[i] - v[k]): "Left out one bar"}, figure=fig)


@template("3.MD.B.4", "566157", "Measure to a fourth of an inch")
def quarter_ruler(r):
    top = r.choice([4, 5]); q = r.choice([x for x in range(3, 4 * top) if x % 4]); L = F(q, 4); w, p = divmod(q, 4)
    return ask("How many inches long is the strip?", mixed(L), f"{w} whole inches and {p} fourths", wrong={f"{w}.{p}": f"Read {p} small spaces as a decimal", **({str(w): "Left off the part of an inch"} if w else {}), str(w + 1): "Rounded up to a whole inch", mixed(L + F(1, 4)): "One mark too far", **({mixed(L - F(1, 4)): "One mark too short"})},
               figure={"kind": "ruler", "max": top, "length": f"{L.numerator}/{L.denominator}"})


# ---- Area
@template("3.MD.C.5.a", "634446", "The unit square")
def unit_square(r):
    n, u = r.randint(2, 6), r.choice(["inch", "foot", "meter"]); many = {"inch": "inches", "foot": "feet", "meter": "meters"}[u]
    if r.random() < .3:
        s = {"inch": "in", "foot": "ft", "meter": "m"}[u]
        return ask(f"A square has sides of 1 {u}. What is its area?", f"1 {s}²", "1 × 1", accept=[f"1 sq {s}", f"1 square {u}"], unit=f"{s}²", need_unit=True, wrong={f"4 {s}": "Found the distance around", f"4 {s}²": "Added the sides"})
    return ask(f"A big square has sides of {n} {many}. How many squares with sides of 1 {u} cover it?", n * n, f"{n} rows of {n}", wrong={4 * n: "Counted around the edge", n: "Counted one row", 2 * n: "Added two sides"})


@template("3.MD.C.5.b", "4e0c04", "Area is the number of squares that cover")
def cover(r):
    w, h1, w2, h2 = r.randint(4, 6), r.randint(1, 3), r.randint(1, 3), r.randint(1, 2)
    fig = {"kind": "tiles", "rects": [[0, 0, w, h1], [0, h1, w2, h2]], "grid": True}; a = lib.tile_area(fig)
    return ask("What is the area in square units?", a, "Count the squares", wrong={w * (h1 + h2): "Counted squares that are not there", lib.tile_perimeter(fig): "Counted around the edge", a - 1: "Missed a square", a + 1: "Counted a square twice"}, figure=fig)


@template("3.MD.C.6", "207674", "Count squares in a rectangle")
def count_area(r):
    a, b = r.randint(3, 8), r.randint(2, 6)
    return ask("What is the area in square units?", a * b, f"{b} rows of {a}", wrong={2 * (a + b): "Counted around the edge", a + b: "Added the sides", a * b - a: "Left out a row"}, figure={"kind": "tiles", "rects": [[0, 0, a, b]], "grid": True})


@template("3.MD.C.6", "f538df", "Tiles along a side")
def tiles_side(r):
    n, b, u = r.randint(8, 15), r.randint(3, 7), r.choice(["foot", "meter"]); many = {"foot": "feet", "meter": "meters"}[u]
    if r.random() < .5:
        return ask(f"Square tiles are 1 {u} wide. {n} of them fit along a wall. How many {many} long is the wall?", n, f"Each tile is 1 {u}", wrong={n * n: "Found an area", 4 * n: "Went around a square"})
    return ask(f"A floor is {n} {many} long and {b} {many} wide. Square tiles are 1 {u} wide. How many tiles fit in one row along the long side?", n, f"One tile for each {u}", wrong={n * b: "Found all the tiles", b: "Used the short side", n + b: "Added the sides"})


@template("3.MD.C.7.a", "bb0d6f", "Rows of tiles")
def tile_rows(r):
    a, b = r.randint(4, 10), r.randint(3, 9)
    return ask(f"{b} rows of {a} square tiles cover a table. Each tile is 1 square inch. What is the area in square inches?", a * b, f"{b} × {a}", wrong=times_wrong(a, b))


@template("3.MD.C.7.b", "d5edcb", "A product as an area")
def product_area(r):
    a, b = r.sample(range(3, 10), 2)
    return choose(r, f"Which rectangle has an area of {nb(f'{a} × {b}')}?", f"{a} long, {b} wide", {f"{a + b} long, 1 wide": "Added the sides", f"{a} long, {a} wide": "Used one side twice"}, f"{a * b} square units")


@template("3.MD.C.7.b", "b06531", "Area from the sides")
def rect_area(r):
    a, b, u = r.randint(5, 10), r.randint(2, 7), r.choice(["cm", "ft", "m"])
    if a == b:
        b -= 1
    return ask("What is the area of this rectangle?", f"{a * b} {u}²", f"{a} × {b}", accept=[f"{a * b} sq {u}"], unit=f"{u}²", need_unit=True, wrong={f"{2 * (a + b)} {u}": "Found the perimeter", f"{a + b} {u}²": "Added the sides", f"{a * b} {u}": "Right number, but area needs square units"},
               figure={"kind": "tiles", "rects": [[0, 0, a, b]], "unit": u})


@template("3.MD.C.7.b", "aa8379", "Area in a story")
def rect_area_story(r):
    a, b = r.randint(5, 10), r.randint(3, 9); thing, u = r.choice([("garden", "meters"), ("rug", "feet"), ("poster", "feet"), ("stage", "meters"), ("patio", "feet")])
    return ask(f"A {thing} is {a} {u} long and {b} {u} wide. How many square {u} does it cover?", a * b, f"{a} × {b}", wrong={2 * (a + b): "Found the perimeter", a + b: "Added the sides"})


@template("3.MD.C.7.c", "8525ce", "Split a multiplication with an area")
def dist_area(r):
    a, b, c = r.randint(3, 9), 5, r.randint(1, 4)
    return ask(f"Write the missing number. {nb(f'{a} × {b + c} = ({a} × {b}) + ({a} × __)')}", c, f"{b + c} is {b} and {c}", wrong={b + c: "Wrote the whole number again", a * c: "Wrote the area, not the side", a: "Wrote the other side"})


@template("3.MD.C.7.c", "a5b242", "Cut a rectangle in two")
def cut_rect(r):
    a, b, c = r.randint(3, 8), r.randint(3, 6), r.randint(2, 4)
    return ask(f"A {a} by {b + c} rectangle is cut into two parts. One part is {a} by {b}. What is the area of the other part?", a * c, f"{a} × {c}", wrong={a * b: "Gave the area of the first part", a * (b + c): "Gave the whole area", c: "Gave the side, not the area"})


@template("3.MD.C.7.d", "29c42e", "Area of an L shape")
def l_area(r):
    w, h1, h2 = r.randint(6, 9), r.randint(2, 4), r.randint(3, 4)
    w2 = r.randint(2, w - 3)                                        # a notch big enough for its two labels
    fig = {"kind": "tiles", "rects": [[0, 0, w, h1], [0, h1, w2, h2]], "unit": "cm"}; a = lib.tile_area(fig)
    return ask("What is the area in square centimeters?", a, f"{w} × {h1} + {w2} × {h2}", wrong={w * (h1 + h2): "Used the whole outside rectangle", lib.tile_perimeter(fig): "Found the perimeter", w * h1: "Found only the lower part"}, figure=fig)


@template("3.MD.C.7.d", "7be9b2", "Area of two joined parts in a story")
def two_rooms(r):
    a, b, c, d = r.randint(5, 9), r.randint(3, 6), r.randint(3, 6), r.randint(2, 4); thing = r.choice(["room", "garden", "deck", "playground"])
    return ask(f"A {thing} has two parts. One is {a} m by {b} m. The other is {c} m by {d} m. What is the area in square meters?", a * b + c * d, f"{a * b} + {c * d}", wrong={a * b: "Found only the first part", a + b + c + d: "Added the sides", (a + c) * (b + d): "Added the sides first, then multiplied"})


@template("3.MD.C.7.d", "a997e2", "Area with a piece missing")
def piece_missing(r):
    a, b, c, d = r.randint(6, 10), r.randint(5, 9), r.randint(2, 4), r.randint(2, 4); thing, hole = r.choice([("yard", "pond"), ("wall", "window"), ("lawn", "sandbox")])
    return ask(f"A {thing} is {a} m by {b} m. A {hole} in it is {c} m by {d} m. How many square meters of the {thing} are left?", a * b - c * d, f"{a * b} – {c * d}", wrong={a * b: f"Did not take away the {hole}", a * b + c * d: f"Added the {hole}", c * d: f"Gave the area of the {hole}"})


# ---- Perimeter
@template("3.MD.D.8", "1a101b", "Same area, different perimeter")
def same_area(r):
    (a, b), (c, d) = r.choice([((2, 6), (3, 4)), ((2, 9), (3, 6)), ((2, 15), (5, 6)), ((4, 6), (3, 8)), ((2, 10), (4, 5)), ((4, 9), (6, 6)), ((3, 10), (5, 6)), ((2, 12), (4, 6))])
    if r.random() < .5 and a * b != 2 * (a + b):                         # area and perimeter must differ
        a, b, c, d = c, d, a, b
    if c * d == 2 * (c + d):
        a, b, c, d = c, d, a, b
    return ask(f"A {a} by {b} rectangle and a {c} by {d} rectangle both have an area of {a * b}. What is the perimeter of the {c} by {d} one?", 2 * (c + d), f"{c} + {d} + {c} + {d}", wrong={c * d: "Gave the area", 2 * (a + b): "Found the perimeter of the other one", c + d: "Added only two sides"})


@template("3.MD.D.8", "bce565", "Same perimeter, different area")
def same_perimeter(r):
    while True:
        h = r.randint(7, 12); a, c = r.sample(range(2, h // 2 + 1), 2); b, d = h - a, h - c
        if c * d != 2 * h:                                               # area and perimeter must differ
            break
    return ask(f"A {a} by {b} rectangle and a {c} by {d} rectangle both have a perimeter of {2 * h}. What is the area of the {c} by {d} one?", c * d, f"{c} × {d}", wrong={2 * h: "Gave the perimeter", a * b: "Found the area of the other one", c + d: "Added the sides"})


def _sides(r):
    n = r.choice([3, 4, 5]); s = [r.randint(4, 12) for _ in range(n)]
    s[0] = min(s[0], sum(s[1:]) - 1)
    m = max(s)
    while m >= sum(s) - m:                                               # so the shape can be drawn
        s[s.index(min(s))] += 1
    return s, {3: "triangle", 4: "quadrilateral", 5: "pentagon"}[n]


def _list(s, u=""):
    return ", ".join(map(str, s[:-1])) + f" and {s[-1]}{u}"


@template("3.MD.D.8", "7f34a6 a278d5", "Perimeter from the sides")
def perimeter(r):
    if r.random() < .4:
        n, name = r.choice([(3, "triangle"), (4, "square"), (5, "pentagon"), (6, "hexagon")]); s = r.randint(4, 12)
        return ask(f"Each side of a {name} is {s} cm. How many cm is its perimeter?", n * s, f"{n} × {s}", wrong={s * (n - 1): "Left out a side", s * (n + 1): "Counted a side twice", **({s * s: "Found the area"} if n == 4 else {n + s: "Added instead of multiplying"})})
    s, name = _sides(r)
    return ask(f"The sides of a {name} are {_list(s, ' cm')}. How many cm is its perimeter?", sum(s), " + ".join(map(str, s)), wrong={sum(s[:-1]): "Left out the last side", s[0] * s[1]: "Multiplied two sides"})


@template("3.MD.D.8", "8ff532 bba3f1", "Perimeter in a story")
def perimeter_story(r):
    s, _ = _sides(r); who = r.choice(KIDS); thing = r.choice([f"{who} walks all the way around a park.", f"{who} puts a fence around a garden.", f"{who} walks around a pond."])
    return ask(f"{thing} Its sides are {_list(s, ' meters')}. How many meters is that?", sum(s), " + ".join(map(str, s)), wrong={sum(s[:-1]): "Left out the last side", s[0] * s[1]: "Multiplied two sides"})


@template("3.MD.D.8", "ede105", "Find a missing side")
def missing_side(r):
    s, name = _sides(r); p = sum(s)
    return ask(f"The perimeter of a {name} is {p} cm. The other sides are {_list(s[:-1], ' cm')}. How many cm is the last side?", s[-1], f"{p} – {p - s[-1]}", wrong={p - s[-1]: "Added the sides but did not subtract", p - s[0]: "Took away only one side", 2 * p - s[-1]: "Added everything"})


@template("3.MD.D.8", "67e309", "Find a missing side in a story")
def missing_side_story(r):
    a, b = r.sample(range(4, 15), 2); thing, u = r.choice([("garden", "meters"), ("rug", "feet"), ("pool", "meters"), ("picture", "inches")])
    return ask(f"It is {2 * (a + b)} {u} all the way around a rectangular {thing}. It is {a} {u} long. How many {u} wide is it?", b, f"Half of {2 * (a + b)} is {a + b}, then – {a}", wrong={a + 2 * b: "Took away only one side", 2 * b: "Did not halve what was left", a + b: "Found length and width together"})


@template("3.MD.D.8", "5b8696", "Perimeter of a rectangle")
def rect_perimeter(r):
    a, b = r.randint(6, 10), r.randint(2, 5)
    return ask("How many cm is the perimeter?", 2 * (a + b), f"{a} + {b} + {a} + {b}", wrong={a * b: "Found the area", a + b: "Added only two sides", 2 * a + b: "Left out a side"}, figure={"kind": "tiles", "rects": [[0, 0, a, b]], "unit": "cm"})


@template("3.MD.D.8", "e10671", "Perimeter of a rectangle in a story")
def rect_perimeter_story(r):
    a, b = r.sample(range(5, 30), 2); t = r.choice([("field", "fence goes around it", "meters"), ("picture", "frame goes around it", "inches"), ("table", "ribbon goes around its edge", "feet")])
    return ask(f"A {t[0]} is {a} {t[2]} long and {b} {t[2]} wide. A {t[1]}. How many {t[2]} is that?", 2 * (a + b), f"{a} + {b} + {a} + {b}", wrong={a + b: "Added only two sides", a * b: "Found the area", 2 * a + b: "Left out a side"})


# ---- Place value
def _round(r, n, to):
    v = (n + to // 2) // to * to; down = n // to * to
    return ask(f"Round {n} to the nearest {'ten' if to == 10 else 'hundred'}.", v, f"{n} is between {down} and {down + to}", wrong={(down + to) if v == down else down: "Rounded the wrong way", **({(n + 5) // 10 * 10: "Rounded to the nearest ten"} if to == 100 else {(n + 50) // 100 * 100: "Rounded to the nearest hundred"})})


@template("3.NBT.A.1", "c9115f", "Round a two-digit number")
def round2(r):
    return _round(r, r.choice([r.randint(11, 98), 10 * r.randint(1, 9) + 5, r.randint(95, 99)]), 10)


@template("3.NBT.A.1", "567ffb", "Round to the nearest ten")
def round10(r):
    return _round(r, r.choice([r.randint(101, 994), 10 * r.randint(11, 98) + 5, 100 * r.randint(1, 9) + r.randint(95, 99)]), 10)


@template("3.NBT.A.1", "b49080", "Round to the nearest hundred")
def round100(r):
    return _round(r, r.choice([r.randint(101, 989), 100 * r.randint(1, 9) + 50, 100 * r.randint(1, 9) + r.randint(44, 56)]), 100)


@template("3.NBT.A.2", "f77314", "Add within 1,000")
def add3(r):
    a = r.randint(135, 699); b = r.randint(117, 999 - a)
    return ask(f"Work out {nb(f'{a} + {b}')}", a + b, f"Hundreds: {a // 100 * 100 + b // 100 * 100}. Tens: {a // 10 % 10 * 10 + b // 10 % 10 * 10}. Ones: {a % 10 + b % 10}", wrong=add_wrong(a, b))


@template("3.NBT.A.2", "18fca5", "Subtract within 1,000")
def sub3(r):
    a = r.choice([r.randint(302, 998), 100 * r.randint(3, 9), 100 * r.randint(3, 9) + r.randint(1, 9)]); b = r.randint(115, a - 25)
    return ask(f"Work out {nb(f'{a} – {b}')}", a - b, f"{b} + {a - b} = {a}", wrong=sub_wrong(a, b))


@template("3.NBT.A.3", "5067ef", "Multiply by a multiple of ten")
def times_tens(r):
    a, b = r.randint(2, 9), r.randint(2, 9)
    return ask(f"Work out {nb(f'{a} × {b}0')}", 10 * a * b, f"{a} × {qty(b, 'tens')} = {qty(a * b, 'tens')}", wrong={a * b: "Left off the zero", 100 * a * b: "One zero too many", a + 10 * b: "Added instead of multiplying"})


# ---- Fractions
@template("3.NF.A.1", "188fe9", "One part of a whole")
def one_part(r):
    b = r.choice([2, 3, 4, 6, 8]); thing = r.choice(["pie", "pizza", "cake", "sandwich", "ribbon"]); who = r.choice(KIDS)
    return ask(f"A {thing} is cut into {b} equal parts. {who} takes 1 part. What fraction of the {thing} is that?", f"1/{b}", f"1 of {b} equal parts", wrong={**({f"1/{b - 1}": "Compared it with the parts that are left", f"{b - 1}/{b}": "Gave the part that is left"} if b > 2 else {}), f"{b}/1": "Wrote the fraction upside down"})


@template("3.NF.A.1", "0f80aa", "Several parts of a whole")
def many_parts(r):
    b = r.choice([3, 4, 6, 8]); a = r.randint(2, b - 1)
    if r.random() < .4:
        return ask(f"How many {nb(f'1/{b}')} parts make {nb(f'{a}/{b}')}?", a, " + ".join([f"1/{b}"] * a), wrong={b: "Gave the number of parts in the whole", b - a: "Gave the parts that are left"})
    return ask("What fraction is shaded?", f"{a}/{b}", f"{a} of {b} equal parts", wrong={f"{b - a}/{b}": "Gave the part that is not shaded", f"{a}/{b - a}" if b > a else "": "Compared shaded parts with white parts", f"{b}/{a}": "Wrote the fraction upside down"},
               figure={"kind": "fractions", "shape": r.choice(["bar", "circle"]), "models": [{"parts": b, "shaded": a}]})


def _line(b, k, top=1):
    return {"kind": "numberline", "parts": b, "max": top, "points": {"P": k}}


@template("3.NF.A.2.a", "9adcd3", "One part on a number line")
def line_one(r):
    b = r.choice([2, 3, 4, 6, 8]); top = r.choice([1, 2])
    return ask("What fraction is at P?", f"1/{b}", f"0 to 1 is cut into {b} equal parts", wrong={**({f"1/{2 * b}": "Counted the parts up to 2, not up to 1"} if top == 2 else {}), f"1/{b + 1}": "Counted the marks, not the parts", "1": "Counted the marks as whole numbers"}, figure=_line(b, 1, top))


@template("3.NF.A.2.b", "d65254", "Any fraction on a number line")
def line_any(r):
    b = r.choice([3, 4, 6, 8]); top = r.choice([1, 2]); k = r.choice([x for x in range(2, b * top) if x % b])
    return ask("What fraction is at P?", f"{k}/{b}", f"{k} parts of 1/{b}", accept=[mixed(F(k, b))], wrong={**({f"{k}/{2 * b}": "Counted the parts up to 2, not up to 1"} if top == 2 else {}), f"{k + 1}/{b + 1}": "Counted the marks, not the parts", f"{k}": "Counted the marks as whole numbers", f"{k + 1}/{b}": "Counted the 0 mark as 1"}, figure=_line(b, k, top))


PAIRS = [(1, 2, 2), (1, 2, 3), (1, 2, 4), (1, 3, 2), (2, 3, 2), (1, 4, 2), (3, 4, 2)]


def _equiv_wrong(a, b, k):
    return {a: "Kept the top the same", a + b * k - b: "Added the same number to the top and bottom", b * k: "Gave the bottom number"}


@template("3.NF.A.3.a", "433011", "Equal fractions on a number line")
def equal_line(r):
    a, b, k = r.choice(PAIRS + [(3, 2, 2), (3, 2, 3), (3, 2, 4), (4, 3, 2), (5, 3, 2), (5, 4, 2), (7, 4, 2)])
    return ask(f"P is at {nb(f'{a}/{b}')}. It is also at {nb(f'?/{b * k}')}. What is the missing number?", a * k, f"Count the {NAMES[b * k]} up to P", wrong={x: w for x, w in _equiv_wrong(a, b, k).items()}, figure=_line(b * k, a * k, 1 if a < b else 2))


@template("3.NF.A.3.a", "a04aae", "Equal fractions of the same size")
def equal_bars(r):
    a, b, k = r.choice(PAIRS)
    return ask(f"The shaded parts are equal. What is the missing number? {nb(f'{a}/{b} = ?/{b * k}')}", a * k, f"Count the shaded {NAMES[b * k]}", wrong=_equiv_wrong(a, b, k),
               figure={"kind": "fractions", "shape": "bar", "models": [{"parts": b, "shaded": a}, {"parts": b * k, "shaded": a * k}]})


@template("3.NF.A.3.b", "463e43", "Make an equal fraction")
def make_equal(r):
    a, b, k = r.choice(PAIRS)
    if r.random() < .35:
        return ask(f"Write the missing number. {nb(f'{a * k}/{b * k} = ?/{b}')}", a, f"Divide the top and bottom by {k}", wrong={a * k: "Kept the top the same", max(a * k - (b * k - b), 0) or b: "Subtracted the same number from the top and bottom"})
    return ask(f"Write the missing number. {nb(f'{a}/{b} = ?/{b * k}')}", a * k, f"Multiply the top and bottom by {k}", wrong=_equiv_wrong(a, b, k))


@template("3.NF.A.3.b", "3194d5", "Find an equal fraction")
def find_equal(r):
    a, b, k = r.choice(PAIRS); v = F(a, b)
    bad = [x for x in (f"{a}/{b * k}", f"{a + b * k - b}/{b * k}", f"{min(a * k + 1, b * k)}/{b * k}", f"{b}/{a}") if F(x) != v]
    bad = list(dict.fromkeys(bad))[:2]
    return choose(r, f"Which is equal to {a}/{b}?", f"{a * k}/{b * k}", {x: "Not the same amount" for x in bad}, f"{a} × {k} and {b} × {k}")


@template("3.NF.A.3.c", "189875", "A whole number as a fraction")
def whole_as(r):
    n, b = r.randint(1, 6), r.choice([2, 3, 4, 6, 8])
    return ask(f"Write the missing number. {nb(f'{n} = ?/{b}')}", n * b, f"{b} in each whole", wrong={n: "Kept the whole number on top", b if n > 1 else 1: "Made only one whole", n + b: "Added"})


@template("3.NF.A.3.c", "42e054", "A fraction equal to a whole number")
def as_whole(r):
    n, b = r.randint(1, 6), r.choice([2, 3, 4, 6, 8])
    if r.random() < .6:
        return ask(f"What whole number is equal to {n * b}/{b}?", n, f"{n * b} ÷ {b}", wrong={n * b: "Gave the top number", n * b - b if n > 1 else b: "Subtracted instead of dividing"})
    return choose(r, f"Which is equal to {n}?", f"{n * b}/{b}", {f"{n}/{b}": "Put the whole number on top", f"{b}/{n * b}" if n > 1 else f"1/{b}": "Wrote it upside down"}, "")


def _sign(x, y, why):
    s = ">" if F(x) > F(y) else "<" if F(x) < F(y) else "="
    return ask(f"Write &gt;, &lt; or = in the gap. {nb(f'{x} __ {y}')}", s, why, wrong={t: "Sign the wrong way round" if t != "=" else "Thought they are equal" for t in "><=" if t != s})


def _order3(r, fs, why, mistake):
    o = [x for _, x in sorted(zip(map(F, fs), "PQR"))]
    return ask(f"Write the letters from least to greatest. {nb('  ').join(nb(f'{a}: {f}') for a, f in zip('PQR', fs))}", ", ".join(o), why, accept=["".join(o), " < ".join(o)], wrong={", ".join(o[::-1]): mistake})


@template("3.NF.A.3.d", "565149 bd5ee9", "Compare fractions with the same bottom")
def same_bottom(r):
    b = r.choice([4, 6, 8]); a = r.sample(range(1, b + 1), 3)
    return _order3(r, [f"{x}/{b}" for x in a], "Same-size parts: more parts is more", "Ordered from greatest to least")


@template("3.NF.A.3.d", "ea2ae8 1f979b", "Compare fractions with the same top")
def same_top(r):
    a = r.choice([1, 2, 3]); bs = r.sample([2, 3, 4, 6, 8], 3)
    return _order3(r, [f"{a}/{b}" for b in bs], "More parts in the whole means smaller parts", "Thought a bigger bottom number means a bigger fraction")


@template("3.NF.A.3.d", "2013ca", "Compare fractions with a sign")
def frac_sign(r):
    if r.random() < .5:
        b = r.choice([3, 4, 6, 8]); x, y = r.sample(range(1, b + 1), 2)
        return _sign(f"{x}/{b}", f"{y}/{b}", "Same-size parts: more parts is more")
    a = r.choice([1, 2, 3, 5]); b, d = r.sample([2, 3, 4, 6, 8], 2)
    return _sign(f"{a}/{b}", f"{a}/{d}", "More parts in the whole means smaller parts")


@template("3.NF.A.3.d", "ee846e", "Compare parts of the same whole")
def same_whole(r):
    x, y = r.sample(KIDS, 2); thing, u = r.choice([("ribbon", "inches"), ("rope", "feet"), ("string", "inches")])
    b = r.choice([2, 3, 4]); p, q = r.sample(range(2, 10), 2); p, q = min(p, q), max(p, q)
    return ask(f"{x} uses 1/{b} of {b * p} {u} of {thing}. {y} uses 1/{b} of {b * q} {u}. How many more {u} does {y} use?", q - p, f"{q} – {p}", wrong={0: "Thought the same fraction is always the same amount", b * (q - p): "Compared the whole lengths, not the parts used", q: f"Found only what {y} uses"})


# ---- What multiplying and dividing mean
BAGS = [("bags", "apples"), ("boxes", "crayons"), ("jars", "beads"), ("bowls", "grapes"), ("crates", "books"), ("packs", "cards")]


def _mul_pair(r, hi=10):
    return r.sample(range(2, hi + 1), 2)


@template("3.OA.A.1", "9c0f38 fa260e", "Find the story for a multiplication")
def mul_story_for(r):
    a, b = _mul_pair(r); g, t = r.choice(BAGS)
    return choose(r, f"Which story is {nb(f'{a} × {b}')}?", f"{a} {g} of {b} {t}", {f"{a} {t}, then {b} more": "That is adding", f"{max(a, b)} {t}, then {min(a, b)} are {'eaten' if t in ('apples', 'grapes') else 'given away'}": "That is subtracting"}, "")


@template("3.OA.A.1", "a01740 9a5c62", "Groups and how many in each")
def mul_meaning(r):
    a, b = _mul_pair(r); g, t = r.choice(BAGS)
    if r.random() < .5:
        return choose(r, f"{a} {g} hold {b} {t} each. What does {nb(f'{a} × {b}')} mean?", f"how many {t} in all", {f"how many {t} in each": "That is already known", f"how many {g}": "That is already known"}, "Groups times how many in each")
    return ask(f"{nb(f'{a} × {b} = {a * b}')}. There are {a} {g} with the same number of {t} in each. How many {t} are in each?", b, f"{a} groups of {b}", wrong={a: f"Gave the number of {g}", a * b: f"Gave all the {t}"})


@template("3.OA.A.1", "5ed8e4 dc76aa", "Write a multiplication")
def write_mul(r):
    if r.random() < .5:
        a, b = r.sample(range(2, 7), 2); q = "Write a multiplication for the dots."
        fig = {"kind": "objects", "groups": [{"n": a * b, "shape": "circle", "arrange": "array", "cols": a}]}
    else:
        a, b = _mul_pair(r); g, t = r.choice(BAGS); fig = None
        q = f"{b} {g} hold {a} {t} each. Write a multiplication for all the {t}."
    f = [f"{b} × {a}", f"{a} × {b}"]
    return ask(q, f[0], f"{b} groups of {a}", accept=[f[1]] + [f"{x} = {a * b}" for x in f], wrong={f"{a} + {b}": "Added the two numbers", f"{a} + {b} = {a + b}": "Added the two numbers", a * b: "Gave only the answer"}, figure=fig)


def _div_pair(r, most=50):
    while True:
        b, q = r.sample(range(2, 11), 2)
        if b * q <= most:
            return b * q, b, q


@template("3.OA.A.2", "2dd980 560b21", "Find the story for a division")
def div_story_for(r):
    n, b, _ = _div_pair(r); g, t = r.choice(BAGS)
    return choose(r, f"Which story is {nb(f'{n} ÷ {b}')}?", f"{n} {t} shared by {b}", {f"{n} {g} of {b} {t}": "That is multiplying", f"{n} {t}, then {b} fewer": "That is subtracting"}, "")


@template("3.OA.A.2", "6d81db 303986", "How many groups")
def how_many_groups(r):
    n, b, q = _div_pair(r); g, t = r.choice(BAGS)
    return ask(f"{n} {t} go into {g} with {b} in each. How many {g} is that?", q, f"{n} ÷ {b}", wrong=over_wrong(n, b))


@template("3.OA.A.2", "fabd7c ab83ad", "How many in each group")
def how_many_each(r):
    n, b, q = _div_pair(r); g, t = r.choice(BAGS)
    return ask(f"{n} {t} go equally into {b} {g}. How many {t} are in each?", q, f"{n} ÷ {b}", wrong=over_wrong(n, b))


@template("3.OA.A.2", "5a4a44 7c6b81", "Write a division")
def write_div(r):
    n, b, q = _div_pair(r); g, t = r.choice(BAGS)
    s = r.choice([f"{n} {t} go equally into {b} {g}.", f"{b} friends share {n} {t} equally."])
    return ask(f"{s} Write a division for how many in each.", f"{n} ÷ {b}", f"{n} shared by {b}", accept=[f"{n} ÷ {b} = {q}"], wrong={f"{b} ÷ {n}": "Wrote the numbers the wrong way round", f"{b} ÷ {n} = {q}": "Wrote the numbers the wrong way round", f"{n} × {b}": "Multiplied instead of dividing", f"{n} – {b}": "Subtracted instead of dividing", q: "Gave only the answer"})


@template("3.OA.A.3", "2b280d fc8751", "Multiplying stories")
def mul_story(r):
    a, b = _mul_pair(r); g, t = r.choice(BAGS); who = r.choice(KIDS)
    s = r.choice([f"{who} has {a} {g} with {b} {t} in each. How many {t} is that?", f"A room has {a} rows of {b} chairs. How many chairs is that?", f"{who} saves ${b} a week. How many dollars is that after {a} weeks?", f"One ticket costs ${b}. How many dollars do {a} tickets cost?"])
    return ask(s, a * b, f"{a} × {b}", wrong=times_wrong(b, a))


@template("3.OA.A.3", "754f84 076bb9 184350", "Dividing stories")
def div_story(r):
    n, b, q = _div_pair(r); who = r.choice(KIDS)
    s = r.choice([f"{n} children make {b} equal teams. How many are on each team?", f"{n} chairs are in rows of {b}. How many rows is that?", f"A ribbon {n} inches long is cut into {b} equal pieces. How many inches is each piece?", f"{who} reads {b} pages a day. How many days do {n} pages take?"])
    return ask(s, q, f"{n} ÷ {b}", wrong=over_wrong(n, b))


@template("3.OA.A.3", "b72584 20682b", "Choose the multiplication for a story")
def mul_equation(r):
    a, b = _mul_pair(r); g, t = r.choice(BAGS)
    return choose(r, f"{a} {g} hold {b} {t} each. Which finds all the {t}?", f"{a} × {b} = ?", {f"{a} + {b} = ?": "Added the two numbers", f"{a} × ? = {b}": "Put the total where one group goes"}, "")


@template("3.OA.A.3", "8f411d 94a5a0", "Choose the division for a story")
def div_equation(r):
    n, b, _ = _div_pair(r); t = r.choice(BAGS)[1]
    return choose(r, f"{b} friends share {n} {t} equally. Which finds how many each gets?", f"{n} ÷ {b} = ?", {f"{n} × {b} = ?": "Multiplied instead of dividing", f"{n} – {b} = ?": "Subtracted instead of dividing"}, "")


# ---- Missing numbers and facts
@template("3.OA.A.4", "26f022 007dac", "Missing factor")
def miss_factor(r):
    a, b = r.randint(2, 10), r.randint(2, 10); s = r.choice([f"{a} × __ = {a * b}", f"__ × {a} = {a * b}"])
    return ask(f"Write the missing number. {nb(s)}", b, f"{a * b} ÷ {a}", wrong={a * b - a: "Subtracted instead of dividing", b + 1: "One too many", b - 1: "One too few"})


@template("3.OA.A.4", "72f366 ac8cd4", "Missing product")
def miss_product(r):
    a, b = r.randint(3, 10), r.randint(3, 10)
    return ask(f"Write the missing number. {nb(f'__ = {a} × {b}')}", a * b, f"{b} groups of {a}", wrong=times_wrong(a, b))


@template("3.OA.A.4", "26cdec 32c5d5", "Missing number in a division")
def miss_divide(r):
    n, b, q = _div_pair(r)
    if r.random() < .5:
        return ask(f"Write the missing number. {nb(f'__ ÷ {b} = {q}')}", n, f"{b} × {q}", wrong={b + q: "Added instead of multiplying", abs(b - q): "Subtracted", **({b // q: "Divided the two numbers"} if b % q == 0 else {})})
    return ask(f"Write the missing number. {nb(f'{n} ÷ __ = {q}')}", b, f"{n} ÷ {q}", wrong={n - q: "Subtracted instead of dividing", n * q: "Multiplied the two numbers"})


@template("3.OA.A.4", "2b2dea 0a25c5", "Missing answer to a division")
def miss_quotient(r):
    n, b, q = _div_pair(r)
    return ask(f"Write the missing number. {nb(f'__ = {n} ÷ {b}')}", q, f"{b} × {q} = {n}", wrong=over_wrong(n, b))


@template("3.OA.B.5", "a28564", "Turn a multiplication around")
def commute(r):
    a, b = r.sample(range(3, 10), 2)
    if r.random() < .5:
        return ask(f"You know {nb(f'{a} × {b} = {a * b}')}. What is {nb(f'{b} × {a}')}?", a * b, "The order does not change the answer", wrong={a + b: "Added", a * b + a: "Worked it out again and miscounted"})
    return ask(f"Write the missing number. {nb(f'{a} × {b} = {b} × __')}", a, "The order does not change the answer", wrong={b: "Wrote the same number twice", a * b: "Wrote the answer to the multiplication"})


@template("3.OA.B.5", "3d90c5", "Group a multiplication")
def associate(r):
    a, b, c = r.randint(2, 9), 2, 5
    if r.random() < .5:
        x = [a, b, c]; r.shuffle(x)
        return ask(f"Work out {nb(' × '.join(map(str, x)))}", a * b * c, f"2 × 5 = 10, then × {a}", wrong={sum(x): "Added the numbers", x[0] * x[1]: "Left out the last number", x[0] * x[1] + x[2]: "Added the last number"})
    a, b, c = r.randint(2, 5), r.choice([2, 3]), r.randint(2, 4)
    return ask(f"Write the missing number. {nb(f'({a} × {b}) × {c} = {a} × ({b} × __)')}", c, "Grouping does not change the answer", wrong={a * b * c: "Wrote the whole answer", a: "Wrote the first number", b * c: "Multiplied the numbers in the brackets"})


@template("3.OA.B.5", "270da5", "Break up a multiplication")
def distribute(r):
    a, b = r.randint(3, 9), r.randint(6, 9)
    return ask(f"Write the missing number. {nb(f'{a} × {b} = {5 * a} + __')}", a * (b - 5), f"{a} × 5 = {5 * a}, and {a} × {b - 5} = {a * (b - 5)}", wrong={b - 5: f"Wrote how many more groups, not how much", a: "Added one more group only" if b != 6 else "", a * b: "Wrote the whole answer"})


@template("3.OA.B.5", "f75f12", "Break up a division")
def dist_div(r):
    b, c = r.randint(3, 9), r.randint(1, 4); n = b * (5 + c)
    return ask(f"Write the missing number. {nb(f'{n} ÷ {b} = 5 + __')}", c, f"{5 * b} ÷ {b} = 5, and {b * c} ÷ {b} = {c}", wrong={b * c: "Wrote what is left to divide", 5 + c: "Wrote the whole answer", n - 5: "Subtracted 5"})


@template("3.OA.B.6", "6c50e1", "Divide by thinking of multiplying")
def think_mul(r):
    b, q = r.randint(3, 9), r.randint(3, 9); n = b * q
    return ask(f"You know {nb(f'{b} × {q} = {n}')}. What is {nb(f'{n} ÷ {b}')}?", q, f"{b} groups of {q} make {n}", wrong={b: "Gave the number divided by", n: "Gave the total", n - b: "Subtracted instead of dividing"})


@template("3.OA.B.6", "3ad298", "Choose the multiplication that helps")
def mul_helps(r):
    b, q = r.sample(range(3, 10), 2); n = b * q
    return choose(r, f"Which helps you find {nb(f'{n} ÷ {b}')}?", f"{b} × ? = {n}", {f"{n} × {b} = ?": "Multiplied the two numbers", f"? × {n} = {b}": "Put the total where a factor goes"}, "")


@template("3.OA.C.7", "dd8b4c ee3360", "Multiplication facts")
def facts_mul(r):
    a, b = r.randint(3, 9), r.randint(3, 9)
    return ask(f"Work out {nb(f'{a} × {b}')}", a * b, f"{b} groups of {a}", wrong=times_wrong(a, b))


@template("3.OA.C.7", "5a0a81", "Division facts")
def facts_div(r):
    b, q = r.randint(3, 9), r.randint(3, 9)
    return ask(f"Work out {nb(f'{b * q} ÷ {b}')}", q, f"{b} × {q} = {b * q}", wrong=over_wrong(b * q, b))


# ---- Two steps and patterns
def _two_step(r):
    """(story, question, answer, working, wrong answers, a wrong expression, what n is)"""
    who, t = r.choice(KIDS), r.choice(["stickers", "beads", "shells", "cards"]); a, b = r.randint(3, 9), r.randint(3, 9); k = r.randrange(4)
    if k == 0:
        c = r.randint(5, 30)
        return f"{who} has {c} {t} and buys {a} packs of {b}.", "How many now?", c + a * b, f"{c} + {a} × {b}", {c + a + b: "Added all the numbers", a * b: f"Left out the {c} at the start"}, f"{c} – {a} × {b}" if c > a * b else f"{a} × {b} – {c}", f"n is how many {who} has now"
    if k == 1:
        c = r.randint(2, a * b - 2)
        return f"{who} buys {a} packs of {b} {t} and gives away {c}.", "How many are left?", a * b - c, f"{a} × {b} – {c}", {a * b: "Stopped after multiplying", a * b + c: "Added instead of subtracting", a + b: "Added the packs"}, f"{a} × {b} + {c}", "n is how many are left"
    if k == 2:
        c = r.randint(2, 20); n = a * b
        return f"{who} shares {n} {t} equally between {a} friends. Each already had {c}.", "How many does each have now?", c + b, f"{n} ÷ {a} + {c}", {b: "Stopped after dividing", n + c: "Did not share them out"}, f"{n} ÷ {a} – {c}", "Now each has n"
    c = r.randint(3, 25); n = a * b + c
    return f"{who} has {n} {t}, gives away {c} and puts the rest equally in {a} bags.", "How many are in each?", b, f"({n} – {c}) ÷ {a}", {a * b: "Stopped after subtracting", n - c - a: "Subtracted again instead of dividing"}, f"({n} + {c}) ÷ {a}", "n is how many are in each bag"


@template("3.OA.D.8", "2aecfd", "Two-step stories")
def two_step(r):
    s, q, v, work, wrong, _, _ = _two_step(r)
    return ask(f"{s} {q}", v, work, wrong=wrong)


@template("3.OA.D.8", "e434c0", "Choose the equation for a two-step story")
def two_step_eq(r):
    s, q, v, work, _, bad, what = _two_step(r); other = work.replace("×", "+") if "×" in work else work.replace("÷", "×")
    return choose(r, f"{s} {what}. Which is right?", f"n = {work}", {f"n = {bad}": "Added where the story takes away, or the other way round", f"n = {other}": "Used the wrong operation for the equal groups"}, "")


@template("3.OA.D.9", "11d232", "Number patterns")
def pattern(r):
    s = r.choice([3, 4, 6, 7, 8, 9, 20, 25, 50]); a = r.randint(1, 30); up = r.random() < .7
    seq = [a + s * k for k in range(5)]
    if not up:
        seq = seq[::-1]
    return ask(f"What number comes next? {nb(', '.join(map(str, seq[:4])) + ', __')}", seq[4], f"{'Add' if up else 'Subtract'} {s} each time", wrong={seq[3] + (1 if up else -1): "Counted by ones", seq[2]: "Went the wrong way", seq[4] + (s if up else -s): "Skipped a number"})


def _table(r, sign):
    f = (lambda x, y: x * y) if sign == "×" else (lambda x, y: x + y)
    a, b = r.randint(3, 7), r.randint(3, 7); i, j = r.randrange(3), r.randrange(3)
    rows = [[sign, *(str(b + x) for x in range(3))]] + [[str(a + y), *("?" if (y, x) == (i, j) else str(f(a + y, b + x)) for x in range(3))] for y in range(3)]
    v = f(a + i, b + j)
    d = a + i if sign == "×" else 1
    return ask("What number should be at the question mark?", v, f"Row {a + i}, column {b + j}", wrong={v + d: "One column too far", v - d: "One column too few", (a + i) + (b + j) if sign == "×" else (a + i) * (b + j): "Added instead of multiplying" if sign == "×" else "Multiplied instead of adding"}, figure={"kind": "table", "rows": rows})


@template("3.OA.D.9", "a08465", "Patterns in a multiplication table")
def mul_table(r):
    return _table(r, "×")


@template("3.OA.D.9", "d340a2", "Patterns in an addition table")
def add_table(r):
    return _table(r, "+")


# ---- Kinds of question from Illustrative Mathematics and Eureka Math (written here)
@template("3.OA.B.5", "a28564 270da5", "True or false: ways to multiply")
def tf_props(r):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 9)
    k = r.randrange(4)
    if k == 0:
        return true_false(f"{a} × {b} = {b} × {a}", True, "The order does not change the product", "Thought the order matters")
    if k == 1:
        return true_false(f"{a} × ({b} + {c}) = {a} × {b} + {a} × {c}", True, f"{a} lots of {b} and {a} lots of {c}", "Did not see the {a} multiplies both".format(a=a))
    if k == 2:
        return true_false(f"{a} × ({b} + {c}) = {a} × {b} + {c}", False, f"{a} × ({b} + {c}) is {a * (b + c)}; the other side is {a * b + c}",
                          "Multiplied only the first number in the brackets")
    return true_false(f"{a} × {b} = {a} + {b}", a * b == a + b, f"{a} × {b} is {a * b}; {a} + {b} is {a + b}", "Mixed up adding and multiplying")


# ---- Times 11 and 12, adding and taking away nearly a hundred, and bar models
@template("3.OA.C.7", "dd8b4c", "Times 11 and 12")
def times_11_12(r):
    a = r.choice([11, 12]); b = r.randint(2, 9 if a == 11 else 8)
    s = f"{a} × {b}" if r.random() < .5 else f"{b} × {a}"
    return ask(f"Work out {nb(s)}", a * b, f"10 × {b} + {a - 10} × {b} = {10 * b} + {(a - 10) * b}",
               wrong={10 * b: "Multiplied by 10 only", a * b - b: "One group too few", a * b + b: "One group too many"})


@template("3.NBT.A.2", "f77314", "Add nearly a hundred")
def add_near_hundred(r):
    a = r.randint(120, 780); k = r.choice([1, 2, 3]); h = r.choice([100, 200]) - k
    return ask(f"Work out {nb(f'{a} + {h}')} by adding {h + k}, then taking away {k}.", a + h, f"{a} + {h + k} = {a + h + k}, then – {k}",
               wrong={a + h + k: f"Added {h + k} and did not take away {k}", a + h + 2 * k: f"Added {k} instead of taking it away"})


@template("3.NBT.A.2", "18fca5", "Take away nearly a hundred")
def sub_near_hundred(r):
    k = r.choice([1, 2, 3]); h = r.choice([100, 200]) - k; a = r.randint(h + 120, 990)
    return ask(f"Work out {nb(f'{a} – {h}')} by taking away {h + k}, then adding {k}.", a - h, f"{a} – {h + k} = {a - h - k}, then + {k}",
               wrong={a - h - k: f"Took away {h + k} and did not add {k} back", a - h - 2 * k: f"Took away {k} too"})


@template("3.OA.A.3", "2b280d fc8751", "A bar model of equal groups")
def tape_times(r):
    n = r.randint(3, 7); each = r.randint(3, 9); g, t = r.choice(BAGS)
    return ask(f"There are {n} {g} with {each} {t} in each. How many {t} are there?", n * each, f"{n} × {each}",
               wrong={n + each: "Added the two numbers", **times_wrong(n, each)},
               figure={"kind": "tape", "bars": [[{"label": str(each), "w": 1} for _ in range(n)]], "total": "?"})


@template("3.OA.A.3", "754f84 076bb9", "A bar model of sharing")
def tape_share(r):
    n = r.randint(3, 7); each = r.randint(3, 9); g, t = r.choice(BAGS)
    return ask(f"{n * each} {t} are put equally into {n} {g}. How many {t} are in each?", each, f"{n * each} ÷ {n}",
               wrong=over_wrong(n * each, n),
               figure={"kind": "tape", "bars": [[{"label": "?" if i == 0 else "", "w": 1} for i in range(n)]], "total": str(n * each)})


@template("3.NBT.A.2", "18fca5", "A bar model that compares")
def tape_compare3(r):
    who, other = r.sample([k for k in KIDS if len(k) <= 4], 2); t = r.choice(["stamps", "stickers", "points", "beads"])
    b = r.randint(120, 480); d = r.randint(105, 400); a = b + d
    return ask(f"{who} has {a} {t}. {other} has {b}. How many more {t} does {who} have?", d, f"{a} – {b}",
               wrong={a + b: "Added the two numbers", **sub_wrong(a, b)},
               figure={"kind": "tape", "names": [who, other], "bars": [[{"label": str(a), "w": a}], [{"label": str(b), "w": b}, {"label": "?", "w": d, "dashed": True}]]})
