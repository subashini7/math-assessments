"""Grade 4. One idea to a question, and few words."""
import math
from decimal import Decimal as D
from fractions import Fraction as F

import pictures
from templates import *
from templates import nb
from templates.grade3 import _sign, over_wrong, times_wrong
from templates.grade6 import big, equations, listed, ordered, pick_letters

dec, frac, mixed = lib.dec, lib.frac, lib.mixed
BOTTOMS = [2, 3, 4, 5, 6, 8, 10, 12]


def an(n):
    return f"an {n}" if str(n)[0] == "8" or n in (11, 18) else f"a {n}"


def which(r, stem, good, bad, work, wrong, figure=None):
    """Find every right one. `wrong` says what choosing only the others suggests."""
    o = [(x, 1) for x in good] + [(x, 0) for x in bad]; r.shuffle(o)
    n = len(o); yes = pick_letters([a for a, x in zip("ABCD", o) if x[1]], n); no = pick_letters([a for a, x in zip("ABCD", o) if not x[1]], n)
    return ask(f"{stem} Write all the letters. {listed([x[0] for x in o])}", yes, work, wrong={no: wrong, "ABCD"[:n]: "Chose all of them"}, figure=figure)


# ---- Lines, angles and shapes
def _spin(pts, deg):
    t = math.radians(deg)
    return [(x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)) for x, y in pts]


@template("4.G.A.1", "1f95ef", "Lines, rays and segments")
def line_kinds(r):
    kinds = r.sample(["line", "ray", "segment"], 3); t = r.choice([0, 12, -12]); items = [{"type": k, "from": _spin([(0, -.45 * i)], t)[0], "to": _spin([(1.6, -.45 * i)], t)[0], "label": a} for i, (k, a) in enumerate(zip(kinds, "ABC"))]
    if r.random() < .5:
        items = [{**it, "from": it["to"], "to": it["from"]} if it["type"] == "ray" else it for it in items]
    q, want, bad = r.choice([("Which one goes on forever in both directions?", "line", "ray"), ("Which one goes on forever in only one direction?", "ray", "line"), ("Which one has two ends?", "segment", "line")])
    at = dict(zip(kinds, "ABC"))
    return ask(q, at[want], "An arrow means it goes on; a dot is an end", wrong={at[k]: "Mixed up arrows and ends" for k in at if k != want}, figure=pictures.lines_figure(items))


# A trapezoid with a square end, another trapezoid, and a parallelogram: (corners, sides that are parallel)
PARALLEL = [([(0, 0), (7, 0), (4.5, 3.5), (0, 3.5)], [(0, 2)]), ([(0, 0), (7, 0), (6, 3.5), (2, 3.5)], [(0, 2)]), ([(0, 0), (6, 0), (7.6, 3.5), (1.6, 3.5)], [(0, 2), (1, 3)])]


@template("4.G.A.1", "3a80ee", "Parallel sides")
def parallel_side(r):
    pts, pairs = r.choice(PARALLEL); k, j = r.sample(r.choice(pairs), 2); names = r.sample("PQRS", 4); t = r.choice([0, 25, 90, 180])
    return ask(f"Which side is parallel to side {names[k]}?", names[j], "They stay the same distance apart", wrong={names[(k + 1) % 4]: "That side meets it", names[(k - 1) % 4]: "That side meets it"}, figure=pictures.polygon(_spin(pts, t), sides=names))


@template("4.G.A.1", "ba8dce", "Perpendicular sides")
def perp_side(r):
    a, h = r.choice([5, 6, 7]), r.choice([3, 4]); t = r.choice([0, 25, 90, 180, 205])
    if r.random() < .5:
        pts, k, j = [(0, 0), (a, 0), (0, h)], 0, 2
        k, j = r.choice([(k, j), (j, k)])
    else:
        pts, k, j = [(0, 0), (a, 0), (a - 2.5, h), (0, h)], r.choice([0, 2]), 3
    n = len(pts); names = r.sample("PQRS", n)
    return ask(f"Which side is perpendicular to side {names[k]}?", names[j], "They meet at a right angle", wrong={x: "Those two do not make a right angle" for i, x in enumerate(names) if i not in (k, j)}, figure=pictures.polygon(_spin(pts, t), sides=names, right=[0] if n == 3 else [0, 3]))


ANGLED = [([(0, 0), (6, 0), (4.4, 3), (1.6, 3)], 2, 2, 0), ([(0, 0), (5, 0), (6.8, 3), (1.8, 3)], 2, 2, 0), ([(0, 0), (6, 0), (3.5, 3.2), (0, 3.2)], 1, 1, 2), ([(0, 0), (6, 0), (2, 1.7)], 2, 1, 0), ([(0, 0), (5, 0), (2.4, 4)], 3, 0, 0), ([(0, 0), (5, 0), (0, 3.5)], 2, 0, 1),
          ([(0, 0), (4, 0), (4, 2.6), (2, 3.8), (0, 2.6)], 0, 3, 2)]


@template("4.G.A.1", "c69a41", "Right, acute and obtuse angles")
def angle_kinds(r):
    pts, ac, ob, ri = r.choice(ANGLED); n = len(pts); t = r.choice([0, 20, 90, 180, 200]); kind, v, why = r.choice([("acute", ac, "smaller"), ("obtuse", ob, "greater")] + ([("right", ri, "")] if ri else []))
    ends = [i for i in range(n) if ri and abs(_corner(pts, i) - 90) < .01]
    return ask(f"How many {kind} angles are inside this shape?", v, f"{'Exactly' if kind == 'right' else why.capitalize() + ' than'} a square corner", wrong={ob if kind == "acute" else ac: "Mixed up acute and obtuse" if kind != "right" else "Counted the wrong kind", n: "Counted every angle"}, figure=pictures.polygon(_spin(pts, t), right=ends))


def _corner(pts, i):
    a, b, z = pts[i], pts[(i + 1) % len(pts)], pts[i - 1]; w = lambda p: math.degrees(math.atan2(p[1] - a[1], p[0] - a[0]))
    return (w(z) - w(b)) % 360


def _flat(r, stem, good, bad, work, why):
    """Pick shapes from a picture."""
    g = r.sample(good, r.choice([1, 2, 2])); s = g + r.sample(bad, 4 - len(g)); r.shuffle(s); at = dict(zip(s, "ABCD"))
    yes = pick_letters([at[x] for x in g])
    return ask(f"{stem} Write all the letters.", yes, work, wrong={pick_letters([at[x] for x in s if x not in g]): why, "ABCD": "Chose every shape", **({at[x]: "Found only one of them" for x in g} if len(g) > 1 else {})}, figure={"kind": "flat", "items": [{"shape": x, "label": a} for x, a in at.items()]})


@template("4.G.A.2", "ec7e77", "Sort shapes by their angles")
def by_angles(r):
    if r.random() < .5:
        return _flat(r, "Which shapes have a right angle?", ["square", "rectangle", "right triangle"], ["triangle", "parallelogram", "trapezoid", "pentagon", "hexagon"], "A right angle is a square corner", "Chose the ones with no square corner")
    return _flat(r, "Which shapes have an obtuse angle?", ["parallelogram", "trapezoid", "pentagon", "hexagon", "octagon"], ["triangle", "square", "rectangle", "right triangle"], "Obtuse is greater than a square corner", "Chose the ones with no obtuse angle")


@template("4.G.A.2", "10bc56", "Sort shapes by parallel or perpendicular sides")
def by_lines(r):
    if r.random() < .5:
        return _flat(r, "Which shapes have parallel sides?", ["parallelogram", "trapezoid", "rectangle", "square", "hexagon"], ["triangle", "right triangle", "pentagon", "circle"], "Parallel sides never meet", "Chose the ones with no parallel sides")
    return _flat(r, "Which shapes have perpendicular sides?", ["rectangle", "square", "right triangle"], ["triangle", "parallelogram", "trapezoid", "pentagon", "circle"], "Perpendicular sides make a right angle", "Chose the ones with no right angle")


@template("4.G.A.2", "db42dc", "Find the right triangles")
def right_triangles(r):
    def tri(kind):
        # Built from its angles, so a corner that is not square is far from it
        # (under 65° or over 115°): the right triangles can be told by eye
        if kind == "right":
            x = r.uniform(30, 60); angles = [90, x, 90 - x]
        elif kind == "acute":
            a = r.uniform(52, 64); b = r.uniform(max(52, 116 - a), min(64, 128 - a)); angles = [a, b, 180 - a - b]
        else:
            big = r.choice([120, 135]); x = r.uniform(25, 180 - big - 25); angles = [big, x, 180 - big - x]
        r.shuffle(angles)
        al, be, ga = (math.radians(t) for t in angles)
        ac = math.sin(be) / math.sin(ga)
        p = _spin([(0, 0), (1, 0), (ac * math.cos(al), ac * math.sin(al))], r.choice([0, 35, 60, 110, 160, 200, 250, 300]))
        x0, y0 = min(x for x, _ in p), min(y for _, y in p); m = max(max(x for x, _ in p) - x0, max(y for _, y in p) - y0)
        return [(round((x - x0) / m, 3), round((y - y0) / m, 3)) for x, y in p]
    k = r.choice([1, 2, 2]); kinds = ["right"] * k + ["obtuse" if i % 2 else "acute" for i in range(4 - k)]; r.shuffle(kinds)
    L = [{"label": a, "pts": tri(kind)} for a, kind in zip("ABCD", kinds)]
    good = pick_letters([a for a, d in zip("ABCD", kinds) if d == "right"])
    return ask("Which are right triangles? Write all the letters.", good, "One square corner, whichever way it is turned", wrong={pick_letters([a for a, d in zip('ABCD', kinds) if d != "right"]): "Chose the ones with no square corner", "ABCD": "Chose every triangle", **({x: "Found only one of them" for x in good.split(", ")} if k > 1 else {})}, figure={"kind": "shapes", "shapes": L})


@template("4.G.A.3", "a0205d", "Lines of symmetry")
def symmetry(r):
    if r.random() < .4:
        s = r.choice(["square", "rectangle", "triangle", "rhombus", "trapezoid", "pentagon", "hexagon", "parallelogram"]); n = pictures.SYMMETRY[s]; k = len(pictures.FLAT[s])
        return ask("How many lines of symmetry does this shape have?", n, "Each fold must make the two halves match", wrong={k: "Counted the sides", 2 * n: "Counted each line twice", 4 if s == "rectangle" else 2 if s == "parallelogram" else 1: "Counted a fold where the halves do not match" if s in ("rectangle", "parallelogram") else "Found only one"}, figure={"kind": "flat", "items": [{"shape": s}]})
    s, turns = r.choice([("square", [0, 45, 90, 135, 20, 65]), ("rectangle", [0, 90, 28, 152]), ("rhombus", [0, 90, 45, 135]), ("parallelogram", [0, 90, 35]), ("trapezoid", [90, 0, 40]), ("triangle", [90, 30, 150, 0, 60]), ("hexagon", [0, 30, 60, 90, 15, 105]), ("pentagon", [90, 18, 0, 45])])
    good = [t for t in turns if pictures.is_symmetry_line(s, t)]; bad = [t for t in turns if t not in good]
    if not good:
        return symmetry(r)
    t = r.sample(good, min(len(good), r.choice([1, 2]))); t += r.sample(bad, min(len(bad), 3 - len(t))); t.sort(); g = [a for a, x in zip("ABC", t) if x in good]
    return ask("Which dashed lines are lines of symmetry? Write all the letters.", pick_letters(g), "Fold on the line: the two halves must match", wrong={pick_letters([a for a in "ABC"[:len(t)] if a not in g]): "Chose a line where the halves do not match", "ABC"[:len(t)]: "Chose every line"}, figure=pictures.symmetry_figure(s, [{"turn": x, "label": a} for x, a in zip(t, "ABC")]))


# ---- Units of measurement
def _sizes(r, units, things):
    """Which is the most, with the same number of each unit; or the unit that fits a thing."""
    if r.random() < .5:
        n = r.randint(2, 12); u = r.sample(units, 3); s = sorted(u, key=units.index); most = r.random() < .6; word = things[0][0 if most else 1]
        return choose(r, f"Which is {word}?", f"{n} {s[-1 if most else 0]}", {f"{n} {s[0 if most else -1]}": "Mixed up the largest and smallest unit", f"{n} {s[1]}": "Did not know how big each unit is"}, f"Same number, so the {'larger' if most else 'smaller'} unit")
    t, right = r.choice(things[1:]); bad = r.sample([u for u in units if u != right], 2)
    return choose(r, t, right, {b: "That unit is much too small" if units.index(b) < units.index(right) else "That unit is much too big" for b in bad}, "Think how big one of each is")


@template("4.MD.A.1", "c1f00f", "Inches, feet, yards and miles")
def customary_length(r):
    return _sizes(r, ["inches", "feet", "yards", "miles"], [("longest", "shortest"), ("A pencil is about 7 __ long.", "inches"), ("Two towns are 30 __ apart.", "miles"), ("A door is about 7 __ tall.", "feet"), ("A car is about 15 __ long.", "feet"), ("A spoon is about 6 __ long.", "inches"), ("A plane flies 800 __ in two hours.", "miles"), ("A football field is 100 __ long.", "yards")])


@template("4.MD.A.1", "07e8b8", "Millimeters, centimeters, meters and kilometers")
def metric_length(r):
    return _sizes(r, ["millimeters", "centimeters", "meters", "kilometers"], [("longest", "shortest"), ("A pencil is about 18 __ long.", "centimeters"), ("Two towns are 40 __ apart.", "kilometers"), ("A door is about 2 __ tall.", "meters"), ("A coin is about 2 __ thick.", "millimeters"), ("A car is about 4 __ long.", "meters"), ("An ant is about 5 __ long.", "millimeters"), ("A book is about 25 __ tall.", "centimeters")])


