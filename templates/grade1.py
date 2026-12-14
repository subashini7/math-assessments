"""Grade 1. One short instruction each; an adult may read it aloud."""
from templates import *
from templates import nb

SIDES = {"triangle": 3, "square": 4, "rectangle": 4, "trapezoid": 4, "hexagon": 6}


# ---- Geometry
@template("1.G.A.1", "a8e2fb", "What makes a shape that shape")
def defining(r):
    s, n = r.choice([("triangle", 3), ("square", 4), ("rectangle", 4), ("hexagon", 6)])
    # A square also has "4 sides", so its right answer is the only one with a 4 in it.
    right = "It has 4 equal sides" if s == "square" else f"It has {n} sides"
    other = r.sample([k for k in (3, 4, 5, 6) if k != n], 2)
    return choose(r, f"What is true of every {s}?", right,
                  {**{f"It has {k} sides": f"Wrong number of sides for a {s}" for k in other},
                   r.choice(["It is blue", "It is red", "It is big", "It is small"]): "Chose something that can change, not what makes the shape"}, "")


@template("1.G.A.1", "eb8d0c", "Count the sides or corners of a shape")
def sides(r):
    s, what = r.choice(list(SIDES)), r.choice(["sides", "corners"])
    n = SIDES[s]
    return ask(f"How many {what} does this shape have?", n, f"A {s} has {n} {what}",
               wrong={n - 1: "Missed one while counting", n + 1: "Counted one twice"},
               figure={"kind": "flat", "items": [{"shape": s, "turn": r.choice([0, 15, 30, 180])}]})


@template("1.G.A.1", "baa386", "Find a shape from its sides")
def find_shape(r):
    want = r.choice(["triangle", "hexagon", "square"])
    shapes = r.sample([s for s in ("triangle", "hexagon", "square", "circle", "pentagon") if s != want], 3) + [want]
    r.shuffle(shapes)
    n = SIDES[want]
    letter = "ABCD"[shapes.index(want)]
    return ask(f"Which shape has {n} straight sides? Write its letter.", letter, f"The {want} has {n} sides",
               figure={"kind": "flat", "items": [{"shape": s, "label": a, "turn": r.choice([0, 20, 340])}
                                                 for s, a in zip(shapes, "ABCD")]})


@template("1.G.A.2", "91c784 5fbfdb", "Count the small shapes that make a big one")
def compose(r):
    n = r.choice([2, 3, 4, 6])
    tri = lambda k: [[0, 0], list(lib.pictures._at(0, 0, 1, 60 * k)), list(lib.pictures._at(0, 0, 1, 60 * k + 60))]
    if r.random() < .5:
        parts, name = [{"poly": tri(k)} for k in range(n)], "triangles"
    else:
        # Squares in one row make a long thin rectangle, which align_and_crop.py
        # took for an answer box (student 2, sheet C). Three go in an L, which is
        # not a rectangle; the others in two rows.
        n = {2: 4}.get(n, n)
        cells = {3: [(0, 0), (1, 0), (0, 1)], 4: [(0, 0), (1, 0), (0, 1), (1, 1)],
                 6: [(x, y) for y in range(2) for x in range(3)]}[n]
        parts = [{"poly": [[x, y], [x + 1, y], [x + 1, y + 1], [x, y + 1]]} for x, y in cells]
        name = "squares"
    return ask(f"How many small {name} make this big shape?", n, f"Count them: {n}",
               wrong={n + 1: "Counted one twice", n - 1: "Missed one"}, figure={"kind": "diagram", "parts": parts})


@template("1.G.A.3", "d40094", "Four fourths make a whole")
def fourths(r):
    thing = r.choice(["pizza", "pie", "cake", "sandwich", "pancake"])
    w = r.choice(["fourths", "quarters"])
    return ask(f"A {thing} is cut into {w}. How many {w} make the whole {thing}?", 4, "4 fourths make 1 whole",
               accept=["four"], wrong={2: "Mixed up fourths and halves", 1: "Gave the number of wholes"})


@template("1.G.A.3", "213a7a", "Two halves make a whole")
def halves(r):
    thing = r.choice(["pizza", "pie", "cake", "sandwich", "pancake"])
    return ask(f"A {thing} is cut into halves. How many halves make the whole {thing}?", 2, "2 halves make 1 whole",
               accept=["two"], wrong={4: "Mixed up halves and fourths", 1: "Gave the number of wholes"})


