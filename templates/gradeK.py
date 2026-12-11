"""Kindergarten. One very short instruction each, for an adult to read aloud."""
import pictures
from templates import *
from templates import nb
from templates.grade4 import which

SHAPES = ["circle", "square", "triangle", "rectangle", "hexagon"]
COUNT = ["circle", "square", "triangle", "star"]


def objects(*groups, **more):
    """Things to count: (how many, shape, arrangement, label)."""
    return {"kind": "objects", "groups": [{"n": n, "shape": s, "arrange": a, **({"label": l} if l else {}), **({"cols": c[0]} if c else {})} for n, s, a, l, *c in groups], **more}


def near(n, top=None):
    """Counting slips."""
    return {n + 1: "Counted one twice", **({n - 1: "Missed one"} if n > 1 else {})}


# ---- Counting
@template("K.CC.A.2", "85bcac", "Count on to 100")
def count_on(r):
    a = r.choice([r.randint(21, 95), 10 * r.randint(2, 9) + r.randint(6, 8)]); a = min(a, 96); k = r.choice([3, 3, 1]); L = [str(a + i) for i in range(5 if k == 3 else 4)]; L[k] = "__"
    return ask(f"Write the missing number. {nb(', '.join(L[:4]))}", a + k, f"Count on from {a}", wrong={a + k + 1: "Skipped a number", a + k - 1: "Said a number twice", **({(a + k) - 10: "Went back to the same ten"} if (a + k) % 10 == 0 else {})})


@template("K.CC.A.2", "0f188e", "Count on from a small number")
def count_on20(r):
    a = r.randint(2, 17); k = r.choice([1, 2, 3]); L = [str(a + i) for i in range(4)]; L[k] = "__"
    return ask(f"Write the missing number. {nb(', '.join(L))}", a + k, f"Count on from {a}", wrong={a + k + 1: "Skipped a number", a + k - 1: "Said a number twice", 1: "Started again from 1"})


@template("K.CC.A.3", "47cdf1", "Write how many")
def write_count(r):
    n, s = r.randint(6, 20), r.choice(COUNT); return ask("How many? Write the number.", n, f"Count them: {n}", wrong={**near(n), **({int(str(n)[::-1]): "Wrote the digits the wrong way round"} if n > 11 else {})}, figure=objects((n, s, "line", "")))


@template("K.CC.A.3", "eaa301", "None is zero")
def zero(r):
    n = r.randint(2, 6); t = r.choice(["apples", "grapes", "cookies", "berries"]); who = r.choice(KIDS)
    if r.random() < .5:
        return ask(f"{who} has {n} {t} and eats all {n}. How many are left?", 0, "None left is 0", wrong={n: "Gave the number eaten", 1: "Thought one is left"})
    s, o = r.sample(COUNT, 2); return ask(f"How many {o}s?", 0, f"There are no {o}s", wrong={n: f"Counted the {s}s"}, figure=objects((n, s, "scatter", "")))


@template("K.CC.A.3", "ef66c6", "Write a number to 20")
def write20(r):
    n = r.choice([r.randint(11, 20), r.randint(11, 20), r.randint(0, 10)]); w = {int(str(n)[::-1]): "Wrote the digits the wrong way round"} if n > 10 else {}
    return ask(f"Write the number {words(n)}.", n, f"{n}", wrong={**w, **({(n - 10) * 10: f"Mixed up {words(n)} and {words((n - 10) * 10)}"} if 12 < n < 20 else {})})


@template("K.CC.A.3", "ad9ed2", "Write a number to 9")
def write9(r):
    n = r.randint(0, 9)
    if r.random() < .5:
        return ask(f"Write the number {words(n)}.", n, f"{n}")
    n = r.randint(1, 8); return ask(f"What number comes after {n}?", n + 1, f"{n}, {n + 1}", wrong={n - 1: "Gave the number before", n: "Gave the same number"})


@template("K.CC.B.4.b", "0a287b 77eec3", "Moving things does not change how many")
def same_either_way(r):
    # The same things, one child's in a line and the other's in a ring: the child has
    # to see that the arrangement changes nothing. Counting both is fine; it agrees.
    n, s = r.randint(4, 6), r.choice(COUNT)                   # few enough to count in a half-width line
    a, b = r.sample([k for k in KIDS if len(k) <= 4], 2)
    return choose(r, f"{a}'s {s}s are in a line, {b}'s in a ring. Who has more?", "Same",
                  {a: "Thought a line has more", b: "Thought a ring has more"},
                  "The same number, just moved", figure=objects((n, s, "line", a), (n, s, "circle", b)))


