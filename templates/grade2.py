"""Grade 2."""
from templates import *
from templates import nb

# ---- Geometry
CORNERS = {"triangle": 3, "square": 4, "rectangle": 4, "trapezoid": 4, "pentagon": 5, "hexagon": 6, "octagon": 8}


def _pick_shape(r, right, others, text):
    """Four labelled flat shapes; `right` is the one to find."""
    shapes = r.sample(others, 3) + [right]
    r.shuffle(shapes)
    letter = "ABCD"[shapes.index(right)]
    wrong = {a: f"Chose the {s}" for a, s in zip("ABCD", shapes) if s != right}
    return ask(text, letter, f"{letter} has {CORNERS[right]} {'corners' if 'corners' in text else 'sides'}", wrong=wrong,
               figure={"kind": "flat", "items": [{"shape": s, "label": a, "turn": r.choice([0, 12, 345])} for s, a in zip(shapes, "ABCD")]})


@template("2.G.A.1", "624d36", "Find the triangle")
def find_triangle(r):
    return _pick_shape(r, "triangle", ["square", "pentagon", "hexagon", "trapezoid"], "Which shape is a triangle?")


@template("2.G.A.1", "d63cce", "Find the quadrilateral")
def find_quadrilateral(r):
    return _pick_shape(r, r.choice(["square", "trapezoid", "rectangle"]), ["triangle", "pentagon", "hexagon", "octagon"], "Which shape is a quadrilateral?")


@template("2.G.A.1", "d7569c", "Find the pentagon")
def find_pentagon(r):
    return _pick_shape(r, "pentagon", ["square", "triangle", "hexagon", "octagon"], "Which shape is a pentagon?")


@template("2.G.A.1", "d2a946", "Find the hexagon")
def find_hexagon(r):
    return _pick_shape(r, "hexagon", ["square", "triangle", "pentagon", "octagon"], "Which shape is a hexagon?")


@template("2.G.A.1", "fe364f", "Find the cube")
def find_cube(r):
    solids = r.sample(["cylinder", "cone", "sphere", "pyramid"], 3) + ["cube"]
    r.shuffle(solids)
    letter = "ABCD"[solids.index("cube")]
    return ask("Which shape is a cube?", letter, "A cube has 6 equal square faces",
               wrong={a: f"Chose the {s}" for a, s in zip("ABCD", solids) if s != "cube"},
               figure={"kind": "solids", "items": [{"solid": s, "label": a} for s, a in zip(solids, "ABCD")]})


@template("2.G.A.1", "6c049f", "Find a shape from its corners or sides")
def shape_by_corners(r):
    s = r.choice(["triangle", "pentagon", "hexagon"])
    return _pick_shape(r, s, [x for x in ("triangle", "square", "pentagon", "hexagon", "octagon") if x != s],
                       f"Which shape has {CORNERS[s]} {r.choice(['corners', 'sides'])}?")


@template("2.G.A.2", "2cd4f5", "Count the squares in a rectangle")
def count_squares(r):
    a, b = r.randint(2, 6), r.randint(2, 5)
    return ask("How many small squares are in the rectangle?", a * b, f"{b} rows of {a}",
               wrong={a + b: "Added the rows and columns", 2 * (a + b) - 4: "Counted only round the edge", 2 * (a + b): "Counted the outside edges"},
               figure={"kind": "tiles", "rects": [[0, 0, a, b]], "grid": True})


@template("2.G.A.3", "75be40", "How many equal parts make a whole")
def parts_whole(r):
    n, w = r.choice([(2, "halves"), (3, "thirds"), (4, "fourths")])
    thing = r.choice(["circle", "rectangle", "pizza", "cake", "ribbon"])
    return ask(f"How many {w} make one whole {thing}?", n, f"{n} {w} make 1 whole", accept=[ONES[n]],
               wrong={1: "Gave the number of wholes", **{m: "Mixed up halves, thirds and fourths" for m in (2, 3, 4) if m != n}})


@template("2.G.A.3", "0b1316", "Equal shares can look different")
def same_share(r):
    # Two named wholes in a picture, each cut a different way: no "first" and
    # "second" to keep track of, and the cuts are there to see. "Half" and
    # "fourth" already say the parts are equal, which leaves room beside the picture.
    (w, cuts), thing = r.choice([("half", ["down", "across", "diagonal"]), ("fourth", ["grid", "strips", "x"])]), \
        r.choice(["cakes", "squares", "cards"])
    a, b = r.sample(KIDS, 2)
    ca, cb = r.sample(cuts, 2)
    bigger = "Thought a different shape means a different size"
    return choose(r, f"Both {thing} are the same size. Whose {w} is bigger?",
                  "Same", {f"{a}'s": bigger, f"{b}'s": bigger},
                  "Equal parts of equal wholes are equal",
                  figure={"kind": "cuts", "items": [{"label": a, "cut": ca}, {"label": b, "cut": cb}]})


# ---- Measurement
@template("2.MD.A.1", "bf50bd", "Choose a measuring tool")
def tool(r):
    thing, right, bad = r.choice([("a pencil", "a ruler", ["a scale", "a clock"]), ("a crayon", "a ruler", ["a measuring cup", "a clock"]),
                                  ("a playground", "a measuring tape", ["a scale", "a measuring cup"]),
                                  ("a room", "a measuring tape", ["a clock", "a scale"]), ("around a tree", "a measuring tape", ["a clock", "a measuring cup"]),
                                  ("a book", "a ruler", ["a scale", "a measuring cup"]), ("a hallway", "a yardstick", ["a scale", "a clock"]),
                                  ("a door", "a yardstick", ["a measuring cup", "a clock"])])
    return choose(r, f"What would you use to find how long {thing} is?" if not thing.startswith("around") else "What would you use to measure around a tree?",
                  right, {b: "Chose a tool that does not measure length" for b in bad}, "")


def _ruler(r, offset):
    n = r.randint(2, 8); s = r.randint(1, 10 - n) if offset else 0
    return ask(f"How many centimeters long is the {r.choice(['strip', 'ribbon', 'stick'])}?", n, f"From {s} to {s + n} is {n}" if s else f"It ends at {n}",
               wrong={s + n: "Read the end without taking off the start", n + 1: "Counted the marks, not the spaces"},
               figure={"kind": "ruler", "unit": "cm", "max": 10, "length": n, "start": s})


@template("2.MD.A.1", "c93f5e", "Read a length on a ruler")
def ruler_read(r):
    return _ruler(r, False)


@template("2.MD.D.9", "33364b", "Measure to the nearest whole unit")
def ruler_offset(r):
    return _ruler(r, True)


@template("2.MD.A.2", "b50924", "Bigger units, smaller number")
def unit_size(r):
    units = r.sample(["inches", "feet", "yards"], 3)
    size = {"inches": 1, "feet": 12, "yards": 36}
    most = r.random() < .5
    right = (min if most else max)(units, key=size.get)
    thing = r.choice(["table", "rug", "shelf", "bench", "hallway"])
    return choose(r, f"You measure the same {thing} three times. Which unit gives the {'biggest' if most else 'smallest'} number?", right,
                  {u: "Chose the middle unit" if u == "feet" else "Thought a bigger unit gives a bigger number" for u in units if u != right}, "The smaller the unit, the more you need")