@template("1.G.A.3", "b3bada", "More parts means smaller parts")
def smaller_share(r):
    thing, who = r.choice(["pizza", "pie", "cake", "pancake"]), r.sample(KIDS, 3)
    eats = {f"a whole {thing}": 4, f"one half of a {thing}": 2, f"one fourth of a {thing}": 1}
    parts = r.sample(list(eats), 3)
    most = r.random() < .5
    ans = who[parts.index((max if most else min)(parts, key=eats.get))]
    return ask(f"Three {thing}s are the same size. " + " ".join(f"{w} eats {p}." for w, p in zip(who, parts)) + f" Who eats the {'most' if most else 'least'}?", ans,
               "A fourth is smaller than a half",
               wrong={w: "Thought a fourth is bigger than a half" if eats[p] in (1, 2) and not (most and eats[p] == 2) else "Mixed up most and least" if eats[p] != 2 else "Chose the middle amount" for w, p in zip(who, parts) if w != ans})


# ---- Measurement and data
@template("1.MD.A.1", "e65034", "Compare two lengths using a third")
def indirect(r):
    a, b, c = r.sample(["pencil", "ribbon", "straw", "brush", "stick"], 3)
    longest = r.random() < .5
    return ask(f"The {a} is longer than the {b}. The {b} is longer than the {c}. Which is the "
               f"{'longest' if longest else 'shortest'}?", a if longest else c, f"{a}, then {b}, then {c}",
               accept=[f"the {a if longest else c}"],
               wrong={c if longest else a: "Mixed up longest and shortest", b: "Chose the middle one"})


@template("1.MD.A.1", "ef4dba", "Put three lengths in order")
def order_lengths(r):
    ls = r.sample([3, 5, 7, 9], 3)
    # P, Q, R rather than A, B, C: the marker treats lists of A-H as sets, and here order counts.
    by = [x for _, x in sorted(zip(ls, "PQR"))]
    return ask("Write the letters in order, from shortest to longest.", ", ".join(by), "Compare where each strip ends",
               accept=["".join(by), " ".join(by)], wrong={", ".join(by[::-1]): "Ordered from longest to shortest"},
               figure={"kind": "lengths", "items": [{"label": a, "length": n} for a, n in zip("PQR", ls)]})


@template("1.MD.A.2", "c325c5", "Measure with blocks laid end to end")
def blocks_long(r):
    n = r.randint(4, 10)
    return ask("How many blocks long is the strip?", n, f"Count the blocks: {n}",
               wrong={n + 1: "Counted one twice", n - 1: "Missed one"},
               figure={"kind": "lengths", "units": True, "items": [{"length": n}]})


@template("1.MD.A.2", "67bf1a", "Measure with no gaps or overlaps")
def no_gaps(r):
    n = r.randint(4, 6)
    w = 9 / n                                                          # one block; the strip is 9 wide
    kinds = r.sample(["right", "gaps", "overlap"], 3)
    parts = []
    for row, kind in enumerate(kinds):
        y, k = -2.5 * row, {"right": n, "gaps": n - 1, "overlap": n + 2}[kind]
        step = (9 - w) / (k - 1)
        parts.append({"poly": [[0, y + .8], [9, y + .8], [9, y + 1.3], [0, y + 1.3]]})
        for b in range(k):
            x, up = b * step, .18 * (b % 2) if kind == "overlap" else 0        # overlapping blocks sit a little unevenly
            parts.append({"poly": [[x, y + up - .2], [x + w, y + up - .2], [x + w, y + up + .4], [x, y + up + .4]]})
        parts.append({"text": [-.6, y + .5], "label": "ABC"[row]})
    letter = "ABC"[kinds.index("right")]
    return ask("Which row of blocks measures the strip the right way?", letter, "The blocks touch, with no gaps and none on top of another",
               wrong={"ABC"[kinds.index("gaps")]: "Left gaps between the blocks", "ABC"[kinds.index("overlap")]: "Put blocks on top of each other"}, figure={"kind": "diagram", "parts": parts})


@template("1.MD.B.3", "de9193", "Tell the time to the hour")
def clock_hour(r):
    h = r.randint(1, 12)
    return ask("What time does the clock show?", f"{h}:00", f"The short hand points to {h}",
               accept=[f"{h} o'clock"], wrong={"12:00": "Read the long hand as the hour"},
               figure={"kind": "clock", "hour": h, "minute": 0})


@template("1.MD.B.3", "556c85", "Tell the time to the half-hour")
def clock_half(r):
    h = r.randint(1, 12)
    return ask("What time does the clock show?", f"{h}:30", f"The short hand is past {h}; the long hand is on 6",
               wrong={f"{h % 12 + 1}:30": "Used the next hour, not the one the short hand has passed",
                      f"{h}:06": "Read the 6 as minutes", f"6:{h:02d}": "Swapped the hands"},
               figure={"kind": "clock", "hour": h, "minute": 30})