@template("4.MD.A.1", "08cdf6", "Ounces, pounds and tons")
def customary_weight(r):
    return _sizes(r, ["ounces", "pounds", "tons"], [("heaviest", "lightest"), ("A slice of bread weighs about 1 __.", "ounces"), ("A cat weighs about 10 __.", "pounds"), ("An elephant weighs about 5 __.", "tons"), ("A letter weighs about 1 __.", "ounces"), ("A truck weighs about 8 __.", "tons"), ("A bicycle weighs about 30 __.", "pounds"), ("An egg weighs about 2 __.", "ounces")])


@template("4.MD.A.1", "4a130b", "Grams and kilograms")
def metric_mass(r):
    if r.random() < .5:
        k = r.randint(2, 9); g = r.choice([k * 100, k * 1000 - 100, k * 1000 + 100, k * 10])
        return choose(r, "Which is heavier?" if g < k * 1000 else "Which is lighter?", f"{k} kg", {f"{big(g)} g": "Looked only at the numbers, not the units", "they are the same": "Mixed up how many grams make a kilogram"}, f"{k} kg is {big(1000 * k)} g")
    t, right = r.choice([("A paper clip", "1 g"), ("A pineapple", "1 kg"), ("An apple", "150 g"), ("A bicycle", "14 kg"), ("A pencil", "6 g"), ("A dog", "20 kg"), ("An egg", "60 g"), ("A chair", "5 kg"), ("A coin", "5 g")]); n, u = right.split()
    n = int(n); o = "kg" if u == "g" else "g"
    return choose(r, f"{t} weighs about", right, {f"{n} {o}": "Chose the wrong unit", f"{big(n * 100)} {u}": "Much too heavy"}, "1 kg is 1,000 g")


@template("4.MD.A.1", "1dc43d", "Seconds, minutes and hours")
def time_units(r):
    k = r.randint(2, 9)
    if r.random() < .5:
        a, b, n = r.choice([("minutes", "seconds", 60), ("hours", "minutes", 60)]); v = r.choice([k * 10, k * 60 - 10, k * 60 + 20])
        return choose(r, "Which is longer?" if v < k * n else "Which is shorter?", f"{k} {a}", {f"{v} {b}": "Looked only at the numbers, not the units", "they are the same": f"Mixed up how many {b} make one of the {a}"}, f"{k} {a} is {k * n} {b}")
    t, right = r.choice([("Tying a shoe takes about 10 __.", "seconds"), ("A night's sleep is about 9 __.", "hours"), ("Eating lunch takes about 20 __.", "minutes"), ("A sneeze lasts about 1 __.", "seconds"), ("A school day is about 7 __.", "hours"), ("Brushing your teeth takes about 2 __.", "minutes")])
    us = ["seconds", "minutes", "hours"]
    return choose(r, t, right, {u: "That unit is much too " + ("small" if us.index(u) < us.index(right) else "big") for u in us if u != right}, "60 seconds is a minute, and 60 minutes is an hour")


CONV = [("feet", "inches", 12), ("yards", "feet", 3), ("pounds", "ounces", 16), ("gallons", "quarts", 4), ("hours", "minutes", 60), ("minutes", "seconds", 60), ("meters", "centimeters", 100), ("kilometers", "meters", 1000), ("kilograms", "grams", 1000), ("liters", "milliliters", 1000), ("days", "hours", 24), ("centimeters", "millimeters", 10)]