@template("K.CC.B.4.b", "f94841", "The last number is how many")
def last_number(r):
    # The last number said when counting tells how many
    n, s, who = r.randint(4, 9), r.choice(COUNT), r.choice(KIDS)
    return ask(f"{who} counted the {s}s. How many {s}s are there?", n, "The last number tells how many",
               wrong={1: "Gave the first number", n + 1: "Gave the next number"}, figure=objects((n, s, "line", "")))


@template("K.CC.B.4.c", "688e70", "One more")
def one_more(r):
    n, s = r.randint(3, 12), r.choice(COUNT); t = r.choice(THINGS)
    if r.random() < .5:
        n = min(n, 9); return ask(f"Draw one more {s}. How many are there now?", n + 1, f"{n}, then {n + 1}", wrong={n: "Did not count the new one", n + 2: "Counted one too many", 1: "Gave only the new one"}, figure=objects((n, s, "line", "")))
    return ask(f"There are {n} {t}. Put in one more. How many now?", n + 1, f"{n}, then {n + 1}", wrong={n: "Did not count the new one", n - 1: "Took one away", n + 2: "Counted one too many"})


def _count(r, lo, hi, how, **kw):
    n, s = r.randint(lo, hi), r.choice(COUNT); return ask(f"How many {s}s?", n, f"Count them: {n}", wrong=near(n), figure=objects((n, s, how, "", *kw.get("cols", ()))))


@template("K.CC.B.5", "d80041", "Count things spread out")
def count_scatter(r):
    return _count(r, 5, 10, "scatter")


@template("K.CC.B.5", "4e127b", "Count up to 20 things")
def count20(r):
    a, b = r.sample(COUNT, 2); m, n = r.randint(4, 10), r.randint(4, 10)
    return ask("How many shapes in all?", m + n, f"Count them all: {m + n}", wrong={**near(m + n), m: f"Counted only the {a}s", n: f"Counted only the {b}s"}, figure=objects((m, a, "line", ""), (n, b, "line", "")))


@template("K.CC.B.5", "1c553f", "Count things in a circle")
def count_circle(r):
    return _count(r, 6, 14, "circle")


@template("K.CC.B.5", "f8ac25", "Count things in a line")
def count_line(r):
    return _count(r, 8, 20, "line")


@template("K.CC.B.5", "ab48b7", "Count things in rows")
def count_rows(r):
    a, b = r.choice([(2, 3), (3, 2), (2, 4), (4, 2), (3, 3), (5, 2), (4, 3), (3, 4), (5, 3), (4, 4), (5, 4)]); s = r.choice(COUNT)
    return ask(f"How many {s}s?", a * b, f"Count them: {a * b}", wrong={**near(a * b), a + b - 1: "Counted only around the edge", a: "Counted only one row"}, figure=objects((a * b, s, "array", "", a)))


def _groups(r, want):
    """Three lettered groups, for which has most or fewest."""
    n = r.sample(range(2, 10), 3); s = r.sample(COUNT, 3); fig = objects(*[(k, x, "line", a) for k, x, a in zip(n, s, "ABC")])
    i = n.index(max(n) if want == "most" else min(n)); j = n.index(min(n) if want == "most" else max(n)); return n, i, j, fig


@template("K.CC.C.6", "61fbfd", "Find the group with the most")
def most(r):
    n, i, j, fig = _groups(r, "most"); return ask("Which row has the most? Write its letter.", "ABC"[i], f"{n[i]} is the most", wrong={"ABC"[j]: "Mixed up most and fewest", "ABC"[3 - i - j]: "Did not count every row"}, figure=fig)


@template("K.CC.C.6", "b7ed56", "Find the group with the fewest")
def fewest(r):
    n, i, j, fig = _groups(r, "fewest"); return ask("Which row has the fewest? Write its letter.", "ABC"[i], f"{n[i]} is the fewest", wrong={"ABC"[j]: "Mixed up fewest and most", "ABC"[3 - i - j]: "Did not count every row"}, figure=fig)