@template("2.MD.A.2", "2c7136", "Measure the same thing with two units")
def two_units(r):
    k, n = r.choice([2, 3]), r.randint(3, 8)
    return ask(f"A strip is {n} long blocks long. Each long block is as long as {k} short blocks. How many short blocks long is the strip?", n * k,
               " + ".join([str(k)] * n), wrong={n + k: "Added instead of counting groups", n: "Thought the number stays the same"})


@template("2.MD.A.3", "5cfd8c", "Estimate a length")
def estimate_length(r):
    thing, right, bad = r.choice([("a new pencil", "7 inches", ["7 feet", "70 inches"]), ("a door's height", "2 meters", ["2 centimeters", "20 meters"]),
                                  ("a paper clip", "3 centimeters", ["3 meters", "30 centimeters"]), ("a bed", "6 feet", ["6 inches", "60 feet"]),
                                  ("a car", "4 meters", ["4 centimeters", "40 meters"]), ("a spoon", "6 inches", ["6 feet", "60 inches"]),
                                  ("a crayon", "9 centimeters", ["9 meters", "90 centimeters"]), ("a baseball bat", "3 feet", ["3 inches", "30 feet"])])
    return choose(r, f"About how long is {thing}?" if "height" not in thing else "About how tall is a door?", right,
                  {bad[0]: "Right number, wrong unit", bad[1]: "Ten times too long"}, "")


@template("2.MD.A.4", "19ea87", "Measure two strips and compare")
def compare_strips(r):
    a, b = r.sample(range(3, 11), 2)
    hi, lo = max(a, b), min(a, b)
    return ask("How many blocks longer is the longer strip?", hi - lo, f"{hi} – {lo}",
               wrong={hi: "Gave the length of the longer strip", hi + lo: "Added the lengths"},
               figure={"kind": "lengths", "units": True, "items": [{"label": "A", "length": a}, {"label": "B", "length": b}]})


@template("2.MD.A.4", "f81bec", "Say how much longer, with the unit")
def how_much_longer(r):
    u, (p, q) = r.choice(["cm", "inches", "feet"]), r.sample(["ribbon", "rope", "string", "stick"], 2)
    b = r.randint(6, 37); a = r.randint(b + 2, 39)
    return ask(f"A {p} is {a} {u} long. A {q} is {b} {u} long. How much longer is the {p}? Write the unit.", f"{a - b} {u}", f"{a} – {b}",
               unit={"inches": "in", "feet": "ft"}.get(u, u), need_unit=True,
               wrong={f"{a + b} {u}": "Added the lengths", f"{small_from_large(a, b)} {u}": "Took the smaller digit from the larger"})


def _length_story(r, op):
    u, thing = r.choice(["cm", "inches", "feet", "meters"]), r.choice(["ribbon", "rope", "string", "path"])
    if op == "+":
        a = r.randint(15, 69); b = r.randint(12, 99 - a)
        return a, b, a + b, f"A {thing} is {a} {u} long. Another is {b} {u} long. If you lay them in a line, one after the other, how many {u} long are they together?"
    a = r.randint(31, 99); b = r.randint(11, a - 5)
    return a, b, a - b, f"A {thing} is {a} {u} long. {r.choice(KIDS)} {'walks' if thing == 'path' else 'cuts off'} {b} {u} of it. How many {u} are left?"


@template("2.MD.B.5", "0adb13 55fefc", "Length stories that add")
def length_add(r):
    a, b, v, text = _length_story(r, "+")
    return ask(text, v, f"{a} + {b}", wrong=add_wrong(a, b))


@template("2.MD.B.5", "a39e99 55fefc", "Length stories that subtract")
def length_sub(r):
    a, b, v, text = _length_story(r, "–")
    return ask(text, v, f"{a} – {b}", wrong=sub_wrong(a, b))


@template("2.MD.B.5", "39ec1f 206766", "Choose the sum for a length story")
def length_eq_add(r):
    a, b = r.sample(range(11, 49), 2); thing = r.choice(["rope", "train track", "fence", "ribbon"])
    return choose(r, f"A {thing} is {a} feet long. {r.choice(KIDS)} adds {b} more feet. Which finds how long it is now?", f"{a} + {b}",
                  {f"{max(a, b)} – {min(a, b)}": "Subtracted, though it gets longer", f"{a} + {a}": "Used the first number twice"}, "")


@template("2.MD.B.5", "453e6e 206766", "Choose the subtraction for a length story")
def length_eq_sub(r):
    a = r.randint(40, 90); b = r.randint(11, a - 10)
    return choose(r, f"A {a}-inch board is cut. One piece is {b} inches long. Which finds the other piece?", f"{a} – {b} = ?",
                  {f"{a} + {b} = ?": "Added the piece on", f"{b} – ? = {a}": "Took the board from the piece"}, "")


@template("2.MD.B.6", "0119f9", "Read a number line")
def number_line(r):
    top, every = r.choice([(20, 5), (20, 10), (10, 5)])
    v = r.choice([x for x in range(1, top) if x % every])
    return ask("What number is at P?", v, f"Count on from {v // every * every}",
               wrong={v + 1: "Counted one mark too many", v - 1: "Counted the starting mark as 1", v % every: "Counted from the last printed number"},
               figure={"kind": "numberline", "parts": 1, "max": top, "label_every": every, "points": {"P": v}})


def _time_wrong(h, m):
    return {f"{h % 12 + 1}:{m:02d}": "Used the next hour", f"{h}:{m // 5:02d}": "Read the number the long hand points to as minutes"}


@template("2.MD.C.7", "9af7bd", "Tell the time to five minutes")
def clock5(r):
    h, m = r.randint(1, 12), 5 * r.choice([1, 2, 3, 4, 5, 7, 8, 9, 10, 11])
    return ask("What time does the clock show?", f"{h}:{m:02d}", f"The long hand is on {m // 5}: count by fives to {m}",
               wrong=_time_wrong(h, m), figure={"kind": "clock", "hour": h, "minute": m})


DAY = [("in the morning", "a.m.", (6, 11)), ("in the afternoon", "p.m.", (1, 5)), ("in the evening", "p.m.", (6, 9))]


@template("2.MD.C.7", "f25112", "Write a clock's time with a.m. or p.m.")
def clock_ampm(r):
    when, half, (lo, hi) = r.choice(DAY)
    h, m = r.randint(lo, hi), 5 * r.randint(1, 11)
    return ask(f"It is {when}. Write the time with a.m. or p.m.", f"{h}:{m:02d} {half}", f"{when} is {half}",
               wrong={f"{h}:{m:02d} {'p.m.' if half == 'a.m.' else 'a.m.'}": "Mixed up a.m. and p.m.", f"{h}:{m:02d}": "Left off a.m. or p.m."},
               figure={"kind": "clock", "hour": h, "minute": m})


