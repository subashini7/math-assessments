"""Geometry, with the probability that goes with it."""
from templates.hs import *
from templates import grade7, grade8
from templates.grade7 import _pi
from templates.grade8 import TRIP

TRIG = {20: ("0.34", "0.94", "0.36"), 25: ("0.42", "0.91", "0.47"), 35: ("0.57", "0.82", "0.7"), 40: ("0.64", "0.77", "0.84"), 50: ("0.77", "0.64", "1.19"), 55: ("0.82", "0.57", "1.43"), 65: ("0.91", "0.42", "2.14"), 70: ("0.94", "0.34", "2.75")}


# ---- Circles
@template("HSG-C.A.2", "acdc1d", "An angle on a diameter")
def thales(r):
    a = r.randint(25, 65); return ask("AB goes through the center. How many degrees is x?", 90 - a, "The angle at C is 90°", accept=[f"{90 - a}°"], wrong={a: "Took the two angles as equal", 180 - a: "Left out the right angle", 90: "Gave the angle at C"}, figure=pictures.circle(points={"A": 180, "B": 0, "C": 2 * a}, chords=[("A", "B"), ("B", "C"), ("A", "C")], angles=[("B", "A", "C", f"{a}°"), ("C", "B", "A", "x")]))


@template("HSG-C.A.2", "9646cd", "A tangent and a radius")
def tangent(r):
    a, c, e = r.choice(TRIP[:6])
    if r.random() < .5:
        return ask(f"A tangent touches a circle at T. Its radius is {a} cm, and P is on the tangent, {c} cm from T. How many cm is P from the center?", e, f"The angle at T is 90°: √({a * a} + {c * c})", wrong={a + c: "Added the lengths", e - a: "Gave the distance to the circle", e * e: "Did not take the square root"})
    g = r.randint(25, 65); return ask(f"A tangent touches a circle with center O at T. P is on the tangent and the angle at P is {g}°. How many degrees is angle TOP?", 90 - g, "The angle at T is 90°", accept=[f"{90 - g}°"], wrong={g: "Took the two angles as equal", 180 - g: "Left out the right angle"})