@template("K.CC.C.6", "80c711", "Find the groups that are the same")
def same(r):
    a, b = r.sample(range(3, 10), 2); L = [a, a, b]; r.shuffle(L); s = r.sample(COUNT, 3); g = [x for x, n in zip("ABC", L) if n == a]; o = [x for x in "ABC" if x not in g][0]
    return ask("Which two rows have the same number? Write both letters.", ", ".join(g), f"Both have {a}", wrong={", ".join(sorted([x, o])): "Did not count every row" for x in g}, figure=objects(*[(k, x, "line", c) for k, x, c in zip(L, s, "ABC")]))


@template("K.CC.C.7", "96c682", "Compare numbers to 10")
def compare(r):
    n = r.sample(range(1, 11), 3); g = r.random() < .6; v, w = (max(n), min(n)) if g else (min(n), max(n)); m = sum(n) - v - w
    return ask(f"Which number is the {'greatest' if g else 'least'}? {nb('   '.join(map(str, n)))}", v, "Count up: the greatest comes last", wrong={w: "Mixed up greatest and least", m: "Chose the middle number"})


# ---- Shapes
LIKE = {"sphere": ["a ball", "an orange", "a marble"], "box": ["a brick", "a cereal box", "a shoe box"], "cylinder": ["a can of soup", "a drum", "a candle"], "cone": ["a party hat", "an ice cream cone"]}


@template("K.G.A.1", "3938ec", "Shapes around us")
def around(r):
    if r.random() < .5:
        s = r.sample(list(LIKE), 4); i = r.randrange(4); return ask(f"Which is shaped like {r.choice(LIKE[s[i]])}?", "ABCD"[i], f"A {s[i]}", wrong={"ABCD"[k]: f"That one is shaped like {LIKE[s[k]][0]}" for k in range(4) if k != i}, figure={"kind": "solids", "items": [{"solid": x, "label": a} for x, a in zip(s, "ABCD")]})
    t, v, bad = r.choice([("a clock face", "circle", ["square", "triangle"]), ("a door", "rectangle", ["circle", "triangle"]), ("a wheel", "circle", ["rectangle", "triangle"]), ("a slice of pizza", "triangle", ["circle", "square"]), ("a dollar bill", "rectangle", ["triangle", "circle"]), ("a coin", "circle", ["square", "rectangle"]), ("a page in a book", "rectangle", ["circle", "triangle"])])
    return choose(r, f"What shape is {t}?", v, {x: "That is a different shape" for x in bad}, "")


@template("K.G.A.1", "2ad934", "Above, below and beside")
def position(r):
    c, *o = r.sample(["circle", "square", "triangle", "star", "hexagon"], 5); at = {"above": (.5, 1.12), "below": (.5, 0), "left of": (.05, .5), "right of": (.95, .5)}; pos = list(at); d = dict(zip(pos, o)); lab = dict(zip(pos, r.sample("ABCD", 4))); w = r.choice(pos); opp = {"above": "below", "below": "above", "left of": "right of", "right of": "left of"}[w]
    say = {"above": "above", "below": "below", "left of": "to the left of", "right of": "to the right of"}[w]
    return ask(f"Which shape is {say} the {c}?", lab[w], f"The {d[w]}", accept=[d[w]], wrong={lab[opp]: f"Mixed up {w.split()[0]} and {opp.split()[0]}", d[opp]: f"Mixed up {w.split()[0]} and {opp.split()[0]}", **{lab[p]: "Chose a different place" for p in pos if p not in (w, opp)}},
               figure={"kind": "flat", "items": [{"shape": c, "x": .5, "y": .5, "size": .5}] + [{"shape": d[p], "label": lab[p], "x": at[p][0], "y": at[p][1], "size": .5} for p in pos]})


def _find(r, want):
    s = [want] + r.sample([x for x in ["circle", "square", "triangle", "rectangle", "hexagon", "star", "pentagon"] if x != want and {x, want} != {"square", "rectangle"}], 3); r.shuffle(s); i = s.index(want)
    return ask(f"Find the {want}. Write its letter.", "ABCD"[i], f"{'It is round' if want == 'circle' else 'It can be turned any way'}", wrong={"ABCD"[k]: f"That is a {s[k]}" for k in range(4) if k != i}, figure={"kind": "flat", "items": [{"shape": x, "label": a, "turn": 0 if x == "circle" else r.choice([0, 20, 45, 160, 200]), "size": r.choice([.75, .9, 1])} for x, a in zip(s, "ABCD")]})