@template("2.MD.C.7", "54e865", "Read a digital time with a.m. or p.m.")
def digital_ampm(r):
    half, h, when, other = r.choice([("a.m.", r.randint(6, 11), "morning", "evening"), ("p.m.", r.randint(1, 4), "afternoon", "morning"), ("p.m.", r.randint(6, 9), "evening", "morning")])
    m = 5 * r.choice([k for k in range(1, 12) if k != h])
    say = lambda x, y, w: f"{x}:{y:02d}, {w}"         # short, to fit beside the clock
    return choose(r, "What time is it?", say(h, m, when), {say(h, m, other): "Mixed up a.m. and p.m.", say(h % 12 + 1, m, when): "Read the wrong hour"}, f"{half} in the {when}",
                  figure={"kind": "digital", "hour": h, "minute": m, "half": half})


@template("2.MD.C.7", "fca56a", "Write a time from words, with a.m. or p.m.")
def words_ampm(r):
    when, half, (lo, hi) = r.choice(DAY)
    h = r.randint(lo, hi)
    say, hh, m = r.choice([(f"quarter past {ONES[h]}", h, 15), (f"half past {ONES[h]}", h, 30), (f"ten minutes past {ONES[h]}", h, 10),
                           (f"twenty minutes past {ONES[h]}", h, 20), (f"five minutes past {ONES[h]}", h, 5)])
    return ask(f"Write this time with numbers, and a.m. or p.m.: {say} {when}.", f"{hh}:{m:02d} {half}", f"{when} is {half}",
               wrong={f"{hh}:{m:02d} {'p.m.' if half == 'a.m.' else 'a.m.'}": "Mixed up a.m. and p.m.", f"{hh}:{m:02d}": "Left off a.m. or p.m."})


@template("2.MD.C.8", "7784a8", "Know what coins are worth")
def coin_value(r):
    coins = sorted(r.sample([25, 10, 5, 1, 25, 10, 5, 1], r.randint(2, 4)), reverse=True)
    v = sum(coins)
    return ask("How many cents are these coins worth?", v, " + ".join(map(str, coins)), accept=[f"{v}¢"],
               wrong={len(coins): "Counted the coins, not their value",
                      sum({10: 5, 5: 10}.get(x, x) for x in coins): "Swapped the values of dimes and nickels"},
               figure={"kind": "coins", "names": True, "coins": coins})


@template("2.MD.C.8", "329aa8", "Add money")
def money_add(r):
    coins = sorted(r.choices([25, 10, 5, 1], k=r.randint(4, 6)), reverse=True)
    while sum(coins) >= 100:
        coins = sorted(r.choices([25, 10, 5, 1], k=5), reverse=True)
    v = sum(coins)
    # Which sign to use is part of the standard, so the question does not say
    return ask("How much money is this?", f"{v}¢", " + ".join(map(str, coins)), unit="¢", need_unit=True,
               accept=[f"${v / 100:.2f}", f"{v} cents"],
               wrong={f"{v - coins[-1]}¢": "Left out a coin", f"{len(coins)}¢": "Counted the coins, not their value"}, figure={"kind": "coins", "coins": coins})


@template("2.MD.C.8", "55158b", "Subtract money")
def money_sub(r):
    who, thing = r.choice(KIDS), r.choice(["a pencil", "a sticker", "an eraser", "a balloon", "an apple"])
    a = r.choice([50, 75, 80, 90, 95]); b = r.randint(12, a - 8)
    return ask(f"{who} has {a}¢ and buys {thing} for {b}¢. How much money is left?", f"{a - b}¢", f"{a} – {b}", unit="¢", need_unit=True,
               accept=[f"${(a - b) / 100:.2f}", f"{a - b} cents"],
               wrong={f"{w}¢": why for w, why in sub_wrong(a, b).items()})


def _bars(r):
    names, cap = r.choice([(["Cat", "Dog", "Fish", "Bird"], "pets"), (["Mon", "Tue", "Wed", "Thu"], "books read"), (["Red", "Blue", "Pink", "Green"], "votes")])
    v = r.sample(range(1, 10), 4)
    return names, v, {"kind": "bars", "data": dict(zip(names, v)), "step": 1, "max": 10, "caption": cap}


# What a bar counts, in words: the chart keeps its short labels, the question says
# "cats" or "on Monday"
PETS = {"Cat": "cats", "Dog": "dogs", "Fish": "fish", "Bird": "birds"}
DAYS = {"Mon": "Monday", "Tue": "Tuesday", "Wed": "Wednesday", "Thu": "Thursday"}


def _bars_ask(fig, kind, i, j=None, total=None):
    cap = fig["caption"]
    if cap == "pets":
        a, b = PETS[i], PETS.get(j)
        if kind == "together": return f"How many {a} and {b} are there altogether?"
        if kind == "more": return f"How many more {a} are there than {b}?"
        return f"There are {total} pets in all. How many pets are not {a}?"
    if cap == "books read":
        a, b = DAYS[i], DAYS.get(j)
        if kind == "together": return f"How many books were read on {a} and {b} altogether?"
        if kind == "more": return f"How many more books were read on {a} than on {b}?"
        return f"{total} books were read in all. How many were not read on {a}?"
    if kind == "together": return f"How many votes did {i} and {j} get altogether?"
    if kind == "more": return f"How many more votes did {i} get than {j}?"
    return f"There were {total} votes in all. How many votes were not for {i}?"


@template("2.MD.D.10", "5ac573", "Put bars together")
def bars_together(r):
    n, v, fig = _bars(r); i, j = r.sample(range(4), 2)
    return ask(_bars_ask(fig, "together", n[i], n[j]), v[i] + v[j], f"{v[i]} + {v[j]}",
               wrong={abs(v[i] - v[j]): "Found the difference", sum(v): "Added all the bars"}, figure=fig)


@template("2.MD.D.10", "d1013e", "Compare two bars")
def bars_compare(r):
    n, v, fig = _bars(r); i, j = r.sample(range(4), 2)
    if v[i] < v[j]:
        i, j = j, i
    return ask(_bars_ask(fig, "more", n[i], n[j]), v[i] - v[j], f"{v[i]} – {v[j]}",
               wrong={v[i] + v[j]: "Added the bars", v[i]: "Gave the taller bar"}, figure=fig)


@template("2.MD.D.10", "51ebaa", "Take bars from a total")
def bars_apart(r):
    n, v, fig = _bars(r); i = r.randrange(4); t = sum(v)
    return ask(_bars_ask(fig, "not", n[i], total=t), t - v[i], f"{t} – {v[i]}",
               wrong={v[i]: "Gave the bar that should be left out", t: "Gave the total"}, figure=fig)