def _digital(r, minute):
    h = r.randint(1, 12)
    say = (lambda x: f"{x} o'clock") if minute == 0 else (lambda x: f"half past {x}")
    return choose(r, "Which one is this time?", say(h),
                  {say(h % 12 + 1): "Chose the next hour",
                   (f"half past {h}" if minute == 0 else f"{h} o'clock"): "Mixed up o'clock and half past"},
                  "", figure={"kind": "digital", "hour": h, "minute": minute})


@template("1.MD.B.3", "f75162", "Read a digital clock to the hour")
def digital_hour(r):
    return _digital(r, 0)


@template("1.MD.B.3", "1b10f8", "Read a digital clock to the half-hour")
def digital_half(r):
    return _digital(r, 30)


@template("1.MD.B.3", "14fb1a", "Write a time from words")
def time_words(r):
    h, half = r.randint(1, 12), r.random() < .7
    return ask(f"Write this time with numbers: {'half past ' + ONES[h] if half else ONES[h] + ' o’clock'}.",
               f"{h}:{'30' if half else '00'}", "Half past is 30 minutes" if half else "O'clock is 00 minutes",
               wrong={f"{h}:{'00' if half else '30'}": "Mixed up o'clock and half past"})


def _votes(r):
    names = r.choice([["Cat", "Dog", "Fish"], ["Red", "Blue", "Green"], ["Apple", "Pear", "Plum"]])
    n = r.sample(range(2, 12), 3)
    return names, n, {"kind": "table", "tally": True, "rows": [["", "Votes"]] + [[a, b] for a, b in zip(names, n)]}


@template("1.MD.C.4", "41a594 2ee06e", "Read one row of a tally chart")
def tally_one(r):
    names, n, fig = _votes(r)
    k = r.randrange(3)
    return ask(f"How many votes did {names[k]} get?", n[k], f"Count the marks in fives: {n[k]}",
               wrong={n[(k + 1) % 3]: "Read the wrong row"}, figure=fig)


@template("1.MD.C.4", "90e477", "Compare two rows of a tally chart")
def tally_compare(r):
    names, n, fig = _votes(r)
    a, b = r.sample(range(3), 2)
    if n[a] < n[b]:
        a, b = b, a
    word = r.choice(["more", "fewer"])
    x, y = (a, b) if word == "more" else (b, a)
    return ask(f"How many {word} votes did {names[x]} get than {names[y]}?", n[a] - n[b], f"{n[a]} – {n[b]}",
               wrong={n[a] + n[b]: "Added instead of finding the difference", n[x]: "Gave the votes for one row"}, figure=fig)


@template("1.MD.C.4", "6cda6e", "Add up a tally chart")
def tally_total(r):
    names, n, fig = _votes(r)
    return ask("How many votes are there in all?", sum(n), f"{n[0]} + {n[1]} + {n[2]}",
               wrong={n[0] + n[1]: "Left out the last row", max(n): "Gave the biggest row"}, figure=fig)


# ---- Counting and place value
def _next(r, start, step, n=3):
    seq = [start + k * step for k in range(n + 1)]
    way = "up" if step > 0 else "down"
    return ask(f"Count {way} by {abs(step)}s. What comes next? " + nb(", ".join(map(str, seq[:-1]))) + f",{NBSP}__", seq[-1],
               f"{seq[-2]} {'+' if step > 0 else '–'} {abs(step)}",
               wrong={seq[-2] - step: "Counted the other way",
                      seq[-2] + (10 if abs(step) == 1 else 1) * (1 if step > 0 else -1): f"Did not count by {abs(step)}s"})


@template("1.NBT.A.1", "da04a9", "Count on by ones")
def up1(r):
    return _next(r, r.choice([r.randint(26, 88), r.choice([47, 57, 68, 78, 97, 98, 107, 108, 116])]), 1)


@template("1.NBT.A.1", "18d6b2", "Say the number just after")
def after(r):
    n = r.choice([29, 39, 49, 59, 69, 79, 89, 99, 100, 109, 110, 119])
    return ask(f"You count by 1s from 0. What number comes just after {n}?", n + 1, f"{n} + 1",
               wrong={n - 1: "Gave the number before", n + 10: "Counted on 10"})


@template("1.NBT.A.1", "c753e6", "Count back by ones")
def down1(r):
    return _next(r, r.choice([22, 32, 43, 52, 61, 72, 83, 92, 101, 102, 103, 112]), -1)


@template("1.NBT.A.1", "c497e2", "Count on by tens")
def up10(r):
    return _next(r, r.randint(11, 88), 10)