@template("K.G.A.2", "742ff2", "Find the circle")
def find_circle(r):
    return _find(r, "circle")


@template("K.G.A.2", "d6a100", "Find the rectangle")
def find_rectangle(r):
    return _find(r, "rectangle")


@template("K.G.A.2", "edb08b", "Find the square")
def find_square(r):
    return _find(r, "square")


@template("K.G.A.2", "0dee77", "Find the triangle")
def find_triangle(r):
    return _find(r, "triangle")


def _name(r, turn, size):
    s = r.choice(SHAPES[1:] if turn else SHAPES); bad = r.sample([x for x in SHAPES if x != s and {x, s} != {"square", "rectangle"}], 2)
    return choose(r, "What shape is this?", s, {b: "That is a different shape" for b in bad}, "", figure={"kind": "flat", "items": [{"shape": s, "turn": r.choice([20, 45, 70, 110, 160]) if turn else 0, "size": r.choice([.35, .5]) if size else 1}]})


@template("K.G.A.2", "813238", "Name a turned shape")
def name_turned(r):
    return _name(r, True, False)


@template("K.G.A.2", "2754c1", "Name a shape of any size")
def name_sized(r):
    if r.random() < .5:
        return _name(r, False, True)
    s = r.choice(SHAPES); z = [1, .6, .4]; r.shuffle(z); o = r.choice([x for x in SHAPES if x != s and {x, s} != {"square", "rectangle"}]); k = r.randrange(4); L = [(s, x) for x in z]; L.insert(k, (o, .8))
    return ask(f"Which one is not a {s}?", "ABCD"[k], f"The others are all {s}s, big and small", wrong={"ABCD"[i]: "Size does not change the shape" for i in range(4) if i != k}, figure={"kind": "flat", "items": [{"shape": a, "size": b, "label": c} for (a, b), c in zip(L, "ABCD")]})


@template("K.G.A.2", "9a476e", "Count one kind of shape")
def name_both(r):
    s = r.choice(["square", "triangle", "rectangle", "hexagon"]); n = r.choice([2, 3, 4]); o = r.sample([x for x in ["circle", "triangle", "hexagon", "star", "pentagon", "square"] if x != s and {x, s} != {"square", "rectangle"}], 2); L = [s] * n + [r.choice(o) for _ in range(6 - n)]; r.shuffle(L)
    return ask(f"How many {s}s?", n, "Big or small, turned or not", wrong={6: "Counted every shape", n - 1: "Missed a small or turned one", 6 - n: "Counted the others"}, figure={"kind": "flat", "items": [{"shape": x, "turn": r.choice([0, 25, 45, 170]), "size": r.choice([.55, .8, 1])} for x in L]})


def _flat_solid(r, flat):
    k = r.choice([1, 2]); a = [{"shape": x} for x in r.sample(["circle", "square", "triangle", "rectangle"], k if flat else 4 - k)]
    b = [{"solid": x} for x in r.sample(["cube", "sphere", "cone", "cylinder", "box"], 4 - len(a))]; L = a + b; r.shuffle(L); g = [c for c, x in zip("ABCD", L) if ("shape" in x) == flat]; o = [c for c in "ABCD" if c not in g]
    return ask(f"Which are {'flat' if flat else 'solid'} shapes? Write all the letters.", ", ".join(g), "Flat shapes can be drawn on paper. Solid shapes can be held", wrong={", ".join(o): "Mixed up flat and solid", "ABCD": "Chose every shape"}, figure={"kind": "solids", "items": [{**x, "label": c} for x, c in zip(L, "ABCD")]})


@template("K.G.A.3", "dc8831", "Find the flat shapes")
def flat(r):
    return _flat_solid(r, True)


@template("K.G.A.3", "9eae2b", "Find the solid shapes")
def solid(r):
    return _flat_solid(r, False)


@template("K.G.B.4", "2b3231", "Count sides or corners")
def sides(r):
    s, n = r.choice([("triangle", 3), ("square", 4), ("rectangle", 4), ("hexagon", 6), ("pentagon", 5)]); w = r.choice(["sides", "corners"])
    return ask(f"How many {w}?", n, f"Count them: {n}", wrong=near(n), figure={"kind": "flat", "items": [{"shape": s, "turn": r.choice([0, 20, 45, 180])}]})