# ---- Place value
@template("2.NBT.7.1", "ec9fbd", "Estimate a sum")
def estimate_sum(r):
    a, b = (10 * r.randint(2, 5) + r.choice([-2, -1, 1, 2]) for _ in range(2))
    v = round(a, -1) + round(b, -1)
    return choose(r, f"About how much is {nb(f'{a} + {b}')}?", v, {v - 30: "Estimated far too low", v + 50: "Estimated far too high"},
                  f"About {round(a, -1)} + {round(b, -1)}")


@template("2.NBT.A.1.a", "e24232", "Ten tens make a hundred")
def ten_tens(r):
    k = r.randint(1, 9)
    if r.random() < .5:
        return ask(f"How many tens are in {k}00?", 10 * k, "100 is 10 tens", wrong={k: "Gave the number of hundreds", 100 * k: "Gave the whole number"})
    return ask(f"What number is {10 * k} tens?", 100 * k, "10 tens make 100", wrong={10 * k: "Gave the number of tens", 1000 * k: "One zero too many"})


@template("2.NBT.A.1.b", "91fb37", "Hundreds in 200, 300, 400 ...")
def hundreds_in(r):
    k = r.randint(2, 9)
    if r.random() < .5:
        return ask(f"How many hundreds are in {k}00?", k, f"{k}00 is {k} hundreds, 0 tens and 0 ones", wrong={100 * k: "Gave the whole number", 10 * k: "Gave the number of tens"})
    return ask(f"What number is {k} hundreds, 0 tens and 0 ones?", 100 * k, f"{k} hundreds", wrong={k: "Gave the number of hundreds", 10 * k: "Left off a zero"})


@template("2.NBT.A.2", "49fe99", "Count past a ten or a hundred")
def count1000(r):
    n = r.choice([r.randint(2, 9) * 100 - 1, r.randint(11, 98) * 10 - 1, 999])
    return ask(f"Count by 1s. What comes next? {nb(f'{n - 2}, {n - 1}, {n}, __')}", n + 1, f"{n} + 1",
               wrong={n - 1: "Counted back", n + 10: "Counted on 10", n + 100: "Counted on 100"})


@template("2.NBT.A.2", "3b089b", "Skip-count")
def skip_count(r):
    s = r.choice([5, 10, 100]); a = s * r.randint(2, 180 if s == 5 else 90 if s == 10 else 6)
    seq = [a + s * k for k in range(4)]
    return ask(f"Count by {s}s. What comes next? {nb(', '.join(map(str, seq[:3])) + ', __')}", seq[3], f"{seq[2]} + {s}",
               wrong={seq[2] + 1: "Counted by ones", seq[2] - s: "Counted back"})


def _hto(r):
    h, t, o = r.randint(1, 9), r.randint(0, 9), r.randint(0, 9)
    if t == 0 and o == 0:
        o = 5
    return 100 * h + 10 * t + o, [x for x in (100 * h, 10 * t, o) if x]


@template("2.NBT.A.3", "10148e", "Expanded form and digits")
def expanded(r):
    n, parts = _hto(r)
    long = "".join(str(p) for p in parts)
    if r.random() < .5:
        return ask(f"Write as one number: {nb(' + '.join(map(str, parts)))}", n, f"{n}", wrong={long: "Wrote the parts side by side"})
    i = r.randrange(len(parts))
    return ask(f"Write the missing number. {nb(f'{n} = ' + ' + '.join('__' if k == i else str(p) for k, p in enumerate(parts)))}", parts[i],
               f"{n} = " + " + ".join(map(str, parts)), wrong={str(parts[i]).rstrip('0'): "Gave the digit, not what it is worth"})