@template("4.MD.A.1", "da70f5", "Change to a smaller unit")
def to_small(r):
    a, b, n = r.choice(CONV); k = r.randint(2, 9); w = {n + k: "Added instead of multiplying", k * (100 if n != 100 else 10): "Used the wrong number of " + b}
    if r.random() < .6:
        return ask(f"How many {b} are in {k} {a}?", k * n, f"{k} × {n}", wrong=w)
    e = r.randint(1, n - 1) if n < 100 else 10 * r.randint(1, n // 10 - 1)
    return ask(f"How many {b} are in {k} {a} and {e} {b if e > 1 else b.replace('feet', 'foot').replace('inches', 'inch').rstrip('s')}?", k * n + e, f"{k} × {n} + {e}", wrong={k * n: f"Left out the {e}", k + e: "Did not change the units"})


@template("4.MD.A.2", "e13cda", "Metric stories")
def metric_story(r):
    who = r.choice(KIDS); k = r.randrange(3)
    if k == 0:
        n, g = r.randint(3, 9), 25 * r.randint(5, 18); t = r.choice([("cans", "soup"), ("bags", "rice"), ("boxes", "pasta")])
        return ask(f"{who} carries {n} {t[0]} of {t[1]}. Each is {g} grams. How many grams is that?", n * g, f"{n} × {g}", wrong=times_wrong(g, n))
    a, b = r.randint(250, 900), r.randint(120, 700)
    if k == 1:
        return ask(f"{who} swims {a} meters on Monday and {b} on Tuesday. How many meters is that?", a + b, f"{a} + {b}", wrong=add_wrong(a, b))
    a, b = max(a, b) + 50, min(a, b)
    return ask(f"A jug holds {a} mL. {who} pours out {b} mL. How many mL are left?", a - b, f"{a} – {b}", wrong=sub_wrong(a, b))


@template("4.MD.A.2", "3d94e3", "Two steps with distances")
def distance_two(r):
    who = r.choice(KIDS); k = r.randrange(3); a, n = r.randint(3, 9), r.randint(3, 7)
    if k == 0:
        c = r.randint(5, 20)
        return ask(f"{who} bikes {a} miles on each of {n} days. Then {who} bikes {c} more. How many miles is that?", a * n + c, f"{a} × {n} + {c}", wrong={a * n: f"Left out the {c}", a + n + c: "Added all the numbers"})
    if k == 1:
        T = a * n + r.randint(5, 40)
        return ask(f"A trail is {T} km. {who} walks {a} km a day for {n} days. How many km are left?", T - a * n, f"{T} – {a} × {n}", wrong={a * n: "Found how far was walked, not what is left", T - a: "Took away only one day", T - a - n: "Subtracted both numbers"})
    c = r.randint(5, 30)
    return ask(f"{who} has to drive {a * n + c} miles. After {c} miles, the rest is split into {n} equal parts. How many miles is each part?", a, f"({a * n + c} – {c}) ÷ {n}", wrong={a * n: "Did not divide", a * n - n: "Subtracted again instead of dividing"})


@template("4.MD.A.2", "ef9f46", "Two steps with time")
def time_two(r):
    who = r.choice(KIDS); k = r.randrange(3)
    if k == 0:
        n, m, c = r.randint(3, 6), 5 * r.randint(3, 9), 5 * r.randint(1, 6)
        return ask(f"{who} reads for {m} minutes on each of {n} days, then {c} more minutes on Saturday. How many minutes is that?", n * m + c, f"{n} × {m} + {c}", wrong={n * m: f"Left out the {c}", n + m + c: "Added all the numbers"})
    if k == 1:
        h, a, b = r.randint(2, 4), 5 * r.randint(4, 12), 5 * r.randint(3, 9)
        return ask(f"A class lasts {h} hours. {a} minutes are for reading and {b} for games. How many minutes are left?", 60 * h - a - b, f"{60 * h} – {a} – {b}", wrong={60 * h - a: "Left out the games", 100 * h - a - b: "Used 100 minutes in an hour", a + b: "Found the time used, not what is left"})
    s, a, b = r.randint(1, 8), 5 * r.randint(5, 9), 5 * r.randint(4, 9)
    while a + b <= 60:
        a += 5
    t = a + b; w = {f"{s}:{t}": "Did not change 60 minutes to an hour", f"{s}:{a:02d}" if a < 60 else f"{s + 1}:{a - 60:02d}": "Left out the playing"}
    return ask(f"{who} starts at {s}:00, works for {a} minutes and then plays for {b}. What time is it when {who} stops?", f"{s + t // 60}:{t % 60:02d}", f"{t} minutes after {s}:00", wrong=w)


@template("4.MD.A.2", "2abe13", "Money and measurement stories")
def money_story(r):
    who = r.choice(KIDS); k = r.randrange(4); n, c = r.randint(3, 9), r.randint(4, 15)
    if k == 0:
        pay = (n * c) // 20 * 20 + 20
        return ask(f"{who} buys {n} books at ${c} each and pays with ${pay}. How many dollars change is that?", pay - n * c, f"{pay} – {n} × {c}", wrong={n * c: "Found the cost, not the change", pay - c: "Counted only one book"})
    if k == 1:
        return ask(f"{n} friends share ${n * c} equally. How many dollars does each get?", c, f"{n * c} ÷ {n}", wrong=over_wrong(n * c, n))
    if k == 2:
        return ask(f"{who} pours {n * c} liters of water equally into {n} tubs. How many liters are in each?", c, f"{n * c} ÷ {n}", wrong=over_wrong(n * c, n))
    q, d = r.randint(3, 7), r.randint(2, 9); v = 25 * q + 10 * d
    return ask(f"{who} has {q} quarters and {d} dimes. How many cents is that?", v, f"{25 * q} + {10 * d}", wrong={10 * q + 25 * d: "Swapped the two coins", 25 * q: "Left out the dimes", 25 * q + 5 * d: "Counted the dimes as nickels"})


@template("4.MD.A.2", "a16722", "Stories with a change of units")
def convert_story(r):
    who = r.choice(KIDS); k = r.randrange(4)
    if k == 0:
        f, i = r.randint(2, 8), r.randint(5, 20)
        return ask(f"{who} has {f} feet of ribbon and uses {i} inches. How many inches are left?", 12 * f - i, f"{12 * f} – {i}", wrong={abs(f - i): "Did not change feet to inches", 10 * f - i: "Used 10 inches in a foot", 12 * f: "Did not take away what was used"})
    if k == 1:
        n, g = r.randint(2, 5), 100 * r.randint(2, 9)
        return ask(f"{who} buys {n} kg of apples and {g} grams of grapes. How many grams is that?", 1000 * n + g, f"{1000 * n} + {g}", wrong={n + g: "Did not change kilograms to grams", 100 * n + g: "Used 100 grams in a kilogram"})
    if k == 2:
        L, n = r.randint(2, 5), r.choice([4, 5, 8])
        return ask(f"{who} shares {L} liters of juice equally between {n} jugs. How many milliliters are in each?", 1000 * L // n, f"{1000 * L} ÷ {n}", wrong={1000 * L: "Did not share it", 100 * L // n if 100 * L % n == 0 else 100 * L: "Used 100 milliliters in a liter"})
    g, c = r.randint(2, 6), r.randint(1, 4)
    return ask(f"A pot holds {g} gallons. {who} scoops out {c} {'quart' if c == 1 else 'quarts'}. How many quarts are left?", 4 * g - c, f"{4 * g} – {c}", wrong={abs(g - c): "Did not change gallons to quarts", 4 * g: "Did not take away what was scooped out"})


@template("4.MD.A.2", "9432b8", "Stories with simple fractions or decimals")
def fraction_measure(r):
    who = r.choice(KIDS); k = r.randrange(3)
    if k == 0:
        b = r.choice([4, 8]); a, c = r.sample(range(1, 2 * b), 2); x, y = F(max(a, c), b) + 1, F(min(a, c), b)
        return ask(f"A rope is {mixed(x)} yards long. {who} cuts off {mixed(y)} {'yard' if y <= 1 else 'yards'}. How many yards are left?", mixed(x - y), f"{mixed(x)} – {mixed(y)}", wrong={mixed(x + y): "Added instead of subtracting"})
    if k == 1:
        c, n = r.choice([25, 50, 75, 125, 150, 250]), r.randint(2, 8); v = D(c * n) / 100
        return ask(f"A drink costs ${c / 100:.2f}. How many dollars do {n} cost?", f"{v:.2f}", f"{n} × {c} cents", wrong={str(c * n): "Gave cents, not dollars", f"{D(c) / 100 + n:.2f}": "Added instead of multiplying"})
    h = r.randint(1, 4); f, m = r.choice([("1/2", 30), ("1/4", 15), ("3/4", 45)])
    return ask(f"{who} plays for {h} {f} hours. How many minutes is that?", 60 * h + m, f"{60 * h} + {m}", wrong={60 * h: "Left out the part of an hour", 100 * h + m: "Used 100 minutes in an hour", 60 * h + int(f[0]): "Took the fraction as minutes"})


def _rect(r):
    a, b = r.randint(5, 18), r.randint(3, 9)
    while a <= b or a * b == 2 * (a + b):
        a, b = r.randint(5, 18), r.randint(3, 9)
    return a, b


@template("4.MD.A.3", "984b8d", "Area of a rectangle")
def area(r):
    a, b = _rect(r)
    if r.random() < .5:
        return ask("What is the area in square cm?", a * b, f"{a} × {b}", wrong={2 * (a + b): "Found the perimeter", a + b: "Added the sides"}, figure={"kind": "tiles", "rects": [[0, 0, a, b]], "unit": "cm"})
    return ask(f"The area of a rectangle is {a * b} square cm. It is {a} cm long. How many cm wide is it?", b, f"{a * b} ÷ {a}", wrong={a * b - a: "Subtracted instead of dividing", a * b - 2 * a: "Treated the area as a perimeter", b + 1: "One too many"})


@template("4.MD.A.3", "92e853", "Area in a story")
def area_story(r):
    a, b = _rect(r); t = r.choice([("garden", "How many square feet is it?"), ("wall", "How many square feet of paint are needed to cover it?"), ("floor", "How many tiles of 1 square foot cover it?")])
    if r.random() < .6:
        return ask(f"A {t[0]} is a rectangle, {a} feet by {b} feet. {t[1]}", a * b, f"{a} × {b}", wrong={2 * (a + b): "Found the perimeter", a + b: "Added the sides"})
    return ask(f"A rectangular {t[0]} covers {a * b} square feet. It is {b} feet wide. How many feet long is it?", a, f"{a * b} ÷ {b}", wrong={a * b - b: "Subtracted instead of dividing", a + 1: "One too many", a - 1: "One too few"})


@template("4.MD.A.3", "1a91a2", "Perimeter of a rectangle")
def perim(r):
    a, b = _rect(r)
    if r.random() < .5:
        return ask("How many cm is the perimeter?", 2 * (a + b), f"2 × ({a} + {b})", wrong={a * b: "Found the area", a + b: "Added only two sides"}, figure={"kind": "tiles", "rects": [[0, 0, a, b]], "unit": "cm"})
    return ask(f"The perimeter of a rectangle is {2 * (a + b)} cm. It is {a} cm long. How many cm wide is it?", b, f"Half of {2 * (a + b)} is {a + b}, then – {a}", wrong={a + 2 * b: "Took away only one side", 2 * b: "Did not halve what was left", a + b: "Found length and width together"})


@template("4.MD.A.3", "8a82f2", "Perimeter in a story")
def perim_story(r):
    a, b = _rect(r); who = r.choice(KIDS)
    if r.random() < .6:
        t = r.choice([f"{who} puts a fence around a rectangular garden, {a} m by {b} m. How many meters of fence is that?", f"{who} walks once around a field, {a} m by {b} m. How many meters is that?", f"{who} glues ribbon around the edge of a card, {a} cm by {b} cm. How many cm of ribbon is that?"])
        return ask(t, 2 * (a + b), f"2 × ({a} + {b})", wrong={a * b: "Found the area", a + b: "Added only two sides"})
    return ask(f"{who} uses {2 * (a + b)} meters of fence around a rectangular yard. It is {b} meters wide. How many meters long is it?", a, f"Half of {2 * (a + b)} is {a + b}, then – {b}", wrong={2 * a + b: "Took away only one side", 2 * a: "Did not halve what was left", a + b: "Found length and width together"})


@template("4.MD.B.4", "751c38", "Add and subtract with a line plot")
def line_plot(r):
    d = r.choice([4, 8]); ks = sorted(r.sample(range(1, 2 * d + 1 if d == 4 else d + 1), 4)); top = 2 if d == 4 else 1; n = [r.randint(1, 4) for _ in ks]; what, u = r.choice([("ropes", "yards"), ("worms", "inches"), ("nails", "inches"), ("pencils", "inches")])
    one = {"ropes": "rope", "worms": "worm", "nails": "nail", "pencils": "pencil"}[what]
    fig = {"kind": "lineplot", "denominator": d, "max": top, "values": {frac(F(k, d)) if F(k, d) < 1 or F(k, d).denominator > 1 else str(F(k, d)): m for k, m in zip(ks, n)}, "caption": f"{what} ({u})"}
    if r.random() < .55:
        return ask(f"How many {u} longer is the longest {one} than the shortest?", mixed(F(ks[-1] - ks[0], d)), f"{mixed(F(ks[-1], d))} – {mixed(F(ks[0], d))}", wrong={mixed(F(ks[-1], d)): f"Gave the longest {one}", mixed(F(ks[-1] + ks[0], d)): "Added instead of subtracting", max(n) - min(n) or 9: "Compared how many Xs, not the lengths"}, figure=fig)
    i = r.choice([0, -1]); n[i] = r.randint(2, 4); fig["values"][list(fig["values"])[i]] = n[i]; v = F(ks[i] * n[i], d)
    return ask(f"All the {'shortest' if i == 0 else 'longest'} {what} are put end to end. How many {u} is that?", mixed(v), f"{n[i]} of {mixed(F(ks[i], d))}", wrong={mixed(F(ks[i], d)): "Counted only one", str(n[i]): "Gave how many there are", f"{n[i] * ks[i]}/{n[i] * d}": "Added the bottom numbers too"}, figure=fig)


# ---- Measuring angles
@template("4.MD.C.5.a", "a16906", "An angle as part of a turn")
def part_turn(r):
    b = r.choice([2, 3, 4, 5, 6, 8, 9, 10, 12]); a = r.choice([x for x in range(1, min(b, 4)) if math.gcd(x, b) == 1]); v = 360 * a // b
    if r.random() < .6:
        return ask(f"A full turn is 360°. How many degrees is {a}/{b} of a full turn?", v, f"360 ÷ {b}" + (f" × {a}" if a > 1 else ""), accept=[f"{v}°"], wrong={180 * a // b if 180 * a % b == 0 else b: "Used 180°, not 360°", 100 * a // b if 100 * a % b == 0 else 360 - v: "Used 100, not 360°", **({360 // b: "Found only one part"} if a > 1 else {})})
    return ask(f"A circle is cut into {b} equal angles at its center. How many degrees is each one?", 360 // b, f"360 ÷ {b}", accept=[f"{360 // b}°"], wrong={s: "Used 180°, not 360°" for s in [180 // b] if 180 % b == 0} | {360 - b: "Subtracted instead of dividing"})


@template("4.MD.C.5.a", "6e1f63", "One degree")
def one_degree(r):
    n = r.choice([1, 2, 3, 4, 5, 10, 15, 20, 30, 45, 60, 90, 120, 180])
    if r.random() < .5:
        return ask(f"A circle is cut into 360 equal angles. {n} of them are put together. How many degrees is that?" if n > 1 else "A circle is cut into 360 equal angles. How many degrees is each?", n, "Each one is 1 degree", accept=[f"{n}°"], wrong={360 - n: "Found the angles that are left", 360: "Gave the whole circle"})
    b = r.choice([2, 3, 4, 6, 8, 10]); return ask(f"How many angles of 1° fit in 1/{b} of a circle?", 360 // b, f"360 ÷ {b}", wrong={360: "Gave the whole circle", s: "Used 180, not 360"} if (s := 180 // b) and 180 % b == 0 else {360: "Gave the whole circle"})


@template("4.MD.C.5.b", "471f63", "Count one-degree angles")
def count_degrees(r):
    k = r.randrange(3)
    # In degrees, as a child is taught to say them: not "15 angles of 1°"
    if k == 0:
        a, n = r.choice([5, 10, 15]), r.randint(2, 9)
        return ask(f"An angle is split into {n} equal parts. Each part is {a}°. How many degrees is the whole angle?", a * n, f"{n} × {a}", accept=[f"{a * n}°"], wrong={a + n: "Added instead of multiplying", a: "Gave only one part"})
    a = r.randint(20, 85)
    if k == 1:
        b = r.randint(10, 60)
        return ask(f"An angle is {a}°. It opens {b}° more. How many degrees is it now?", a + b, f"{a} + {b}", accept=[f"{a + b}°"], wrong={a - b if a > b else b - a: "Subtracted", b: "Gave only the second part"})
    return ask(f"An angle is {a}°. How many more degrees make a right angle?", 90 - a, f"90 – {a}", accept=[f"{90 - a}°"], wrong={180 - a: "Used 180°, not 90°", 100 - a: "Took a right angle as 100°"})


@template("4.MD.C.6", "522dfb", "Read a protractor")
def protractor(r):
    v = 5 * r.choice([x for x in range(4, 34) if x != 18])
    if r.random() < .7:
        return ask("How many degrees is this angle?", v, "Read from 0 at the first side", accept=[f"{v}°"], wrong={180 - v: "Read the wrong scale", **({v - 5: "Miscounted the small marks", v + 5: "Miscounted the small marks"})}, figure=pictures.angles([0, v], protractor=True))
    a = 5 * r.randint(4, 14); b = a + 5 * r.randint(5, 18)
    return ask("How many degrees is the angle between ray P and ray Q?", b - a, f"{b} – {a}", accept=[f"{b - a}°"], wrong={b: "Read Q without taking away P", a: "Read P only"}, figure=pictures.angles([0, a, b], names=["", "P", "Q"], protractor=True))


def _whole(r):
    a, b = r.randint(22, 75), r.randint(22, 75); return a, b


@template("4.MD.C.7", "4086d3", "Angles made of smaller angles")
def add_angles(r):
    if r.random() < .5:
        a, b, c = r.randint(22, 55), r.randint(22, 55), r.randint(22, 55)
        return ask("How many degrees are the three angles together?", a + b + c, f"{a} + {b} + {c}", accept=[f"{a + b + c}°"], wrong={a + b: "Left out one angle", 180: "Took it as a straight line", a + b + c - 10: "Did not carry"}, figure=pictures.angles([0, a, a + b, a + b + c], labels=[f"{a}°", f"{b}°", f"{c}°"]))
    n, a = r.choice([(2, r.randint(25, 60)), (3, r.randint(20, 50)), (4, r.randint(20, 40)), (5, r.randint(18, 30))])
    return ask(f"{n} equal angles make an angle of {n * a}°. How many degrees is each one?", a, f"{n * a} ÷ {n}", accept=[f"{a}°"], wrong={n * a - n: "Subtracted instead of dividing", n * a * n: "Multiplied"})


@template("4.MD.C.7", "7a331e", "Find a whole angle")
def whole_angle(r):
    a, b = _whole(r)
    return ask("How many degrees is the whole angle?", a + b, f"{a} + {b}", accept=[f"{a + b}°"], wrong={no_carry(a, b): "Did not carry", abs(a - b): "Subtracted", max(a, b): "Gave only one part"}, figure=pictures.angles([0, a, a + b], labels=[f"{a}°", f"{b}°"]))


@template("4.MD.C.7", "3a05b3", "Find a missing angle")
def missing_angle(r):
    a, b = _whole(r); k = r.random()
    if k < .4:
        a = r.randint(20, 70); w, note = 90, "The whole angle is a right angle."
    elif k < .65:
        a = r.choice([x for x in range(25, 156) if abs(x - 90) > 4]); w, note = 180, "The two angles make a straight line."
    else:
        w, note = a + b, f"The whole angle is {a + b}°."
    return ask("How many degrees is x?", w - a, f"{w} – {a}", accept=[f"{w - a}°"], wrong={w + a: "Added instead of subtracting", a: "Took the two parts as equal", **({180 - a: "Used 180°"} if w != 180 else {})}, figure=pictures.angles([0, a, w], labels=[f"{a}°", "x"], note=note))


@template("4.MD.C.7", "9e47d9", "Choose an adding equation for an angle")
def angle_add_eq(r):
    a, b = _whole(r)
    return choose(r, "Which is right?", f"x = {a} + {b}", {f"x + {a} = {b}": "Put the whole angle where a part goes", f"x = {max(a, b)} – {min(a, b)}": "Subtracted the parts"}, "", figure=pictures.angles([0, a, a + b], labels=[f"{a}°", f"{b}°"], note="x is the whole angle."))


@template("4.MD.C.7", "cf96b8", "Choose a subtracting equation for an angle")
def angle_sub_eq(r):
    a, b = _whole(r); w = a + b
    return choose(r, "Which is right?", f"x = {w} – {a}", {f"x = {w} + {a}": "Added instead of subtracting", f"x – {a} = {w}": "Put the part where the whole goes"}, "", figure=pictures.angles([0, a, w], labels=[f"{a}°", "x"], note=f"The whole angle is {w}°."))


@template("4.MD.C.7", "2d3836", "Add angles in a story")
def angle_add_story(r):
    a, b = r.randint(20, 85), r.randint(20, 85); t = r.choice([f"A door opens {a}°, then {b}° more.", f"A fan turns {a}°, then {b}° more.", f"{r.choice(KIDS)} turns {a}° left, then {b}° more to the left."])
    return ask(f"{t} How many degrees is that in all?", a + b, f"{a} + {b}", accept=[f"{a + b}°"], wrong={no_carry(a, b): "Did not carry", abs(a - b): "Subtracted"})


@template("4.MD.C.7", "b9ddd8", "Subtract angles in a story")
def angle_sub_story(r):
    k = r.randrange(3); a = r.randint(15, 75)
    if k == 0:
        return ask(f"A square corner of paper is cut into two angles. One is {a}°. How many degrees is the other?", 90 - a, f"90 – {a}", accept=[f"{90 - a}°"], wrong={180 - a: "Used 180°, not 90°", 90 + a: "Added", 100 - a: "Took a square corner as 100°"})
    w = r.choice([100, 120, 150, 180]); t = r.choice([f"A door can open {w}°. It is open {a}° now. How many more degrees can it open?", f"A lamp has to turn {w}°. It has turned {a}°. How many degrees are left?"])
    return ask(t, w - a, f"{w} – {a}", accept=[f"{w - a}°"], wrong={w + a: "Added instead of subtracting", small_from_large(w, a): "Did not regroup"})


# ---- Whole numbers to a million
@template("4.NBT.A.1", "cb2cec", "Ten times, and divided by ten")
def tens(r):
    d = r.randint(2, 9); k = r.choice([1, 2, 3, 4]); a, b = d * 10 ** k, d * 10 ** (k - 1)
    if k > 1 and r.random() < .4:
        x = r.randint(11, 98)
        return ask(f"Work out {nb(f'{big(x * 10 ** (k - 1))} × 10')}", big(x * 10 ** k), "Each digit moves one place left", wrong={big(x * 10 ** (k + 1)): "One zero too many", big(x * 10 ** (k - 1) + 10): "Added 10"})
    c = r.random()
    if c < .35:
        return ask(f"Work out {nb(f'{big(a)} ÷ 10')}", big(b), "Each digit moves one place right", wrong={big(a - 10): "Subtracted 10", big(a * 10): "Multiplied instead of dividing"})
    if c < .55:
        return ask(f"Work out {nb(f'{big(a)} ÷ {big(b)}')}", 10, f"{big(b)} × 10 = {big(a)}", wrong={1: "One zero too few", 100: "One zero too many", big(a - b): "Subtracted"})
    return ask(f"{big(a)} is 10 times as much as what number?", big(b), f"{big(a)} ÷ 10", wrong={big(a * 10): "Multiplied instead of dividing", big(a - 10): "Subtracted 10"})


@template("4.NBT.A.1", "10c7a2", "A digit and its neighbor")
def neighbor(r):
    k, g = r.choice([4, 5, 6]), r.choice([1, 1, 2]); i = r.randrange(k - g); s = r.randint(2, 9); n = [r.choice([x for x in range(1, 10) if x != s]) for _ in range(k)]; n[i] = n[i + g] = s
    v = int("".join(map(str, n))); x = s * 10 ** (k - 1 - i); y = x // 10 ** g
    if r.random() < .5:
        return ask(f"In {big(v)}, the first {s} is worth how many times as much as the second {s}?", 10 ** g, f"{big(x)} and {big(y)}", wrong={1: "Looked at the digits, not their places", 110 - 10 ** g: "One place out", big(x - y): "Found how much more it is worth"})
    return ask(f"What is the first {s} in {big(v)} worth?", big(x), f"{s} × {big(x // s)}", wrong={s: "Gave the digit, not what it is worth", big(y): "Gave what the second one is worth", big(x * 10): "One place too big"})


def _bign(r, digits=None):
    """A number with a zero somewhere inside, most of the time."""
    k = digits or r.choice([4, 5, 5, 6, 6]); d = [r.randint(1, 9) for _ in range(k)]
    for i in r.sample(range(1, k), r.choice([0, 1, 1, 2] if k > 4 else [0, 1, 1])):
        d[i] = 0
    return int("".join(map(str, d)))


def _expanded(n):
    s = str(n); return [int(c) * 10 ** (len(s) - 1 - i) for i, c in enumerate(s) if c != "0"]


@template("4.NBT.A.2", "66dbae", "Expanded form to 1,000,000")
def expand(r):
    n = _bign(r); p = _expanded(n); squash = "".join(c for c in str(n) if c != "0")
    while len(p) < 3:
        n = _bign(r); p = _expanded(n); squash = "".join(c for c in str(n) if c != "0")
    if r.random() < .5:
        return ask(f"Write as one number: {nb(' + '.join(map(big, p)))}" if len(p) < 5 else f"Write as one number: {' + '.join(map(big, p))}", big(n), "Put 0 in any empty place", wrong={big(int(squash)): "Left out the zeros"})
    i = r.randrange(len(p))
    return ask(f"Write the missing number. {big(n)} = {' + '.join('__' if j == i else big(x) for j, x in enumerate(p))}", big(p[i]), " + ".join(map(big, p)), wrong={str(p[i]).rstrip("0"): "Gave the digit, not what it is worth", big(p[i] * 10): "One place too big", big(p[i] // 10): "One place too small"})


@template("4.NBT.A.2", "8b6dc1", "Numbers in words to 1,000,000")
def in_words(r):
    n = _bign(r); t, o = divmod(n, 1000); w = {}
    if o < 100:
        w[f"{t}{o}"] = "Left out the zeros"
    w[f"{t}000{o}"] = "Wrote the thousands out in full, then the rest"
    if r.random() < .65:
        return ask(f"Write as a number: {words(n)}.", big(n), f"{t} thousand, then {o:03d}", wrong=w)
    others = [int(x) for x in {"".join(r.sample(str(n), len(str(n)))) for _ in range(40)} if x[0] != "0" and int(x) != n]
    if len(words(n)) < 36 and len(others) > 1:
        a, b = sorted(others, key=lambda x: len(words(x)))[:2]
        return choose(r, f"How do you say {big(n)}?", words(n), {words(a): "Mixed up the places", words(b): "Mixed up the places"}, "Say the thousands first")
    return ask(f"Write as a number: {words(n)}.", big(n), f"{t} thousand, then {o:03d}", wrong=w)


@template("4.NBT.A.2", "0bfafd", "Words and expanded form")
def words_expand(r):
    while True:
        n = _bign(r); p = _expanded(n)
        if 3 <= len(p) <= 4:
            break
    i = r.randrange(len(p))
    return ask(f"Write the missing number. {words(n).capitalize()} = {' + '.join('__' if j == i else big(x) for j, x in enumerate(p))}", big(p[i]), " + ".join(map(big, p)), wrong={str(p[i]).rstrip("0"): "Gave the digit, not what it is worth", big(p[i] * 10): "One place too big", big(p[i] // 10): "One place too small"})


def _near(r, k):
    """Three numbers of about k digits that are easy to mix up."""
    n = _bign(r, k); s = str(n); i = r.randrange(1, k - 1); swap = s[:i] + s[i + 1] + s[i] + s[i + 2:]; short = r.randint(8 * 10 ** (k - 2), 10 ** (k - 1) - 1); out = {n, int(swap), short}
    while len(out) < 3:
        out.add(n + r.choice([-1, 1]) * r.randint(1, 9) * 10 ** r.randrange(k - 1))
    out = list(out); r.shuffle(out); return out


@template("4.NBT.A.2", "8b7a45", "Order numbers to 1,000,000")
def order_big(r):
    v = _near(r, r.choice([5, 6, 6])); return ordered(r, "Order from least to greatest.", [big(x) for x in v], v, "Compare from the left, place by place", "Ordered from greatest to least", ([int(str(x)[0]) * 10 ** 7 + x for x in v], "Looked at the first digit, not how many digits there are"))


@template("4.NBT.A.2", "eca9bc", "Order numbers to 10,000")
def order_4(r):
    v = _near(r, 4); return ordered(r, "Order from least to greatest.", [big(x) for x in v], v, "Compare from the left, place by place", "Ordered from greatest to least", ([int(str(x)[0]) * 10 ** 5 + x for x in v], "Looked at the first digit, not how many digits there are"))


def _cmp(r, a, b):
    s = ">" if a > b else "<" if a < b else "="
    return ask(f"Write &gt;, &lt; or = in the gap. {nb(f'{big(a)} __ {big(b)}')}", s, "Compare from the left, place by place", wrong={t: "Sign the wrong way round" if t != "=" else "Thought they are equal" for t in "><=" if t != s})


@template("4.NBT.A.2", "7ff0a1", "Compare numbers to 1,000,000 with a sign")
def sign_big(r):
    v = _near(r, r.choice([5, 6])); return _cmp(r, v[0], v[1])


@template("4.NBT.A.2", "1d1c64", "Compare numbers to 10,000 with a sign")
def sign_4(r):
    v = _near(r, 4); return _cmp(r, v[0], v[1])


PLACE = {10: "ten", 100: "hundred", 1000: "thousand", 10000: "ten thousand", 100000: "hundred thousand"}


@template("4.NBT.A.3", "8f3e37", "Round large numbers")
def round_big(r):
    k = r.choice([4, 5, 6]); to = 10 ** r.randint(1, k - 1); n = r.randint(10 ** (k - 1), 10 ** k - 1)
    if r.random() < .3 and to < 10 ** (k - 1):
        n = n // (to * 10) * to * 10 + 9 * to + r.randint(to // 2, to - 1)                    # a 9 that carries
    if n % to == 0:
        n += to // 2
    down = n // to * to; v = (n + to // 2) // to * to
    return ask(f"Round {big(n)} to the nearest {PLACE[to]}.", big(v), f"{big(n)} is between {big(down)} and {big(down + to)}", wrong={big(down if v != down else down + to): "Rounded the wrong way", **({big((n + 50 * to // 10) // (to * 10) * to * 10): f"Rounded to the nearest {PLACE[to * 10]}"} if to * 10 in PLACE and n > to * 10 else {}), big(v // to): "Left out the zeros"})


@template("4.NBT.B.4", "bd0c4c", "Add large numbers")
def add_big(r):
    k = r.choice([4, 5, 6]); a = r.randint(10 ** (k - 1), 10 ** k * 8 // 10); b = r.randint(10 ** (k - 2), 10 ** k - a - 1); t = f"{big(a)} + {big(b)}"
    w = {big(no_carry(a, b)): "Added each column but did not carry", big(a - b) if a > b else big(b - a): "Subtracted instead of adding", big(a + b * 10): "Did not line up the places"}
    if r.random() < .3:
        return ask(f"A town has {big(a)} people. {big(b)} more move in. How many people are there now?", big(a + b), t, wrong=w)
    return ask(f"Work out {nb(t)}", big(a + b), "", wrong=w)


@template("4.NBT.B.4", "7d5e2e", "Subtract large numbers")
def sub_big(r):
    k = r.choice([4, 5, 6]); a = r.randint(3 * 10 ** (k - 1), 10 ** k - 1)
    if r.random() < .35:
        a = a // 10 ** (k - 2) * 10 ** (k - 2) + (r.randint(0, 9) if r.random() < .5 else 0)    # zeros to regroup across
    b = r.randint(10 ** (k - 2), a - 10 ** (k - 2)); t = f"{big(a)} – {big(b)}"
    w = {big(small_from_large(a, b)): "Took the smaller digit from the larger in each column instead of regrouping", big(a + b): "Added instead of subtracting"}
    if r.random() < .3:
        return ask(f"A library has {big(a)} books. {big(b)} are out. How many are not out?", big(a - b), t, wrong=w)
    return ask(f"Work out {nb(t)}", big(a - b), "", wrong=w)


def _mul_wrong(a, b):
    """Multiplying by a one-digit b, without carrying, and other slips."""
    s = [int(c) for c in str(a)]; nc = int("".join(str(x * b % 10) for x in s)); top = s[0] * 10 ** (len(s) - 1)
    return {big(nc): "Multiplied each digit but did not carry", big(top * b): "Multiplied only the first digit", big(a * b - (a * b % 10)) if a * b % 10 else big(a * (b + 1)): "Slipped in the ones" if a * b % 10 else "One group too many", big(a + b): "Added instead of multiplying"}


@template("4.NBT.B.5", "57a1b6", "Four digits times one digit")
def mul41(r):
    a, b = _bign(r, 4), r.randint(3, 9)
    if r.random() < .3:
        return ask(f"A boat costs ${big(a)}. How many dollars do {b} cost?", big(a * b), f"{big(a)} × {b}", wrong=_mul_wrong(a, b))
    return ask(f"Work out {nb(f'{big(a)} × {b}')}", big(a * b), "", wrong=_mul_wrong(a, b))


@template("4.NBT.B.5", "17023c", "Three digits times one digit")
def mul31(r):
    a, b = _bign(r, 3), r.randint(3, 9)
    if r.random() < .3:
        return ask(f"A box holds {a} {r.choice(THINGS)}. How many are in {b} boxes?", big(a * b), f"{a} × {b}", wrong=_mul_wrong(a, b))
    return ask(f"Work out {nb(f'{a} × {b}')}", big(a * b), "", wrong=_mul_wrong(a, b))


@template("4.NBT.B.5", "4e8bd7", "Multiply by breaking up the places")
def mul31_places(r):
    a, b = r.randint(2, 9) * 100 + r.randint(2, 9) * 10 + r.randint(2, 9), r.randint(3, 9); p = _expanded(a); i = r.choice([0, 1])
    return ask(f"Write the missing number. {nb(f'{b} × {a}')} = {nb(' + '.join('__' if j == i else big(b * x) for j, x in enumerate(p)))}", big(b * p[i]), f"{b} × {p[i]}", wrong={b * int(str(p[i])[0]): "Used the digit, not what it is worth", p[i]: "Did not multiply", big(b * p[i] * 10): "One zero too many"})


@template("4.NBT.B.5", "9a9320", "Multiply a number near a hundred")
def mul31_props(r):
    h, b = 100 * r.randint(2, 9), r.randint(3, 9); e = r.choice([1, 2, 3]); up_ = r.random() < .4; a = h + e if up_ else h - e
    if r.random() < .5:
        return ask(f"Write the missing number. {nb(f'{b} × {a}')} = {nb(f'{b} × {h}')} {'+' if up_ else '–'} __", b * e, f"{a} is {h} {'+' if up_ else '–'} {e}, and {b} × {e} = {b * e}", wrong={e: "Changed it by the small part only once", b: "Gave the other factor", h: "Gave the round number"})
    x, y = r.choice([(2, 5), (5, 2), (4, 25), (2, 50), (5, 20)]); n = r.randint(3, 9) if x * y == 100 else 10 * r.randint(11, 45)
    return ask(f"Write the missing number. {nb(f'{n * y} × {x}')} = {nb(f'{n} × __')}", x * y, f"{n * y} is {n} × {y}, and {y} × {x} = {x * y}", wrong={x: "Left out one factor", y: "Left out one factor", x + y: "Added the factors"})


def _mul22_wrong(a, b):
    return {big(a * (b // 10) + a * (b % 10)): "Multiplied by the tens digit as if it were ones", big((a // 10) * (b // 10) * 100 + (a % 10) * (b % 10)): "Multiplied only tens by tens and ones by ones", big(a * (b % 10)): "Multiplied only by the ones"}


@template("4.NBT.B.5", "bb6ce8", "Two digits times two digits")
def mul22(r):
    a, b = r.randint(12, 98), r.randint(12, 98)
    while a % 10 == 0 or b % 10 == 0:
        a, b = r.randint(12, 98), r.randint(12, 98)
    if r.random() < .3:
        return ask(f"There are {a} rows of {b} seats. How many seats is that?", big(a * b), f"{a} × {b}", wrong=_mul22_wrong(a, b))
    return ask(f"Work out {nb(f'{a} × {b}')}", big(a * b), f"{big(a * (b // 10 * 10))} + {a * (b % 10)}", wrong=_mul22_wrong(a, b))


@template("4.NBT.B.5", "1e8857", "Break up a two-digit multiplication by places")
def mul22_places(r):
    a, b = r.randint(12, 89), r.randint(13, 69)
    while a % 10 == 0 or b % 10 == 0:
        a, b = r.randint(12, 89), r.randint(13, 69)
    t, o = b // 10 * 10, b % 10
    if r.random() < .5:
        return ask(f"Write the missing number. {nb(f'{a} × {b} = {a} × __ + {a} × {o}')}", t, f"{b} is {t} + {o}", wrong={t // 10: "Used the digit, not what it is worth", b: "Did not take off the ones"})
    # Say how the number was split: the child should not have to guess that a part is a × ones
    who = r.choice(KIDS)
    return ask(f"To work out {a} × {b}, {who} splits {b} into {t} and {o}. {a} × {o} = {a * o}. What is {a} × {t}?", big(a * t), f"{a} × {t}",
               accept=[str(a * t)], wrong={a * t // 10: "Multiplied by the tens digit as if it were ones", t: "Did not multiply"})


@template("4.NBT.B.5", "a0cdda", "Make a two-digit multiplication easier")
def mul22_props(r):
    if r.random() < .5:
        t = 10 * r.randint(2, 9); e = r.choice([1, 2]); b = r.randint(12, 45)
        return ask(f"Write the missing number. {nb(f'{t - e} × {b}')} = {nb(f'{t} × {b}')} – __", e * b, f"{t - e} is {t} – {e}, and {e} × {b} = {e * b}", wrong={e: "Took away the small part only once", t: "Gave the round number", 2 * e * b: "Took away twice as much"})
    x, n = r.choice([(4, 25), (2, 15), (2, 35), (2, 45), (4, 15), (2, 25), (6, 15)]); k = r.randint(3, 9); m = k * x
    if m < 10:
        m, k = 6 * x, 6
    return ask(f"Write the missing number. {nb(f'{m} × {n}')} = {nb(f'{k} × __')}", x * n, f"{m} is {k} × {x}, and {x} × {n} = {x * n}", wrong={n: "Left out one factor", x: "Left out one factor", x + n: "Added the factors"})


def _div(r, digits):
    """(dividend, divisor, quotient) with the quotient's zeros kept in some of the time."""
    while True:
        d = r.randint(3, 9); n = r.randint(10 ** (digits - 1), 10 ** digits - 1) // d * d
        if n >= 10 ** (digits - 1) and n // d > 10:
            return n, d, n // d


def _div_exact(r, digits):
    n, d, q = _div(r, digits); w = {big(q * 10): "One place too big", big(n - d): "Subtracted instead of dividing", big(q + 1): "One too many"}
    if "0" in str(q)[:-1] + "x" and "0" in str(q):
        w[str(q).replace("0", "")] = "Left out a zero"
    if r.random() < .35:
        t = r.choice(THINGS); return ask(f"{big(n)} {t} are packed equally in {d} boxes. How many are in each box?", big(q), f"{big(n)} ÷ {d}", wrong=w)
    return ask(f"Work out {nb(f'{big(n)} ÷ {d}')}", big(q), f"{d} × {big(q)} = {big(n)}", wrong=w)


def _div_rem(r, digits):
    n, d, q = _div(r, digits); m = r.randint(1, d - 1); n += m
    if n >= 10 ** digits:
        n -= d; q -= 1
    k = r.randrange(4); t = r.choice(THINGS)
    if k == 0:
        return ask(f"What is the remainder when {big(n)} is divided by {d}?", m, f"{d} × {big(q)} = {big(n - m)}", wrong={big(q): "Gave the answer to the division, not the remainder", d - m: "Found how many more are needed", 0: "Thought it divides exactly"})
    if k == 1:
        return ask(f"{big(n)} {t} are put in bags of {d}. How many full bags is that?", big(q), f"{big(n)} ÷ {d} is {big(q)}, with {m} left over", wrong={big(q + 1): "Counted the bag that is not full", m: "Gave what is left over", big(q * 10): "One place too big"})
    if k == 2:
        # Several settings, and sometimes the share rather than what is left
        each = r.random() < .4
        story = r.choice([f"{big(n)} {t} are shared equally between {d} children.", f"{big(n)} chairs are set out in rows of {d}.",
                          f"{big(n)} eggs are packed in boxes of {d}."])
        if each and "children" in story:
            return ask(f"{story} How many does each child get?", big(q), f"{big(n)} ÷ {d} is {big(q)}, with {m} left over",
                       wrong={m: "Gave what is left over", big(q + 1): "Counted one more than there is enough for"})
        left = "How many are left over?" if "children" in story else "How many chairs are in the row that is not full?" if "chairs" in story else "How many eggs are left over?"
        return ask(f"{story} {left}", m, f"{d} × {big(q)} = {big(n - m)}", wrong={big(q): "Found how many fit, not how many are left", d - m: "Found how many more are needed"})
    return ask(f"Write the missing number. {nb(f'{big(n)} = {d} × __ + {m}')}", big(q), f"{big(n - m)} ÷ {d}", wrong={big(q + 1): "One too many", big(q - 1): "One too few", big(q * 10): "One place too big"})


@template("4.NBT.B.6", "f68090", "Divide two digits exactly")
def div2(r):
    return _div_exact(r, 2)


@template("4.NBT.B.6", "437e69", "Divide three digits exactly")
def div3(r):
    return _div_exact(r, 3)


@template("4.NBT.B.6", "d5bcfb", "Divide four digits exactly")
def div4(r):
    return _div_exact(r, 4)


@template("4.NBT.B.6", "f7db06", "Divide two digits with a remainder")
def rem2(r):
    return _div_rem(r, 2)


@template("4.NBT.B.6", "81aefb", "Divide three digits with a remainder")
def rem3(r):
    return _div_rem(r, 3)


@template("4.NBT.B.6", "47171d", "Divide four digits with a remainder")
def rem4(r):
    return _div_rem(r, 4)


# ---- Equal fractions and comparing
def _frac(r, bottoms=BOTTOMS):
    b = r.choice(bottoms); a = r.choice([x for x in range(1, b) if math.gcd(x, b) == 1]); return a, b


def _bigger(r, b):
    return r.choice([k for k in range(2, 13) if b * k in BOTTOMS + [100]] or [2])


@template("4.NF.A.1", "c3b684 13498e", "Make an equal fraction")
def equal_frac(r):
    a, b = _frac(r, [2, 3, 4, 5, 6, 10]); k = _bigger(r, b); c = r.randrange(3)
    if c == 0:
        return ask(f"Write the missing number. {nb(f'{a}/{b} = ?/{b * k}')}", a * k, f"Multiply the top and bottom by {k}", wrong={a: "Kept the top the same", a + b * k - b: "Added the same number to the top and bottom", b * k: "Gave the bottom number"})
    if c == 1:
        return ask(f"Write the missing number. {nb(f'{a}/{b} = {a * k}/?')}", b * k, f"Multiply the top and bottom by {k}", wrong={b: "Kept the bottom the same", b + a * k - a: "Added the same number to the top and bottom"})
    return ask(f"Write the missing number. {nb(f'{a * k}/{b * k} = ?/{b}')}", a, f"Divide the top and bottom by {k}", wrong={a * k: "Kept the top the same", max(a * k - (b * k - b), 0) or b: "Subtracted the same number from the top and bottom"})


@template("4.NF.A.1", "5f61cb df5f3f", "Find equal fractions")
def find_equal(r):
    a, b = _frac(r, [2, 3, 4, 5]); ks = [k for k in range(2, 13) if b * k in BOTTOMS + [100]]; k = r.sample(ks, min(len(ks), r.choice([1, 2]))); good = [f"{a * x}/{b * x}" for x in k]; bad = [f"{a + b * k[0] - b}/{b * k[0]}", f"{a}/{b * k[0]}", f"{a * k[0]}/{b}", f"{a + 1}/{b + 1}", f"{b}/{a}"]
    bad = [x for x in dict.fromkeys(bad) if F(x) != F(a, b)]
    return which(r, f"Which are equal to {a}/{b}?", good, r.sample(bad, 4 - len(good)), "The top and bottom are multiplied by the same number", "Changed the top and bottom in different ways")


def _unlike(r):
    while True:
        a, b = _frac(r), _frac(r)
        if a[0] != b[0] and a[1] != b[1] and F(*a) != F(*b) and abs(F(*a) - F(*b)) < F(1, 2):
            return a, b


@template("4.NF.A.2", "82d042 b5c4b5", "Put fractions in order")
def order_frac(r):
    while True:
        f = [_frac(r) for _ in range(3)]; v = [F(*x) for x in f]
        if len({x[1] for x in f}) == 3 and len({x[0] for x in f}) > 1 and len(set(v)) == 3 and min(abs(p - q) for i, p in enumerate(v) for q in v[:i]) >= F(1, 12):
            break
    return ordered(r, "Order from least to greatest.", [f"{a}/{b}" for a, b in f], v, "Give them the same bottom number, or compare each with 1/2", "Ordered from greatest to least", ([x[1] * 100 + x[0] for x in f], "Compared only the bottom numbers"))


@template("4.NF.A.2", "e1eb33 c7ecef", "Compare fractions with a sign")
def sign_frac(r):
    if r.random() < .2:
        a, b = _frac(r, [2, 3, 4, 5]); k = _bigger(r, b); return _sign(f"{a}/{b}", f"{a * k}/{b * k}", f"Multiply the top and bottom by {k}")
    (a, b), (c, d) = _unlike(r); m = math.lcm(b, d); return _sign(f"{a}/{b}", f"{c}/{d}", f"{a * m // b}/{m} and {c * m // d}/{m}")


@template("4.NF.A.2", "b8719b", "Fractions of different wholes")
def diff_whole(r):
    x, y = r.sample(KIDS, 2); b = r.choice([4, 6, 8, 12]); k = r.choice([2, 3]); t, u = r.choice([("rope", "feet"), ("ribbon", "inches")]); f = r.choice(["1/2", "1/4"]) if b % 4 == 0 else "1/2"; g = {"1/2": "1/4", "1/4": "1/2"}[f] if b % 4 == 0 and k == 3 else f; p, q = F(f) * b, F(g) * b * k
    if p >= q:
        return diff_whole(r)
    return choose(r, f"{x} uses {f} of {an(b)}-{u.replace('feet', 'foot').replace('inches', 'inch')} {t}. {y} uses {g} of {an(b * k)}-{u.replace('feet', 'foot').replace('inches', 'inch')} {t}. Who uses more?", y, {x: "Compared the fractions, not the lengths" if f != g else "Chose the shorter one", "they use the same": "Compared the fractions without looking at the size of the whole"} , f"{qty(p, u)} and {qty(q, u)}")


# ---- Adding and subtracting fractions
def _ab(r, b=None):
    b = b or r.choice([4, 5, 6, 8, 10, 12]); s = r.randint(3, b - 1); a = r.randint(1, s - 1); return a, s - a, b


@template("4.NF.B.3.a", "2f52e8", "Join parts of a whole")
def join(r):
    a, c, b = _ab(r); x, y = r.sample(KIDS, 2); t = r.choice([("pizza", "slices", "eats"), ("cake", "pieces", "eats"), ("fence", "parts", "paints")])
    return ask(f"A {t[0]} has {b} equal {t[1]}. {x} {t[2]} {a}/{b} of it and {y} {t[2]} {c}/{b}. What fraction is that together?", f"{a + c}/{b}", f"{a} + {c} {t[1]} of {b}", wrong={f"{a + c}/{2 * b}": "Added the bottom numbers too", str(a + c): "Counted the parts, not the fraction", f"{b - a - c}/{b}": "Found what is left"})


@template("4.NF.B.3.a", "0745e1", "Take parts from a whole")
def separate(r):
    a, c, b = _ab(r); who = r.choice(KIDS); s = a + c; t = r.choice([("pie", "eats"), ("cake", "eats"), ("pizza", "eats")])
    if r.random() < .5:
        return ask(f"{who} has a whole {t[0]} and {t[1]} {a}/{b} of it. What fraction is left?", frac(F(b - a, b)), f"{b}/{b} – {a}/{b}", accept=[f"{b - a}/{b}"], wrong={f"{a}/{b}": "Gave the part eaten", str(b - a): "Counted the parts, not the fraction"})
    return ask(f"A {t[0]} is cut into {b} equal pieces. {s} pieces are left. {who} {t[1]} {a} of them. What fraction of the {t[0]} is left now?", f"{c}/{b}", f"{s}/{b} – {a}/{b}",
               wrong={f"{s + a}/{b}": "Added instead of subtracting", f"{b - a}/{b}": "Started from a whole one", str(c): "Counted the pieces, not the fraction"})


def _sum_text(parts, b):
    return " + ".join(f"{p}/{b}" for p in parts)


@template("4.NF.B.3.b", "144856 78c91f", "Different sums for a fraction")
def decompose(r):
    b = r.choice([4, 5, 6, 8, 10, 12]); a = r.randint(4, b + 3)
    while a % b == 0:
        a = r.randint(4, b + 3)
    def split(total, n):
        c = sorted(r.sample(range(1, total), n - 1)); return tuple(sorted(y - x for x, y in zip([0] + c, c + [total])))
    good = set()
    while len(good) < 2:
        good.add(split(a, r.choice([2, 3])))
    p = split(a, 2); bad = [_sum_text(split(a + 1, 2), b), f"{p[0]}/{b - 1} + {p[1]}/1" if b < 5 else f"{p[0]}/{b // 2} + {p[1]}/{b - b // 2}"]
    bad = [x for x in bad if sum(F(y) for y in x.split(" + ")) != F(a, b)]
    return which(r, f"Which are equal to {a}/{b}?", [_sum_text(g, b) for g in good], bad, f"The top numbers must add to {a}", "Did not keep the same parts" if len(bad) > 1 else "That one has an extra part")


@template("4.NF.B.3.b", "7b4b5b b6ee14", "Write a fraction as a sum")
def decompose_eq(r):
    b = r.choice([3, 4, 5, 6, 8, 10, 12]); a = r.randint(4, 2 * b - 1)
    while a == b:
        a = r.randint(4, 2 * b - 1)
    x = r.randint(1, a - 3); y = r.randint(1, a - x - 1); z = a - x - y
    return ask(f"Write the missing fraction. {nb(f'{a}/{b} = {x}/{b} + {y}/{b} + __')}", f"{z}/{b}", f"{a} – {x} – {y} = {z}", wrong={f"{a}/{b}": "Gave the whole fraction", str(z): "Gave the top number only", f"{a - x}/{b}": "Left out one part"})


@template("4.NF.B.3.b", "8dc1a9 a3248b", "Different sums for a mixed number")
def decompose_mixed(r):
    b = r.choice([3, 4, 5, 6, 8]); w = r.choice([1, 2]); a = r.choice([x for x in range(2, b)]); good = [nb(" + ".join(["1"] * w + [f"1/{b}"] * a)) if a < 4 else f"{w} + 1/{b} + {a - 1}/{b}", f"{b * w}/{b} + {a}/{b}", f"{w * b + a - 1}/{b} + 1/{b}"]
    good = r.sample(good, 2)
    return which(r, f"Which are equal to {w} {a}/{b}?", good, r.sample([f"{w}/{b} + {a}/{b}", f"{w + a}/{b} + 1/{b}" if w + a + 1 != w * b + a else f"{w} + {a}/{b} + 1/{b}", f"{w} + {a}/{b} + 1/{b}"], 2) if f"{w + a}/{b}" and w + a + 1 != w * b + a else [f"{w}/{b} + {a}/{b}", f"{w} + {a}/{b} + 1/{b}"], f"1 is {b}/{b}", f"Took 1 as 1/{b}, or added a part")


@template("4.NF.B.3.b", "1e84f1 d533aa", "Write a mixed number as a sum")
def mixed_eq(r):
    b = r.choice([3, 4, 5, 6, 8, 10]); w = r.randint(1, 4); a = r.randint(1, b - 1); k = r.randrange(3)
    if k == 0:
        return ask(f"Write the missing number. {nb(f'{w} {a}/{b} = ?/{b}')}", w * b + a, f"{w} × {b} + {a}", wrong={w + a: "Added the whole number to the top", w * a: "Multiplied the whole number by the top", f"{w}{a}": "Wrote the digits side by side", w * b: "Left out the fraction part"})
    if k == 1:
        return ask(f"Write the missing number. {nb(f'{w} {a}/{b} = ?/{b} + {a}/{b}')}", w * b, f"{w} is {w * b}/{b}", wrong={w: "Kept the whole number as the top", w * b + a: "Counted the fraction part twice"})
    w += 1
    return ask(f"Write the missing number. {nb(f'{w} {a}/{b} = {w - 1} + ?/{b}')}", b + a, f"1 is {b}/{b}", wrong={a: "Lost one whole", 1 + a: "Took 1 as one part", w * b + a: "Changed all of it, not just one whole"})


@template("4.NF.B.3.c", "35f78f 32a33b", "Add mixed numbers")
def add_mixed(r):
    b = r.choice([3, 4, 5, 6, 8, 10, 12]); w, x = r.randint(1, 8), r.randint(1, 8); a, c = r.randint(1, b - 1), r.randint(1, b - 1); v = w + x + F(a + c, b)
    return ask(f"Work out {nb(f'{w} {a}/{b} + {x} {c}/{b}')}", mixed(v), f"Wholes: {w} + {x} = {w + x}. Fractions: {a}/{b} + {c}/{b} = {a + c}/{b}", wrong={mixed(w + x + F(a + c, 2 * b)): "Added the bottom numbers too", mixed(F(w + x)): "Left out the fractions", **({mixed(v - 1): "Did not carry the extra whole"} if a + c >= b else {})})


@template("4.NF.B.3.c", "80e84a d688c5", "Subtract mixed numbers")
def sub_mixed(r):
    b = r.choice([3, 4, 5, 6, 8, 10, 12]); w, x = r.randint(4, 9), r.randint(1, 3); a, c = r.sample(range(0, b), 2); c = c or 1; a = a if a != c else 0; v = w - x + F(a - c, b)
    return ask(f"Work out {nb(f'{w} {a}/{b} – {x} {c}/{b}' if a else f'{w} – {x} {c}/{b}')}", mixed(v), f"{w - 1} {a + b}/{b} – {x} {c}/{b}" if a < c else "Wholes, then parts", wrong={mixed(w - x + F(abs(a - c), b)): "Took the smaller fraction from the larger" if a else "Did not take a whole apart", mixed(v + 2 * x + F(2 * c, b)): "Added instead of subtracting", **({mixed(v + 1): "Did not take the whole it was made from"} if a < c else {})})


@template("4.NF.B.3.d", "123700 832d4e", "Add fractions in a story")
def add_story(r):
    b = r.choice([3, 4, 5, 6, 8, 10, 12]); a, c = r.randint(1, 2 * b - 1), r.randint(1, b - 1); a = a if a != b else 1; x, y = F(a, b), F(c, b); who = r.choice(KIDS); sh = lambda n: f"{n // b} {n % b}/{b}" if n > b else f"{n}/{b}"
    t, u = r.choice([(f"{who} walks {{}} {{}} in the morning and {{}} {{}} after lunch.", "mile"), (f"{who} uses {{}} {{}} of flour and {{}} {{}} of sugar.", "cup"), (f"{who} reads for {{}} {{}} on Monday and {{}} {{}} on Tuesday.", "hour")]); pl = lambda n: u + "s" * (n > b)
    return ask(f"{t.format(sh(a), pl(a), sh(c), pl(c))} How many {u}s is that in all?", mixed(x + y), f"{a}/{b} + {c}/{b}", wrong={f"{a + c}/{2 * b}": "Added the bottom numbers too", mixed(abs(x - y)): "Subtracted instead of adding"})


@template("4.NF.B.3.d", "80c881 63e768", "Subtract fractions in a story")
def sub_story(r):
    b = r.choice([3, 4, 5, 6, 8, 10, 12]); a = r.randint(2, 3 * b - 1); a += a % b == 0; c = r.randint(1, min(a, 2 * b) - 1); c = c if c != b else 1; who = r.choice(KIDS); x, y = F(a, b), F(c, b); sh = lambda n: f"{n // b} {n % b}/{b}" if n > b else f"{n}/{b}"
    t, u = r.choice([("has {} {} of ribbon and uses {} {}.", "yard"), ("has {} {} of milk and drinks {} {}.", "cup"), ("has {} {} of clay and gives away {} {}.", "pound")]); pl = lambda n: u + "s" * (n > b)
    return ask(f"{who} {t.format(sh(a), pl(a), sh(c), pl(c))} How many {u}s are left?", mixed(x - y), f"{a}/{b} – {c}/{b}", wrong={mixed(x + y): "Added instead of subtracting", **({mixed(a // b - c // b + F(abs(a % b - c % b), b)): "Took the smaller fraction from the larger"} if a % b < c % b else {})})


# ---- Fractions times whole numbers
def _unit_parts(r, over):
    b = r.choice([3, 4, 5, 6, 8, 10, 12]); a = r.randint(b + 1, 2 * b + 3) if over else r.randint(2, b - 1)
    if r.random() < .5:
        return ask(f"Write the missing number. {nb(f'{a}/{b} = __ × 1/{b}')}", a, f"{a} parts of 1/{b}", wrong={b: "Gave the bottom number", a * b: "Multiplied the top and bottom", **({a - b: "Took away a whole"} if over else {b - a: "Counted the parts that are missing"})})
    return ask(f"How many times do you add 1/{b} to make {a}/{b}?" if not over else f"How many pieces of 1/{b} make {mixed(F(a // b))} {a % b}/{b}?" if a % b else f"How many pieces of 1/{b} make {a // b}?", a, f"{a} parts of 1/{b}", wrong={b: "Gave the bottom number", **({a % b or 1: "Left out the wholes"} if over else {b - a: "Counted the parts that are missing"})})


@template("4.NF.B.4.a", "1df660", "Build a fraction less than 1")
def unit_under(r):
    return _unit_parts(r, False)


@template("4.NF.B.4.a", "42bbf9", "Build a fraction greater than 1")
def unit_over(r):
    return _unit_parts(r, True)


def _nab(r):
    b = r.choice([3, 4, 5, 6, 8, 10, 12]); return r.randint(2, 9), r.choice([x for x in range(2, b) if math.gcd(x, b) == 1] or [1]), b


@template("4.NF.B.4.b", "14047f", "Groups of a fraction as unit fractions")
def as_units(r):
    n, a, b = _nab(r)
    while a == 1:
        n, a, b = _nab(r)
    return ask(f"Write the missing number. {nb(f'{n} × {a}/{b} = __ × 1/{b}')}", n * a, f"{n} groups of {a} parts", wrong={n + a: "Added instead of multiplying", n: "Counted each group as one part", a: "Counted only one group"})


@template("4.NF.B.4.b", "4671de", "Multiply a fraction by a whole number")
def mul_frac(r):
    n, a, b = _nab(r); return ask(f"Work out {nb(f'{n} × {a}/{b}')}", mixed(F(n * a, b)), f"{n * a}/{b}", wrong={f"{n * a}/{n * b}": "Multiplied the bottom number too", f"{n} {a}/{b}": "Wrote them side by side", mixed(F(n + a, b)): "Added instead of multiplying"})


def _mul_story(r):
    n, a, b = _nab(r); who = r.choice(KIDS); f = f"{a}/{b}"
    t, q, u = r.choice([(f"{who} runs {f} of a mile on each of {n} days.", "How many miles in total?", "miles"), (f"Each of {n} people eats {f} of a pound of fish.", "How many pounds in total?", "pounds"), (f"One batch takes {f} of a cup of sugar. {who} makes {n} batches.", "How many cups in total?", "cups"), (f"{who} fills {n} jars with {f} of a liter each.", "How many liters in total?", "liters")])
    return t, q, u, n, a, b


@template("4.NF.B.4.c", "317f9c b54464", "Fractions times whole numbers in a story")
def mul_story(r):
    t, q, u, n, a, b = _mul_story(r); return ask(f"{t} {q}", mixed(F(n * a, b)), f"{n} × {a}/{b} = {n * a}/{b}", wrong={f"{n * a}/{n * b}": "Multiplied the bottom number too", f"{n} {a}/{b}": "Added the two numbers", mixed(F(n * a // b)) if n * a > b and n * a % b else str(n): "Left out the part that is not whole" if n * a > b and n * a % b else "Gave the whole number"})


@template("4.NF.B.4.c", "4d7712", "Choose an equation for a fraction story")
def mul_story_eq(r):
    t, q, u, n, a, b = _mul_story(r); return choose(r, f"{t} x is the number of {u} in total. Which is right?", f"x = {n} × {a}/{b}", {f"x = {n} + {a}/{b}": "Added instead of multiplying equal groups", f"x = {n} – {a}/{b}": "Subtracted instead of multiplying equal groups"}, "")


# ---- Tenths and hundredths
@template("4.NF.C.5", "09f9db", "Tenths as hundredths")
def tenths_hund(r):
    a = r.randint(1, 19)
    while a == 10:
        a = r.randint(1, 19)
    if r.random() < .6:
        return ask(f"Write the missing number. {nb(f'{a}/10 = ?/100')}", 10 * a, "Multiply the top and bottom by 10", wrong={a: "Kept the top the same", a + 90: "Added 90 to the top and bottom", 100 * a: "One zero too many"})
    return ask(f"Write the missing number. {nb(f'?/10 = {10 * a}/100')}", a, "Divide the top and bottom by 10", wrong={10 * a: "Kept the top the same", 100 * a: "Multiplied instead of dividing"})


@template("4.NF.C.5", "91c291", "Add tenths and hundredths")
def add_hund(r):
    a, c = r.randint(1, 9), r.randint(2, 79); p = [f"{a}/10", f"{c}/100"]; r.shuffle(p); v = 10 * a + c
    return ask(f"Work out {nb(' + '.join(p))}. Write it as a fraction.", f"{v}/100", f"{10 * a}/100 + {c}/100", accept=[mixed(F(v, 100))], wrong={f"{a + c}/100": "Added the tops without changing tenths to hundredths", f"{a + c}/110": "Added the tops and the bottoms", f"{a + c}/10": "Kept tenths"})


@template("4.NF.C.6", "dc3440", "Decimals on a number line")
def dec_line(r):
    top = r.choice([1, 2]); low = r.choice([0, 0, 1, 3]); k = r.choice([x for x in range(1, 10 * top) if x % 10]); fig = {"kind": "numberline", "parts": 10, "min": low, "max": low + top, "points": {"P": k}}; v = D(10 * low + k) / 10
    if r.random() < .6:
        return ask("What decimal is at P?", dec(v), "Each small part is 0.1", accept=[frac(F(10 * low + k, 10)), mixed(F(10 * low + k, 10))], wrong={dec(v + D("0.1")): "Counted the marks, not the parts", str(10 * low + k): "Left out the decimal point", dec(D(low) + D(k) / 100): "Took each part as 0.01"}, figure=fig)
    return ask("Q is halfway from P to the next mark on the right. What decimal is at Q?", dec(v + D("0.05")), f"Halfway from {dec(v)} to {dec(v + D('0.1'))}", wrong={dec(v + D("0.5")): "Added half of 1, not half of 0.1", dec(v): "Gave the decimal at P", dec(v + D("0.1")): "Went to the next mark"}, figure=fig)


def _dec_both(r, n, bottom):
    places = {10: 1, 100: 2}[bottom]; v = dec(D(n) / bottom); w = n // bottom; m = n % bottom; f = f"{n}/{bottom}" if not w else r.choice([f"{n}/{bottom}", f"{w} {m}/{bottom}"])
    if r.random() < .6:
        bad = {f"{n}.{bottom}": "Wrote the two numbers with a point between", dec(D(n) / bottom / 10): "One place too small", dec(D(n) / bottom * 10): "One place too big"}
        return ask(f"Write {f} as a decimal.", v, f"The last digit is in the {'tenths' if places == 1 else 'hundredths'} place", wrong=bad)
    return ask(f"Write {v if D(v).as_tuple().exponent == -places else f'{D(n) / bottom:.{places}f}'} as a fraction.", f if w else f"{n}/{bottom}", f"{n} {'tenths' if places == 1 else 'hundredths'}", wrong={f"{n}/{bottom * 10}": "One place too small", (f"{m}/{bottom}" if w else f"{n}/{bottom // 10}"): "Left out the whole number" if w else "One place too big", f"1/{n}": "Put the digits on the bottom"})


@template("4.NF.C.6", "86f60c", "Tenths as decimals")
def dec_tenths(r):
    n = r.randint(1, 89)
    while n % 10 == 0:
        n = r.randint(1, 89)
    return _dec_both(r, n, 10)


@template("4.NF.C.6", "269378", "Hundredths as decimals")
def dec_hund(r):
    n = r.choice([r.randint(1, 9), r.randint(11, 99), r.randint(101, 109), r.randint(111, 899)]); n += n % 10 == 0
    if n < 100 and r.random() < .5:
        return ask("The big square is 1. Write the shaded part as a decimal.", dec(D(n) / 100), f"{n} of 100 small squares", accept=[f"{n}/100"], wrong={dec(D(n) / 10): "Took each small square as a tenth", str(n): "Left out the decimal point", dec(D(100 - n) / 100): "Counted the white squares"}, figure={"kind": "hundredths", "shaded": [n]})
    return _dec_both(r, n, 100)


def _decs(r):
    w, t = r.choice([0, 0, 1, 4, 12]), r.randint(2, 9); return [f"{w}.{t}", f"{w}.{t - 1}{r.randint(1, 9)}", f"{w}.0{r.randint(1, 9)}", f"{w}.{t}{r.randint(1, 9)}", f"{w + 1}.{r.randint(0, 1)}{r.randint(1, 9)}"]


@template("4.NF.C.7", "f44fba", "Put decimals in order")
def order_decs(r):
    v = r.sample(_decs(r), 3); return ordered(r, "Order from least to greatest.", v, list(map(D, v)), "Compare ones, then tenths, then hundredths", "Ordered from greatest to least", ([int(x.split(".")[0]) * 1000 + int(x.split(".")[1]) for x in v], "Read the digits after the point as a whole number"))


@template("4.NF.C.7", "0bf728", "Compare decimals with a sign")
def sign_dec(r):
    if r.random() < .2:
        x = f"{r.randint(0, 9)}.{r.randint(1, 9)}"; v = [x, x + "0"]; r.shuffle(v)
    else:
        v = r.sample(_decs(r), 2)
    return _sign(*v, "Compare ones, then tenths, then hundredths")


@template("4.NF.C.7", "971e94", "Decimals of different wholes")
def dec_whole(r):
    # The everyday word first, the decimal beside it: the point is that the same
    # decimal of a longer path is a longer walk
    x, y = r.sample(KIDS, 2)
    words = {"0.5": "half", "0.25": "a quarter", "0.75": "three quarters"}
    a, b = r.choice([("0.5", "0.25"), ("0.5", "0.5"), ("0.75", "0.5"), ("0.25", "0.25"), ("0.75", "0.25")])
    n = r.choice([20, 40, 100]); k = r.choice([2, 3, 4]); u = "m"
    p, q = D(a) * n, D(b) * n * k
    right = y if q > p else x if p > q else "the same"
    why = {x: "Compared the decimals, not the lengths", y: "Chose the shorter walk", "the same": "Compared the decimals without looking at the size of the path"}
    return choose(r, f"{x} walks {words[a]} ({a}) of {an(n)} {u} path. {y} walks {words[b]} ({b}) of {an(n * k)} {u} path. Who walks further?",
                  right, {o: why[o] for o in (x, y, "the same") if o != right}, f"{dec(p)} {u} and {dec(q)} {u}")


# ---- Times as many
@template("4.OA.A.1", "3ab3de", "Read a multiplication as a comparison")
def read_compare(r):
    a, b = r.sample(range(3, 13), 2); p = a * b
    if r.random() < .5:
        return ask(f"{nb(f'{p} = {a} × {b}')}. So {p} is __ times as many as {b}. What is the missing number?", a, f"{a} groups of {b}", wrong={b: "Gave the number it is compared with", p - b: "Found how many more, not how many times", p: "Gave the larger number"})
    return choose(r, f"What does {nb(f'{p} = {a} × {b}')} tell you?", f"{p} is {a} times as many as {b}", {f"{p} is {a} more than {b}": "Read times as more than", f"{a} is {b} times as many as {p}": "Compared the wrong way round"}, "")


@template("4.OA.A.1", "87c73c", "Write a comparison as a multiplication")
def write_compare(r):
    a, b = r.sample(range(3, 13), 2); p = a * b; f = equations(f"{p} = {a} × {b}", f"{p} = {b} × {a}"); t = r.choice([f"{p} is {a} times as many as {b}.", f"{p} is {a} times as much as {b}."])
    return ask(f"{t} Write this as a multiplication equation.", f[0], "", accept=f[1:], wrong={f"{p} = {a} + {b}": "Added instead of multiplying", f"{b} = {a} × {p}": "Put the numbers in the wrong places", f"{p} × {a} = {b}": "Put the numbers in the wrong places"})


def _cmp_story(r):
    x, y = r.sample(KIDS, 2); a, b = r.randint(3, 9), r.randint(4, 25); t = r.choice(THINGS); return x, y, a, b, t


@template("4.OA.A.2", "b8565b", "Times as many: multiply")
def cmp_mul(r):
    x, y, a, b, t = _cmp_story(r); s = r.choice([f"{x} has {b} {t}. {y} has {a} times as many. How many does {y} have?", f"A pen costs ${b}. A bag costs {a} times as much. How many dollars is the bag?", f"A cat weighs {b} pounds. A dog weighs {a} times as much. How many pounds is the dog?"])
    return ask(s, a * b, f"{a} × {b}", wrong={a + b: "Added: found how many with more, not times as many", a * b + b: "Counted one group too many", a * b - b: "Counted one group too few"})


@template("4.OA.A.2", "b8565b 195e87", "Times as many, or more than")
def times_or_more(r):
    # The grade 4 mix-up: "9 times as many" read as "9 more than"
    x, y, a, b, t = _cmp_story(r)
    if r.random() < .5:
        z = r.choice([k for k in KIDS if k not in (x, y)])
        return ask(f"{x} has {b} {t}. {y} has {a} more than {x}. {z} has {a} times as many as {x}. How many more {t} does {z} have than {y}?",
                   a * b - a - b, f"{z} has {a * b}, {y} has {a + b}", wrong={a * b: f"Gave how many {z} has", a + b: f"Gave how many {y} has",
                   0: "Read times as many and more than as the same"})
    return choose(r, f"Which means {nb(f'{b} × {a}')}?", f"{a} times as many as {b}",
                  {f"{a} more than {b}": "Read times as many as more than", f"{b} more than {a}": "Read times as many as more than"}, "")


@template("4.OA.A.2", "81f35b", "Times as many: divide")
def cmp_div(r):
    x, y, a, b, t = _cmp_story(r); p = a * b; s, v, w = r.choice([(f"{x} has {p} {t}. That is {a} times as many as {y} has. How many does {y} have?", b, {p * a: "Multiplied instead of dividing", p - a: "Subtracted instead of dividing"}), (f"{x} has {p} {t} and {y} has {b}. How many times as many does {x} have?", a, {p - b: "Found how many more, not how many times", p + b: "Added", a + 1: "One too many"}), (f"A bag costs ${p}. That is {a} times as much as a pen. How many dollars is the pen?", b, {p * a: "Multiplied instead of dividing", p - a: "Subtracted instead of dividing"})])
    return ask(s, v, f"{p} ÷ {p // v}", wrong=w)


@template("4.OA.A.2", "195e87", "Choose an equation for times as many")
def cmp_eq(r):
    x, y, a, b, t = _cmp_story(r); p = a * b
    if r.random() < .5:
        return choose(r, f"{x} has {b} {t}. {y} has {a} times as many. {y} has n. Which is right?", f"n = {a} × {b}", {f"n = {a} + {b}": "Read times as more than", f"{a} × n = {b}": "Compared the wrong way round"}, "")
    return choose(r, f"{x} has {p} {t}. That is {a} times as many as {y}. {y} has n. Which is right?", f"{a} × n = {p}", {f"n = {a} × {p}": "Compared the wrong way round", f"{a} + n = {p}": "Read times as more than"}, "")


# ---- Stories with several steps
def _steps(r, kind):
    """(story, question, answer, working, what n is, wrong answers, two wrong right-hand sides)"""
    who, t = r.choice(KIDS), r.choice(THINGS)
    if kind == "mul":
        k = r.randrange(3); a, b, c = r.randint(4, 24), r.randint(12, 85), r.randint(15, 90)
        if k == 0:
            return f"{who} has {c} {t} and buys {a} boxes of {b}.", "How many now?", c + a * b, f"{c} + {a} × {b}", f"{who} has n now", {a * b: f"Left out the {c} at the start", (c + a) * b: "Added before multiplying"}, [f"{c} + {a} + {b}", f"({c} + {a}) × {b}"]
        if k == 1:
            return f"A shop has {a} boxes of {b} {t} and sells {c}." if a * b > c else f"A shop has {a + 5} boxes of {b} {t} and sells {c}.", "How many are left?", (a if a * b > c else a + 5) * b - c, f"{a if a * b > c else a + 5} × {b} – {c}", "n are left", {(a if a * b > c else a + 5) * b: "Stopped after multiplying", (a if a * b > c else a + 5) * b + c: "Added instead of subtracting"}, [f"{a if a * b > c else a + 5} × {b} + {c}", f"{a if a * b > c else a + 5} + {b} – {c}"]
        d = r.randint(3, 9); e = d + r.randint(3, 18)
        return f"Tickets are ${e} for adults and ${d} for children. {a} adults and {b} children go.", "How many dollars is that?", a * e + b * d, f"{a} × {e} + {b} × {d}", "It costs n dollars", {a * d + b * e: "Swapped the two prices", a * e: "Left out the children"}, [f"{a} × {d} + {b} × {e}", f"({a} + {b}) × {e}"]
    if kind == "div":
        d, q = r.randint(3, 9), r.randint(12, 150); n = d * q; k = r.randrange(2)
        if k == 0:
            c = r.randint(10, 90)
            return f"{who} has {big(n + c)} {t}, gives away {c} and puts the rest equally in {d} bags.", "How many are in each?", q, f"({n + c} – {c}) ÷ {d}", "Each bag has n", {n: "Stopped after subtracting", n - d: "Subtracted again instead of dividing"}, [f"({n + c} + {c}) ÷ {d}", f"({n + c} – {c}) × {d}"]
        c = r.randint(5, 60)
        return f"{who} shares {big(n)} {t} equally between {d} friends. Each friend already had {c}.", "How many does each have now?", q + c, f"{n} ÷ {d} + {c}", "Each friend has n now", {q: "Stopped after dividing", n + c: "Did not share them out"}, [f"{n} ÷ {d} – {c}", f"({n} + {c}) ÷ {d}"]
    a, b, c = r.randint(1200, 9800), r.randint(400, 4500), r.randint(200, 1100); u = r.choice([("people", "A town has", "people. {} move in and {} move away."), ("books", "A library has", "books, buys {} and gives away {}.")])
    return f"{u[1]} {big(a)} {u[2].format(big(b), big(c))}", f"How many {u[0]} are there now?", a + b - c, f"{a} + {b} – {c}", "Now it has n", {big(a + b): "Stopped after adding", big(a + b + c): "Added all the numbers", **({big(a - b - c): "Subtracted both"} if a > b + c else {})}, [f"{a} + {b} + {c}", f"{a} – {b} – {c}"]


def _solve(r, kind):
    s, q, v, work, _, w, _ = _steps(r, kind); return ask(f"{s} {q}", big(v), work, wrong={big(k) if isinstance(k, int) else k: x for k, x in w.items()})


def _equation(r, kind):
    s, q, v, work, n, _, bad = _steps(r, kind); why = "Used the wrong operation or order"
    return choose(r, f"{s} {n}. {nb('n = ?')}", work, {bad[0]: why, bad[1]: why}, "")


@template("4.OA.A.3", "6f0d3e 7e5610", "Several steps with multiplying")
def steps_mul(r):
    return _solve(r, "mul")


@template("4.OA.A.3", "3b7082 cbea54", "Several steps with dividing")
def steps_div(r):
    return _solve(r, "div")


@template("4.OA.A.3", "24e4f9", "Several steps with large numbers")
def steps_add(r):
    return _solve(r, "add")


@template("4.OA.A.3", "432f50 140c90", "Choose an equation: multiplying")
def steps_mul_eq(r):
    return _equation(r, "mul")


@template("4.OA.A.3", "8457db d26c91", "Choose an equation: dividing")
def steps_div_eq(r):
    return _equation(r, "div")


@template("4.OA.A.3", "7c9d2f", "Choose an equation: large numbers")
def steps_add_eq(r):
    return _equation(r, "add")


def _left(r, d, n, q, m, first, work, t):
    """The last step of a story that ends in a division with something left over."""
    k = r.randrange(3)
    if k == 0:
        return ask(f"{first} Each box holds {d} {t}. How many boxes are needed to hold them all?", q + 1, f"{work}, then {n} ÷ {d} is {q} with {m} left over", wrong={q: "Left out the box that is not full", m: "Gave what is left over", n: "Stopped before dividing"})
    if k == 1:
        return ask(f"{first} Each box holds {d} {t}. How many boxes can be completely filled?", q, f"{work}, then {n} ÷ {d} is {q} with {m} left over", wrong={q + 1: "Counted the box that is not full", m: "Gave what is left over", n: "Stopped before dividing"})
    return ask(f"{first} Each box holds {d} {t}. As many boxes as possible are filled. How many {t} are left over?", m, f"{work}, then {n} ÷ {d} is {q} with {m} left over", wrong={q: "Gave the number of boxes", d - m: "Found how many more are needed", n: "Stopped before dividing"})


@template("4.OA.A.3", "4eaabd e1589f", "Multiply, then think about what is left over")
def left_mul(r):
    while True:
        a, b, d = r.randint(3, 12), r.randint(12, 45), r.choice([4, 5, 6, 7, 8, 9]); n = a * b; q, m = divmod(n, d)
        if m and m != q:
            break
    who = r.choice(KIDS); return _left(r, d, n, q, m, f"{who} picks {b} apples from each of {a} trees.", f"{a} × {b} = {n}", "apples")


@template("4.OA.A.3", "b17b13 ec3925 165bed", "Add or subtract, then think about what is left over")
def left_add(r):
    while True:
        a, b, d = r.randint(120, 950), r.randint(40, 110), r.choice([4, 5, 6, 8, 9, 12]); plus = r.random() < .5; n = a + b if plus else a - b; q, m = divmod(n, d)
        if m and m != q:
            break
    who, t = r.choice(KIDS), r.choice(THINGS); return _left(r, d, n, q, m, f"{who} has {a} {t} and {'gets' if plus else 'sells'} {b}{' more' if plus else ''}.", f"{a} {'+' if plus else '–'} {b} = {n}", t)


@template("4.OA.A.3", "44a214", "Estimate an answer")
def estimate(r):
    a, b, c = r.randint(3, 9), 10 * r.randint(3, 9), 100 * r.randint(1, 4); e = r.choice([-1, 1]); t = r.choice(THINGS); plus = r.random() < .5 or a * b <= c; v = a * b + (c if plus else -c)
    return choose(r, f"{r.choice(KIDS)} has {a} boxes of {b + e} {t}{' and' if plus else ', and gives away'} {c - 2 * e}{' more' if plus else ''}. About how many {'is that' if plus else 'are left'}?", big(v), {big(a * b * 10 + (c if plus else -c)): "Put one zero too many in the multiplication", big(a + b + c if plus else a * b): "Added all the numbers" if plus else "Left out what was given away"}, f"{a} × {b} {'+' if plus else '–'} {c}")


# ---- Factors, multiples and patterns
@template("4.OA.B.4", "6c81ab", "Find multiples")
def multiples(r):
    d = r.randint(3, 9); g = [d * k for k in r.sample(range(3, min(100 // d, 14) + 1), r.choice([1, 2, 2]))]; bad = set()
    while len(bad) < 4 - len(g):
        x = d * r.randint(3, min(100 // d, 14)) + r.choice([-1, 1, 2]); x = x if r.random() < .6 else 10 * r.randint(1, 9) + d
        if x % d and x <= 100:
            bad.add(x)
    return which(r, f"Which are multiples of {d}?", g, sorted(bad), f"{d} divides them exactly", f"Did not check that {d} divides them exactly")


def _prime(n):
    return n > 1 and all(n % k for k in range(2, int(n ** .5) + 1))


@template("4.OA.B.4", "f548ce", "Prime and composite numbers")
def primes(r):
    P = [n for n in range(2, 100) if _prime(n)]; C = [n for n in range(4, 100) if not _prime(n)]; tricky = [9, 15, 21, 27, 33, 39, 49, 51, 57, 63, 69, 77, 81, 87, 91, 93]; k = r.choice([1, 2, 2]); good = r.sample(P, k); bad = r.sample(tricky, 2) + r.sample([x for x in C if x not in tricky], 1)
    if r.random() < .6:
        return which(r, "Which are prime?", good, bad[:4 - k], "A prime has only two factors, 1 and itself", "Chose the composite ones, or thought odd means prime")
    return which(r, "Which are composite?", bad[:k], r.sample(P, 4 - k), "A composite number has more than two factors", "Chose the prime ones")


@template("4.OA.B.4", "8970cb", "Factor pairs")
def factor_pairs(r):
    n = r.choice([12, 16, 18, 20, 24, 28, 30, 32, 36, 40, 42, 45, 48, 50, 54, 56, 60, 63, 64, 66, 70, 72, 75, 80, 84, 90, 96, 100]); f = [x for x in range(1, n + 1) if n % x == 0]; p = [(x, n // x) for x in f if x * x <= n]; k = r.randrange(2)
    if k == 0:
        return ask(f"How many factors does {n} have?", len(f), ", ".join(map(str, f)), wrong={len(f) - 2: "Left out 1 and the number itself", len(p): "Counted the pairs", len(f) - 1: "Left out one factor"})
    x, y = r.choice(p[1:]); i = p.index((x, y)); L = [f"{a} and {b}" for j, (a, b) in enumerate(p) if j != i]
    return ask(f"These pairs multiply to {n}: {'; '.join(L)}. One pair is missing. What is its smaller number?", x, f"{x} × {y} = {n}", wrong={y: "Gave the larger number", x + 1: f"That does not divide {n} exactly" if n % (x + 1) else "That pair is in the list"})


@template("4.OA.B.4", "a19972", "A number is a multiple of its factors")
def factor_multiple(r):
    while True:
        a, b = r.randint(3, 9), r.randint(4, 12); n = a * b
        if a != b and n <= 100:
            break
    if r.random() < .5:
        g = [x for x in range(2, 13) if n % x == 0 and x < n]; bad = [x for x in range(2, 13) if n % x]; k = min(len(g), 2)
        return which(r, f"{n} is a multiple of which numbers?", r.sample(g, k), r.sample(bad, 4 - k), f"{n} is a multiple of each of its factors", f"Those do not divide {n} exactly")
    return ask(f"{a} is a factor of a number. The number is between {n - a + 1} and {n + a - 1}. What is the number?", n, f"{a} × {b}", wrong={n + 1: f"Not a multiple of {a}", n - 1: f"Not a multiple of {a}", b: "Gave the other factor"})


@template("4.OA.C.5", "f14ddf", "Make a pattern from a rule")
def pattern(r):
    k = r.randrange(3); s = r.randint(2, 9)
    if k == 0:
        a, n = r.randint(1, 20), r.choice([5, 6]); v = a + s * (n - 1)
        return ask(f"Start at {a}. Add {s} each time. {a} is the 1st number. What is the {n}th?", v, ", ".join(str(a + s * i) for i in range(n)), wrong={v + s: "Went one step too far", v - s: "Stopped one step early", a + n: "Added the position"})
    if k == 1:
        a, m = r.randint(1, 5), r.choice([2, 3]); L = [a * m ** i for i in range(5)]
        return ask(f"Start at {a}. Multiply by {m} each time. {a} is the 1st number. What is the 5th?", L[4], ", ".join(map(str, L)), wrong={a + 4 * m: "Added instead of multiplying", L[3]: "Stopped one step early", L[4] * m: "Went one step too far"})
    a = r.randint(60, 120); return ask(f"Start at {a}. Subtract {s} each time. {a} is the 1st number. What is the 5th?", a - 4 * s, ", ".join(str(a - s * i) for i in range(5)), wrong={a - 5 * s: "Went one step too far", a - 3 * s: "Stopped one step early", a + 4 * s: "Added instead of subtracting"})


@template("4.OA.C.5", "d76ac6", "Something else about a pattern")
def features(r):
    k = r.randrange(3)
    if k == 0:
        a, s = r.randint(1, 9), r.choice([3, 5, 7, 9]); n = r.choice([7, 9, 10, 11, 13]); L = [a + s * i for i in range(n)]; w = r.choice(["even", "odd"]); v = sum((x % 2 == 0) == (w == "even") for x in L)
        return ask(f"A pattern starts {', '.join(map(str, L[:4]))} and adds {s} each time. How many of the first {n} numbers are {w}?", v, f"They go {'odd, even' if a % 2 else 'even, odd'}, {'odd, even' if a % 2 else 'even, odd'}, and so on: {v} of the first {n} are {w}", wrong={n: "Thought they are all the same", 2: "Counted only the numbers shown", n - v: "Counted the others"})
    if k == 1:
        a = r.randint(1, 9); n = r.choice([8, 10, 12, 15]); return ask(f"A pattern starts {a}, {a + 10}, {a + 20} and adds 10 each time. What is the ones digit of the {n}th number?", a, "Adding 10 does not change the ones digit", wrong={0: "Thought adding 10 makes the ones 0", a + 10 * (n - 1): "Gave the whole number"})
    a = r.choice([1, 2, 3, 4, 6, 7, 8, 9]); L = [a, a + 5, a + 10, a + 15]; n = r.choice([9, 11, 10, 12]); v = (a + 5 * (n - 1)) % 10
    return ask(f"A pattern starts {', '.join(map(str, L))} and adds 5 each time. What is the ones digit of the {n}th number?", v, f"The ones digits go {a % 10}, {(a + 5) % 10}, {a % 10}, {(a + 5) % 10}", wrong={(v + 5) % 10: "One step out", 5: "Gave the number added", 0: "Thought counting by 5 always ends in 5 or 0"})


# ---- Kinds of question from Illustrative Mathematics and Eureka Math (written here)
@template("4.NBT.B.5", "bb6ce8", "An area model of a 2-digit product")
def area_model(r):
    a1, a2, b1, b2 = r.randint(1, 9), r.randint(1, 9), r.randint(1, 9), r.randint(1, 9)
    a, b = 10 * a1 + a2, 10 * b1 + b2
    cells = [[a1 * 10 * b1 * 10, a2 * b1 * 10], [a1 * 10 * b2, a2 * b2]]
    i, j = r.randrange(2), r.randrange(2)
    ans = cells[i][j]
    shown = [[("" if (x, y) == (i, j) else f"{v:,}") for y, v in enumerate(row)] for x, row in enumerate(cells)]
    digits = [[a1 * b1, a2 * b1], [a1 * b2, a2 * b2]][i][j]
    return ask(f"The area model shows {a} × {b}. What number goes in the empty box?", ans,
               f"{[a1 * 10, a2][j]} × {[b1 * 10, b2][i]}", accept=[f"{ans:,}"],
               wrong={digits: "Left out the zeros of the tens" } if digits != ans else {},
               figure={"kind": "area", "cols": [a1 * 10, a2], "rows": [b1 * 10, b2], "cells": shown})


@template("4.NBT.B.5", "bb6ce8", "The best estimate of a product")
def estimate_mul(r):
    def near():
        while True:
            n = r.randint(12, 98)
            if n % 10 not in (0, 5):
                return n
    a, b = near(), near()
    best = round(a, -1) * round(b, -1)
    others = {f"{best // 10:,}": "Lost a zero", f"{best * 10:,}": "Added a zero too many"}
    return choose(r, f"Which is the best estimate of {a} × {b}?", f"{best:,}", others, f"About {round(a, -1)} × {round(b, -1)}")


@template("4.NF.C.5", "09f9db", "True or false: tenths and hundredths")
def tf_tenths(r):
    n = r.randint(1, 9); true = r.random() < .5
    other = f"{10 * n}/100" if true else r.choice([f"{n}/100", f"{n + 10}/100"])
    return true_false(f"{n}/10 = {other}", true, f"{n} tenths is {10 * n} hundredths",
                      "Thought tenths and hundredths with the same top are equal" if not true else "Did not see 1 tenth is 10 hundredths")