@template("K.G.B.4", "7ea56e", "What solids are like")
def solids_like(r):
    roll, not_ = ["sphere", "cylinder", "cone"], ["cube", "box", "pyramid"]; k = r.randrange(2)
    q, good, bad, why = [("Which can roll? Write all the letters.", roll, not_, "Round ones can roll"), ("Which have a point at the top? Write all the letters.", ["cone", "pyramid"], ["cube", "box", "sphere", "cylinder"], "It comes to a point")][k]
    n = r.choice([1, 2]); L = r.sample(good, n) + r.sample(bad, min(4 - n, len(bad))); r.shuffle(L); g = [c for c, x in zip("ABCD", L) if x in good]
    return ask(q, ", ".join(g), why, wrong={", ".join(c for c in "ABCD"[:len(L)] if c not in g): "Chose the other ones", "ABCD"[:len(L)]: "Chose every shape", **({c: "Found only one of them" for c in g} if n > 1 else {})}, figure={"kind": "solids", "items": [{"solid": x, "label": c} for x, c in zip(L, "ABCD")]})


JOIN = [("square", [[(0, 0), (2, 0), (2, 2)], [(0, 0), (2, 2), (0, 2)]]), ("rectangle", [[(0, 0), (3.4, 0), (3.4, 2)], [(0, 0), (3.4, 2), (0, 2)]]), ("rectangle", [[(0, 0), (2, 0), (2, 2), (0, 2)], [(2, 0), (4, 0), (4, 2), (2, 2)]]), ("triangle", [[(0, 0), (2, 0), (2, 3)], [(2, 0), (4, 0), (2, 3)]]), ("square", [[(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)] for x in (0, 1) for y in (0, 1)]), ("rectangle", [[(x, 0), (x + 1, 0), (x + 1, 2), (x, 2)] for x in (0, 1, 2)])]


@template("K.G.B.6", "e72e9e", "Join small shapes")
def join(r):
    v, parts = r.choice(JOIN); n = len(parts); one = {3: "triangles", 4: "squares" if len(parts) != 3 else "rectangles"}[len(parts[0])]
    if r.random() < .5:
        return ask(f"How many {one} make the big shape?", n, f"Count them: {n}", wrong={n + 1: "Counted the big shape too", 1: "Counted only the big shape"}, figure={"kind": "diagram", "parts": [{"poly": p} for p in parts]})
    return choose(r, "What big shape do these make?", v, {x: "Named the small shapes" if x + "s" == one else "That is a different shape" for x in ["circle", "triangle" if v != "triangle" else "rectangle"]}, "", figure={"kind": "diagram", "parts": [{"poly": p} for p in parts]})


# ---- Comparing and sorting
def _measure(r, more):
    if r.random() < .5:
        n = r.sample([3, 4, 5, 7, 8, 9], 3); i, j = n.index(max(n) if more else min(n)), n.index(min(n) if more else max(n))
        return ask(f"Which is the {'longest' if more else 'shortest'}?", "ABC"[i], "Look at where each one ends", wrong={"ABC"[j]: "Mixed up longest and shortest", "ABC"[3 - i - j]: "Chose the middle one"}, figure={"kind": "lengths", "items": [{"label": a, "length": x} for a, x in zip("ABC", n)]})
    a, b = r.sample("ABCDEF", 2); h = r.choice(["left", "right"]); hv, lt = (a, b) if h == "left" else (b, a)
    return ask(f"Which is {'heavier' if more else 'lighter'}?", hv if more else lt, "The heavier side goes down", wrong={lt if more else hv: "Mixed up heavier and lighter", "same": "Thought they are the same"}, figure={"kind": "balance", "left": a, "right": b, "heavier": h})


@template("K.MD.A.2", "fbd247", "Longest or heavier")
def more_of(r):
    return _measure(r, True)


@template("K.MD.A.2", "75eff2", "Shortest or lighter")
def less_of(r):
    return _measure(r, False)


@template("K.MD.B.3", "b8e1e8", "Sort shapes")
def sort_shapes(r):
    a, b, c = r.sample(["circle", "square", "triangle", "star"], 3); n = [r.randint(2, 6) for _ in range(3)]
    return ask(f"How many are not {a}s?", n[1] + n[2], f"{n[1]} {b}s and {n[2]} {c}s", wrong={n[0]: f"Counted the {a}s", sum(n): "Counted every shape", n[1]: f"Counted only the {b}s", n[2]: f"Counted only the {c}s"}, figure=objects(*[(k, s, "scatter", "") for k, s in zip(n, (a, b, c))], mixed=True))