@template("1.NBT.A.1", "17f4ad", "Count by tens from zero")
def tens_from_zero(r):
    k = r.randint(4, 12)
    return ask(f"Count by 10s from 0. What is the {k}th number you say after 0?", 10 * k,
               f"{qty(k, 'tens')} is {10 * k}", wrong={k: "Counted by ones", 10 * (k - 1): "Counted the 0 as the first number"})


@template("1.NBT.A.1", "3c1df0", "Count back by tens")
def down10(r):
    return _next(r, r.randint(51, 120), -10)


@template("1.NBT.A.1", "aa4cdc", "Write how many blocks there are")
def how_many_blocks(r):
    h, t, o = r.choice([0, 0, 1]), r.randint(1, 9), r.randint(1, 9)
    if h:
        t = r.choice([0, 1])
    n = 100 * h + 10 * t + o
    return ask("How many small blocks are there?", n, f"{qty(h, 'hundreds')}, {qty(t, 'tens')}, {qty(o, 'ones')}" if h else f"{qty(t, 'tens')} and {qty(o, 'ones')}",
               wrong={h + t + o: "Counted each stick as one", int(f"{o}{t}"): "Swapped the tens and ones"},
               figure={"kind": "blocks", "hundreds": h, "tens": t, "ones": o})


@template("1.NBT.A.1", "8c23a3", "Write a number from words")
def write_number(r):
    k = r.random()
    n = r.randint(11, 19) if k < .4 else r.choice([30, 40, 50, 60, 70, 80, 90]) if k < .5 else r.randint(21, 99) if k < .75 else r.randint(101, 120)
    t, o = n // 10, n % 10
    if n > 100:
        wrong = {int(f"100{n - 100}"): "Wrote the hundred in full, then the rest"}
        if 113 <= n <= 119:
            wrong[100 + 10 * o] = f"Mixed up {words(n - 100)} and {words(10 * o)}"
    elif n < 20:
        wrong = {int(f"{o}1"): "Wrote the digits in the order they are said", int(f"10{o}"): "Wrote ten, then the ones"}
        if o > 2:
            wrong[10 * o] = f"Mixed up {words(n)} and {words(10 * o)}"
    else:
        wrong = {10 + t: f"Mixed up {words(n)} and {words(10 + t)}"} if o == 0 else {int(f"{o}{t}"): "Swapped the tens and ones", int(f"{t}0{o}"): "Wrote the tens in full, then the ones"}
    return ask(f"Write {words(n)} as a number.", n, f"{words(n)} is {n}", wrong=wrong)


@template("1.NBT.B.2.a", "bc0611 71ab99", "Ten ones make a ten")
def ten_ones(r):
    # Neither version has the answer in the question: the ten is shown, or made
    if r.random() < .5:
        return ask("This stick is 1 ten. How many ones make it?", 10, "1 ten is 10 ones",
                   wrong={1: "Gave the number of tens"}, figure={"kind": "blocks", "tens": 1, "flat": True})
    n, who = r.randint(1, 6), r.choice(KIDS)
    return ask(f"{who} has {10 + n} cubes. {HE[who].capitalize()} snaps 10 of them together. How many tens did {HE[who]} make?", 1,
               "10 ones make 1 ten", wrong={10 + n: "Gave all the cubes", n: "Gave the ones left over", 10: "Gave the number of ones"})


@template("1.NBT.B.2.b", "b192af", "Teen numbers are a ten and some ones")
def teens(r):
    n = r.randint(11, 19)
    return ask(f"{n} is 1 ten and how many ones?", n - 10, f"{n} = 10 + {n - 10}",
               wrong={n: "Gave the whole number", 1: "Gave the number of tens"})


@template("1.NBT.B.2.c", "78e037", "Tens in 20, 30, 40 ...")
def tens_in(r):
    n = r.randint(2, 9)
    if r.random() < .5:
        return ask(f"How many tens are in {n}0?", n, f"{n}0 is {qty(n, 'tens')} and 0 ones", wrong={10 * n: "Gave the whole number", 0: "Gave the ones"})
    return ask(f"What number is {n} tens and 0 ones?", 10 * n, f"{qty(n, 'tens')} is {n}0", wrong={n: "Gave the number of tens"})