@template("2.NBT.A.3", "be537a", "Write a number from words")
def from_words(r):
    n, parts = _hto(r)
    return ask(f"Write this number with digits: {words(n)}.", n, f"{words(n)} is {n}",
               wrong={f"{parts[0]}{n % 100}": "Wrote the hundreds in full, then the rest", **({f"{n // 100}{n % 10}": "Left out the zero for no tens"} if n // 10 % 10 == 0 else {})})


@template("2.NBT.A.3", "d5c3d2", "Words and expanded form")
def words_expanded(r):
    n, parts = _hto(r)
    while len(parts) < 3:
        n, parts = _hto(r)
    e = " + ".join(map(str, parts))
    h, t, o = n // 100, n // 10 % 10, n % 10
    return choose(r, f"Which is {words(n)}?", e, {f"{h} + {t} + {o}": "Used the digits, not what they are worth",
                                                  f"{100 * h} + {t} + {o}": "Wrote the tens digit as ones"}, "")


def _pair3(r):
    a = r.randint(101, 998)
    b = r.choice([a, a // 100 * 100 + r.randint(0, 99), a // 10 * 10 + r.randint(0, 9), int(str(a)[0] + str(a)[2] + str(a)[1])])
    return a, b


@template("2.NBT.A.4", "24cff8 b404ce", "Compare three-digit numbers")
def compare3(r):
    a, b = _pair3(r)
    s = ">" if a > b else "<" if a < b else "="
    return ask(f"Write &gt;, &lt; or = in the gap. {nb(f'{a} __ {b}')}", s, "Compare hundreds, then tens, then ones", wrong={{">": "<", "<": ">", "=": ">"}[s]: "Sign the wrong way round"})


@template("2.NBT.A.4", "0f972f", "Say which three-digit number is greater")
def greater3(r):
    a, b = _pair3(r)
    while a == b:
        a, b = _pair3(r)
    return ask(f"Write “greater” or “less”. {a} is __ than {b}.", "greater" if a > b else "less", "Compare hundreds, then tens, then ones",
               accept=["more"] if a > b else [], wrong={"less" if a > b else "greater": "Compared the wrong way round"})


@template("2.NBT.B.5", "39d56a", "Add within 100")
def add100(r):
    a = r.randint(13, 79); b = r.randint(11, 99 - a)
    return ask(f"Work out {nb(f'{a} + {b}')}", a + b, f"Tens: {a // 10 * 10 + b // 10 * 10}. Ones: {a % 10 + b % 10}", wrong=add_wrong(a, b))


@template("2.NBT.B.5", "41093b", "Subtract within 100")
def sub100(r):
    a = r.randint(31, 99); b = r.randint(12, a - 4)
    return ask(f"Work out {nb(f'{a} – {b}')}", a - b, f"{b} + {a - b} = {a}", wrong=sub_wrong(a, b))


@template("2.NBT.B.6", "ff4149", "Add several two-digit numbers")
def add_several(r):
    ns = [r.randint(11, 39) for _ in range(r.choice([3, 4]))]
    return ask(f"Work out {nb(' + '.join(map(str, ns)))}", sum(ns), f"Tens: {sum(n // 10 * 10 for n in ns)}. Ones: {sum(n % 10 for n in ns)}",
               wrong={sum(n // 10 * 10 for n in ns) + sum(n % 10 for n in ns) % 10: "Added the ones but did not carry", sum(ns[:-1]): "Left out the last number"})


def _add3(r):
    a = r.randint(125, 699); b = r.randint(111, 999 - a)
    return a, b


@template("2.NBT.B.7", "03fe17 0bbb23", "Add within 1,000")
def add1000(r):
    a, b = _add3(r)
    return ask(f"Work out {nb(f'{a} + {b}')}", a + b, f"Hundreds: {a // 100 * 100 + b // 100 * 100}. Tens: {a // 10 % 10 * 10 + b // 10 % 10 * 10}. Ones: {a % 10 + b % 10}", wrong=add_wrong(a, b))


@template("2.NBT.B.7", "5dfb9a 961d40", "Subtract within 1,000")
def sub1000(r):
    while True:
        a, b = r.randint(301, 999), r.randint(115, 899)
        if a - b > 20 and (a % 10 < b % 10 or a // 10 % 10 < b // 10 % 10):
            break
    return ask(f"Work out {nb(f'{a} – {b}')}", a - b, f"{b} + {a - b} = {a}", wrong=sub_wrong(a, b))


def _mental(r, step, sign):
    n = r.randint(200, 890)
    other = 110 - step
    return ask(f"What is {step} {'more' if sign > 0 else 'less'} than {n}?", n + sign * step, f"Change the {'tens' if step == 10 else 'hundreds'} by 1",
               wrong={n + sign * other: f"Changed by {other} instead of {step}", n - sign * step: "Went the wrong way"})


@template("2.NBT.B.8", "0dccf8", "Ten more than a three-digit number")
def more10(r):
    return _mental(r, 10, 1)


@template("2.NBT.B.8", "3a1db4", "A hundred more")
def more100(r):
    return _mental(r, 100, 1)


@template("2.NBT.B.8", "f7a052", "Ten less than a three-digit number")
def less10(r):
    return _mental(r, 10, -1)


@template("2.NBT.B.8", "2a4d41", "A hundred less")
def less100(r):
    return _mental(r, 100, -1)


# ---- Stories, odd and even, arrays
@template("2.OA.A.1", "c11298", "One-step adding stories")
def one_add(r):
    who, thing = r.choice(KIDS), r.choice(THINGS)
    a = r.randint(14, 69); b = r.randint(12, 98 - a)
    if r.random() < .5:
        return ask(f"{who} had some {thing} and gave away {b}. Now {who} has {a}. How many at the start?", a + b, f"{a} + {b}", wrong={abs(a - b): "Subtracted the two numbers in the story", no_carry(a, b): "Added each column but did not carry"})
    return ask(f"{who} has {a} {thing} and gets {b} more. How many now?", a + b, f"{a} + {b}", wrong=add_wrong(a, b))


@template("2.OA.A.1", "ecfbb8", "One-step subtracting stories")
def one_sub(r):
    who, other = r.sample(KIDS, 2); thing = r.choice(THINGS)
    a = r.randint(35, 98); b = r.randint(12, a - 6)
    t = r.choice([f"{who} has {a} {thing} and gives away {b}. How many are left?", f"{who} has {a} {thing}. {other} has {b}. How many more does {who} have?",
                  f"{who} had {b} {thing} and got some more. Now {who} has {a}. How many more did {who} get?"])
    return ask(t, a - b, f"{a} – {b}", wrong=sub_wrong(a, b))


@template("2.OA.A.1", "38ae28", "Two-step adding stories")
def two_add(r):
    who, thing = r.choice(KIDS), r.choice(THINGS)
    a, b, c = r.randint(12, 40), r.randint(11, 30), r.randint(5, 25)
    return ask(f"{who} has {a} {thing}. {who} gets {b} on Monday and {c} on Tuesday. How many now?", a + b + c, f"{a} + {b} + {c}",
               wrong={a + b: "Stopped after the first step", b + c: "Left out the starting number"})


@template("2.OA.A.1", "a12524", "Two-step subtracting stories")
def two_sub(r):
    who, thing = r.choice(KIDS), r.choice(THINGS)
    b, c = r.randint(8, 25), r.randint(7, 25); a = b + c + r.randint(6, 45)
    return ask(f"{who} has {a} {thing}. {who} gives {b} to a friend and loses {c}. How many are left?", a - b - c, f"{a} – {b} – {c}",
               wrong={a - b: "Stopped after the first step", a - b + c: "Added the second number", b + c: "Gave how many were taken away"})


@template("2.OA.A.1", "f298b8", "Stories that add and subtract")
def two_both(r):
    who, thing = r.choice(KIDS), r.choice(THINGS)
    a, b = r.randint(20, 55), r.randint(12, 40); c = r.randint(8, min(40, a + b - 5))
    return ask(f"{who} has {a} {thing}. {who} gets {b} more, then gives away {c}. How many now?", a + b - c, f"{a} + {b} – {c}",
               wrong={a + b + c: "Added all the numbers", a + b: "Stopped after the first step"})


@template("2.OA.A.1", "9410f0 62f8e4", "Choose the equation: one-step adding")
def eq_one_add(r):
    who, thing = r.choice(KIDS), r.choice(THINGS)
    a, b = r.randint(12, 40), r.randint(11, 40)
    return choose(r, f"{who} had some {thing}, gave away {b} and has {a} left. Which fits?", f"? – {b} = {a}",
                  {f"{b} – ? = {a}": "Put the start and the change the wrong way round", f"? + {b} = {a}": "Added what was given away"}, "")


@template("2.OA.A.1", "219ac1 62f8e4", "Choose the equation: one-step subtracting")
def eq_one_sub(r):
    who, thing = r.choice(KIDS), r.choice(THINGS)
    a, b = r.randint(12, 40), r.randint(11, 40)
    return choose(r, f"{who} had {a} {thing}, got some more and now has {a + b}. Which fits?", f"{a} + ? = {a + b}",
                  {f"{a} + {a + b} = ?": "Added the two numbers in the story", f"{a} – ? = {a + b}": "Took away, though there are more"}, "")


@template("2.OA.A.1", "85d030 62f8e4", "Choose the equation: two-step adding")
def eq_two_add(r):
    who, thing = r.choice(KIDS), r.choice(THINGS)
    a, b, c = r.sample(range(8, 35), 3)
    return choose(r, f"{who} has {a} {thing}, buys {b} and finds {c}. Which shows how many now?", f"{a} + {b} + {c} = ?",
                  {f"{a} + {b} – {c} = ?": "Took away what was found", f"{b} + {c} = ?": "Left out the starting number"}, "")


@template("2.OA.A.1", "d57ecf 62f8e4", "Choose the equation: two-step subtracting")
def eq_two_sub(r):
    who, thing = r.choice(KIDS), r.choice(THINGS)
    b, c = r.sample(range(6, 25), 2); a = b + c + r.randint(5, 40)
    return choose(r, f"{who} has {a} {thing}, gives away {b} and loses {c}. Which shows how many now?", f"{a} – {b} – {c} = ?",
                  {f"{a} – {b} + {c} = ?": "Added what was lost", f"{a} + {b} + {c} = ?": "Added everything"}, "")


@template("2.OA.B.2", "f2c9aa 8cecfb", "Know your sums to 20")
def fact_add(r):
    a, b = r.randint(3, 9), r.randint(4, 9)
    return ask(f"Work out {nb(f'{a} + {b}')}", a + b, f"{a} + {b} = {a + b}", wrong={a + b - 1: "One too few: counted the first number as 1", a + b + 1: "One too many"})


@template("2.OA.B.2", "7ded9e", "Subtract within 20")
def fact_sub(r):
    a = r.randint(11, 18); b = r.randint(a - 9, 9)
    return ask(f"Work out {nb(f'{a} – {b}')}", a - b, f"{b} + {a - b} = {a}", wrong={a - b + 1: "Counted the starting number as 1", 10 + b - a % 10: "Took the smaller ones digit from the larger"})


@template("2.OA.C.3", "85cc2d 4d7979", "Odd or even")
def odd_even(r):
    n = r.randint(5, 20)
    return ask("Is the number of dots odd or even?", "even" if n % 2 == 0 else "odd", f"{n}: " + ("the dots make pairs" if n % 2 == 0 else "one is left over"),
               wrong={"odd" if n % 2 == 0 else "even": "Miscounted, or mixed up odd and even"}, figure={"kind": "objects", "groups": [{"n": n, "shape": "circle", "arrange": "scatter"}]})


@template("2.OA.C.3", "2a88d4", "An even number as a double")
def double(r):
    n = r.randint(3, 10)
    return ask(f"Write {2 * n} as a sum of two equal numbers.", f"{n} + {n}", f"{n} + {n} = {2 * n}", accept=forms(f"{n} + {n} = {2 * n}"),
               wrong={f"{n - 1} + {n + 1}": "The two numbers are not equal", n: "Gave only the number"})


@template("2.OA.C.4", "4de8aa", "Count an array")
def array_total(r):
    a, b = r.randint(2, 5), r.randint(2, 5)
    return ask("How many dots are there in all?", a * b, " + ".join([str(a)] * b), wrong={a + b: "Added the rows and columns", a * b - a: "Left out a row"},
               figure={"kind": "objects", "groups": [{"n": a * b, "shape": "circle", "arrange": "array", "cols": a}]})


@template("2.OA.C.4", "abdead", "Choose the sum for an array")
def array_sum(r):
    b = r.randint(2, 3); a = r.choice([x for x in range(2, 6) if x != b])       # a longer sum does not fit beside the picture
    e = lambda x, n: " + ".join([str(x)] * n)
    return choose(r, "Which sum adds up the rows?", e(a, b), {f"{a} + {b}": "Added one row and one column", e(a, b + 1): "Added one row too many"}, f"{b} rows of {a}",
                  figure={"kind": "objects", "groups": [{"n": a * b, "shape": "circle", "arrange": "array", "cols": a}]})


# ---- Kinds of question from Illustrative Mathematics and Eureka Math (written here)
@template("2.OA.A.1", "c11298", "A tape diagram with a missing part")
def tape_part(r):
    who, other = r.sample(KIDS, 2); t = r.choice(THINGS)
    a, b = r.randint(12, 45), r.randint(12, 45)
    return ask(f"{who} and {other} have {a + b} {t} in all. {who} has {a}. How many {t} does {other} have?", b, f"{a + b} – {a}",
               wrong={a + b + a: "Added the two numbers", a: "Gave the part that is shown"},
               figure={"kind": "tape", "bars": [[{"label": str(a), "w": a}, {"label": "?", "w": b, "dashed": True}]], "total": str(a + b)})


@template("2.OA.A.1", "ecfbb8", "A tape diagram that compares")
def tape_compare(r):
    who, other = r.sample([k for k in KIDS if len(k) <= 4], 2); t = r.choice(THINGS)
    b, d = r.randint(10, 40), r.randint(5, 30); a = b + d
    return ask(f"{who} has {a} {t}. {other} has {b}. How many more {t} does {who} have?", d, f"{a} – {b}",
               wrong={a + b: "Added the two numbers", a: "Gave the bigger number", b: "Gave the smaller number"},
               figure={"kind": "tape", "names": [who, other], "bars": [[{"label": str(a), "w": a}], [{"label": str(b), "w": b}, {"label": "?", "w": d, "dashed": True}]]})


@template("2.NBT.B.7", "03fe17", "True or false: hundreds, tens and ones")
def tf_place(r):
    h, t, o = r.randint(1, 9), r.randint(1, 9), r.randint(1, 9)
    while o == t:
        o = r.randint(1, 9)
    true = r.random() < .5
    n = 100 * h + 10 * t + o if true else 100 * h + 10 * o + t
    return true_false(f"{h}00 + {t}0 + {o} = {n}", true, f"{h} hundreds, {t} tens and {o} ones is {100 * h + 10 * t + o}",
                      "Did not check which digit is the tens" if not true else "Did not see the parts make the number")


# ---- More kinds of question for grade 2. Each is filed
# under the Learning Commons part it tests, whatever grade that part belongs to.
@template("1.MD.C.4", "41a594 90e477 6cda6e", "Read a line plot of lengths")
def read_line_plot(r):
    noun, label, unit, tall = r.choice([("child", "Height (inches)", "inches", " tall"), ("ribbon", "Length (inches)", "inches", " long"),
                                        ("pencil", "Length (cm)", "cm", " long"), ("leaf", "Length (cm)", "cm", " long")])
    lo = r.choice([40, 41, 42]) if noun == "child" else r.randint(2, 6)
    hi = lo + r.randint(6, 9)
    vals = []
    for v in range(lo, hi + 1):
        vals += [v] * r.choice([0, 0, 1, 1, 2, 3, 4])
    if len(set(vals)) < 3:
        vals += [lo + 1, lo + 1, hi - 1]
    count = {v: vals.count(v) for v in set(vals)}
    fig = {"kind": "dotplots", "data": {label: sorted(vals)}, "min": lo, "max": hi, "step": 1}
    each = f"Each dot is one {noun}."
    k = r.randrange(3)
    a, b = sorted(count, key=lambda v: -count[v])[:2]
    if k == 0:
        v = r.choice([v for v in count if count[v] > 1] or list(count))
        return ask(f"{each} How many are {v} {unit}{tall}?", count[v], f"Count the dots above {v}",
                   wrong={count.get(v + 1, 0): "Counted the dots one place over"}, figure=fig)
    if k == 1 and count[a] != count[b]:
        return ask(f"{each} How many more are {a} {unit} than {b} {unit}?", count[a] - count[b], f"{count[a]} – {count[b]}",
                   wrong={count[a]: f"Gave how many are {a} {unit}", count[a] + count[b]: "Added instead of finding the difference"}, figure=fig)
    return ask(f"{each} How many were measured in all?", len(vals), "Count every dot", wrong={len(count): "Counted the lengths, not the dots"}, figure=fig)


_UNITS = {"customary": ["inches", "feet", "yards", "miles"], "metric": ["centimeters", "meters", "kilometers"]}
_THINGS = [("a pencil", "inches", "customary"), ("a dog", "feet", "customary"), ("a soccer field", "yards", "customary"),
           ("the way from one town to another", "miles", "customary"), ("a crayon", "centimeters", "metric"),
           ("a classroom", "meters", "metric"), ("the way from one city to another", "kilometers", "metric"), ("a book", "inches", "customary")]


@template("2.MD.A.3", "5cfd8c", "Choose the best unit")
def best_unit(r):
    thing, right, system = r.choice(_THINGS)
    others = [u for u in _UNITS[system] if u != right]
    others = r.sample(others, min(2, len(others)))
    return choose(r, f"Which unit is best for measuring the length of {thing}?", right,
                  {o: "Chose a unit that is too small" if _UNITS[system].index(o) < _UNITS[system].index(right) else "Chose a unit that is too big" for o in others}, "")


@template("4.MD.A.1", "c1f00f 07e8b8", "Which measurement is shorter")
def shorter_measure(r):
    system = r.choice(["customary", "metric"])
    small, large = sorted(r.sample(range(len(_UNITS[system])), 2))
    n = r.randint(1, 20)
    a, b = f"{n} {_UNITS[system][small]}", f"{n} {_UNITS[system][large]}"
    longer = r.random() < .5
    right = b if longer else a
    return choose(r, f"Which is {'longer' if longer else 'shorter'}?", right, {b if not longer else a: "Mixed up the sizes of the units"}, "")


_SOLID_NAME = {"cube": "cube", "box": "rectangular prism", "cylinder": "cylinder", "cone": "cone", "sphere": "sphere", "pyramid": "square pyramid"}
_SOLID_FACES = {"cylinder": "has two circular faces", "cone": "has one circular face", "sphere": "has no faces", "cube": "has 6 equal square faces",
                "pyramid": "has 4 triangular faces and 1 square face"}


@template("K.G.B.4", "7ea56e", "Faces of solid shapes")
def solid_faces(r):
    if r.random() < .3:
        solid = r.choice(["cube", "box", "pyramid"])
        n = {"cube": 6, "box": 6, "pyramid": 5}[solid]
        return ask(f"How many faces does this {_SOLID_NAME[solid]} have?", n, "Count the hidden faces too", wrong={3: "Counted only the faces you can see", n - 1: "Missed a face"},
                   figure={"kind": "solids", "items": [{"solid": solid}]})
    want = r.choice(list(_SOLID_FACES))
    items = [want] + r.sample([x for x in _SOLID_FACES if x != want], 3)
    r.shuffle(items)
    letter = "ABCD"[items.index(want)]
    return ask(f"Which solid {_SOLID_FACES[want]}? Write its letter.", letter, f"The {_SOLID_NAME[want]}",
               wrong={a: f"Chose the {_SOLID_NAME[x]}" for a, x in zip("ABCD", items) if x != want},
               figure={"kind": "solids", "items": [{"solid": x, "label": a} for a, x in zip("ABCD", items)]})


@template("K.G.A.2", "813238", "Name a solid shape")
def solid_named(r):
    items = r.sample(list(_SOLID_NAME), 4)
    want = r.choice(items)
    letter = "ABCD"[items.index(want)]
    return ask(f"Which shape is the {_SOLID_NAME[want]}? Write its letter.", letter, "",
               wrong={a: f"Chose the {_SOLID_NAME[x]}" for a, x in zip("ABCD", items) if x != want},
               figure={"kind": "solids", "items": [{"solid": x, "label": a} for a, x in zip("ABCD", items)]})


_PART_WORD = {2: "one half", 3: "one third", 4: "one fourth"}


@template("3.NF.A.1", "188fe9", "Name the shaded part in words")
def shaded_words(r):
    b = r.choice([2, 3, 4])
    word = _PART_WORD[b]
    accept = [word, word.replace(" ", "-"), "a " + word.split()[1], f"1/{b}"] + (["one quarter", "a quarter"] if b == 4 else [])
    return ask("The parts are equal. What part of the whole is shaded? Write it in words.", word, f"1 of {b} equal parts",
               accept=accept, wrong={**({f"one {_PART_WORD[b - 1].split()[1]}": "Compared the shaded part with the white parts"} if b > 2 else {}), str(b): "Counted the parts"},
               figure={"kind": "fractions", "shape": r.choice(["bar", "circle"]), "models": [{"parts": b, "shaded": 1}]})


@template("2.G.A.3", "75be40", "Equal parts in a whole")
def equal_parts(r):
    b = r.choice([2, 3, 4])
    name = {2: "halves", 3: "thirds", 4: "fourths"}[b]
    return ask(f"The shape is cut into equal parts. How many {name} make the whole shape?", b, f"There are {b} equal parts",
               wrong={1: "Counted only the shaded part", b - 1: "Counted only the white parts"},
               figure={"kind": "fractions", "shape": r.choice(["bar", "circle"]), "models": [{"parts": b, "shaded": 1}]})


@template("2.NBT.B.7", "03fe17 5dfb9a", "Check an addition with a subtraction")
def check_addition(r):
    a, b = r.randint(105, 499), r.randint(105, 399)
    if r.random() < .5:
        return ask(f"{a} + {b} = {a + b}. Check it: {a + b} – {b} = __", a, "Taking away what was added gives back the first number",
                   wrong={a + 2 * b: "Added instead of taking away", b: "Gave the number taken away"})
    return choose(r, f"Which one checks {a} + {b} = {a + b}?", nb(f"{a + b} – {b}"),
                  {nb(f"{a + b} + {b}"): "Added again instead of taking away", nb(f"{a} – {b}"): "Took away from the wrong number"}, "")


# Reading an addition or subtraction shown as jumps on a number line. Learning Commons only
# has drawing them (2.MD.B.6, not on a sheet), so this is filed under adding and
# subtracting within 100 using strategies.
def _jumps(r, add):
    """Jumps of 10 on a 50-wide stretch of the line, marked in fives: start, end, and the picture."""
    n, size = r.choice([2, 3, 3, 4]), 10
    low = 10 * r.randint(0, 5)                      # the line runs from low to low + 50
    if add:
        start = low + 5 * r.randint(0, (50 - n * size) // 5)
    else:
        start = low + 5 * r.randint((n * size) // 5, 10)
    sign = 1 if add else -1
    end = start + sign * n * size
    hops = [(start + sign * k * size, start + sign * (k + 1) * size) for k in range(n)]
    fig = {"kind": "numberline", "parts": 1, "tick": 5, "min": low, "max": low + 50, "label_every": 10,
           "points": {"": (start - low) // 5}, "jumps": [((a - low) // 5, (b - low) // 5, f"{'+' if add else '–'}{size}") for a, b in hops]}
    return start, end, n, size, fig


@template("2.NBT.B.5", "39d56a", "Read an addition on a number line")
def jumps_add(r):
    start, end, n, size, fig = _jumps(r, True)
    return ask(f"Start at the dot, {start}. Follow the jumps. What number do they end on?", end, f"{start} + {n * size}",
               wrong={start + size: "Counted only one jump", start + n: "Counted each jump as 1"}, figure=fig)


@template("2.NBT.B.5", "41093b", "Read a subtraction on a number line")
def jumps_sub(r):
    start, end, n, size, fig = _jumps(r, False)
    return ask(f"Start at the dot, {start}. Follow the jumps back. What number do they end on?", end, f"{start} – {n * size}",
               wrong={start + n * size: "Jumped forward instead of back", start - size: "Counted only one jump"}, figure=fig)


@template("1.MD.C.4", "41a594 90e477 2ee06e", "Read a picture graph")
def picture_graph(r):
    names = r.sample([("star", "stars"), ("square", "squares"), ("circle", "circles"), ("triangle", "triangles")], 3)
    while True:
        ns = [r.randint(2, 9) for _ in names]
        if len(set(ns)) == 3:
            break
    fig = {"kind": "objects", "groups": [{"n": n, "shape": s, "arrange": "line"} for (s, _), n in zip(names, ns)]}
    intro = "Each picture is one shape seen in a room."
    k = r.randrange(3)
    if k == 0:
        i, j = sorted(r.sample(range(3), 2), key=lambda x: -ns[x])
        return ask(f"{intro} How many more {names[i][1]} than {names[j][1]}?", ns[i] - ns[j], f"{ns[i]} – {ns[j]}",
                   wrong={ns[i]: f"Gave how many {names[i][1]}", ns[i] + ns[j]: "Added instead of finding the difference"}, figure=fig)
    most = r.random() < .5
    i = ns.index(max(ns) if most else min(ns))
    if k == 1:
        other = names[ns.index(min(ns) if most else max(ns))][1]
        return ask(f"{intro} Which shape was seen the {'most' if most else 'least'}? Write its name.", names[i][1], f"{ns[i]} {names[i][1]}",
                   accept=[names[i][0]], wrong={other: "Read the graph the wrong way"}, figure=fig)
    i = r.randrange(3)
    return ask(f"{intro} How many {names[i][1]} were seen?", ns[i], "Count the pictures in that row",
               wrong={ns[i] - 1: "Missed one", ns[i] + 1: "Counted one twice"}, figure=fig)


# ---- Exchanging coins, and which coins make an amount
_COIN = {1: ("penny", "pennies"), 5: ("nickel", "nickels"), 10: ("dime", "dimes"), 25: ("quarter", "quarters")}


@template("2.MD.C.8", "7784a8", "Exchange a coin for smaller coins")
def coin_exchange(r):
    big, small = r.choice([(10, 1), (10, 5), (25, 5), (25, 1), (5, 1)])
    k = r.choice([1, 1, 2]) if big != 25 or small != 1 else 1
    n = k * big // small
    many = f"{k} {_COIN[big][1] if k > 1 else _COIN[big][0]}"
    return ask(f"{many.capitalize()} {'are' if k > 1 else 'is'} worth the same as how many {_COIN[small][1]}?", n,
               f"{k * big}¢ ÷ {small}¢", wrong={k * big: "Gave the cents, not the number of coins"} if small != 1 else {})


def _coins_text(coins):
    parts = []
    for c in (25, 10, 5, 1):
        k = coins.count(c)
        if k:
            parts.append(f"{k} {_COIN[c][1] if k > 1 else _COIN[c][0]}")
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


@template("2.MD.C.8", "7784a8", "Which coins make the amount")
def coins_make(r):
    while True:
        coins = sorted(r.choices([25, 10, 5, 1], k=r.randint(2, 4)), reverse=True)
        total = sum(coins)
        if 10 <= total <= 75 and len(set(coins)) >= 2:
            break
    # Wrong sets: a dime read as a nickel, and one coin too many
    swap = [5 if c == 10 else 10 if c == 5 else c for c in coins]
    extra = sorted(coins + [r.choice([1, 5, 10])], reverse=True)
    others = {}
    for w, why in ((swap, "Mixed up the values of dimes and nickels"), (extra, "Did not check the total")):
        if sum(w) != total and _coins_text(w) not in others and _coins_text(w) != _coins_text(coins):
            others[_coins_text(w)] = why
    return choose(r, f"Which coins make {total}¢?", _coins_text(coins), others, " + ".join(map(str, coins)) + f" = {total}")



# ---- Dollar bills, and comparing two amounts of money
_BILL = {1: "$1 bill", 5: "$5 bill", 10: "$10 bill", 20: "$20 bill"}


def _bills_text(bills):
    parts = []
    for b in (20, 10, 5, 1):
        k = bills.count(b)
        if k:
            parts.append(f"a {_BILL[b]}" if k == 1 else f"{['two', 'three', 'four'][k - 2]} {_BILL[b]}s")
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def _some_bills(r, top):
    while True:
        bills = sorted(r.choices([20, 10, 5, 1], k=r.randint(2, 4)), reverse=True)
        if len(set(bills)) >= 2 and sum(bills) <= top:
            return bills


@template("2.MD.C.8", "329aa8", "Add dollar bills")
def bills_add(r):
    who = r.choice(KIDS); bills = _some_bills(r, 60); v = sum(bills)
    return ask(f"{who} has {_bills_text(bills)}. How much money is that?", f"${v}", " + ".join(f"${b}" for b in bills), unit="$", need_unit=True,
               accept=[f"{v} dollars", f"${v}.00"],
               wrong={f"${len(bills)}": "Counted the bills, not their value", f"${v - bills[-1]}": "Left out a bill"})


@template("2.MD.C.8", "55158b", "How much more money")
def money_more(r):
    who, other = r.sample(KIDS, 2)
    if r.random() < .5:
        a, b = sorted(r.sample([_some_bills(r, 60) for _ in range(4)], 2), key=sum, reverse=True)
        if sum(a) == sum(b):
            a = a + [1]
        sa, sb, unit, ta, tb = sum(a), sum(b), "$", _bills_text(a), _bills_text(b)
        fmt = lambda v: f"${v}"
        accept = [f"{sa - sb} dollars"]
    else:
        def coins():
            while True:
                cs = sorted(r.choices([25, 10, 5, 1], k=r.randint(2, 4)), reverse=True)
                if len(set(cs)) >= 2 and sum(cs) < 100:
                    return cs
        a, b = sorted((coins(), coins()), key=sum, reverse=True)
        if sum(a) == sum(b):
            a = sorted(a + [5], reverse=True)
        sa, sb, unit, ta, tb = sum(a), sum(b), "¢", _coins_text(a), _coins_text(b)
        fmt = lambda v: f"{v}¢"
        accept = [f"{sa - sb} cents", f"${(sa - sb) / 100:.2f}"]
    return ask(f"{who} has {ta}. {other} has {tb}. How much more money does {who} have?", fmt(sa - sb), f"{fmt(sa)} – {fmt(sb)}",
               unit=unit, need_unit=True, accept=accept,
               wrong={fmt(sa): f"Gave how much {who} has", fmt(sa + sb): "Added the two amounts"})