@template("K.MD.B.3", "7c6016", "Count one kind")
def count_kind(r):
    a, b = r.sample(COUNT, 2); m, n = r.sample(range(3, 11), 2)
    return ask(f"How many {a}s?", m, f"Count only the {a}s", wrong={n: f"Counted the {b}s", m + n: "Counted every shape", m - 1: "Missed one"}, figure=objects((m, a, "scatter", ""), (n, b, "scatter", ""), mixed=True))


@template("K.MD.B.3", "17c755", "Put groups in order")
def order_groups(r):
    n = r.sample(range(1, 10), 3); s = r.sample(COUNT, 3); o = [x for _, x in sorted(zip(n, "PQR"))]
    return ask("Write the letters in order, from fewest to most.", ", ".join(o), ", ".join(map(str, sorted(n))), accept=["".join(o), " ".join(o)], wrong={", ".join(o[::-1]): "Went from most to fewest"}, figure=objects(*[(k, x, "line", a) for k, x, a in zip(n, s, "PQR")]))


# ---- Ten and some more
@template("K.NBT.A.1", "ec5ef2", "Ten and some more make a number")
def compose(r):
    k, who, t = r.randint(1, 9), r.choice(KIDS), r.choice(THINGS)
    return ask(f"{who} has 10 {t}. {HE[who].capitalize()} gets {k} more. How many {t} does {HE[who]} have now?", 10 + k, f"10 and {k} is {10 + k}", wrong={int(f"10{k}"): "Wrote the two numbers side by side", k: "Left out the ten", 9 + k: "Counted the ten again"})


@template("K.NBT.A.1", "d2918c", "Take a number apart into ten and more")
def decompose(r):
    k, t = r.randint(1, 9), r.choice(THINGS)
    return ask(f"There are {10 + k} {t}. 10 are in a bag. How many are not in the bag?", k, f"{10 + k} is 10 and {k}",
               wrong={10 + k: "Gave the whole number", 10: "Gave the ten in the bag", k + 1: "One too many"})


@template("K.NBT.A.1", "901c35", "Read a teen number from ten-frames")
def teen_frame(r):
    k = r.randint(1, 9); return ask("How many dots?", 10 + k, f"A full ten and {k} more", wrong={k: "Left out the full ten", 9 + k: "Missed one", 11 + k: "Counted one twice", 20: "Counted the empty boxes"}, figure={"kind": "tenframe", "n": [10, k]})


@template("K.NBT.A.1", "b2046c", "Add to ten")
def compose_eq(r):
    k = r.randint(1, 9); return ask(f"Write the missing number. {nb(f'10 + {k} = __' if r.random() < .5 else f'{k} + 10 = __')}", 10 + k, f"10 and {k} is {10 + k}", wrong={int(f"10{k}"): "Wrote the two numbers side by side", k: "Left out the ten", 10 - k: "Took away"})


@template("K.NBT.A.1", "177046", "Write a teen number as ten and more")
def decompose_eq(r):
    k = r.randint(1, 9)
    if r.random() < .7:
        return ask(f"Write the missing number. {nb(f'{10 + k} = 10 + __')}", k, f"{10 + k} is 10 and {k}", wrong={10 + k: "Gave the whole number", 20 + k: "Added ten again"})
    return ask(f"Write the missing number. {nb(f'{10 + k} = __ + {k}')}", 10, f"{10 + k} is 10 and {k}", wrong={1: "Gave the digit, not what it is worth", 10 + k: "Gave the whole number"})


# ---- Adding and taking away
def _add(r, top=10):
    a = r.randint(1, top - 1); return a, r.randint(1, top - a)


def _pic(r, a, b):
    s, t = r.sample(COUNT, 2); return s, t, objects((a, s, "line", ""), (b, t, "line", ""))


@template("K.OA.A.1", "39fb55", "Write adding")
def add_expr(r):
    a, b = _add(r); s, t, fig = _pic(r, a, b); return ask("Write a number sentence with + for the picture.", f"{a} + {b}", f"{a} and {b}", accept=[f"{b} + {a}", f"{a} + {b} = {a + b}", f"{b} + {a} = {a + b}"], wrong={f"{a} – {b}": "Wrote taking away", a + b: "Wrote only the answer"}, figure=fig)