@template("1.NBT.B.3", "b2b488 53a266", "Compare two-digit numbers with >, < or =")
def compare2(r):
    a = r.randint(12, 98)
    b = r.choice([a, int(str(a)[::-1]) if a % 10 else a + 7, r.randint(12, 98), a // 10 * 10 + r.randint(0, 9)])
    s = ">" if a > b else "<" if a < b else "="
    return ask(f"Write &gt;, &lt; or = in the gap. {nb(f'{a} __ {b}')}", s, "Compare the tens first, then the ones", wrong={{">": "<", "<": ">", "=": ">"}[s]: "Sign the wrong way round"})


@template("1.NBT.B.3", "fd3f3e", "Say which number is more or less")
def more_less(r):
    a, b = r.sample(range(12, 98), 2)
    return ask(f"Write “more” or “less”. {a} is __ than {b}.", "more" if a > b else "less", "Compare the tens first",
               accept=["greater"] if a > b else ["fewer"], wrong={"less" if a > b else "more": "Compared the wrong way round"})


@template("1.NBT.C.4", "2e678c 125bff", "Add a multiple of ten")
def add_tens(r):
    a = r.randint(11, 69); b = 10 * r.randint(1, (99 - a) // 10)
    return ask(f"Work out {nb(f'{a} + {b}')}", a + b, f"Add the tens: {a // 10} + {b // 10} = {qty(a // 10 + b // 10, 'tens')}",
               wrong={a + b // 10: "Added the tens as ones", abs(a - b): "Subtracted instead of adding"})


@template("1.NBT.C.4", "5b26e3 890139", "Add a one-digit number")
def add_one_digit(r):
    a, b = r.randint(12, 89), r.randint(3, 9)
    return ask(f"Work out {nb(f'{a} + {b}')}", a + b, f"Add the ones: {a % 10} + {b} = {a % 10 + b}",
               wrong={no_carry(a, b): "Did not make a new ten", a + 10 * b: "Added the ones as tens", a - b: "Subtracted instead of adding"})


@template("1.NBT.C.4", "cf6b4f", "Add two two-digit numbers")
def add_two_digit(r):
    while True:
        a, b = r.randint(12, 79), r.randint(11, 79)
        if a + b <= 100 and b % 10:
            break
    return ask(f"Work out {nb(f'{a} + {b}')}", a + b, f"Tens: {a // 10 * 10 + b // 10 * 10}. Ones: {a % 10 + b % 10}", wrong=add_wrong(a, b))


@template("1.NBT.C.5", "2626d3", "Ten more")
def ten_more(r):
    n = r.randint(11, 89)
    return ask(f"What is 10 more than {n}?", n + 10, "One more ten; the ones stay the same", wrong={n + 1: "Added 1", n - 10: "Took away 10"})


@template("1.NBT.C.5", "00c575", "Ten less")
def ten_less(r):
    n = r.randint(21, 99)
    return ask(f"What is 10 less than {n}?", n - 10, "One ten fewer; the ones stay the same", wrong={n - 1: "Took away 1", n + 10: "Added 10"})


@template("1.NBT.C.6", "7312da 0a9701", "Subtract tens from tens")
def sub_tens(r):
    a, b = sorted(r.sample(range(1, 10), 2), reverse=True)
    return ask(f"Work out {nb(f'{a}0 – {b}0')}", 10 * (a - b), f"{qty(a, 'tens')} – {qty(b, 'tens')} = {qty(a - b, 'tens')}",
               wrong={a - b: "Left off the zero", 10 * (a + b): "Added instead of subtracting"})


# ---- Adding and subtracting
@template("1.OA.A.1", "fe904c", "Adding stories")
def story_add(r):
    who, thing = r.choice(KIDS), r.choice(THINGS)
    a, b = r.randint(3, 11), r.randint(3, 9)
    k = r.randrange(3)
    if k == 0:
        return ask(f"{who} has {a} {thing} and gets {b} more. How many {thing} does {who} have now?", a + b, f"{a} + {b}", wrong={abs(a - b): "Subtracted instead of adding"})
    he, He = HE[who], HE[who].capitalize()
    if k == 1:
        return ask(f"{who} has {a} {thing}. {He} gets some more, and now {he} has {a + b}. How many {thing} did {he} get?", b, f"{a} + ? = {a + b}",
                   wrong={2 * a + b: "Added the two numbers in the story"})
    return ask(f"{who} has some {thing}. {He} gets {b} more, and now {he} has {a + b}. How many {thing} did {he} have at the start?", a, f"? + {b} = {a + b}",
               wrong={a + 2 * b: "Added the two numbers in the story"})


@template("1.OA.A.1", "17aaf4", "Taking-away stories")
def story_sub(r):
    who, thing = r.choice(KIDS), r.choice(THINGS)
    b, c = r.randint(2, 9), r.randint(2, 10)
    a = b + c
    k = r.randrange(3)
    if k == 0:
        return ask(f"{who} has {a} {thing} and gives away {b}. How many are left?", c, f"{a} – {b}", wrong={a + b: "Added instead of subtracting"})
    if k == 1:
        return ask(f"{who} has {a} {thing} and gives some away. {c} are left. How many did {who} give away?", b, f"{a} – ? = {c}",
                   wrong={a + c: "Added the two numbers in the story"})
    return ask(f"{who} gives away {b} {thing}. {c} are left. How many did {who} have at the start?", a, f"? – {b} = {c}",
               wrong={abs(b - c): "Subtracted the two numbers in the story"})


def _two(r):
    x, y = r.sample(KIDS, 2)
    return x, y, r.choice(THINGS)


@template("1.OA.A.1", "951e92", "How many more or fewer")
def story_difference(r):
    x, y, thing = _two(r)
    b, d = r.randint(2, 10), r.randint(2, 9)
    a = b + d
    w = r.choice(["more", "fewer"])
    p, q = (x, y) if w == "more" else (y, x)
    return ask(f"{x} has {a} {thing}. {y} has {b} {thing}. How many {w} {thing} does {p} have than {q}?", d, f"{a} – {b}",
               wrong={a + b: "Added instead of finding the difference", a if w == "more" else b: "Gave one child's number"})


@template("1.OA.A.1", "cf1426", "Comparing stories that need adding")
def story_compare_add(r):
    x, y, thing = _two(r)
    b, d = r.randint(3, 11), r.randint(2, 8)
    if r.random() < .5:
        t = f"{x} has {b} {thing}. {y} has {d} more {thing} than {x}. How many {thing} does {y} have?"
    else:
        t = f"{x} has {b} {thing}. {x} has {d} fewer {thing} than {y}. How many {thing} does {y} have?"
    return ask(t, b + d, f"{b} + {d}", wrong={b - d: "Subtracted: read it as having fewer", d: "Gave the difference"})


def _three(r, teen):
    while True:
        a = r.randint(10, 14) if teen else r.randint(2, 9)
        b, c = r.randint(1, 9), r.randint(1, 9)
        if a + b + c <= 20:
            break
    who = r.choice(KIDS)
    things = r.sample(["red", "blue", "green", "yellow", "white"], 3)
    return ask(f"{who} has {a} {things[0]}, {b} {things[1]} and {c} {things[2]} beads. How many beads in all?", a + b + c,
               f"{a} + {b} + {c}", wrong={a + b: "Left out the last number", a + c: "Left out the middle number"})


@template("1.OA.A.2", "686ee7", "Add three small numbers")
def three_small(r):
    return _three(r, False)


@template("1.OA.A.2", "74008d", "Add three numbers, one with two digits")
def three_teen(r):
    return _three(r, True)


@template("1.OA.A.2", "04b586", "Choose the sum for a story")
def three_equation(r):
    a, b, c = r.sample(range(2, 7), 3)
    who = r.choice(KIDS)
    return choose(r, f"{who} picks {a} plums, {b} pears and {c} figs. Which shows how many in all?", f"{a} + {b} + {c} = ?",
                  {f"{a} + {b} – {c} = ?": "Took the last number away", f"{a} + {b} = ?": "Left out the last number"}, "")


@template("1.OA.B.3", "108ea2", "Use a fact or a ten to add")
def add_properties(r):
    if r.random() < .5:
        a, b = r.sample(range(2, 10), 2)
        return ask(f"You know {nb(f'{a} + {b} = {a + b}')}. What is {nb(f'{b} + {a}')}?", a + b, "The order does not change the sum",
                   wrong={a + b + 1: "Worked it out again and miscounted", abs(a - b): "Subtracted"})
    a, c = r.randint(1, 9), r.randint(2, 9)
    return ask(f"Make a ten first. {nb(f'{a} + {c} + {10 - a}')} = ?", 10 + c, f"{a} + {10 - a} = 10, then + {c}",
               wrong={10: "Stopped at the ten", a + c: "Left out the last number"})


@template("1.OA.B.3", "4309ce", "Break a number up to subtract")
def sub_properties(r):
    ones = r.randint(1, 7); b = r.randint(ones + 1, 9); a = 10 + ones
    return ask(f"Write the missing number. {nb(f'{a} – {b} = {a} – {ones} – __')}", b - ones, f"{b} is {ones} and {b - ones}. Take away {ones} to get to 10, then {b - ones} more",
               wrong={b: "Took the whole number away again", a - b: "Gave the answer to the subtraction", b + ones: "Added instead of breaking the number up"})


@template("1.OA.B.4", "fb04b2 304a8b", "Subtract by finding the missing part")
def missing_part(r):
    a, b = r.randint(3, 9), r.randint(2, 9)
    return ask(f"You know {nb(f'{a} + {b} = {a + b}')}. What is {nb(f'{a + b} – {a}')}?", b, f"{a} and {b} make {a + b}",
               wrong={a: "Gave the part already taken away", 2 * a + b: "Added instead of subtracting"})


@template("1.OA.B.4", "4abe18", "Choose the sum that helps you subtract")
def helping_sum(r):
    a, b = r.randint(3, 9), r.randint(2, 9)
    t = a + b
    return choose(r, f"Which one helps you find {nb(f'{t} – {a}')}?", f"{a} + ? = {t}",
                  {f"{t} + {a} = ?": "Added the two numbers", f"? + {t} = {a}": "Put the whole where a part goes"}, "The missing part is the answer")


@template("1.OA.C.5", "60239d", "Count on to add")
def count_on(r):
    a, b = r.randint(5, 15), r.randint(2, 4)
    return ask(f"Start at {a}. Count on {b}. What number do you land on?", a + b, ", ".join(str(a + k) for k in range(1, b + 1)),
               wrong={a + b - 1: "Counted the starting number as 1", a - b: "Counted back"})


@template("1.OA.C.5", "1f109a", "Count back to subtract")
def count_back(r):
    a, b = r.randint(7, 19), r.randint(2, 4)
    return ask(f"Start at {a}. Count back {b}. What number do you land on?", a - b, ", ".join(str(a - k) for k in range(1, b + 1)),
               wrong={a - b + 1: "Counted the starting number as 1", a + b: "Counted on"})


@template("1.OA.C.6", "a00966", "Add within 10")
def add10(r):
    a = r.randint(1, 8); b = r.randint(1, 10 - a)
    return ask(f"Work out {nb(f'{a} + {b}')}", a + b, f"{a} + {b} = {a + b}", wrong={a + b - 1: "Counted the first number as 1", abs(a - b): "Subtracted"})


@template("1.OA.C.6", "c7ac60", "Subtract within 10")
def sub10(r):
    a = r.randint(3, 10); b = r.randint(1, a - 1)
    return ask(f"Work out {nb(f'{a} – {b}')}", a - b, f"{a} – {b} = {a - b}", wrong={a - b + 1: "Counted the starting number as 1", a + b: "Added"})


@template("1.OA.C.6", "690add", "Add within 20")
def add20(r):
    a = r.randint(5, 9); b = r.randint(11 - a, 9)
    return ask(f"Work out {nb(f'{a} + {b}')}", a + b, f"Make a ten: {a} + {10 - a} = 10, then + {b - 10 + a}",
               wrong={a + b - 1: "Counted the first number as 1", a + b - 10: "Left off the ten", abs(a - b): "Subtracted"})


@template("1.OA.C.6", "e1cb57", "Subtract within 20")
def sub20(r):
    a = r.randint(11, 18); b = r.randint(a - 9, 9)
    return ask(f"Work out {nb(f'{a} – {b}')}", a - b, f"{b} + {a - b} = {a}",
               wrong={a - b + 1: "Counted the starting number as 1", 10 + b - a % 10: "Took the smaller ones digit from the larger", a + b: "Added"})


def _true_false(r, op):
    a, b = r.randint(3, 9), r.randint(1, 8)
    if op == "–":
        a, b = a + b, b
    val = a + b if op == "+" else a - b
    if op == "+":
        c = r.randint(1, val - 1); other = lambda v: f"{c} + {v - c}"
    else:
        c = r.randint(1, 6); other = lambda v: f"{v + c} – {c}"
    true = r.random() < .5
    shown = val if true else val + r.choice([-1, 1])
    if shown <= c and op == "+":
        shown, true = val, True
    return ask(f"Is this true or false? {nb(f'{a} {op} {b} = {other(shown)}')}", "true" if true else "false",
               f"{a} {op} {b} is {val}; the other side is {shown}", accept=["T" if true else "F"],
               wrong={"false" if true else "true": "Did not check that both sides are the same"})


@template("1.OA.D.7", "32458a", "True or false: adding")
def tf_add(r):
    return _true_false(r, "+")


@template("1.OA.D.7", "5d2ed8", "True or false: subtracting")
def tf_sub(r):
    return _true_false(r, "–")


@template("1.OA.D.7", "93ef1d", "Make both sides equal")
def both_sides(r):
    a, b = r.randint(3, 9), r.randint(2, 8)
    c = r.randint(1, a + b - 1)
    while c in (a, b):
        c = r.randint(1, a + b - 1)
    return ask(f"What number makes both sides the same? {nb(f'{a} + {b} = __ + {c}')}", a + b - c, f"{a} + {b} = {a + b}, and {a + b - c} + {c} = {a + b}",
               wrong={a + b: "Wrote the sum after the equal sign", a + b + c: "Added all the numbers"})


@template("1.OA.D.8", "b9ab4f", "Missing number in an addition")
def missing_add(r):
    a, b = r.randint(2, 10), r.randint(2, 10)
    s = r.choice([f"{a} + __ = {a + b}", f"__ + {a} = {a + b}"])
    return ask(f"Write the missing number. {nb(s)}", b, f"{a} + {b} = {a + b}", wrong={2 * a + b: "Added the two numbers shown"})


@template("1.OA.D.8", "fb83f5", "Missing number in a subtraction")
def missing_sub(r):
    b, c = r.randint(2, 9), r.randint(2, 10)
    a = b + c
    if r.random() < .5:
        return ask(f"Write the missing number. {nb(f'{a} – __ = {c}')}", b, f"{a} – {b} = {c}", wrong={a + c: "Added the two numbers shown"})
    return ask(f"Write the missing number. {nb(f'__ – {b} = {c}')}", a, f"{a} – {b} = {c}", wrong={abs(c - b): "Subtracted the two numbers shown"})


# ---- Doubles and fact families
@template("1.OA.C.6", "690add", "Doubles and near doubles")
def near_double(r):
    n = r.randint(2, 9)
    if r.random() < .5:
        return ask(f"{n} + {n} = {2 * n}. So {n} + {n + 1} = __", 2 * n + 1, f"The double, and 1 more",
                   wrong={2 * n: "Gave the double", 2 * n + 2: "Added 2 more, not 1"})
    s = r.choice(["circle", "star", "square"])
    fig = {"kind": "objects", "groups": [{"n": n, "shape": s, "arrange": "line"}, {"n": n + 1, "shape": s, "arrange": "line"}]}
    return ask(f"Use a double to help. {n} + {n + 1} = __", 2 * n + 1, f"{n} + {n} = {2 * n}, and 1 more",
               wrong={2 * n: "Gave the double", 2 * n + 2: "Added 2 more, not 1"}, figure=fig)


@template("1.OA.B.4", "fb04b2 304a8b", "Fact families")
def fact_family(r):
    a, b = r.randint(1, 9), r.randint(1, 9)
    while a == b:
        b = r.randint(1, 9)
    s, t = r.sample(["circle", "square", "star", "triangle"], 2)
    fig = {"kind": "objects", "groups": [{"n": a, "shape": s, "arrange": "line"}, {"n": b, "shape": t, "arrange": "line"}]}
    take, left = (b, a) if r.random() < .5 else (a, b)
    return ask(f"{a} + {b} = {a + b}. So {a + b} – {take} = __", left, f"{a}, {b} and {a + b} are a fact family",
               wrong={take: "Gave the number taken away", a + b: "Gave the whole", a + b + take: "Added"}, figure=fig)


# ---- Ordering three numbers, two more or less, equal groups
@template("1.NBT.B.3", "b2b488", "Order three numbers")
def order_three(r):
    top = r.choice([20, 40, 99])
    while True:
        lo = 11 if top == 20 else 12
        v = r.sample(range(lo, top + 1), 3)
        if max(v) - min(v) <= (9 if top == 20 else 30):
            break
    least_first = r.random() < .5
    mid = sorted(v)[1]
    return ask(f"Put {', '.join(map(str, v))} in order from {'least to greatest' if least_first else 'greatest to least'}. "
               f"Which number is in the middle?", mid, f"In order: {', '.join(map(str, sorted(v, reverse=not least_first)))}",
               wrong={v[1]: "Gave the middle number as written, not in order"} if v[1] != mid else {})


@template("1.OA.C.5", "60239d 1f109a", "Two more or two less")
def two_more_less(r):
    more = r.random() < .5
    n = r.randint(3, 18)
    ans = n + 2 if more else n - 2
    return ask(f"What is 2 {'more' if more else 'less'} than {n}?", ans, f"Count {'on' if more else 'back'} 2 from {n}",
               wrong={n + (1 if more else -1): f"Counted {'on' if more else 'back'} only 1", n - 2 if more else n + 2: f"Counted {'back' if more else 'on'} instead"})


@template("1.OA.A.2", "686ee7 04b586", "Add equal groups")
def equal_groups(r):
    n = r.randint(2, 6)
    thing, holder, shape, where = r.choice([("apples", "plates", "circle", "on"), ("stars", "boxes", "star", "in"), ("blocks", "bags", "square", "in")])
    fig = {"kind": "objects", "groups": [{"n": n, "shape": shape, "arrange": "scatter"} for _ in range(3)]}
    return ask(f"There are 3 {holder} with {n} {thing} {where} each. How many {thing} in all? {nb(f'{n} + {n} + {n} = __')}", 3 * n,
               f"Add the same number 3 times", wrong={2 * n: "Added only 2 groups", n + 3: "Added the number of groups"}, figure=fig)