@template("HSG-C.A.2", "b0669e", "Chords and the center")
def chord(r):
    a, c, e = r.choice(TRIP[:6]); k = r.randrange(3)
    if k == 0:
        return ask(f"A chord {2 * c} cm long is {a} cm from the center of a circle. How many cm is the radius?", e, f"Half the chord is {c}: √({c * c} + {a * a})", wrong={round((4 * c * c + a * a) ** .5, 1): "Did not halve the chord", a + c: "Added the lengths"})
    if k == 1:
        p, q, x = r.choice([(3, 8, 4), (2, 12, 4), (4, 9, 6), (3, 12, 4), (2, 18, 3), (5, 8, 10), (6, 6, 4)]); return ask(f"Two chords cross. One is cut into {p} cm and {q} cm. A piece of the other is {x} cm. How many cm is its other piece?", p * q // x, f"{p} × {q} = {x} × __", wrong={p + q - x: "Added the pieces instead of multiplying", s(F(q * x, p)) if F(q * x, p) != F(p * q, x) else 1: "Matched the wrong pieces"})
    t = r.randint(5, 25); return ask(f"Two tangents from P touch a circle at A and B. PA is {t} cm and the radius is {r.randint(3, 12)} cm. How many cm is PB?", t, "Two tangents from one point are equal", wrong={2 * t: "Doubled it", t + 1: "One out"})


@template("HSG-C.A.2", "e30dbc", "Angles at the center and on the circle")
def inscribed(r):
    c = 2 * r.randint(25, 70); k = r.randrange(2); p0 = 270 - c // 2; pts = {"O": None, "A": p0, "B": p0 + c, "C": r.choice([80, 90, 100])}; lab = (f"{c}°", "x") if k else ("x", None)         # its size would be printed over O
    if r.random() < .25:
        return ask(f"PA and PB are tangents to a circle with center O. Angle AOB is {c}°. How many degrees is the angle at P?", 180 - c, "The two angles add to 180°", accept=[f"{180 - c}°"], wrong={c // 2: "Took half, as for an angle on the circle", c: "Took them as equal", 360 - c: "Used 360°"})
    return ask("O is the center. " + ("" if k else f"Angle C is {c // 2}°. ") + "How many degrees is x?", c // 2 if k else c, "The angle at the center is twice the one on the circle", accept=[f"{c // 2 if k else c}°"], wrong={c if k else c // 2: "Took the two angles as equal", 2 * c if k else c // 4 if c % 4 == 0 else 180 - c: "Doubled instead of halving" if k else "Halved instead of doubling", 180 - c: "Took it from 180°"}, figure=pictures.circle(points=pts, chords=[("O", "A"), ("O", "B"), ("C", "A"), ("C", "B")], angles=[("A", "O", "B", lab[0]), ("A", "C", "B", lab[1])]))


def _sector(r, want):
    while True:
        R, a = r.randint(2, 12), r.choice([30, 36, 40, 45, 60, 72, 90, 120, 135, 150, 180, 240, 270]); arc, ar = F(2 * R * a, 360), F(R * R * a, 360)
        if (arc if want == "arc" else ar).denominator == 1 and (a >= 45 or want in ("ang", "rad")):
            break
    if want in ("arc", "area"):
        v = arc if want == "arc" else ar; return ask(f"The radius is {R} cm. The {'curved edge of the slice' if want == 'arc' else 'shaded area'} is how many times pi?", s(v), f"{a}/360 of {'2 × ' + str(R) if want == 'arc' else str(R) + '²'}", wrong={s(ar if want == "arc" else arc): "Found the area" if want == "arc" else "Found the arc", s(2 * R if want == "arc" else R * R): "Used the whole circle", s(v / 2 if want == "arc" else v * 2): "Left out the 2" if want == "arc" else "Doubled"}, figure=pictures.circle(radius=None, sector=a, sector_label=f"{a}°"))
    if want == "ang":
        return ask(f"A slice of a circle has a radius of {R} cm and an area of {s(ar)} × pi cm². How many degrees is its angle?", a, f"{s(ar)}/{R * R} of 360", accept=[f"{a}°"], wrong={360 - a: "Gave the rest of the circle", s(F(ar * 360, 2 * R)): "Used the distance around", s(ar * 360 / R): "Did not square the radius"})
    return ask(f"A slice of a circle has an angle of {a}° and an area of {s(ar)} × pi cm². How many cm is its radius?", R, f"{s(ar)} × 360 ÷ {a} = {R * R}", wrong={R * R: "Did not take the square root", 2 * R: "Gave the diameter", s(ar): "Gave the area"})


for k, p, nm in [("arc", "00f08b", "Length of an arc"), ("area", "ab08d0", "Area of a slice"), ("ang", "e378dc", "Angle of a slice"), ("rad", "49644f", "Radius of a slice")]:
    reg("HSG-C.B.5", p, nm, f"sector_{k}")(lambda r, k=k: _sector(r, k))


# ---- What the words mean, by using them
@template("HSG-CO.A.1", "0af31c", "Split an angle")
def use_angle(r):
    a = r.randint(15, 80); return ask(f"A ray cuts an angle into two equal angles. Each is {a}°. How many degrees is the whole angle?", 2 * a, f"2 × {a}", accept=[f"{2 * a}°"], wrong={a: "Gave one part", s(F(a, 2)): "Halved instead of doubling", 180 - a: "Took it from 180°"}) if r.random() < .5 else ask(f"Ray OB is inside angle AOC. AOB is {a}° and AOC is {a + 20 + a // 2}°. How many degrees is BOC?", 20 + a // 2, f"{a + 20 + a // 2} – {a}", accept=[f"{20 + a // 2}°"], wrong={2 * a + 20 + a // 2: "Added instead of subtracting", 180 - a: "Took it from 180°"})


@template("HSG-CO.A.1", "85a750", "Points on a circle")
def use_circle(r):
    R = r.choice([5, 10, 13]); good = {5: [(3, 4), (5, 0), (-4, 3), (0, -5)], 10: [(6, 8), (10, 0), (-8, 6), (0, -10)], 13: [(5, 12), (13, 0), (-12, 5), (0, -13)]}[R]; bad = {5: [(4, 4), (5, 5), (2, 3), (1, 4)], 10: [(5, 5), (7, 8), (10, 10), (9, 1)], 13: [(6, 7), (13, 13), (10, 9), (12, 1)]}[R]; k = r.choice([1, 2]); return which(r, f"A circle is every point {R} from (0, 0). Which points are on it?", [pt(*x) for x in r.sample(good, k)], [pt(*x) for x in r.sample(bad, 4 - k)], f"x² + y² = {R * R}", "Those are not that far away")


@template("HSG-CO.A.1", "d8c95d", "Parts of a segment")
def use_segment(r):
    a, c = r.randint(3, 20), r.randint(3, 20); k = r.randrange(3)
    if k == 0:
        return ask(f"B is on segment AC. AB is {a} cm and AC is {a + c} cm. How many cm is BC?", c, f"{a + c} – {a}", wrong={2 * a + c: "Added instead of subtracting", s(F(a + c, 2)): "Took B as the middle"})
    if k == 1:
        return ask(f"M is the middle of segment AB. AM is {a} cm. How many cm is AB?", 2 * a, f"2 × {a}", wrong={s(F(a, 2)): "Halved instead of doubling", a: "Gave one half"})
    x = r.randint(2, 9); p = r.randint(2, 5); return ask(f"M is the middle of AB. AM is {nb(f'{p + 1}x')} cm and MB is {nb(f'{p}x + {x}')} cm. What is x?", x, "The two halves are equal", wrong={(p + 1) * x: "Gave the length of a half", s(F(x, 2 * p + 1)): "Added the x terms instead of subtracting"})


@template("HSG-CO.A.1", "9e0d44", "Parallel and perpendicular from a slope")
def use_par(r):
    m = F(signed(r, 1, 5), r.choice([1, 1, 2, 3])); p = r.random() < .5; return ask(f"A line has a slope of {s(m)}. What is the slope of a line {'parallel' if p else 'perpendicular'} to it?", s(m if p else -1 / m), "Parallel lines have the same slope" if p else "Turn it over and change the sign", wrong={s(-1 / m if p else m): "Mixed up parallel and perpendicular", s(1 / m): "Turned it over without changing the sign", s(-m): "Changed the sign without turning it over"})


@template("HSG-CO.A.1", "dc6cd2", "Parallel or perpendicular")
def use_both(r):
    k = r.randrange(2); a = r.randint(20, 70)
    if k:
        return pick(r, "Lines a and b are both perpendicular to line c, on a flat page. What are a and b to each other?", "parallel", {"perpendicular": "Copied the first fact", "neither": "Both make 90° with c"})
    return ask(f"Lines a and b are parallel. c is perpendicular to a. How many degrees does c make with b?", 90, "It crosses both the same way", accept=["90°"], wrong={0: "Thought it is parallel to b", 180: "Took it as a straight line", 45: "Halved the right angle"}) if a % 2 else pick(r, "Line a is parallel to b, and b is perpendicular to c. What are a and c to each other?", "perpendicular", {"parallel": "Copied the first fact", "neither": "a goes the same way as b"})


@template("HSG-CO.A.1", "0b2fd3", "Distance and turning")
def use_dist(r):
    R, a = r.randint(3, 20), r.choice([60, 90, 120, 180]); k = r.randrange(2)
    if k:
        x, m, n = r.randint(2, 9), r.randint(2, 5), r.randint(1, 9); return ask(f"A and B are on a circle with center O. OA is {nb(f'{m}x + {n}')} cm and OB is {m * x + n} cm. What is x?", x, f"OA = OB: {m}x + {n} = {m * x + n}", accept=[f"x = {x}"], wrong={m * x + n: "Gave the radius", m * x: "Did not divide", s(F(m * x + 2 * n, m)): "Added instead of subtracting"})
    return ask(f"The minute hand of a clock turns {a}°. How many minutes go by?", a // 6, f"{a} ÷ 6", wrong={a: "Took degrees as minutes", s(F(a, 30)): "Used the hour hand", a // 6 * 2: "Took a full turn as 180°"})


# ---- Moving figures
@template("HSG-CO.A.2", "b59bc0", "Moves that keep the size")
def keeps(r):
    a, c = r.randint(2, 6), r.randint(2, 6); good = [f"(x + {a}, y – {c})", "(–x, y)", "(y, x)", "(–y, x)", "(–x, –y)"]; bad = [f"({a}x, {a}y)", f"({a}x, y)", f"(x, {c}y)", "(x ÷ 2, y ÷ 2)"]; k = r.choice([1, 2]); return which(r, "(x, y) goes to a new point. Which moves keep lengths and angles the same?", r.sample(good, k), r.sample(bad, 3 - k), "Sliding, flipping and turning keep the size", "Multiplying x or y stretches the figure")


@template("HSG-CO.A.2", "f38d65", "Stretch in one direction")
def stretch(r):
    k, w, h = r.choice([2, 3, 4]), r.randint(2, 9), r.randint(2, 9); d = r.random() < .5; return ask(f"A rectangle has corners {pt(0, 0)}, {pt(w, 0)}, {pt(w, h)} and {pt(0, h)}. Every point (x, y) moves to {nb(f'({k}x, y)' if d else f'(x, {k}y)')}. What is the area of the new rectangle?", w * h * k, f"Only the {'width' if d else 'height'} is multiplied by {k}", wrong={w * h * k * k: "Multiplied both sides", w * h: "Thought the area does not change", 2 * (w * k + h if d else w + h * k): "Found a perimeter"})


@template("HSG-CO.A.2", "a06a71", "Rules for moves")
def rule(r):
    R = {"reflect across the x-axis": "(x, –y)", "reflect across the y-axis": "(–x, y)", "turn 180° about the origin": "(–x, –y)", "turn 90° counterclockwise about the origin": "(–y, x)", "turn 90° clockwise about the origin": "(y, –x)", "reflect across y = x": "(y, x)"}; w = r.choice(list(R)); o = r.sample([v for k, v in R.items() if k != w], 2)
    return pick(r, f"Which rule does this: {w}? (x, y) goes to", R[w], {x: "That is a different move" for x in o})


SELF = {"rectangle that is not a square": (4, 2, 180), "square": (4, 4, 90), "parallelogram that is not a rectangle or rhombus": (4, 0, 180), "isosceles trapezoid": (4, 1, 360), "regular pentagon": (5, 5, 72), "regular hexagon": (6, 6, 60), "regular octagon": (8, 8, 45), "equilateral triangle": (3, 3, 120), "regular decagon": (10, 10, 36), "rhombus that is not a square": (4, 2, 180)}


def _self(r, kind):
    n = r.choice(list(SELF)); k, f, t = SELF[n]; art = "a" if n[0] not in "aeiou" else "an"
    if kind == "refl":
        return ask(f"How many lines of symmetry does {art} {n} have?", f, "Count the lines of symmetry", wrong={k: "Counted the sides", 2 * f: "Counted each line twice", 4 if n[:4] == "rect" else 2: "Counted the diagonals" if n[:4] == "rect" else "Counted a line that does not work"} if f != k else {2 * f: "Counted each line twice", 1: "Found only one"})
    if kind == "rot":
        if t == 360:
            return _self(r, kind)
        return ask(f"What is the smallest rotation, in degrees, that carries {art} {n} onto itself?", t, f"360 ÷ {360 // t}", accept=[f"{t}°"], wrong={360: "Gave a full turn", s(F(360, k)) if F(360, k) != t else 180 - t: "Divided by the number of sides" if F(360, k) != t else "Gave the angle at a corner", s(F(t, 2)): "Halved it"})
    v = f + 360 // t; return ask(f"How many rotations and reflections carry {art} {n} onto itself? Count the 360° rotation as one.", v, f"{360 // t} turns and {f} flips", wrong={f: "Counted only flips", 360 // t: "Counted only turns", v - 1: "Left out the full turn"})


for k, p, nm in [("refl", "368387", "Flips that change nothing"), ("rot", "f6b9c8", "Turns that change nothing"), ("both", "45579d", "Turns and flips that change nothing")]:
    reg("HSG-CO.A.3", p, nm, f"self_{k}")(lambda r, k=k: _self(r, k))


@template("HSG-CO.A.5", "fe6330", "One move for two")
def combine(r):
    a, c = r.sample(range(3, 10), 2); t = r.choice([("reflect across the x-axis, then the y-axis", "turn 180°", ["turn 90°", "slide"]), (f"slide {a} right, then {c} right", f"slide {a + c} right", [f"slide {abs(a - c) or 1} right", f"slide {a * c} right"]), ("turn 90° counterclockwise, then 180° clockwise", "turn 90° clockwise", ["turn 90° counterclockwise", "flip"]), ("turn 60° clockwise, then 120° clockwise", "turn 180°", ["turn 60°", "turn 90°"]), ("reflect across x = 0, then across x = 3", "slide 6 right", ["slide 3 right", "turn 180°"])]); return pick(r, f"All turns are about the origin. Which single move does the same as: {t[0]}?", t[1], {x: "That ends in a different place" for x in t[2]})


template("HSG-CO.A.5", "f4c935", "Two moves with coordinates")(grade8.turn_flip)


@template("HSG-CO.B.6", "2e096f", "Are they congruent")
def congr(r):
    a, c = r.choice([(1, 3), (1, 4), (2, 3), (2, 4)]); bad = [x for x in ((a, c + 1), (a, c - 1), (a + 1, c), (a - 1, c)) if 0 < min(x) and max(x) < 5 and x[0] != x[1]]
    sizes = [(a, c), *r.sample(bad, 2)]; r.shuffle(sizes); v = "ABC"[sizes.index((a, c))]; polys, names = [], {}
    for name, (w, h), (sx, sy) in zip("PABC", [(a, c), *sizes], [(-1, 1), (1, 1), (-1, -1), (1, -1)]):
        w, h = (w, h) if name == "P" or r.random() < .5 else (h, w); e, f = r.choice([1, 0]), r.choice([1, 0])     # which corner is the right angle
        x, y = (1 + e * w, 1 + f * h); L = [(x, y), (1 + (1 - e) * w, y), (x, 1 + (1 - f) * h)]; L = [(sx * p, sy * q) for p, q in L]; polys.append(L); names[name] = max(L, key=lambda q: (abs(q[0]) + abs(q[1]), abs(q[0])))     # lettered at the corner far from the axes
    return ask("Which triangle is congruent to P? You can slide, turn or flip it.", v, f"Its short sides are {a} and {c}, like P's", wrong={x: "One of its sides is a different length" for x in "ABC" if x != v}, figure=graph([], (-6, 6), (-6, 6), blank=True, square=True, polys=polys, points=names))


template("HSG-CO.B.6", "ab111e", "Where a corner goes")(grade8.turn)

CRIT = {"ASA": ("252bcc", "two angles and the side between them"), "SAS": ("649af4", "two sides and the angle between them"), "SSS": ("355083", "three sides")}


def _crit(r, w):
    p, q, t = r.sample(range(4, 15), 3); g, h = r.sample(range(35, 80), 2); D_ = {"ASA": f"angles of {g}° and {h}° with a {p} cm side between them", "SAS": f"sides of {p} cm and {q} cm with a {g}° angle between them", "SSS": f"sides of {p}, {p + 2} and {p + 3} cm"}
    if w == "SAS" and r.random() < .4:
        a, c, e = r.choice(TRIP[:5]); return ask(f"Two right triangles each have a longest side of {e} cm and another side of {a} cm. How many cm is the third side of each?", c, "They must be the same triangle", wrong={e - a: "Subtracted the sides", e + a: "Added the sides"})
    k = {"ASA": (f"One has {g}° and {h}° with {p} cm between them. The other has {g}° and __° with {p} cm between them.", h, {g: "Copied the first angle", 180 - g - h: "Gave the third angle"}), "SAS": (f"One has sides {p} and {q} cm with {g}° between them. The other has {p} and __ cm with {g}° between them.", q, {p: "Copied the first side", g: "Gave the angle"}), "SSS": (f"One has sides {p}, {p + 2} and {p + 3} cm. The other has {p + 3}, {p} and __ cm.", p + 2, {p: "Copied a side that is already there", p + 3: "Copied a side that is already there"})}[w]
    if r.random() < .6:
        return ask(f"Two triangles are congruent. {k[0]} What goes in the blank?", k[1], "Matching parts are equal", wrong=k[2])
    q = p + 2 if w == "SSS" else q; good = {"ASA": f"{g}° and {h}° with {p} cm between them", "SAS": f"{p} cm and {q} cm with {g}° between them", "SSS": f"{p} cm, {p + 2} cm and {p + 3} cm"}[w]
    bad = {f"{g}°, {h}° and {180 - g - h}°": "That fixes the shape, not the size", f"{p} cm and {g}°": "Many triangles have those", f"{p} cm and {q} cm": "The third side can change"}; o = r.sample(list(bad), 2)
    return pick(r, "Which facts fit only one size and shape of triangle?", good, {x: bad[x] for x in o})


for w, (p, d) in CRIT.items():
    reg("HSG-CO.B.8", p, f"Same triangle: {d}", f"crit_{w}")(lambda r, w=w: _crit(r, w))


@template("HSG-CO.C.10", "9f1d2b", "Facts about triangles")
def tri_facts(r):
    a = r.randint(20, 80); k = r.randrange(4)
    if k == 0:
        return ask(f"A triangle has two equal sides. The angle between them is {2 * a}°. How many degrees is each of the others?" if a < 80 else f"A triangle has two equal sides. The angle between them is {a}°. How many degrees is each of the others?", 90 - a if a < 80 else 50, "The other two are equal", accept=[f"{90 - a if a < 80 else 50}°"], wrong={180 - 2 * a: "Did not halve", 2 * a: "Took all the angles as equal"})
    if k == 1:
        m = r.randint(3, 20); return ask(f"A line joins the middles of two sides of a triangle. The third side is {2 * m} cm. How many cm is the line?", m, "It is half the third side", wrong={2 * m: "Took them as equal", 4 * m: "Doubled instead of halving"})
    if k == 2:
        c = r.randint(20, 170 - a); return ask(f"Two angles of a triangle are {a}° and {c}°. How many degrees is the angle outside the triangle at the third corner?", a + c, "It equals the two far angles together", accept=[f"{a + c}°"], wrong={180 - a - c: "Gave the angle inside", 180 - a: "Used only one angle"})
    m = 2 * r.randint(2, 10); return ask(f"The lines from each corner of a triangle to the middle of the opposite side meet at G. One is {3 * m} cm long. How far is G from its corner, in cm?", 2 * m, "Two thirds of the way", wrong={m: "Gave the shorter part", s(F(3 * m, 2)): "Took G as the middle"})


@template("HSG-CO.C.10", "70b1e5", "Triangles in a story")
def tri_story(r):
    k = r.randrange(2)
    if k:
        m = r.randint(10, 60); C, B, A, P, Q = (5, 0), (10, 7), (0, 7), (2.5, 3.5), (7.5, 3.5); fig = pictures.polygon([C, B, A], sides=[None, "pond", None], corners=["C", "B", "A"], extra=[{"seg": [P, Q]}, {"text": (5, 3.5), "label": f"{m} m", "at": 90}, {"seg": [C, P], "ticks": 1}, {"seg": [P, A], "ticks": 1}, {"seg": [C, Q], "ticks": 2}, {"seg": [Q, B], "ticks": 2}])
        return ask("The short line joins the middles of CA and CB. How many meters is A from B?", 2 * m, "The line between the middles is half", wrong={m: "Took them as equal", s(F(m, 2)): "Halved instead of doubling"}, figure=fig)
    a = r.randint(35, 65); fig = pictures.polygon([(0, 0), (10, 0), (5, 5 * math.tan(math.radians(a)))], angles=[f"{a}°", f"{a}°", "x"], ticks=[0, 1, 1])
    return ask("This is the front of a roof. Its two sloping sides are equal. How many degrees is x?", 180 - 2 * a, f"180 – 2 × {a}", accept=[f"{180 - 2 * a}°"], wrong={180 - a: "Took away only one angle", 90 - a: "Used 90°", 2 * a: "Added the two angles"}, figure=fig)


@template("HSG-CO.C.11", "49db83", "Facts about parallelograms")
def par_facts(r):
    a, p, q = r.randint(40, 140), r.randint(3, 15), r.randint(3, 15); k = r.randrange(4); a += a == 90
    if k == 0:
        return ask(f"One angle of a parallelogram is {a}°. How many degrees is the next angle?", 180 - a, "Angles next to each other add to 180°", accept=[f"{180 - a}°"], wrong={a: "Took them as equal", 360 - a: "Used 360°"})
    if k == 1:
        return ask(f"The diagonals of parallelogram ABCD cross at E. AE is {p} cm. How many cm is AC?", 2 * p, "They cut each other in half", wrong={p: "Gave half", s(F(p, 2)): "Halved instead of doubling"})
    if k == 2:
        x = r.randint(2, 9); n = r.randint(2, 5); return ask(f"Opposite sides of a parallelogram are {nb(f'{n + 1}x')} and {nb(f'{n}x + {x}')} cm. What is x?", x, "Opposite sides are equal", wrong={(n + 1) * x: "Gave the length of a side", s(F(180 - x, 2 * n + 1)): "Made them add to 180"})
    c, d, e = r.choice(TRIP[:5]); return ask(f"The diagonals of a rhombus are {2 * c} cm and {2 * d} cm. How many cm is one side?", e, f"They cross at 90°: √({c * c} + {d * d})", wrong={c + d: "Added the halves", 2 * e: "Did not halve the diagonals"})


@template("HSG-CO.C.11", "ddd100", "Parallelograms in a story")
def par_story(r):
    a, p, q = r.randint(50, 130), r.randint(10, 40), r.randint(10, 40); a += a == 90; return r.choice([lambda: ask(f"A gate is a parallelogram. One corner sags to {a}°. How many degrees is the corner next to it?", 180 - a, "Corners next to each other add to 180°", accept=[f"{180 - a}°"], wrong={a: "Took them as equal", 360 - a: "Used 360°"}), lambda: ask(f"A lamp arm is a parallelogram with sides of {p} cm and {q} cm. How many cm of rod are in its four sides?", 2 * (p + q), "Opposite sides are equal", wrong={p + q: "Counted two sides", p * q: "Multiplied the sides"}), lambda: ask(f"A field is a rectangle. From one corner to the opposite corner is {2 * p} m. How many meters is it from a corner to the middle?", p, "The diagonals cut each other in half", wrong={2 * p: "Gave the whole diagonal", 4 * p: "Doubled instead of halving"})])()


@template("HSG-CO.C.9", "61ed59", "Facts about lines and angles")
def line_facts(r):
    return r.choice([grade8.parallel_angle, grade8.parallel_angle, _line_x])(r)


def _line_x(r):
    x = r.randint(8, 25); k = r.choice([2, 3]); c = r.choice([n for n in range(5, 60) if n != 0]); w = 180 - (k + 1) * x; return ask(f"Two parallel lines are cut by a third. Two angles that add to 180° are {nb(f'{k}x')}° and {nb(f'(x + {w})')}°. What is x?", x, f"{k + 1}x = {180 - w}", wrong={k * x: "Gave the angle", s(F(w, k - 1)): "Made them equal"})


@template("HSG-CO.C.9", "ae498f", "Lines and angles in a story")
def line_story(r):
    a = r.choice([x for x in range(35, 146) if x != 90]); d = r.randint(5, 40); return r.choice([lambda: ask(f"Two parallel streets are crossed by a straight road. It makes {a}° with the first. How many degrees is the matching angle at the second?", a, "Matching angles are equal", accept=[f"{a}°"], wrong={180 - a: "Gave the angle beside it", 90: "Took the road as perpendicular"}), lambda: ask(f"A tree stands on the line through the middle of AB, at 90° to AB. It is {d} m from A. How many meters is it from B?", d, "Every point on that line is as far from A as from B", wrong={2 * d: "Doubled it", s(F(d, 2)): "Halved it"})])()


# ---- Scaling
def _scale(r, dim, known=True):
    k = r.choice([2, 3, 4, 5, 10]); n = r.randint(2, 12); nm = {1: ("perimeter", "cm"), 2: ("area", "cm²"), 3: ("volume", "cm³")}[dim]; o = {1: k * k, 2: k, 3: k}[dim]
    if known and dim == 1:
        return ask(f"Every side of a polygon is multiplied by {k}. What is its perimeter multiplied by?", k, f"Every side is multiplied by {k}, so their sum is too", wrong={k * k: "Used the wrong power", k + 1: "One out"})
    if known:
        return ask(f"Every length of a {'solid' if dim == 3 else 'shape'} is multiplied by {k}. What is its {nm[0]} multiplied by?", k ** dim, f"{k}" + {1: "", 2: "²", 3: "³"}[dim], wrong={o: "Used the wrong power", dim * k if dim * k != k ** dim and dim > 1 else k + 1: "Multiplied by the number of dimensions" if dim > 1 else "One out", **({k * k: "Used the area rule"} if dim == 3 else {})})
    if dim == 1:
        return ask(f"A polygon has a perimeter of {n} cm. Every side is multiplied by {k}. What is the new perimeter, in cm?", n * k, f"{n} × {k}", wrong={n * k * k: "Used the wrong power", n + k: "Added the scale factor"})
    return ask(f"A {'solid' if dim == 3 else 'shape'} has {'an' if dim == 2 else 'a'} {nm[0]} of {n} {nm[1]}. Every length is multiplied by {k}. What is the new {nm[0]}, in {nm[1]}?", n * k ** dim, f"{n} × {k ** dim}", wrong={n * o: "Used the wrong power", n + k: "Added the scale factor", **({n * k * k: "Used the area rule"} if dim == 3 else {})})


for d, a, c, nm in [(1, "fb9e60", "395b28", "lengths"), (2, "c74a62", "de3226", "area"), (3, "2ba193", "33c956", "volume")]:
    reg("HSG-GMD.5", a, f"What scaling does to {nm}", f"sc_{d}")(lambda r, d=d: _scale(r, d))
    reg("HSG-GMD.5", c, f"Use a scale factor: {nm}", f"use_sc_{d}")(lambda r, d=d: _scale(r, d, False))


@template("HSG-GMD.5", "05976a", "From area or volume back to length")
def sc_back(r):
    k, n = r.choice([2, 3, 4, 5]), r.randint(2, 9); f = r.choice([2, 3]); g = 5 - f if r.random() < .5 else 1; w = {2: "area", 3: "volume", 1: "height"}; return ask(f"Two solids have the same shape. The larger has {k ** f} times the {'surface ' if f == 2 else ''}{w[f]}. The smaller has a {'surface ' if g == 2 else ''}{w[g]} of {n}. What is the larger's?", n * k ** g, f"Lengths are multiplied by {k}", wrong={n * k ** f: "Used the same factor", n * k ** (6 - f - g) if 6 - f - g not in (f, g) else n * k * k * k: "Used the wrong power"})


def _tri_order(r, ang):
    a = sorted(r.sample(range(35, 85), 2)); c = 180 - sum(a)
    while c in a or c < 25 or min(abs(c - x) for x in a) < 6 or a[1] - a[0] < 6:
        a = sorted(r.sample(range(35, 85), 2)); c = 180 - sum(a)
    return a + [c]


def _bigside(r, story, from_sides):
    P = r.sample("PQR", 3); big_ = r.random() < .5
    if from_sides:
        n = r.sample(range(5, 12), 3)
        while sum(n) <= 2 * max(n):
            n = r.sample(range(5, 12), 3)
        i = n.index(max(n) if big_ else min(n)); j = n.index(min(n) if big_ else max(n)); S = {0: P[1] + P[2], 1: P[0] + P[2], 2: P[0] + P[1]}; L = "; ".join(f"{S[k]} = {n[k]}" for k in range(3)); say = f"Three towns P, Q and R are joined by straight roads, in km: {L}. You stand at each town. Where is the angle between the roads" if story else f"In triangle PQR, {L}. Which angle is the"
        return ask(f"{say} {'greatest' if big_ else 'smallest'}?", P[i], f"It is opposite the {'longest' if big_ else 'shortest'} side", wrong={P[j]: "Mixed up greatest and smallest", P[3 - i - j]: "Did not look opposite"})
    a = _tri_order(r, 0); i = a.index(max(a) if big_ else min(a)); j = a.index(min(a) if big_ else max(a)); S = lambda k: "".join(sorted(x for t, x in enumerate(P) if t != k)); G = dict(zip(P, a)); say = f"Roads join towns P, Q and R in a triangle. The angle at P is {G['P']}°, at Q it is {G['Q']}° and at R it is {G['R']}°. Which road is the" if story else f"In triangle PQR, angle P is {G['P']}°, angle Q is {G['Q']}° and angle R is {G['R']}°. Which side is the"
    return ask(f"{say} {'longest' if big_ else 'shortest'}?", S(i), f"It is opposite {P[i]}", accept=[S(i)[::-1]], wrong={S(j): "Mixed up longest and shortest", S(3 - i - j): "Did not look opposite"})


for p, st, fs, nm, key in [("21ba49", 0, 1, "Greatest angle from the sides", "ang_s"), ("8c6d62", 1, 1, "Greatest angle in a story", "ang_st"), ("4ab3fd", 0, 0, "Longest side from the angles", "side_a"), ("c5a026", 1, 0, "Longest side in a story", "side_st")]:
    reg("HSG-GMD.6", p, nm, key)(lambda r, st=st, fs=fs: _bigside(r, st, fs))


@template("HSG-GMD.6", "815465", "Can the sides meet")
def tri_ineq(r):
    return grade7.can_make(r) if r.random() < .5 else _third(r)


def _third(r):
    a, c = r.sample(range(4, 20), 2); lo = r.random() < .5; return ask(f"Two sides of a triangle are {a} and {c}. What is the {'least' if lo else 'greatest'} whole number the third side can be?", abs(a - c) + 1 if lo else a + c - 1, f"More than {abs(a - c)} and less than {a + c}", wrong={abs(a - c) if lo else a + c: "The sides would lie flat", a + c - 1 if lo else abs(a - c) + 1: "Mixed up least and greatest"})


@template("HSG-GMD.6", "8c6873", "Use side and angle facts together")
def tri_rel(r):
    a = r.randint(30, 80); g = _tri_order(r, 0); return r.choice([lambda: _bigside(r, 0, 0), lambda: _bigside(r, 0, 1), lambda: _third(r)])()


@template("HSG-GMD.6", "711032", "Side and angle facts in a story")
def tri_rel_story(r):
    a, c = r.sample(range(5, 30), 2); lo = r.random() < .5; return ask(f"It is {a} km from your house to school and {c} km from school to the park. {'At least' if lo else 'At most'} how many km can it be from your house to the park?", abs(a - c) if lo else a + c, "When they are in a straight line", wrong={a + c if lo else abs(a - c): "Mixed up least and most", s(F(a + c, 2)): "Found the average"})


# ---- Solids
template("HSG-GMD.A.3", "bd9471", "Cones in a story")(grade8.vol_cone_story)
template("HSG-GMD.A.3", "593d27", "Cylinders in a story")(grade8.vol_cyl_story)
template("HSG-GMD.A.3", "32a32b", "Spheres in a story")(grade8.vol_sphere_story)


@template("HSG-GMD.A.3", "75edae", "Pyramids in a story")
def vol_pyr(r):
    b_, h = r.randint(2, 12), 3 * r.randint(1, 8); V = b_ * b_ * h // 3; k = r.random() < .6
    if k:
        return ask(f"A {r.choice(['tent', 'candle', 'paperweight'])} is a pyramid with a square base {b_} cm wide. It is {h} cm tall. How many cubic cm is it?".replace("tent", "toy tent"), V, f"{b_} × {b_} × {h} ÷ 3", wrong={3 * V: "Did not divide by 3", s(F(3 * V, 2)): "Divided by 2, not 3", b_ * h: "Did not square the base"})
    return ask(f"A pyramid holds {V} cubic m. Its square base is {b_} m wide. How many meters tall is it?", h, f"3 × {V} ÷ {b_ * b_}", wrong={s(F(h, 3)): "Did not multiply by 3", s(F(V, b_)): "Did not square the base"})


@template("HSG-GMD.A.3", "6aecfc", "Two solids joined")
def vol_join(r):
    R, h = r.choice([3, 6]), r.randint(4, 12); k = r.randrange(3)
    if k == 0:
        v = R * R * h + 2 * R ** 3 // 3; return ask(f"Half a ball sits on a cylinder. Both have a radius of {R} cm, and the cylinder is {h} cm tall. The volume is how many times pi, in cubic cm?", v, f"{R * R * h} + {2 * R ** 3 // 3}", wrong={R * R * h + 4 * R ** 3 // 3: "Used a whole ball", R * R * h: "Left out the half ball"})
    if k == 1:
        c = 3 * r.randint(1, 3); v = R * R * h + R * R * c // 3; return ask(f"A cone {c} cm tall sits on a cylinder {h} cm tall. Both have a radius of {R} cm. The volume is how many times pi, in cubic cm?", v, f"{R * R * h} + {R * R * c // 3}", wrong={R * R * (h + c): "Did not divide the cone by 3", R * R * h: "Left out the cone"})
    n = r.randint(2, 4); v = R * R * 2 * R * n - 4 * R ** 3 * n // 3; return ask(f"{n} balls with a radius of {R} cm just fit in a tube. The empty space is how many times pi, in cubic cm?", v, f"{2 * R ** 3 * n} – {4 * R ** 3 * n // 3}", wrong={4 * R ** 3 * n // 3: "Gave the balls", 2 * R ** 3 * n: "Gave the tube"})


def _spinning(pts, **kw):
    """A flat shape to the right of the dashed line it spins around, with an arrow going round the line."""
    top, low = max(y for _, y in pts), min(y for _, y in pts); h = top - low; y0, a, b = top + .17 * h, .2 * h, .07 * h
    ring = [(a * math.cos(math.radians(d)), y0 + b * math.sin(math.radians(d))) for d in range(140, 401, 20)]
    return pictures.polygon(pts, extra=[{"seg": [(0, low - .08 * h), (0, top + .3 * h)], "dash": True}, *({"seg": [p, q]} for p, q in zip(ring, ring[1:-1])), {"seg": ring[-2:], "arrow": 1}], note="Spin it like a flag on a pole", **kw)


@template("HSG-GMD.B.4", "273249", "Spin a flat shape")
def spin(r):
    a, h = r.sample(range(2, 13), 2)
    if r.random() < .5:
        w, d = r.randint(5, 9), r.randint(6, 10)
        pts, right, others = r.choice([([(0, 0), (w, 0), (w, d), (0, d)], "cylinder", ["cone", "sphere"]), ([(0, 0), (w, 0), (0, d)], "cone", ["cylinder", "pyramid"]), ([(5 * math.cos(math.radians(g)), 5 * math.sin(math.radians(g))) for g in range(-90, 91, 6)], "sphere", ["cylinder", "cone"])])
        return pick(r, "Spin this. What solid do you get?", right, {x: "Did not picture the whole turn" for x in others}, figure=_spinning(pts))
    while not .4 <= a / h <= 2.5:
        a, h = r.sample(range(2, 13), 2)
    return ask("Spin this around the dashed line to make a cylinder. How many cm is its diameter?", 2 * a, f"The radius is {a}", wrong={a: "Gave the radius", h: "Gave the height", 2 * h: "Spun it around the wrong side"}, figure=_spinning([(0, 0), (a, 0), (a, h), (0, h)], sides=[f"{a} cm", f"{h} cm"]))


template("HSG-GMD.B.4", "33b06e", "Cut a solid")(grade7.slice_any)


# ---- Shapes with coordinates
def _cc(h, k, R2):
    f = lambda v, a: up(v, 2) if not a else up(f"({v} {'–' if a > 0 else '+'} {abs(a)})", 2); return f"{f('x', h)} + {f('y', k)} = {R2}"


@template("HSG-GPE.A.1", "a5dc03", "Write the equation of a circle")
def circ_eq(r):
    h, k, R = signed(r, 1, 9), signed(r, 1, 9), r.randint(2, 12)
    if r.random() < .5:
        return ask(f"A circle has its center at {pt(h, k)} and a radius of {R}. {nb(_cc(h, k, '__'))} What goes in the blank?", R * R, f"{R} squared", wrong={R: "Did not square the radius", 2 * R: "Doubled the radius"})
    return pick(r, f"Which circle has its center at {pt(h, k)} and a radius of {R}?", _cc(h, k, R * R), {_cc(-h, -k, R * R): "Wrong signs on the center", _cc(h, k, R): "Did not square the radius"})


@template("HSG-GPE.A.1", "6cac74", "Read a circle's equation")
def circ_read(r):
    h, k, R = signed(r, 1, 8), signed(r, 1, 8), r.randint(2, 12); t = r.randrange(3)
    if t == 0:
        return ask(f"What is the center of {nb(_cc(h, k, R * R))}?", pt(h, k), "Each bracket is 0 there", wrong={pt(-h, -k): "Wrong signs", pt(k, h): "Swapped x and y"})
    if t == 1:
        return ask(f"What is the radius of {nb(_cc(h, k, R * R))}?", R, f"√{R * R}", wrong={R * R: "Did not take the square root", s(F(R * R, 2)): "Halved instead of taking the root"})
    c = h * h + k * k - R * R; g = lambda a, v: f" {'–' if a > 0 else '+'} {2 * abs(a)}{v}"; e = f"{up('x', 2)}{g(h, 'x')} + {up('y', 2)}{g(k, 'y')} = {s(-c)}"; return ask(f"What is the radius of the circle {nb(e)}?", R, f"{s(-c)} + {h * h} + {k * k} = {R * R}", wrong={R * R: "Did not take the square root", s(-c): "Did not complete the squares"})


@template("HSG-GPE.A.2", "0470d0", "A parabola from its focus")
def parabola(r):
    h, p, k = r.choice([0, 0, signed(r, 1, 4)]), r.choice([1, 2, 3, 4, 5]), r.choice([0, 0, signed(r, 1, 4)]); q = r.randrange(3); t = f"A parabola has its focus at {pt(h, k + p)} and its directrix is {nb(f'y = {s(k - p)}')}."
    if q == 0:
        return ask(f"{t} What is its lowest point?", pt(h, k), "Halfway between them", wrong={pt(h, k + p): "Gave the focus", pt(h, k - p): "Gave a point on the directrix"})
    X = up("x", 2) if not h else up(f"(x {'–' if h > 0 else '+'} {abs(h)})", 2); Y = "y" if not k else f"(y {'–' if k > 0 else '+'} {abs(k)})"; return ask(f"{t} Write the missing number. {nb(f'{X} = __{Y}')}", 4 * p, f"4 × {p}", wrong={p: "Left out the 4", 2 * p: "Used the distance from focus to directrix", s(F(1, 4 * p)): "Turned it over"})


@template("HSG-GPE.B.4", "9f3615", "Is the point on the circle")
def on_circ(r):
    a, c, e = r.choice(TRIP[:4]); h, k = r.randint(-4, 4), r.randint(-4, 4); a, c = r.choice([(a, c), (c, a)])
    if r.random() < .5:
        return ask(f"A circle has its center at {pt(h, k)} and goes through {pt(h + a, k + c)}. What is its radius?", e, f"√({a * a} + {c * c})", wrong={a + c: "Added across and up", e * e: "Did not take the square root"})
    g = r.sample([(h + a, k + c), (h - c, k + a), (h + e, k), (h, k - e)], r.choice([1, 2])); bad = r.sample([(h + a, k + a), (h + e, k + e), (h + a + 1, k + c), (h + c, k + c)], 3); return which(r, f"Which points are {e} away from {pt(h, k)}?", [pt(*x) for x in g], [pt(*x) for x in bad if x not in g][:4 - len(g)], "Use across and up with the Pythagorean theorem", "Those are nearer or further")


@template("HSG-GPE.B.5", "702809", "Use slopes to test or find a line")
def slopes(r):
    m = F(signed(r, 1, 4), r.choice([1, 2, 3])); x, y = signed(r, 1, 5), signed(r, 1, 5); p = r.random() < .5; n = m if p else -1 / m; d = n.denominator * r.choice([1, 2]); return ask(f"A line through {pt(x, y)} and {nb(f'({x + d}, __)')} is {'parallel' if p else 'perpendicular'} to a line with slope {s(m)}. What goes in the blank?".replace(f"({x + d}", f"({s(x + d)}"), s(y + n * d), f"Its slope is {s(n)}", wrong={s(y + (-1 / m if p else m) * d): "Mixed up parallel and perpendicular", s(y - n * d): "Wrong sign on the slope", s(n * d): f"Started from 0, not {s(y)}"})


def _through(r, par):
    while True:
        m = F(signed(r, 1, 4), r.choice([1, 1, 2, 3])); n = m if par else -1 / m; x = signed(r, 1, 3) * n.denominator; c = signed(r, 1, 8); y = n * x + c
        if abs(y) < 20:
            break
    return ask(f"A line through {pt(int(x), int(y)) if y == int(y) else ''} is {'parallel' if par else 'perpendicular'} to {nb(f'y = {lin(m, chr(120), signed(r, 1, 9))}')}. Write its equation as {nb(f'y = {lin(n, chr(120), 0)} + __')}. What goes in the blank?", s(c), f"{s(y)} – {b(n * x)}", wrong={s(y): "Gave the y of the point", s(y + n * x): "Wrong sign", s(y - (-1 / n) * x): "Used the wrong slope"})


reg("HSG-GPE.B.5", "e54726", "A parallel line through a point", "par_thru")(lambda r: _through(r, True))
reg("HSG-GPE.B.5", "e79c39", "A perpendicular line through a point", "perp_thru")(lambda r: _through(r, False))


@template("HSG-GPE.B.6", "d7f72f", "Middle of a segment")
def midpoint(r):
    x, y, a, c = signed(r, 0, 8), signed(r, 0, 8), signed(r, 1, 6), signed(r, 1, 6)
    if r.random() < .65:
        return ask(f"What is the middle of the segment from {pt(x, y)} to {pt(x + 2 * a, y + 2 * c)}?", pt(x + a, y + c), "The average of the x values and of the y values", wrong={pt(a, c): "Subtracted instead of adding", pt(2 * x + 2 * a, 2 * y + 2 * c): "Did not halve"})
    return ask(f"M is the middle of AB. A is {pt(x, y)} and M is {pt(x + a, y + c)}. What is B?", pt(x + 2 * a, y + 2 * c), "Go the same way again", wrong={pt(x - a, y - c): "Went the wrong way", pt(2 * x + a, 2 * y + c): "Added the points"})


@template("HSG-GPE.B.6", "fa6fd7", "Cut a segment in a ratio")
def partition(r):
    p, q = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2), (1, 4)]); x, y, a, c = signed(r, 0, 5), signed(r, 0, 5), signed(r, 1, 3), signed(r, 1, 3); n = p + q; return ask(f"A is {pt(x, y)} and B is {pt(x + n * a, y + n * c)}. P is on AB, and {nb(f'AP : PB = {p} : {q}')}. Where is P?", pt(x + p * a, y + p * c), f"{p}/{n} of the way from A", wrong={pt(x + q * a, y + q * c): "Started from B", pt(p * a, p * c): "Left out where A is"})


@template("HSG-GPE.B.7", "d216f0", "Areas with coordinates")
def coord_area(r):
    x, y, w, h = signed(r, 1, 4), signed(r, 1, 4), r.randint(3, 9), r.randint(3, 9); k = r.randrange(2)
    if k:
        t = r.randint(0, w); return ask(f"What is the area of the triangle with corners {pt(x, y)}, {pt(x + w, y)} and {pt(x + t, y + h)}?", s(F(w * h, 2)), f"{w} × {h} ÷ 2", wrong={w * h: "Did not halve", w + h: "Added the sides"})
    a, c, e = r.choice(TRIP[:2]); m = r.choice([1, 2]); P = [(x, y), (x + a, y + c), (x + a - m * c, y + c + m * a), (x - m * c, y + m * a)]; return ask(f"What is the area of the quadrilateral with corners {', '.join(pt(*q) for q in P[:3])} and {pt(*P[3])}?", e * e * m, f"It is a {'square' if m == 1 else 'rectangle'} with sides of {e} and {m * e}", wrong={2 * e * (1 + m): "Found the perimeter", a * c: "Multiplied across by up"})


@template("HSG-GPE.B.7", "e9f727", "Perimeters with coordinates")
def coord_per(r):
    a, c, e = r.choice(TRIP[:4]); x, y = signed(r, 1, 4), signed(r, 1, 4); return ask(f"What is the perimeter of the triangle with corners {pt(x, y)}, {pt(x + a, y)} and {pt(x, y + c)}?", a + c + e, f"{a} + {c} + {e}", wrong={a + c: "Left out the slanted side", s(F(a * c, 2)): "Found the area", 2 * (a + c): "Took it as a rectangle"}) if r.random() < .6 else ask(f"What is the perimeter of the shape with corners {pt(x, y)}, {pt(x + a, y + c)}, {pt(x + 2 * a, y)} and {pt(x + a, y - c)}?", 4 * e, f"Four sides of {e}", wrong={e: "Found one side", 2 * a * c: "Found the area", 4 * (a + c): "Added across and up"})


# ---- Using shapes
@template("HSG-MG.A.1", "c42a0f", "Model a real thing")
def model(r):
    R, h = r.randint(2, 9), r.randint(5, 30); k = r.randrange(2)
    if k:
        t = r.choice([("a tree trunk", "cylinder", ["cone", "sphere"]), ("an orange", "sphere", ["cylinder", "cube"]), ("a pile of sand", "cone", ["box", "sphere"]), ("a brick", "box", ["cylinder", "cone"]), ("the roof of a square tower", "pyramid", ["sphere", "cylinder"])]); return pick(r, f"Which solid is the best model of {t[0]}?", t[1], {x: "Its shape is different" for x in t[2]})
    return ask(f"A tree trunk is like a cylinder {2 * R} feet across and {h} feet tall. How many cubic feet is it? Use 3.14 for pi.", _pi(R * R * h), f"3.14 × {R * R} × {h}", wrong={_pi(4 * R * R * h): "Used the width as the radius", _pi(2 * R * h): "Used the distance around"})


@template("HSG-MG.A.2", "05afb8", "People per square mile")
def density_area(r):
    d, a = r.randint(20, 400), r.randint(3, 40); k = r.randrange(3); q, v, w = [(f"{big(d * a)} people live on {a} square miles. How many is that for each square mile?", d, {big(d * a * a): "Multiplied instead of dividing", big(d * a - a): "Subtracted"}), (f"There are {d} people for each square mile. How many live on {a} square miles?", d * a, {d + a: "Added instead of multiplying", s(F(d, a)): "Divided instead of multiplying"}), (f"A town has {d} people for each square mile and {big(d * a)} people. How many square miles is it?", a, {big(d * d * a): "Multiplied instead of dividing", big(d * a - d): "Subtracted"})][k]; return ask(q, big(v), "people ÷ area = density", wrong=w)


@template("HSG-MG.A.2", "acb720", "Grams per cubic centimeter")
def density_vol(r):
    d, (l, w, h) = r.choice([2, 3, 8, 11, 19, F(1, 2)]), (r.randint(2, 9), 2 * r.randint(1, 4), r.randint(2, 9)); V = l * w * h; k = r.random() < .5; return ask(f"A block is {l} by {w} by {h} cm. Each cubic cm is {mixed(F(d))} grams. How many grams is the block?", mixed(F(d) * V), f"{V} × {mixed(F(d))}", wrong={mixed(V / F(d)): "Divided instead of multiplying", V: "Gave the volume", mixed(F(d) * (l + w + h)): "Added the edges"}) if k else ask(f"A block is {l} by {w} by {h} cm and weighs {mixed(F(d) * V)} grams. How many grams is each cubic cm?", mixed(F(d)), f"{mixed(F(d) * V)} ÷ {V}", wrong={mixed(1 / F(d)): "Divided the wrong way round", mixed(F(d) * V): "Gave the weight of the block"})


@template("HSG-MG.A.3", "bd3e69", "Design something")
def design(r):
    k = r.randrange(3); a = r.randint(3, 12)
    if k == 0:
        w, g = r.choice([8, 10, 12]), r.randint(2, 4); n = r.randint(3, 8); T = n * w + (n - 1) * g + r.randint(0, g + w - 1); return ask(f"A page is {T} cm wide. Columns are {w} cm wide with {g} cm between them. How many columns fit?", n, f"{n} × {w} + {n - 1} × {g} = {n * w + (n - 1) * g}", wrong={n + 1: "One too many", T // w: "Left out the gaps"} if T // w != n else {n + 1: "One too many", T // (w + g) if T // (w + g) != n else n - 1: "Counted a gap after the last one"})
    if k == 1:
        return ask(f"You have {4 * a} m of fence for a rectangular pen. What is the greatest area it can have, in square meters?", a * a, f"A square with sides of {a}", wrong={a: "Gave the side", 4 * a * a: "Used half the fence for each side"})
    return ask(f"You have {4 * a} m of fence for a pen against a wall, so only three sides need fence. The side along the wall is {2 * a} m. What is the area, in square meters?", 2 * a * a, f"The other two sides are {a} each", wrong={a * a: "Made it a square", 4 * a * a: "Did not halve what was left"})


# ---- Similarity
@template("HSG-SRT.A.1.a", "ead80c", "A line through the center of a dilation")
def dil_thru(r):
    m, k = signed(r, 1, 4), r.choice([2, 3, 4]); return pick(r, f"A dilation makes every point {k} times as far from the origin. What does the line {nb(f'y = {lin(m, chr(120), 0)}')} become?", f"y = {lin(m, 'x', 0)}", {f"y = {lin(m * k, 'x', 0)}": "Multiplied the slope", f"y = {lin(m, 'x', 0)} + {k}": "Moved the line"}, "It goes through the center, so it does not move")


@template("HSG-SRT.A.1.a", "f91118", "A line that misses the center")
def dil_line(r):
    m, c, k = signed(r, 1, 4), signed(r, 1, 6), r.choice([2, 3, 4]); q = r.random() < .5; return ask(f"A dilation makes every point {k} times as far from the origin. {'What is the new slope of' if q else 'Where does it make'} the line {nb(f'y = {lin(m, chr(120), c)}')}{'?' if q else ' cross the y-axis? Write y = __'}", s(m if q else c * k), "It stays parallel, and its distance from the center is multiplied", accept=[] if q else [f"y = {s(c * k)}"], wrong={s(m * k if q else c): "Multiplied the slope" if q else "Thought it does not move", s(F(1, m) if q else c + k): "Turned it over" if q else "Added the scale factor"})


@template("HSG-SRT.A.1.b", "768d53", "Length after a dilation")
def dil_len(r):
    a, c, e = r.choice(TRIP[:4]); k = r.choice([F(2), F(3), F(1, 2), F(5, 2)]); x, y = signed(r, 1, 4), signed(r, 1, 4); return ask(f"The segment from {pt(x, y)} to {pt(x + a, y + c)} is dilated (resized) by a scale factor of {mixed(k)}. How long is it now?", mixed(e * k), f"{e} × {mixed(k)}", wrong={e: "Gave the length before", mixed(e + k): "Added the scale factor", mixed(e / k): "Divided instead of multiplying"})


@template("HSG-SRT.A.2", "9340a6", "Are they similar")
def is_sim(r):
    a, c, e = sorted(r.sample(range(4, 10), 3)); k = r.choice([2, 3]); f = lambda t: ", ".join(map(str, t)); g = [(a * k, c * k, e * k)]; bad = [(a + k, c + k, e + k), (a * k, c * k, e * k + 1)]
    if a + c <= e:
        return is_sim(r)
    return pick(r, f"Which triangle is similar to one with sides {f((a, c, e))}?", f(g[0]), {f(bad[0]): "Added the same amount to each side", f(bad[1]): "One side does not match"})


template("HSG-SRT.B.4", "0aa48e", "Similar from two angles")(grade8.aa)


@template("HSG-SRT.B.4", "f8da15", "Similar from two sides and the angle between")
def sim_sas(r):
    p, q = r.sample(range(3, 10), 2); k, g = r.choice([2, 3, F(3, 2)]), r.randint(30, 80); p, q = (2 * p, 2 * q) if k == F(3, 2) else (p, q); return ask(f"Two similar triangles each have a {g}° angle. In one it is between sides of {p} and {q}. In the other, the side matching {p} is {int(p * k)}. How long is the side matching {q}?", int(q * k), f"Each side is multiplied by {mixed(F(k))}", wrong={int(q + p * k - p): "Added the same amount to both", q: "Copied the side", mixed(F(p * p * k, q)): "Matched the wrong sides"})


@template("HSG-SRT.B.4", "d79aa7", "Similar from three sides")
def sim_sss(r):
    a, c, e = sorted(r.sample(range(4, 10), 3)); k = r.choice([2, 3, 4])
    if a + c <= e:
        return sim_sss(r)
    return ask(f"Triangles with sides {a}, {c}, {e} and {a * k}, {c * k}, __ are similar. What goes in the blank?", e * k, f"Each side is multiplied by {k}", wrong={e + a * k - a: "Added the same amount to each", e: "Copied the side"})


@template("HSG-SRT.B.5", "cb92d8", "Use matching parts")
def use_cong(r):
    x, p = r.randint(3, 12), r.randint(2, 5); c = r.randint(1, 20); L = p * x + c; return ask(f"Triangles ABC and DEF are congruent. AB is {nb(f'{p}x + {c}')} and DE is {L}. What is x?", x, f"{p}x = {p * x}", wrong={p * x: "Did not divide", s(F(L + c, p)): "Added instead of subtracting"}) if r.random() < .6 else ask(f"Triangles ABC and DEF are congruent. Angle A is {20 + 3 * x}° and angle B is {30 + c}°. How many degrees is angle F?", 130 - 3 * x - c, "F matches C", accept=[f"{130 - 3 * x - c}°"], wrong={20 + 3 * x: "Gave A", 30 + c: "Gave B"})


@template("HSG-SRT.B.5", "dbe242", "Congruent triangles in a story")
def cong_story(r):
    c, a, e = r.choice([*((3 * k, 4 * k, 5 * k) for k in range(2, 16)), (20, 21, 29), (40, 42, 58)])
    fig = pictures.polygon([(0, 0), (a, 0), (0, c)], right=[0], corners=["A", None, "B"], extra=[{"poly": [(a, 0), (2 * a, -c), (2 * a, 0)]}, {"arc": [(2 * a, 0), 180, 270], "square": True}, {"seg": [(-.15 * a, 0), (2.15 * a, 0)]}, {"seg": [(-.15 * a, c), (2.15 * a, c)]}, {"text": (1.6 * a, .7 * c), "label": "river"}, {"text": (a, 0), "label": "C", "at": 235}, {"text": (2 * a, 0), "label": "D", "at": 45}, {"text": (2 * a, -c), "label": "E", "at": 270}, {"text": (1.55 * a, 0), "label": f"{a} m", "at": 90}, {"text": (2 * a, -c / 2), "label": f"{c} m", "at": 0}, {"text": (1.6 * a, -.6 * c), "label": f"{e} m", "at": 215}])
    return ask("Triangles ABC and DEC are congruent. How many meters wide is the river?", c, "AB matches DE", wrong={a: "Used CD, which matches CA", e: "Used CE, which matches CB"}, figure=fig)


@template("HSG-SRT.B.5", "82add1", "Find a side with similar triangles")
def use_sim(r):
    return grade8.similar(r) if r.random() < .5 else _split(r)


def _split(r):
    a, c = r.sample(range(2, 10), 2); k = r.choice([2, 3]); return ask(f"A line parallel to one side of a triangle cuts the other two. One is cut into {a} and {a * k}. The shorter part of the other is {c}. How long is its longer part?", c * k, f"The parts have the same ratio", wrong={c + a * k - a: "Added the same amount to both", c * (k + 1): "Gave the whole side", s(F(c, k)): "Divided instead of multiplying"})


@template("HSG-SRT.B.5", "59f0c9", "Shadows and similar triangles")
def sim_story(r):
    h, k = r.choice([4, 5, 6]), r.choice([2, 3, 4, 5, 6, 8]); sh = r.choice([3, 4, 6, 8, 9]); return ask(f"A {h}-foot child has {an(sh)}-foot shadow. At the same time a tree's shadow is {sh * k} feet. How many feet tall is the tree?", h * k, f"{sh * k} ÷ {sh} = {k} times", wrong={h + sh * k - sh: "Added the same amount to both", s(F(sh * k * sh, h)): "Matched the wrong lengths"})


@template("HSG-SRT.B.5", "4a5f2d", "Similar or congruent shapes")
def both_use(r):
    p, q = r.choice([(4, 9), (9, 4), (2, 8), (3, 12), (5, 20), (4, 16), (9, 16)]); h = math.isqrt(p * q)
    return ask(f"In a right triangle, the height to the longest side cuts it into {p} and {q}. How long is the height?", h, f"√({p} × {q})", wrong={p * q: "Did not take the square root", s(F(p + q, 2)): "Found the average"}) if r.random() < .6 else ask(f"A rectangle is cut along a diagonal. One piece has an area of {p * q} cm². How many cm² is the rectangle?", 2 * p * q, "The two pieces are congruent", wrong={p * q: "Gave one piece", s(F(p * q, 2)): "Halved instead of doubling"})


# ---- Right triangle trigonometry
def _rt(r):
    a, c, e = r.choice([t for t in TRIP if t[1] / t[0] < 3.6]); return a, c, e


@template("HSG-SRT.C.6", "165b60", "Sine, cosine and tangent as fractions")
def ratio(r):
    a, c, e = _rt(r); w = r.choice(["sin", "cos", "tan"]); v = {"sin": F(a, e), "cos": F(c, e), "tan": F(a, c)}; return ask(f"What is {w} x, as a fraction?", frac(v[w]), {"sin": "Opposite over longest", "cos": "Next to it over longest", "tan": "Opposite over next to it"}[w], accept=[f"{v[w].numerator}/{v[w].denominator}"], wrong={frac(v[k]): f"Gave the {dict(sin='sine', cos='cosine', tan='tangent')[k]}" for k in v if k != w} | {frac(1 / v[w]): "Turned the fraction over"}, figure=pictures.right_triangle(c, a, (c, a, e), angle="x"))


@template("HSG-SRT.C.6", "19124e", "The same angle, the same ratio")
def ratio_same(r):
    a, c, e = r.choice(TRIP[:4]); k = r.choice([2, 3, 4, 10]); return ask(f"In a right triangle, sin A = {a}/{e}. In a larger one with the same angle A, the longest side is {e * k}. How long is the side opposite A?", a * k, f"{a}/{e} = __/{e * k}", wrong={a: "Copied the side", c * k: "Gave the other side", a + e * k - e: "Added the same amount to both"})


@template("HSG-SRT.C.7", "c15920", "Sine of one angle, cosine of the other")
def cofn(r):
    a = r.choice([x for x in range(5, 86) if x != 45]); k = r.randrange(3)
    if k < 2:
        return ask(f"{nb(f'{[chr(115) + chr(105) + chr(110), chr(99) + chr(111) + chr(115)][k]} {a}° = {[chr(99) + chr(111) + chr(115), chr(115) + chr(105) + chr(110)][k]} __°')}. What goes in the blank?", 90 - a, "The two angles add to 90°", wrong={a: "Copied the angle", 180 - a: "Used 180°"})
    x = r.randint(5, 25); n = r.choice([2, 3]); w = 90 - (n + 1) * x
    if w <= 0:
        return cofn(r)
    return ask(f"{nb(f'sin(x + {w})° = cos({n}x)°')}, and both angles are less than 90°. What is x?", x, f"{n + 1}x + {w} = 90", wrong={s(F(w, n - 1)): "Made the angles equal", n * x: "Gave the angle"})


EXACT = {"sin": {30: (2, 1), 45: (2, 2), 60: (2, 3)}, "cos": {30: (2, 3), 45: (2, 2), 60: (2, 1)}, "tan": {30: (3, 3), 45: (1, 1), 60: (1, 3)}}     # (d, m) is √m ÷ d


def _times(n, w, g):
    """n × the sine, cosine or tangent of 30°, 45° or 60°, and the other ways to write it."""
    d, m = EXACT[w][g]; k = n // d
    return (f"{k}√{m}", [f"{k} × √{m}", f"√{m} × {k}", f"√{k * k * m}", f"{n}√{m}/{d}", *([f"{n}/√{m}"] if d == m else []), f"{k * m ** .5:.1f}", f"{k * m ** .5:.2f}"]) if m > 1 else (str(k), [])


def _trig(r, w):
    """The angle is always one whose sine, cosine and tangent the student should know, and the
    question never says which of the three to use."""
    g, n = r.choice([30, 45, 60]), 6 * r.randint(1, 10); v, ok = _times(n, w, g); known = {30: "1, √3, 2", 45: "1, 1, √2", 60: "1, √3, 2"}[g]
    if r.random() < .3:
        q = {"sin": f"A {n}-foot ladder reaches {v} feet up a wall. How many degrees does it make with the ground?", "cos": f"The foot of a {n}-foot ladder is {v} feet from a wall. How many degrees does it make with the ground?", "tan": f"A point on the ground is {n} feet from a wall that is {v} feet tall. A straight wire joins it to the top of the wall. How many degrees does the wire make with the ground?"}[w]
        return ask(q, g, f"{w} {g}° = {v} ÷ {n}", accept=[f"{g}°"], wrong={x: "Gave the other angle" if x == 90 - g else "Matched the wrong ratio" for x in (30, 45, 60) if x != g})
    x = math.cos(math.radians(g)), math.sin(math.radians(g)); draw = lambda *L: pictures.right_triangle(*x, L, angle=f"{g}°")
    q, fig = r.choice({
        "sin": [(f"A {n}-foot ladder leans on a wall and makes {g}° with the ground. How many feet up the wall does it reach?", None), (f"A ramp is {n} m long and makes {g}° with the ground. How many meters does it rise?", None), (f"A kite's string is {n} m long. Exactly how many meters high is the kite?", draw(None, "x", f"{n} m"))],
        "cos": [(f"A {n}-foot ladder leans on a wall and makes {g}° with the ground. How many feet is the foot of the ladder from the wall?", None), (f"A cable holds up a pole. Exactly how many meters is its end from the pole?", draw("x", None, f"{n} m"))],
        "tan": [(f"A tree's shadow is {n} feet long. Exactly how many feet tall is the tree?", draw(f"{n} ft", "x", None)), (f"A boat is {n} m from a cliff. Exactly how many meters tall is the cliff?", draw(f"{n} m", "x", None)), (f"A wire goes from the top of a pole to the ground, {n} feet from the pole, and makes {g}° with the ground. How many feet tall is the pole?", None)]}[w])
    o = [f for f in ("sin", "cos", "tan") if f != w]
    return ask(q if fig else f"{q} Give an exact answer.", v, f"{n} × {w} {g}°; the sides go {known}", accept=ok, wrong={_times(n, f, g)[0]: f"Used {dict(sin='sine', cos='cosine', tan='tangent')[f]}" for f in o} | {n * g: "Multiplied by the angle"}, figure=fig)


for w, p, nm in [("cos", "fdde33", "cosine"), ("sin", "6c2491", "sine"), ("tan", "3c246e", "tangent")]:
    reg("HSG-SRT.C.8", p, f"Use {nm} in a story", f"trig_{w}")(lambda r, w=w: _trig(r, w))


def _sp(r, a):
    n = r.randint(2, 15)
    if a == 45:
        k = r.randrange(2); return ask(f"A right triangle has two 45° angles. Each short side is {n}. The longest side is {nb('__√2')}. What goes in the blank?" if k else f"The diagonal of a square is {nb(f'{n}√2')}. How long is a side?", n, "Longest = short × √2", wrong={2 * n: "Multiplied by 2, not √2", s(F(n, 2)): "Halved it", n * n: "Squared it"})
    k = r.randrange(4); q, v, w = [(f"The shortest side is {n}. How long is the longest?", 2 * n, {n: "Took them as equal", 3 * n: "Multiplied by 3"}), (f"The longest side is {2 * n}. How long is the shortest?", n, {4 * n: "Doubled instead of halving", 2 * n: "Took them as equal"}), (f"The shortest side is {n}. The middle side is {nb('__√3')}. What goes in the blank?", n, {2 * n: "Used the longest side", 3 * n: "Multiplied by 3"}), (f"The longest side is {2 * n}. The middle side is {nb('__√3')}. What goes in the blank?", n, {2 * n: "Did not halve first", 3 * n: "Multiplied by 3"})][k]; return ask(f"A triangle has angles of 30°, 60° and 90°. {q}", v, "Sides go 1, √3, 2", wrong=w)


for std in ("HSG-SRT.C.8", "HSG-SRT.C.8.1"):
    reg(std, "d2f19b", "The 30°, 60°, 90° triangle", "sp30")(lambda r: _sp(r, 30))
    reg(std, "70d8b4", "The 45°, 45°, 90° triangle", "sp45")(lambda r: _sp(r, 45))


@template("HSG-SRT.C.8", "c5c0a7", "Right triangles in a story")
def rt_story(r):
    return grade8.pyth_story(r) if r.random() < .5 else _trig(r, r.choice(["sin", "cos", "tan"]))


@template("HSG-SRT.D.10", "e2f1c7", "Law of cosines")
def law_cos(r):
    a, c, e = r.choice([(5, 8, 7), (3, 8, 7), (7, 15, 13), (8, 15, 13), (5, 21, 19), (16, 21, 19)]); t = r.choice([60, 60, 120]); a, c, e = (a, c, e) if t == 60 else r.choice([(3, 5, 7), (7, 8, 13), (5, 16, 19), (9, 15, 21), (6, 10, 14)]); cs = "0.5" if t == 60 else "–0.5"
    return ask(f"Two sides of a triangle are {a} and {c}, with {t}° between them. {nb(f'cos {t}° = {cs}')}. How long is the third side?", e, f"{a * a} + {c * c} {'–' if t == 60 else '+'} {a * c} = {e * e}", wrong={e * e: "Did not take the square root", round((a * a + c * c) ** .5, 1): "Used the Pythagorean theorem", round((a * a + c * c + (a * c if t == 60 else -a * c)) ** .5, 1): "Wrong sign on the last part"})


def _lsin(r):
    n = r.randint(3, 20); A, B, sa, sb = r.choice([(30, 90, "0.5", "1"), (30, 53, "0.5", "0.8"), (37, 53, "0.6", "0.8"), (37, 30, "0.6", "0.5"), (53, 30, "0.8", "0.5"), (24, 53, "0.4", "0.8")]); a = D(n) * D(sa) * 10; x = D(n) * D(sb) * 10; return A, B, sa, sb, a, x


@template("HSG-SRT.D.10", "bd6d80", "Law of sines")
def law_sin(r):
    A, B, sa, sb, a, x = _lsin(r); return ask(f"In a triangle, the side opposite {A}° is {dec(a)} cm. How many cm is the side opposite {B}°? Use {nb(f'sin {A}° = {sa}')} and {nb(f'sin {B}° = {sb}')}.", dec(x), f"{dec(a)} ÷ {sa} × {sb}", wrong={dec((a * D(sa) / D(sb)).quantize(D("0.01"))): "Turned the ratio over", s(F(str(a)) * B / A): "Used the angles instead of their sines"})


@template("HSG-SRT.D.11", "bbdb5e", "Any triangle in a story")
def law_story(r):
    if r.random() < .5:
        a, c, e = r.choice([(5, 8, 7), (3, 8, 7), (7, 15, 13), (8, 15, 13), (16, 21, 19)]); k = r.choice([1, 2, 10])
        fig = pictures.polygon([(0, 0), (c, 0), (a / 2, a * math.sqrt(3) / 2)], sides=[f"{c * k} km", "x", f"{a * k} km"], angles=["60°"], corners=["P", "R", "Q"])
        return ask(f"Ships sail from port P to Q and R. How many km is Q from R? Use {nb('cos 60° = 0.5')}.", e * k, f"√({(a * k) ** 2} + {(c * k) ** 2} – {a * c * k * k})", wrong={round(((a * k) ** 2 + (c * k) ** 2) ** .5, 1): "Used the Pythagorean theorem", (a + c) * k: "Added the distances"}, figure=fig)
    A, B, sa, sb, a, x = _lsin(r); u, v = math.radians(A), math.radians(B); t = 10 * math.sin(v) / math.sin(u + v)
    fig = pictures.polygon([(0, 0), (10, 0), (t * math.cos(u), t * math.sin(u))], sides=[None, f"{dec(a)} km", "x"], angles=[f"{A}°", f"{B}°"], corners=["P", "Q", "F"])
    return ask(f"How many km is the fire, F, from tower P? Use {nb(f'sin {A}° = {sa}')} and {nb(f'sin {B}° = {sb}')}.", dec(x), f"{dec(a)} ÷ {sa} × {sb}", wrong={dec((a * D(sa) / D(sb)).quantize(D("0.01"))): "Turned the ratio over", s(F(str(a)) * B / A): "Used the angles instead of their sines"}, figure=fig)


@template("HSG-SRT.D.11", "5f9c89", "Law of sines in a right triangle")
def law_rt(r):
    n = r.randint(3, 25); return ask(f"A right triangle has a 30° angle. The side opposite it is {n} cm. {nb('sin 30° = 0.5')} and {nb('sin 90° = 1')}. How many cm is the longest side?", 2 * n, f"{n} ÷ 0.5 × 1", wrong={s(F(n, 2)): "Multiplied by the sine instead of dividing", 3 * n: "Used the angles instead of their sines"}) if r.random() < .5 else ask(f"A right triangle has short sides {TRIP[n % 5][0]} and {TRIP[n % 5][1]}. {nb('cos 90° = 0')}. What does the law of cosines give for the longest side?", TRIP[n % 5][2], "The last part is 0", wrong={TRIP[n % 5][2] ** 2: "Did not take the square root", TRIP[n % 5][0] + TRIP[n % 5][1]: "Added the sides"})


@template("HSG-SRT.D.9", "a4edaf", "Area from two sides and an angle")
def area_sin(r):
    a, c = 2 * r.randint(2, 10), r.randint(3, 15); g = r.choice([30, 150, *TRIG]); v = D("0.5") if g in (30, 150) else D(TRIG[g][0]); A = v * a * c / 2; return ask(f"Two sides of a triangle are {a} cm and {c} cm, with {g}° between them. {nb(f'sin {g}° = {dec(v)}')}. How many square cm is its area?", dec(A), f"{a} × {c} × {dec(v)} ÷ 2", wrong={dec(2 * A): "Did not halve", s(F(a * c, 2)): "Left out the sine"})


# ---- Probability
@template("HSS-CP.A.1", "3adc18", "Count what can happen")
def space(r):
    return r.choice([grade7.count_space, grade7.pick_results])(r)


@template("HSS-CP.A.1", "99f8fb", "And, or, not")
def sets(r):
    n = r.choice([10, 12, 15, 20]); d = r.choice([3, 4, 5]); A, B_ = {x for x in range(1, n + 1) if x % 2 == 0}, {x for x in range(1, n + 1) if x % d == 0}; w, S = r.choice([("even and a multiple of {}", A & B_), ("even or a multiple of {}", A | B_), ("not even and not a multiple of {}", set(range(1, n + 1)) - A - B_)]); o = {len(A & B_): "Found “and”", len(A | B_): "Found “or”", len(A) + len(B_): "Counted some twice", n - len(S): "Counted the others"}; return ask(f"Cards are numbered 1 to {n}. How many are {w.format(d)}?", len(S), ", ".join(map(str, sorted(S))), wrong=o)


@template("HSS-CP.A.2", "f703c6", "Independent events")
def indep(r):
    p, q = r.sample(["0.2", "0.3", "0.4", "0.5", "0.6", "0.8"], 2); k = r.randrange(3)
    if k == 0:
        return ask(f"A and B are independent. P(A) is {p} and P(B) is {q}. What is P(A and B)?", dec(D(p) * D(q)), f"{p} × {q}", wrong={dec(D(p) + D(q)): "Added instead of multiplying", p: "Gave P(A)"})
    if k == 1:
        return ask(f"A and B are independent. P(A) is {p} and P(B) is {q}. What is the chance of A if B has happened?", p, "B does not change it", wrong={q: "Gave P(B)", dec(D(p) * D(q)): "Found P(A and B)"})
    return pick(r, f"P(A) is {p} and P(B) is {q}. Which P(A and B) would make them independent?", dec(D(p) * D(q)), {dec(D(p) + D(q)): "Added instead of multiplying", dec(abs(D(p) - D(q))): "Subtracted instead of multiplying"})


def _bag(r):
    a, c = r.randint(3, 9), r.randint(3, 9); return a, c, a + c


@template("HSS-CP.A.3", "91be62", "Chance when you know something")
def cond(r):
    n, d, A = r.choice([(6, "even", [2, 4, 6]), (6, "more than 2", [3, 4, 5, 6]), (6, "odd", [1, 3, 5]), (8, "even", [2, 4, 6, 8]), (10, "more than 4", [5, 6, 7, 8, 9, 10])]); x = r.choice(A); return ask(f"A spinner has equal parts 1 to {n}. You are told it landed on a number that is {d}. What is the chance it is {x}?", f"1/{len(A)}", f"Only {', '.join(map(str, A))} are left", wrong={f"1/{n}": "Left out what you were told", f"{len(A)}/{n}": "Found the chance of what you were told"})


@template("HSS-CP.A.3", "3a9257", "Chance of both, and of one given the other")
def cond_rule(r):
    q = r.choice([F(1, 2), F(2, 5), F(3, 5), F(4, 5), F(3, 10), F(1, 4)]); g = r.choice([x for x in (F(1, 2), F(1, 3), F(2, 3), F(3, 4), F(1, 4)) if x != q]); j = q * g
    return ask(f"P(A and B) is {frac(j)} and P(B) is {frac(q)}. What is the chance of A if B has happened?", frac(g), f"{frac(j)} ÷ {frac(q)}", wrong={frac(j * q): "Multiplied instead of dividing", frac(q / j) if q != j else "1": "Divided the wrong way round", frac(j): "Gave P(A and B)"}) if r.random() < .6 else ask(f"P(B) is {frac(q)}. If B happens, the chance of A is {frac(g)}. What is P(A and B)?", frac(j), f"{frac(q)} × {frac(g)}", wrong={frac(q + g): "Added instead of multiplying", frac(g): "Gave the second chance"})


def _twt(r):
    R, C = r.choice([(("boys", "girls"), ("soccer", "tennis")), (("adults", "children"), ("tea", "juice")), (("9th", "10th"), ("bus", "walk"))]); n = [[r.randint(2, 20) for _ in C] for _ in R]; return R, C, n, table(("", *C), (R[0], *n[0]), (R[1], *n[1]))


@template("HSS-CP.A.4", "02a710", "Chances from a table")
def two_way_p(r):
    R, C, n, fig = _twt(r); T = sum(map(sum, n)); i, j = r.randrange(2), r.randrange(2); row, col = sum(n[i]), n[0][j] + n[1][j]
    if r.random() < .5:
        return ask(f"One person is picked. What is the chance of “{R[i]}” and “{C[j]}”?", frac(F(n[i][j], T)), f"{n[i][j]} of {T}", accept=[f"{n[i][j]}/{T}"], wrong={frac(F(n[i][j], row)): "Divided by the row, not everyone", frac(F(n[i][j], col)): "Divided by the column, not everyone"}, figure=fig)
    return ask(f"One of the “{C[j]}” people is picked. What is the chance of “{R[i]}”?", frac(F(n[i][j], col)), f"{n[i][j]} of {col}", accept=[f"{n[i][j]}/{col}"], wrong={frac(F(n[i][j], T)): "Divided by everyone", frac(F(n[i][j], row)): "Divided by the row, not the column"}, figure=fig)


template("HSS-CP.A.4", "42c829", "A table with no link")(grade8.no_link)


@template("HSS-CP.A.5", "395bd3", "Does one change the other")
def everyday(r):
    L = [("You flip a coin twice", 1), ("You roll a cube, then flip a coin", 1), ("You pick a card, put it back, pick again", 1), ("You pick a marble, keep it, pick another", 0), ("It is cloudy, and it rains", 0), ("You study, and you pass", 0), ("You draw a name, keep it, draw another", 0)]; k = r.random() < .5; g = [x for x, i in L if i == k]; o = [x for x, i in L if i != k]; return pick(r, f"Where does the first {'not change' if k else 'change'} the chance of the second?", r.choice(g), {x: "Mixed up independent and dependent" for x in r.sample(o, 2)})


@template("HSS-CP.B.6", "95905e", "Find a conditional chance")
def cond_calc(r):
    a, c, t = r.randint(3, 15), r.randint(3, 15), r.randint(3, 15); return ask(f"{a + c} students play a sport and {a} of those also play music. There are {a + c + t} students. One who plays a sport is picked. What is the chance they also play music?", frac(F(a, a + c)), f"{a} of {a + c}", accept=[f"{a}/{a + c}"], wrong={frac(F(a, a + c + t)): "Divided by all the students", frac(F(a + c, a + c + t)): "Found the chance of playing a sport"})


@template("HSS-CP.B.6", "5b179f", "What a conditional chance says")
def cond_mean(r):
    n = r.choice([100, 200]); sick = r.choice([10, 20, 30, 40]); well = n - sick; tp = r.randint(sick * 6 // 10, sick - 1); fp = r.randint(2, well // 5)
    while fp == sick - tp:
        fp = r.randint(2, well // 5)
    return ask(f"Of {n} people, {sick} are ill and {well} are well. A test is positive for {tp} of the ill people and {fp} of the well people. One person with a positive test is picked. What is the chance they are ill?", frac(F(tp, tp + fp)), f"{tp} + {fp} = {tp + fp} tested positive, and {tp} of them are ill", accept=[f"{tp}/{tp + fp}"], wrong={frac(F(tp, sick)): "Found the chance of a positive test when ill", frac(F(sick, n)): "Left out the test", frac(F(tp, n)): "Divided by everyone tested"})


@template("HSS-CP.B.7", "fca764", "Add chances without counting twice")
def add_rule(r):
    while True:
        p, q, j = D(r.randint(2, 7)) / 10, D(r.randint(2, 7)) / 10, D(r.randint(1, 3)) / 10
        if j < min(p, q) and p + q - j <= 1:
            break
    return ask(f"P(A) is {dec(p)}, P(B) is {dec(q)} and P(A and B) is {dec(j)}. What is P(A or B)?", dec(p + q - j), f"{dec(p)} + {dec(q)} – {dec(j)}", wrong={dec(p + q): "Counted both twice", dec(p * q): "Multiplied", dec(p + q - 2 * j): "Took away both twice"})


@template("HSS-CP.B.7", "9ed455", "Events that cannot both happen")
def disjoint(r):
    g = r.sample(["roll a 2 / roll a 5", "pick a red card / pick a spade", "it is Monday / it is Friday", "roll an odd number / roll a 4"], r.choice([1, 2])); bad = r.sample(["roll a 2 / roll an even number", "pick a king / pick a heart", "it rains / it is Monday", "roll more than 3 / roll a 5"], 3 - len(g)); return which(r, "One roll, one card or one day. Which pairs cannot both happen?", g, bad, "Nothing is in both", "Both can happen at once in those")


@template("HSS-CP.B.7", "fdfc32", "Or, in a story")
def or_story(r):
    a, c, j, o = r.randint(5, 20), r.randint(5, 20), r.randint(2, 4), r.randint(2, 15); T = a + c - j + o; return ask(f"Of {T} students, {a} have a dog, {c} have a cat and {j} have both. One is picked. What is the chance they have a dog or a cat?", frac(F(a + c - j, T)), f"{a} + {c} – {j} = {a + c - j}", accept=[f"{a + c - j}/{T}"], wrong={frac(F(a + c, T)) if a + c < T else str(a + c): "Counted those with both twice", frac(F(j, T)): "Found those with both", frac(F(o, T)): "Found those with neither"})


@template("HSS-CP.B.8", "3b6e17", "Two picks without putting back")
def no_replace(r):
    a, c, n = _bag(r); same = r.random() < .6; v = F(a * (a - 1), n * (n - 1)) if same else F(a * c, n * (n - 1)); return ask(f"A bag has {a} red and {c} blue marbles. Two are taken out, one after the other. What is the chance {'both are red' if same else 'the first is red and the second is blue'}?", frac(v), f"{a}/{n} × {a - 1 if same else c}/{n - 1}", wrong={frac(F(a * a, n * n) if same else F(a * c, n * n)): "Put the first one back", frac(F(a, n)): "Found only the first pick"})


@template("HSS-CP.B.8", "4f5998", "Both, in a story")
def and_story(r):
    p, q = r.choice([20, 30, 40, 50, 60, 80]), r.choice([10, 20, 50, 70, 90]); N = r.choice([100, 200, 500, 1000]); v = N * p * q // 10000; return ask(f"{p}% of {big(N)} people buy a phone. {q}% of those also buy a case. How many buy both?", v, f"{q}% of {N * p // 100}", wrong={N * q // 100: "Took the second percent of everyone", N * p // 100: "Stopped after the first percent", N * (p + q) // 100: "Added the percents"})


@template("HSS-CP.B.9", "f9ceb3", "Choose in order")
def perm(r):
    n = r.randint(5, 10); k = r.choice([2, 3]); v = math.perm(n, k); t = r.choice([f"{n} runners race. In how many ways can the first {k} places go?", f"A club of {n} picks {'a leader and a helper' if k == 2 else 'a leader, a helper and a treasurer'}. In how many ways?", f"In how many ways can {k} of {n} books stand in a row?"]); return ask(t, v, " × ".join(str(n - i) for i in range(k)), wrong={math.comb(n, k): "Left out the order", n ** k: "Used one more than once", n * k: "Multiplied the two numbers"})


@template("HSS-CP.B.9", "06c73e", "Choose a group")
def comb(r):
    n = r.randint(5, 10); k = r.choice([2, 3]); v = math.comb(n, k); t = r.choice([f"In how many ways can you choose {k} of {n} friends to come with you?", f"A pizza has {k} different toppings from a list of {n}. How many such pizzas are there?", f"{n} people each shake hands once with everyone else. How many handshakes are there?" if k == 2 else f"How many groups of 3 can be picked from {n} people?"]); return ask(t, v, f"{math.perm(n, k)} ÷ {math.factorial(k)}", wrong={math.perm(n, k): "Counted each group more than once", n * k: "Multiplied the two numbers", n ** k: "Used one more than once"})


@template("HSS-CP.B.9", "d74dd6", "Does order matter")
def perm_or_comb(r):
    n = r.randint(5, 9); return perm(r) if r.random() < .35 else comb(r) if r.random() < .5 else pick(r, "In which does the order matter?", r.choice(["a 4-digit code", "first, second and third prize", "the order of songs in a show"]), {x: "The order does not change those" for x in r.sample(["3 friends for a trip", "2 toppings for a pizza", "5 cards in a hand", "a team of 4"], 2)})


@template("HSS-MD.B.6", "a161c5", "A fair way to choose")
def fair(r):
    n = r.choice([3, 4, 5]); t = {3: ("roll a cube: 1–2, 3–4, 5–6", ["flip two coins: 0, 1 or 2 heads", "guess a number"]), 4: ("flip two coins: HH, HT, TH, TT", ["flip three coins: 0, 1, 2 or 3 heads", "roll a cube: 1, 2, 3, more"]), 5: ("draw one of 5 equal slips", ["roll a cube: 1, 2, 3, 4, more", "spin 4 equal parts"])}[n]
    if r.random() < .6:
        return pick(r, f"{n} people want one prize. Which gives each the same chance?", t[0], {x: "Some are more likely than others" for x in t[1]})
    k = r.choice([6, 10, 12, 20]); m = r.choice([d for d in (2, 3, 4, 5, 6) if k % d]); return ask(f"Numbers 1 to {k} are equally likely. {m} people want the same chance. What is the most numbers you can use?", k // m * m, f"{k // m} each", wrong={k: "They cannot be shared equally", k // m: "Gave how many each person gets"})


def _ev(r):
    n = r.choice([4, 5, 8, 10]); w = n * r.randint(1, 4); c = r.randint(1, 6); return n, w, c


@template("HSS-MD.B.7", "36ff13", "Is the game worth it")
def decide(r):
    n, w, c = _ev(r); v = F(w, n) - c; return ask(f"A game costs ${c}. 1 time in {n} you win ${w}. On average, how many dollars do you gain or lose each time? Use a minus sign for a loss.", s(v), f"{w} ÷ {n} – {c}", accept=[f"–${-v}"] if v < 0 and v.denominator == 1 else [], wrong={s(F(w, n)): "Left out the cost", s(w - c): "Thought you always win", s(-v): "Wrong sign"})


@template("HSS-MD.B.7", "ef6abc", "Which plan is better")
def strategy(r):
    a, p, q, c = 10 * r.randint(2, 9), r.choice([20, 30, 40, 50]), r.choice([60, 70, 80, 90]), 10 * r.randint(1, 6); A, B_ = a * p // 10, c * q // 10
    if A == B_:
        return strategy(r)
    return ask(f"Shot A scores {a} points {p}% of the time. Shot B scores {c} points {q}% of the time. On average, how many points more is the better shot?", s(F(abs(a * p - c * q), 100)), f"{s(F(a * p, 100))} and {s(F(c * q, 100))}", wrong={abs(a - c): "Left out the chances", s(F(max(a * p, c * q), 100)): "Gave the better average"})