@template("K.OA.A.1", "2ad5b1", "Finish an adding sentence")
def add_eq(r):
    # Kindergarten puts together and asks how many in all; a missing part (3 + __ = 8)
    # is grade 1, and in kindergarten only on a number bond
    a, b = _add(r); s, t, fig = _pic(r, a, b)
    return ask(f"How many in all? {nb(f'{a} + {b} = __')}", a + b, f"{a} + {b} = {a + b}",
               wrong={a: "Gave a number that is already there", a + b + 1: "Counted one twice"}, figure=fig)


@template("K.OA.A.1", "895a23", "Write taking away")
def sub_expr(r):
    a = r.randint(4, 10); b = r.randint(2, a - 1)
    t, where, go = r.choice([("birds", "sit on a fence", "fly away"), ("frogs", "sit on a log", "hop away"),
                             ("ducks", "swim in a pond", "swim away"), ("cats", "sit on a wall", "run away")])
    return ask(f"{a} {t} {where}. {b} {go}. Write a number sentence with –.", f"{a} – {b}", f"{a} take away {b}", accept=[f"{a} – {b} = {a - b}"], wrong={f"{a} + {b}": "Wrote adding", f"{b} – {a}": "Wrote the numbers the wrong way round", a - b: "Wrote only the answer"})


@template("K.OA.A.1", "3ecee7", "Finish a taking-away sentence")
def sub_eq(r):
    a = r.randint(3, 10); b = r.randint(1, a - 1); s = r.choice(COUNT)
    return ask(f"There are {a} {s}s. Cross out {b}. How many are left? {nb(f'{a} – {b} = __')}", a - b, f"{a} take away {b} is {a - b}", wrong={a: "Took nothing away", b: "Gave the number taken away", a - b + 1: "Took away one too few"}, figure=objects((a, s, "line", "")))


@template("K.OA.A.2", "10c585", "Add within 10")
def add10(r):
    a, b = _add(r); return ask(f"{nb(f'{a} + {b} = __')}", a + b, f"Start at {a} and count on {b}", wrong={a + b - 1: "Counted the first number again", a + b + 1: "Counted one too many", abs(a - b): "Took away"})


@template("K.OA.A.2", "5c48ad", "Take away within 10")
def sub10(r):
    a = r.randint(3, 10); b = r.randint(1, a); return ask(f"{nb(f'{a} – {b} = __')}", a - b, f"Start at {a} and count back {b}", wrong={a - b + 1: "Counted the first number again", a + b: "Added", a - b - 1: "Counted back one too many"} if a > b else {1: "Counted the first number again", a + b: "Added"})


@template("K.OA.A.2", "f22b98", "Adding stories")
def add_story(r):
    a = r.randint(2, 8); b = r.randint(2, 10 - a); who = r.choice(KIDS); t = r.choice(THINGS); s = r.choice([f"{who} has {a} {t} and gets {b} more. How many now?", f"{a} ducks swim. {b} more come. How many ducks now?", f"{a} red cars and {b} blue cars. How many cars in all?"])
    return ask(s, a + b, f"{a} and {b} is {a + b}", wrong={abs(a - b): "Took away", a + b - 1: "Counted one too few", a + b + 1: "Counted one too many"})


@template("K.OA.A.2", "567548", "Taking-away stories")
def sub_story(r):
    a = r.randint(4, 10); b = r.randint(2, a - 1); who = r.choice(KIDS); s = r.choice([f"{who} has {a} grapes and eats {b}. How many are left?", f"{a} birds sit on a fence. {b} fly away. How many are left?", f"{who} has {a} {r.choice(THINGS)} and gives away {b}. How many are left?"])
    return ask(s, a - b, f"{a} take away {b} is {a - b}", wrong={a + b: "Added", b: "Gave the number taken away", a - b + 1: "Took away one too few"})


def _ways(r, n):
    good = [(a, n - a) for a in range(1, n)]; g = r.sample(good, r.choice([1, 2, 2])); bad = set()
    while len(bad) < 4 - len(g):
        a = r.randint(1, 9); b = n - a + r.choice([-1, 1])
        if b > 0:
            bad.add((a, b))
    f = lambda p: f"{p[0]} and {p[1]}"; return which(r, f"Which make {n}?", [f(x) for x in g], [f(x) for x in bad], f"The two parts must make {n}", "Did not count both parts together")


@template("K.OA.A.3", "272d96", "Ways to make 10")
def ways10(r):
    return _ways(r, 10)


@template("K.OA.A.3", "748cd8", "Ways to make a smaller number")
def ways9(r):
    return _ways(r, r.randint(5, 9))


def _part_eq(r, n):
    a = r.randint(1, n - 1); b = r.choice([x for x in range(1, n) if x != a])
    return ask(f"{nb(f'{n} = {a} + {n - a}')}. Now another way. {nb(f'{n} = {b} + __')}", n - b, f"{b} and {n - b} make {n}", wrong={n - a: "Copied the first way", n: "Gave the whole number", n + b: "Added"})


@template("K.OA.A.3", "5d4318", "Write 10 in two ways")
def eq10(r):
    return _part_eq(r, 10)


@template("K.OA.A.3", "c7bb08", "Write a smaller number in two ways")
def eq9(r):
    return _part_eq(r, r.randint(4, 9))


@template("K.OA.A.4", "af9a99", "Fill the ten-frame")
def frame10(r):
    n = r.randint(1, 9); return ask("How many boxes are empty?", 10 - n, f"{n} and {10 - n} make 10", wrong={n: "Counted the dots that are there", 10: "Counted every box", 11 - n: "Counted one too many"}, figure={"kind": "tenframe", "n": [n]})


@template("K.OA.A.4", "e3d2b0", "How many more make 10")
def more10(r):
    n = r.randint(2, 9); who = r.choice(KIDS); t = r.choice(THINGS); return ask(r.choice([f"{who} has {n} {t}. How many more to have 10?", f"{n} and how many more make 10?"]), 10 - n, f"{n} and {10 - n} make 10", wrong={10 + n: "Added", n: "Gave the number already there", 11 - n: "Counted one too many"})


@template("K.OA.A.4", "3ad73d", "Finish a sum to 10")
def eq_to10(r):
    n = r.randint(1, 9); return ask(f"Write the missing number. {nb(r.choice([f'{n} + __ = 10', f'__ + {n} = 10', f'10 = {n} + __']))}", 10 - n, f"{n} and {10 - n} make 10", wrong={10 + n: "Added", n: "Copied the number", 11 - n: "Counted one too many"})


def _bond(r, whole):
    # A number bond as taught in many kindergartens: the whole joined to its two
    # parts, one part left empty
    a = r.randint(1, whole - 1)
    return ask("What is the missing number?", whole - a, f"{a} and {whole - a} make {whole}",
               wrong={whole: "Gave the whole", whole + a: "Added the whole and the part", a: "Copied the part that is there"},
               figure={"kind": "bond", "whole": whole, "parts": [a, None] if r.random() < .5 else [None, a]})


@template("K.OA.A.3", "748cd8", "Number bonds")
def bond(r):
    return _bond(r, r.randint(4, 9))


@template("K.OA.A.4", "e3d2b0", "Number bonds for 10")
def bond10(r):
    return _bond(r, 10)


@template("K.OA.A.5", "ed56ad", "Add within 5")
def add5(r):
    a = r.randint(0, 5); b = r.randint(0, 5 - a); return ask(f"{nb(f'{a} + {b} = __')}", a + b, f"{a} and {b} is {a + b}", wrong={a + b + 1: "Counted one too many", abs(a - b): "Took away", **({a + b - 1: "Counted one too few"} if a + b else {})})


@template("K.OA.A.5", "7d8ac5", "Take away within 5")
def sub5(r):
    a = r.randint(1, 5); b = r.randint(0, a); return ask(f"{nb(f'{a} – {b} = __')}", a - b, f"{a} take away {b} is {a - b}", wrong={a + b: "Added", a - b + 1: "Took away one too few", b: "Gave the number taken away"})


# ---- Kinds of question from Illustrative Mathematics and Eureka Math (written here)
@template("K.CC.C.6", "61fbfd 80c711", "Compare two ten-frames")
def frames_compare(r):
    a = r.randint(2, 10); b = a if r.random() < .25 else r.choice([x for x in range(1, 11) if x != a])
    right = "the top one" if a > b else "the bottom one" if b > a else "the same"
    others = {o: ("Did not count both frames" if o != "the same" else "Thought they had the same") for o in ("the top one", "the bottom one", "the same") if o != right}
    return choose(r, "Which frame has more dots?", right, others, f"{a} and {b}", figure={"kind": "tenframe", "n": [a, b]})
