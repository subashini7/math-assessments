"""High school standards outside Algebra I, Geometry and Algebra II: vectors, matrices,
more trigonometry, polar and parametric equations, and expected value."""
from templates.hs import *
from templates import grade7
from templates.grade_hs_algebra2 import PI, XY, _uc, _val, ang, cplx, log, sub
from templates.grade_hs_geometry import TRIP, _ev

vec = lambda x, y: f"({s(x)}, {s(y)})"


def mat(m):
    return " and ".join("(" + ", ".join(s(x) for x in row) + ")" for row in m)


def rmat(r, lo=1, hi=6):
    return [[signed(r, lo, hi) for _ in "ab"] for _ in "cd"]


def mmul(a, c):
    return [[sum(a[i][k] * c[k][j] for k in range(len(c))) for j in range(len(c[0]))] for i in range(len(a))]


det = lambda m: m[0][0] * m[1][1] - m[0][1] * m[1][0]
SPOT = {(0, 0): "top left", (0, 1): "top right", (1, 0): "bottom left", (1, 1): "bottom right"}


def entry(r):
    k = r.choice(list(SPOT)); return k, SPOT[k]


# ---- Systems with matrices
@template("HSA-REI.C.8", "52b216", "Write a system with a matrix")
def sys_mat(r):
    m = rmat(r); c = [signed(r, 1, 20) for _ in "ab"]; (i, j), say = entry(r); f = lambda row: poly([row[0], 0]) + (" + " if row[1] > 0 else " – ") + term(row[1], "y", 1); return ask(f"{nb(f(m[0]) + ' = ' + s(c[0]))} and {nb(f(m[1]) + ' = ' + s(c[1]))} are written as a matrix times (x, y). What is the {say} number of the matrix?", s(m[i][j]), "One row for each equation", wrong={s(m[j][i]): "Swapped rows and columns", s(c[i]): "Used the number on the right", s(-m[i][j]): "Wrong sign"})


@template("HSA-REI.C.9", "a40929", "Does the matrix have an inverse")
def has_inv(r):
    k = r.choice([1, 2]); g, n = [], []
    while len(n) < 3 - k:
        a, c, t = r.randint(1, 4), r.randint(1, 5), r.randint(2, 3); n.append([[a, c], [a * t, c * t]])
    while len(g) < k:
        m = [[r.randint(1, 6) for _ in "ab"] for _ in "cd"]
        if det(m):
            g.append(m)
    f = lambda m: "rows " + mat(m)
    if len({f(x) for x in g + n}) < 3:
        return has_inv(r)
    return which(r, "Which matrices have an inverse?", [f(x) for x in g], [f(x) for x in n], "ad – bc is not 0", "ad – bc is 0 for those")


def _unit(r):
    while True:
        m = rmat(r, 1, 6)
        if abs(det(m)) == 1:
            return m


@template("HSA-REI.C.9", "bfa4ed", "Find an inverse")
def inv_mat(r):
    m = _unit(r); d = det(m); v = [[m[1][1] * d, -m[0][1] * d], [-m[1][0] * d, m[0][0] * d]]; (i, j), say = entry(r); return ask(f"A matrix has rows {mat(m)}. What is the {say} number of its inverse?", s(v[i][j]), f"ad – bc = {s(d)}", wrong={s(-v[i][j]): "Wrong sign", s(m[i][j]): "Copied the matrix", s(v[j][i]): "Swapped rows and columns"})


@template("HSA-REI.C.9", "228407", "Solve with an inverse")
def inv_solve(r):
    m = _unit(r); x, y = signed(r, 1, 6), signed(r, 1, 6); d = det(m); v = [[m[1][1] * d, -m[0][1] * d], [-m[1][0] * d, m[0][0] * d]]; c = [m[0][0] * x + m[0][1] * y, m[1][0] * x + m[1][1] * y]; k = r.random() < .5; return ask(f"A × (x, y) = {vec(*c)}. The inverse of A has rows {mat(v)}. What is {'x' if k else 'y'}?", s(x if k else y), f"The inverse times {vec(*c)}", wrong={s(y if k else x): "Gave the other one", s(-(x if k else y)): "Wrong sign", s(c[0 if k else 1]): "Did not multiply"})


# ---- Logs and powers undo each other
@template("HSF-BF.B.5", "583960", "Logs and powers undo each other")
def log_undo(r):
    b_, n = r.choice([2, 3, 5, 7, 10]), r.randint(2, 30); k = r.randrange(2); return ask(f"What is {nb(up(b_, log(b_, n)) if k else log(b_, up(b_, n)))}?", n, "One undoes the other", wrong={b_ * n: "Multiplied them", b_: "Gave the base", b_ + n: "Added them"})


@template("HSF-BF.B.5", "be8712", "Undo a log or a power")
def log_use(r):
    b_, n, c = r.choice([2, 3, 10]), r.randint(2, 4), r.randint(1, 9); k = r.randrange(2)
    if k:
        x = b_ ** n - c; return ask(f"Solve {nb(f'{log(b_, f_(c))} = {n}')}", s(x), f"x + {c} = {b_ ** n}", accept=[f"x = {s(x)}"], wrong={s(b_ * n - c): "Multiplied instead of using a power", s(b_ ** n + c): "Wrong sign"})
    return ask(f"Solve {nb(f'{up(b_, f_(c)[1:-1])} = {big(b_ ** (n + c))}')}" if n + c < 9 else f"Solve {nb(f'{up(b_, f_(1)[1:-1])} = {big(b_ ** (n + 1))}')}", n, "Match the powers", accept=[f"x = {n}"], wrong={n + c if n + c < 9 else n + 1: "Left out the number added", n + 2 * c: "Wrong sign"})


def f_(c):
    return f"(x + {c})"


# ---- Parametric and polar
@template("HSF-IF.C.10", "26f25a", "Take out t")
def param_rect(r):
    a, c, d, e = r.choice([1, 2, 3]), signed(r, 1, 6), r.choice([2, 3, 4, 5]), signed(r, 1, 6); m, n = d, e - d * c; return ask(f"{nb(f'x = {lin(1, chr(116), c)}')} and {nb(f'y = {lin(d, chr(116), e)}')}. Without t, {nb(f'y = {d}x + __')}. What goes in the blank?", s(n), f"t = x {'–' if c > 0 else '+'} {abs(c)}", wrong={s(e): "Copied the number from y", s(e + d * c): "Wrong sign", s(e - c): f"Did not multiply by {d}"})


@template("HSF-IF.C.10", "fdc975", "Where it is at a time")
def param_eval(r):
    a, c, d, e, t = signed(r, 1, 5), signed(r, 1, 9), r.choice([1, 2, 3]), signed(r, 1, 9), r.randint(1, 5); x, y = a * t + c, d * t * t + e; return ask(f"{nb(f'x = {lin(a, chr(116), c)}')} and {nb(f'y = {poly([d, 0, e], chr(116))}')}. What point is it at when t = {t}?", vec(x, y), f"Put {t} in both", wrong={vec(y, x): "Wrote y first", vec(x, 2 * d * t + e): "Doubled instead of squaring", vec(a + c, d + e): "Used t = 1"}) if t != 1 else param_eval(r)


@template("HSF-IF.C.10", "45e219", "Find the time from a point")
def param_point(r):
    a, c, d, e, t = r.randint(1, 5), signed(r, 1, 9), r.randint(1, 5), signed(r, 1, 9), r.randint(2, 9); return ask(f"{nb(f'x = {lin(a, chr(116), c)}')} and {nb(f'y = {lin(d, chr(116), e)}')}. For what t is it at {vec(a * t + c, d * t + e)}?", t, f"{s(a * t)} ÷ {a}", accept=[f"t = {t}"], wrong={a * t + c: "Gave x", s(F(a * t + 2 * c, a)): "Wrong sign"})


@template("HSF-IF.C.11", "38b142", "From polar to x and y")
def polar_rect(r):
    R, d = 2 * r.randint(1, 8), r.choice([0, 60, 90, 120, 180, 240, 270, 300, 30, 150, 210, 330]); c, sn = map(_val, _uc(d)); k = r.choice([i for i, v in enumerate((c, sn)) if v is not None]); v = R * (c, sn)[k]; f = F(d, 180); return ask(f"A point has r = {R} and {nb('θ = ' + (ang(f.numerator, f.denominator) if d else '0'))}. What is its {'xy'[k]}?", s(v), f"{R} × {['cos', 'sin'][k]} {d}°", wrong={s(-v): "Wrong sign", R: "Gave r", s(R - v): "Subtracted"})


@template("HSF-IF.C.11", "9b8805", "From x and y to polar")
def rect_polar(r):
    a, c, e = r.choice(TRIP); x, y = r.choice([1, -1]) * a, r.choice([1, -1]) * c
    if r.random() < .6:
        return ask(f"What is r for the point {vec(x, y)}?", e, f"√({a * a} + {c * c})", wrong={a + c: "Added the lengths", e * e: "Did not take the square root", abs(x + y): "Added x and y"})
    n = r.randint(1, 9); d, X = r.choice([(45, (n, n)), (135, (-n, n)), (225, (-n, -n)), (315, (n, -n)), (90, (0, n)), (180, (-n, 0)), (270, (0, -n))]); return ask(f"How many degrees is θ, from 0 up to 360, for the point {vec(*X)}?", d, "Measure from the right, counterclockwise", accept=[f"{d}°"], wrong={360 - d: "Went clockwise", 45 if d != 45 else 90: "Used the wrong quadrant"})


def _cv(r):
    n = r.randint(2, 9); return n


@template("HSF-IF.C.11", "672857", "An equation in polar form")
def eq_polar(r):
    n = r.randint(2, 12); X, Y = up("x", 2), up("y", 2); t = r.choice([(f"{X} + {Y} = {n * n}", f"r = {n}", [f"r = {n * n}", f"θ = {n}"]), (f"x = {n}", f"r cos θ = {n}", [f"r sin θ = {n}", f"r = {n}"]), (f"y = {n}", f"r sin θ = {n}", [f"r cos θ = {n}", f"r = {n}"]), (f"{X} + {Y} = {n}x", f"r = {n} cos θ", [f"r = {n} sin θ", f"r = {n}"])]); return pick(r, f"Which is the polar form of {nb(t[0])}?", t[1], {x: "Mixed up x, y and r" for x in t[2]})


@template("HSF-IF.C.11", "d74145", "A polar equation in x and y")
def polar_eq(r):
    n = r.randint(2, 12); X, Y = up("x", 2), up("y", 2); t = r.choice([(f"r = {n}", f"{X} + {Y} = {n * n}", [f"{X} + {Y} = {n}", f"x + y = {n}"]), (f"r sin θ = {n}", f"y = {n}", [f"x = {n}", f"{X} + {Y} = {n}"]), (f"r cos θ = {n}", f"x = {n}", [f"y = {n}", f"{X} + {Y} = {n}"]), (f"r = {2 * n} sin θ", f"{X} + {Y} = {2 * n}y", [f"{X} + {Y} = {2 * n}x", f"y = {2 * n}"]), ("θ = π/4", "y = x", ["y = –x", "x = 1"])]); return pick(r, f"Which is {nb(t[0])} in x and y?", t[1], {x: "Mixed up x, y and r" for x in t[2]})


# ---- More trigonometry
SPV = {3: {"sin": "√3/2", "cos": "1/2", "tan": "√3"}, 4: {"sin": "√2/2", "cos": "√2/2", "tan": "1"}, 6: {"sin": "1/2", "cos": "√3/2", "tan": "√3/3"}}


def _spec(r, n):
    sh, T = {3: ("A triangle with equal sides of 2 is cut in half.", {"short": "1", "tall": "√3", "long": "2"}), 4: ("A right triangle has two sides of 1.", {"short": "1", "tall": "1", "long": "√2"}), 6: ("A triangle with equal sides of 2 is cut in half.", {"short": "1", "tall": "√3", "long": "2"})}[n]
    fn = r.choice(["sin", "cos", "tan"]); v = SPV[n][fn]; o = [x for x in ("1/2", "√2/2", "√3/2", "√3", "√3/3", "1", "2") if x != v]; L = r.randint(2, 12)
    if r.random() < .5:
        e = r.randint(2, 15); R_ = {3: ("half", f"The longest side is {2 * e}. What is the side next to the {PI}/3 angle?", e), 4: ("same", f"One short side is {e}. What is the other?", e), 6: ("half", f"The longest side is {2 * e}. What is the side across from the {PI}/6 angle?", e)}[n]; return ask(f"A right triangle has a {PI}/{n} angle. {R_[1]}", R_[2], "It is half the longest side" if n != 4 else "The two short sides are equal", wrong={2 * e: "Gave the longest side" if n != 4 else "Doubled it", 4 * e if n != 4 else s(F(e, 2)): "Doubled instead of halving" if n != 4 else "Halved it"})
    return pick(r, f"{sh} Use it to find {nb(f'{fn}({PI}/{n})')}.", v, {x: "Used the wrong two sides" for x in ([SPV[n][k] for k in SPV[n] if SPV[n][k] != v] + r.sample(o, 3))[:2] if x != v} | {o[0]: "Used the wrong two sides", o[1]: "Used the wrong two sides"})


for n, p in [(3, "5ead07"), (4, "5fe398"), (6, "6fa66a")]:
    reg("HSF-TF.A.3", p, f"Special triangles: {PI}/{n}", f"spec_{n}")(lambda r, n=n: _spec(r, n))


def _refl(r, how):
    fn = r.choice(["sin", "cos", "tan"]); v = D(r.randint(11, 89)) / 100; e, sg = {"2π – x": {"sin": -1, "cos": 1, "tan": -1}, "π + x": {"sin": -1, "cos": -1, "tan": 1}, "π – x": {"sin": 1, "cos": -1, "tan": -1}}[how], 0; x = e[fn] * v; t = lambda q: ("–" if q < 0 else "") + dec(abs(q)); return ask(f"{nb(f'{fn} x = {dec(v)}')}. What is {nb(f'{fn}({how})')}?", t(x), "Same size, check the sign on the unit circle", wrong={t(-x): "Wrong sign", dec(1 - v): "Took it from 1"})


for how, p, key in [("2π – x", "9aee6f", "two"), ("π + x", "35bd89", "plus"), ("π – x", "00d897", "minus")]:
    reg("HSF-TF.A.3", p, f"From x to {how}", f"refl_{key}")(lambda r, how=how: _refl(r, how))


@template("HSF-TF.B.6", "5f2690", "Make a wave that can be undone")
def restrict(r):
    k = r.randrange(2)
    if k:
        t = r.choice([("sin x", "–π/2 to π/2", ["0 to π", "0 to 2π"]), ("cos x", "0 to π", ["–π/2 to π/2", "0 to 2π"]), ("tan x", "–π/2 to π/2", ["0 to π", "0 to 2π"])]); return pick(r, f"On which part does {t[0]} take each value only once?", t[1], {x: "It takes some values twice there, or has a gap" for x in t[2]})
    d, v = r.choice([(30, "1/2"), (90, "1"), (0, "0"), (-30, "–1/2"), (-90, "–1")]) if r.random() < .5 else (None, None)
    if d is None:
        d, v = r.choice([(60, "1/2"), (0, "1"), (90, "0"), (120, "–1/2"), (180, "–1")]); return ask(f"The inverse cosine gives angles from 0° to 180°. How many degrees is the inverse cosine of {v}?", d, f"cos {d}° = {v}", accept=[f"{d}°"], wrong={360 - d if d else 360: "Outside 0° to 180°", 90 - d if d != 45 and 90 - d != d else 1: "Used sine"})
    return ask(f"The inverse sine gives angles from –90° to 90°. How many degrees is the inverse sine of {v}?", s(d), f"sin {s(d)}° = {v}", accept=[f"{s(d)}°"], wrong={180 - d: "Outside –90° to 90°", s(90 - d) if 90 - d != d else 1: "Used cosine"})


def _tide(r):
    A, M, P = r.choice([2, 4, 6, 10]), r.randint(11, 25), r.choice([12, 24]); return A, M, P


@template("HSF-TF.B.7", "112145", "When does a wave reach a height")
def trig_solve(r):
    A, M, P = _tide(r); k, u, w = r.choice([(M + A // 2, F(1, 12), "sin = 1/2"), (M + A, F(1, 4), "sin = 1"), (M - A, F(3, 4), "sin = –1")]); return ask(f"Water is {nb(f'{A} × sin(2πt ÷ {P}) + {M}')} feet deep after t hours. After how many hours is it first {k} feet deep?", s(P * u), w, wrong={s(P * u * 2): "Doubled the time", P: "Gave the time for a whole wave", s(P * F(1, 2)): "Gave when it is back at the middle"})


@template("HSF-TF.B.7", "b5ef9e", "Use an inverse you are given")
def trig_tech(r):
    n = 10 * r.randint(1, 6); g, sn = r.choice([(37, "0.6"), (53, "0.8"), (24, "0.4"), (44, "0.7"), (17, "0.3"), (64, "0.9"), (12, "0.2")]); h = D(n) * D(sn); return ask(f"A {n}-foot ramp rises {dec(h)} feet. A calculator gives {nb(f'sin<super>–1</super>({sn}) = {g}°')} and {nb(f'sin<super>–1</super>({dec(1 - D(sn))}) = {round(math.degrees(math.asin(1 - float(sn))))}°')}. How many degrees is the ramp's angle?", g, f"{dec(h)} ÷ {n} = {sn}", accept=[f"{g}°"], wrong={round(math.degrees(math.asin(1 - float(sn)))): "Used the wrong ratio", sn: "Gave the sine", 90 - g: "Gave the other angle"})


@template("HSF-TF.B.7", "b92848", "Other times a wave is at that height")
def trig_mean(r):
    P = r.choice([12, 24, 20]); t = r.randint(1, P // 4 - 1); k = r.randrange(2); return ask(f"A wave has the height {nb(f'sin(2πt ÷ {P})')} after t seconds. It is at one height at t = {t}. When is it next at that height?", s(F(P, 2) - t), f"The same on both sides of {s(F(P, 4))}", wrong={P + t: "Skipped one", s(F(P, 2) + t): "Its height is the opposite there", 2 * t: "Doubled the time"}) if k else ask(f"A wheel's height repeats every {P} seconds. It is at the top after {t} seconds. After how many seconds is it at the top for the third time?", t + 2 * P, f"{t} + 2 × {P}", wrong={t + 3 * P: "One turn too many", 3 * t: "Multiplied the first time", 3 * P: "Left out the start"})


@template("HSF-TF.C.10", "e15854", "Double angles")
def dbl(r):
    a, c, e = r.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17)]); k = r.randrange(2); v = F(2 * a * c, e * e) if k else F(c * c - a * a, e * e); return ask(f"{nb(f'sin x = {a}/{e}')} and {nb(f'cos x = {c}/{e}')}. What is {'sin' if k else 'cos'} 2x?", s(v), "2 sin x cos x" if k else "cos² x – sin² x", wrong={s(F(2 * a, e) if k else F(2 * c, e)): "Doubled the value", s(F(a * c, e * e) if k else F(c * c + a * a, e * e)): "Left out the 2" if k else "Added the squares", **({} if k else {s(-v): "Subtracted the wrong way round"})})


@template("HSF-TF.C.10", "b99667", "Half angles")
def half(r):
    p, q = r.choice([(7, 25), (1, 9), (7, 9), (-7, 25), (1, 2), (-1, 2), (17, 25), (-1, 9), (31, 49), (119, 169)]); cs = F(p, q); S2, C2 = (1 - cs) / 2, (1 + cs) / 2; rt = lambda f: F(math.isqrt(f.numerator), math.isqrt(f.denominator)) if math.isqrt(f.numerator) ** 2 == f.numerator and math.isqrt(f.denominator) ** 2 == f.denominator else None; o = [(n, f, rt(f)) for n, f in (("sin", S2), ("cos", C2)) if rt(f) is not None]; n, f, v = r.choice(o); return ask(f"{nb(f'cos x = {s(cs)}')}, and x is between 0° and 180°. What is {n}(x ÷ 2)?", s(v), f"√((1 {'–' if n == 'sin' else '+'} {b(cs)}) ÷ 2)", wrong={s(cs / 2): "Halved the value", s(f): "Did not take the square root", s(rt(1 - f)) if rt(1 - f) else "0": "Used the other sign"})


@template("HSF-TF.C.10", "1eb04a", "Double or half angles")
def dbl_half(r):
    if r.random() < .5:
        p, q = r.choice([(1, 3), (2, 3), (1, 4), (3, 4), (1, 5), (2, 5), (3, 5), (4, 5)]); k = r.random() < .5; v = 1 - 2 * F(p * p, q * q) if k else 2 * F(p * p, q * q) - 1; return ask(f"{nb(f'{chr(115) + chr(105) + chr(110) if k else chr(99) + chr(111) + chr(115)} x = {p}/{q}')}. What is cos 2x?", s(v), "1 – 2 sin² x" if k else "2 cos² x – 1", wrong={s(-v): "Wrong sign", s(F(2 * p, q)): "Doubled the value", s(1 - F(p * p, q * q) if k else F(p * p, q * q) - 1): "Left out the 2"})
    return (dbl if r.random() < .5 else half)(r)


@template("HSF-TF.C.9", "ed0014", "Add or subtract angles")
def add_ang(r):
    X, Y = r.sample([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13)], 2); sx, cx, sy, cy = F(X[0], X[2]), F(X[1], X[2]), F(Y[0], Y[2]), F(Y[1], Y[2]); fn, o = r.choice(["sin", "cos"]), r.choice("+–"); k = 1 if o == "+" else -1; v = sx * cy + k * cx * sy if fn == "sin" else cx * cy - k * sx * sy; w = sx * cy - k * cx * sy if fn == "sin" else cx * cy + k * sx * sy; return ask(f"{nb(f'sin x = {frac(sx)}, cos x = {frac(cx)}')}, {nb(f'sin y = {frac(sy)}, cos y = {frac(cy)}')}. What is {nb(f'{fn}(x {o} y)')}?", s(v), {"sin": f"sin x cos y {o} cos x sin y", "cos": f"cos x cos y {'–' if o == '+' else '+'} sin x sin y"}[fn], wrong={s(w): "Wrong sign in the middle", s(sx + k * sy if fn == "sin" else cx + k * cy): f"Added or subtracted the {'sines' if fn == 'sin' else 'cosines'}"})


# ---- Ellipses and hyperbolas
def _conic(r, hyp):
    c, d, e = r.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (6, 8, 10)]); c, d = r.choice([(c, d), (d, c)]); X, Y = up("x", 2), up("y", 2)
    if hyp:
        return ask(f"A hyperbola has foci at {vec(-e, 0)} and {vec(e, 0)} and crosses the x-axis at {s(-c)} and {c}. {nb(f'{X} ÷ {c * c} – {Y} ÷ __ = 1')}. What goes in the blank?", d * d, f"{e * e} – {c * c}", wrong={e * e: "Used the foci", d: "Did not square", e * e + c * c: "Added instead of subtracting"})
    return ask(f"An ellipse has foci at {vec(-c, 0)} and {vec(c, 0)} and crosses the x-axis at {s(-e)} and {e}. {nb(f'{X} ÷ {e * e} + {Y} ÷ __ = 1')}. What goes in the blank?", d * d, f"{e * e} – {c * c}", wrong={c * c: "Used the foci", d: "Did not square", e * e + c * c: "Added instead of subtracting"})


reg("HSG-GPE.A.3", "2b1c7d", "A hyperbola from its foci", "hyperbola")(lambda r: _conic(r, True))
reg("HSG-GPE.A.3", "f68477", "An ellipse from its foci", "ellipse")(lambda r: _conic(r, False))


# ---- More complex numbers
@template("HSN-CN.A.3", "0396ab", "Conjugates")
def conj(r):
    a, c = signed(r, 1, 12), signed(r, 1, 12); return ask(f"The conjugate of {nb(cplx(a, c))} is {nb(f'{s(a)} + __i')}. What goes in the blank?", s(-c), "Change the sign of the i part", wrong={s(c): "Did not change the sign", s(-a): "Changed the wrong part"}) if r.random() < .5 else ask(f"What do you get when you add {nb(cplx(a, c))} and its conjugate?", s(2 * a), "The i parts cancel", wrong={s(a): "Gave one of them", 0: "Thought everything cancels", s(2 * c): "Added the i parts"})


@template("HSN-CN.A.3", "b6582c", "Divide complex numbers")
def cn_div(r):
    a, c, d, e = signed(r, 1, 5), signed(r, 1, 5), signed(r, 1, 4), signed(r, 1, 4); x, y = a * d - c * e, a * e + c * d; i = r.randrange(2)
    if not x or not y:
        return cn_div(r)
    blank = nb(f"__ {'+' if c > 0 else '–'} {abs(c)}i") if i == 0 else nb(f"{s(a)} + __i"); return ask(f"{nb(f'({cplx(x, y)}) ÷ ({cplx(d, e)})')} = {blank}. What goes in the blank?", s([a, c][i]), f"Multiply top and bottom by {cplx(d, -e)}", wrong={s([a, c][i] * (d * d + e * e)): f"Did not divide by {d * d + e * e}", s(-[a, c][i]): "Wrong sign", s(F([x, y][i], [d, e][i])): "Divided the matching parts"})


@template("HSN-CN.A.3", "68bf45", "Size of a complex number")
def modulus(r):
    a, c, e = r.choice(TRIP); a, c = r.choice([(a, c), (c, a)]); a, c = r.choice([1, -1]) * a, r.choice([1, -1]) * c; k = r.random() < .4; return ask(f"What is {nb(f'({cplx(a, c)})')} times its conjugate?" if k else f"What is {nb(f'|{cplx(a, c)}|')}?", e * e if k else e, f"{a * a} + {c * c} = {e * e}", wrong={(e if k else e * e): "Took a square root too many" if k else "Did not take the square root", abs(a) + abs(c): "Added the parts", a * a - c * c: "Subtracted the squares"})


@template("HSN-CN.B.4", "b6efb9", "A complex number from its size and angle")
def cn_rect(r):
    R, d = 2 * r.randint(1, 8), r.choice([0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330]); c, sn = map(_val, _uc(d)); k = r.choice([i for i, v in enumerate((c, sn)) if v is not None]); v = R * (c, sn)[k]; return ask(f"{nb(f'{R}(cos {d}° + i sin {d}°)')} is a + bi. What is {'ab'[k]}?", s(v), f"{R} × {['cos', 'sin'][k]} {d}°", wrong={s(-v): "Wrong sign", R: "Gave the size", s(R - v): "Subtracted"})


@template("HSN-CN.B.4", "f75af7", "Size and angle of a complex number")
def cn_polar(r):
    if r.random() < .5:
        a, c, e = r.choice(TRIP); return ask(f"{nb(f'{a} + {c}i = r(cos θ + i sin θ)')}. What is r?", e, f"√({a * a} + {c * c})", wrong={a + c: "Added the parts", e * e: "Did not take the square root"})
    n = r.randint(1, 9); d, x, y = r.choice([(45, n, n), (135, -n, n), (225, -n, -n), (315, n, -n), (90, 0, n), (180, -n, 0), (270, 0, -n)]); return ask(f"What angle does {nb(cplx(x, y) if x else ('' if abs(y) == 1 and y > 0 else '–' if y == -1 else s(y)) + 'i')} make on the complex plane, in degrees from 0 to 360?", d, "Measure from the right, counterclockwise", accept=[f"{d}°"], wrong={360 - d: "Went clockwise", 45 if d != 45 else 90: "Used the wrong quadrant"})


@template("HSN-CN.B.5", "227902", "Multiply by turning")
def cn_turn(r):
    p, q, a, c = r.randint(2, 9), r.randint(2, 9), 10 * r.randint(2, 12), 10 * r.randint(2, 12); k = r.randrange(3)
    if k < 2:
        return ask(f"One complex number has size {p} and angle {a}°. Another has size {q} and angle {c}°. What is the {'size' if k else 'angle'} of their product{'' if k else ', in degrees'}?", p * q if k else a + c, "Multiply the sizes and add the angles", accept=[] if k else [f"{a + c}°"], wrong={(p + q if k else a * c): "Added the sizes" if k else "Multiplied the angles", (a + c if k else p * q): "Mixed up size and angle"})
    x, y = signed(r, 1, 9), signed(r, 1, 9); return ask(f"Multiplying by i turns a number 90° counterclockwise. {nb(cplx(x, y))} goes to which point {nb('(a, b)')} for a + bi?", vec(-y, x), f"i × ({cplx(x, y)})", wrong={vec(y, -x): "Turned clockwise", vec(x, -y): "Took the conjugate", vec(-x, -y): "Turned 180°"})


@template("HSN-CN.B.6", "e4fc8c", "Distance between complex numbers")
def cn_dist(r):
    a, c, e = r.choice(TRIP[:5]); x, y = signed(r, 1, 6), signed(r, 1, 6); return ask(f"How far is {nb(cplx(x, y))} from {nb(cplx(x + a, y + c)) if y + c else s(x + a)} on the complex plane?", e, f"√({a * a} + {c * c})", wrong={a + c: "Added the differences", e * e: "Did not take the square root"})


@template("HSN-CN.B.6", "564c90", "Middle of two complex numbers")
def cn_mid(r):
    x, y, a, c = signed(r, 1, 8), signed(r, 1, 8), signed(r, 1, 5), signed(r, 1, 5); y = y if y + c and y + 2 * c else y + 7; k = r.random() < .5; return ask(f"Halfway between {nb(cplx(x, y))} and {nb(cplx(x + 2 * a, y + 2 * c))} is a + bi. What is {'a' if k else 'b'}?", s(x + a if k else y + c), "The average", wrong={s(2 * x + 2 * a if k else 2 * y + 2 * c): "Did not halve", s(a if k else c): "Subtracted instead of adding", s(y + c if k else x + a): "Gave the other part"})


# ---- Vectors
@template("HSN-VM.A.1", "3a23b4", "Size and direction")
def v_mag(r):
    a, c, e = r.choice(TRIP); x, y = r.choice([1, -1]) * a, r.choice([1, -1]) * c
    if r.random() < .65:
        return ask(f"What is the size (length) of the vector {vec(x, y)}?", e, f"√({a * a} + {c * c})", wrong={a + c: "Added the parts", e * e: "Did not take the square root", abs(x + y): "Added x and y"})
    return pick(r, "Which is a vector, with a size and a direction?", r.choice(["5 km north", "a push of 10 pounds to the left", "20 miles an hour east"]), {x: "That has a size but no direction" for x in r.sample(["12 kg", "30 minutes", "18°C", "7 liters"], 2)})


@template("HSN-VM.A.1", "bfa146", "Write vectors")
def v_sym(r):
    a, c, e = r.choice(TRIP[:6]); k = r.random() < .5; return ask(f"v = {vec(a, c)}. What is {nb('|v|')}?", e, "|v| is its size", wrong={a + c: "Added the parts", a * c: "Multiplied the parts", e * e: "Did not take the square root"}) if k else ask(f"v = {vec(a, -c)}. What is its second (up and down) part?", s(-c), "Across first, then up", wrong={a: "Gave the first part", c: "Dropped the sign", e: "Gave its size"})


@template("HSN-VM.A.2", "fd70ea", "From one point to another")
def v_comp(r):
    p, q = (signed(r, 1, 8), signed(r, 1, 8)), (signed(r, 1, 8), signed(r, 1, 8)); d = (q[0] - p[0], q[1] - p[1]); return ask(f"A vector goes from {vec(*p)} to {vec(*q)}. Write it as (x, y).", vec(*d), "End minus start", wrong={vec(-d[0], -d[1]): "Start minus end", vec(p[0] + q[0], p[1] + q[1]): "Added the points", vec(*q): "Gave the end point"})


@template("HSN-VM.A.3", "88de05", "Speed with wind or water")
def v_vel(r):
    a, c, e = r.choice(TRIP); t = f"A plane flies north at {c * 10} miles an hour. The wind blows east at {a * 10} miles an hour." if (k := r.choice([1, 10])) == 10 else f"A boat heads north at {c} km an hour. The river flows east at {a} km an hour."; return ask(f"{t} What is its real speed, in those units?", e * k, f"√({(a * k) ** 2} + {(c * k) ** 2})", wrong={(a + c) * k: "Added the speeds", abs(c - a) * k: "Subtracted the speeds"})


@template("HSN-VM.A.3", "a1a885", "Moves and pushes")
def v_prob(r):
    if r.random() < .5:
        a, c, e = r.choice(TRIP); x = r.randint(1, 5); return ask(f"You walk {a + x} km east, {c} km north and {x} km west. How many km are you from the start?", e, f"{a} east and {c} north", wrong={a + c + 2 * x: "Added everything you walked", round(((a + x) ** 2 + c * c) ** .5, 1): "Left out the walk west"})
    p, q = r.randint(5, 40), r.randint(5, 40); s_ = r.random() < .5; p += p == q; return ask(f"One person pushes a box with {p} pounds to the right and another with {q} pounds to the {'right' if s_ else 'left'}. How many pounds is the push in all?", p + q if s_ else abs(p - q), "Same way: add" if s_ else "Opposite ways: subtract", wrong={abs(p - q) if s_ else p + q: "Mixed up the two ways", max(p, q): "Used only one push"})


def _v2(r):
    return (signed(r, 1, 9), signed(r, 1, 9)), (signed(r, 1, 9), signed(r, 1, 9))


@template("HSN-VM.B.4.a", "44dc09", "Add vectors")
def v_add(r):
    u, v = _v2(r); return ask(f"What is {vec(*u)} + {vec(*v)}?", vec(u[0] + v[0], u[1] + v[1]), "Add across, then up", wrong={vec(u[0] - v[0], u[1] - v[1]): "Subtracted", vec(u[0] + v[1], u[1] + v[0]): "Mixed up the parts", vec(u[0] * v[0], u[1] * v[1]): "Multiplied"})


@template("HSN-VM.B.4.a", "b6b4a9", "Size of a sum")
def v_addmag(r):
    a, c, e = r.choice(TRIP); p, q = r.sample(range(3, 20), 2); k = r.randrange(2); return ask(f"What is the size of {vec(a, 0)} + {vec(0, c)}?", e, f"√({a * a} + {c * c})", wrong={a + c: "Added the sizes", e * e: "Did not take the square root"}) if k else ask(f"Two vectors have sizes {p} and {q}. What is the {'greatest' if (g := r.random() < .5) else 'least'} size their sum can have?", p + q if g else abs(p - q), "When they point the same way" if g else "When they point opposite ways", wrong={abs(p - q) if g else p + q: "Mixed up greatest and least", p * q: "Multiplied"})


@template("HSN-VM.B.4.b", "940c51", "Add vectors given by size and direction")
def v_addpol(r):
    a, c, e = r.choice(TRIP); k = r.randrange(3)
    if k == 0:
        return ask(f"One vector has size {a} at 0° and another has size {c} at 90°. What is the size of their sum?", e, f"√({a * a} + {c * c})", wrong={a + c: "Added the sizes", abs(c - a): "Subtracted the sizes"})
    n = r.randint(2, 20); d = 10 * r.randint(1, 9)
    if k == 1:
        return ask(f"Two vectors both have size {n}. One is at {d}° and the other at {d + 90}°. At how many degrees is their sum?", d + 45, "Halfway, because the sizes are equal", accept=[f"{d + 45}°"], wrong={2 * d + 90: "Added the angles", d + 90: "Gave one of them", 45: "Left out where the first one is"})
    return ask(f"Two vectors both have size {n}. One is at {d}° and the other at {d + 120}°. What is the size of their sum?", n, "They make a triangle with equal sides", wrong={2 * n: "Added the sizes", 0: "Thought they cancel"})


@template("HSN-VM.B.4.c", "21465d", "Subtract vectors")
def v_sub(r):
    u, v = _v2(r); return ask(f"What is {vec(*u)} – {vec(*v)}?", vec(u[0] - v[0], u[1] - v[1]), "Subtract across, then up", wrong={vec(u[0] + v[0], u[1] + v[1]): "Added", vec(v[0] - u[0], v[1] - u[1]): "Subtracted the wrong way round"})


@template("HSN-VM.B.4.c", "1fb7e6", "Subtract by adding the opposite")
def v_opp(r):
    u, v = _v2(r); k = r.random() < .5; return ask(f"{vec(*u)} – {vec(*v)} is the same as {vec(*u)} + which vector?", vec(-v[0], -v[1]), "The opposite one", wrong={vec(*v): "Did not change the signs", vec(-v[0], v[1]): "Changed only one sign"}) if k else ask(f"What vector has the same size as {vec(*v)} but points the opposite way?", vec(-v[0], -v[1]), "Change both signs", wrong={vec(-v[0], v[1]): "Changed only one sign", vec(v[1], v[0]): "Swapped the parts"})


@template("HSN-VM.B.5.a", "4b6301", "Multiply a vector by a number")
def v_scale(r):
    u, v = _v2(r); k = r.choice([2, 3, 4, -2, -3, F(1, 2)]); u = (2 * u[0], 2 * u[1]) if k == F(1, 2) else u; return ask(f"What is {s(k)} × {vec(*u)}?", vec(int(k * u[0]), int(k * u[1])), "Multiply both parts", wrong={vec(int(k * u[0]), u[1]): "Multiplied only one part", vec(-int(k * u[0]), -int(k * u[1])): "Wrong sign"})


@template("HSN-VM.B.5.b", "cd31c3", "Size after multiplying")
def v_scmag(r):
    a, c, e = r.choice(TRIP[:6]); k = r.choice([2, 3, 4, -2, -3, -5]); n = r.randint(3, 20); return ask(f"v has a size of {n}. What is the size of {s(k)}v?", abs(k) * n, f"{abs(k)} × {n}", wrong={k * n if k < 0 else n + k: "A size is not negative" if k < 0 else "Added instead of multiplying", n: "Thought the size does not change"}) if r.random() < .5 else ask(f"What is the size of {s(k)} × {vec(a, c)}?", abs(k) * e, f"{abs(k)} × {e}", wrong={e: "Left out the number in front", abs(k) * (a + c): "Added the parts", k * k * e: "Squared the number"})


@template("HSN-VM.B.5.b", "ff2626", "Direction after multiplying")
def v_scdir(r):
    d, k = 10 * r.randint(0, 17), r.choice([2, 3, 5, -1, -2, -4]); v = d if k > 0 else d + 180; return ask(f"v points at {d}°. At how many degrees, from 0 to 360, does {s(k) if k != -1 else '–'}v point?", v, "The same way" if k > 0 else "The opposite way: 180° round", accept=[f"{v}°"], wrong={d + 180 if k > 0 else d: "Turned it round" if k > 0 else "Did not turn it round", k * d: "Multiplied the angle"})


# ---- Matrices
def _two_m(r):
    return rmat(r), rmat(r)


def _mop(r, op):
    a, c = _two_m(r); (i, j), say = entry(r); v = a[i][j] + c[i][j] if op == "+" else a[i][j] - c[i][j]; return ask(f"A has rows {mat(a)}. B has rows {mat(c)}. What is the {say} number of A {op} B?", s(v), f"{s(a[i][j])} {op} {b(c[i][j])}", wrong={s(a[i][j] - c[i][j] if op == "+" else a[i][j] + c[i][j]): "Used the wrong operation", s(a[i][j] * c[i][j]): "Multiplied", s(a[j][i] + c[j][i] if op == "+" else a[j][i] - c[j][i]): "Swapped rows and columns"})


reg("HSN-VM.C.8", "05d087", "Add matrices", "m_add")(lambda r: _mop(r, "+"))
reg("HSN-VM.C.8", "561ace", "Subtract matrices", "m_sub")(lambda r: _mop(r, "–"))


@template("HSN-VM.C.8", "f0f829", "Multiply matrices")
def m_mul(r):
    a, c = rmat(r, 1, 5), rmat(r, 1, 5); (i, j), say = entry(r); p, q = mmul(a, c), mmul(c, a); return ask(f"A has rows {mat(a)}. B has rows {mat(c)}. What is the {say} number of A × B?", s(p[i][j]), f"{s(a[i][0])} × {b(c[0][j])} + {b(a[i][1])} × {b(c[1][j])}", wrong={s(a[i][j] * c[i][j]): "Multiplied the matching numbers", s(q[i][j]): "Multiplied B by A"})


@template("HSN-VM.C.7", "25b05f", "Multiply a matrix by a number")
def m_sc(r):
    a = rmat(r); k = signed(r, 2, 6); (i, j), say = entry(r); return ask(f"A has rows {mat(a)}. What is the {say} number of {s(k)}A?", s(k * a[i][j]), f"{s(k)} × {b(a[i][j])}", wrong={s(a[i][j]): "Did not multiply", s(k + a[i][j]): "Added instead of multiplying", s(-k * a[i][j]): "Wrong sign"})


STORE = [("store A", "store B"), ("Monday", "Tuesday"), ("team 1", "team 2")]


@template("HSN-VM.C.7", "95aed6", "Scale a table of numbers")
def m_sc_story(r):
    a = [[r.randint(2, 20) * 10 for _ in "ab"] for _ in "cd"]; R = r.choice(STORE); C = ("apples", "pears"); p = r.choice([10, 20, 50]); (i, j), _ = entry(r); return ask(f"Every price goes up {p}%. What is the new price of {C[j]} at {['A', 'B'][i]}, in cents?", d_(F(a[i][j] * (100 + p), 100)), f"{a[i][j]} × {dec(D(100 + p) / 100)}", wrong={d_(F(a[i][j] * p, 100)): "Gave only the change", a[i][j] + p: "Added the percent as cents", d_(F(a[j][i] * (100 + p), 100)): "Read the wrong row"}, figure=table(("cents", *C), ("A", *a[0]), ("B", *a[1])))


@template("HSN-VM.C.6", "1a7619", "Combine two tables")
def m_data(r):
    a = [[r.randint(5, 40) for _ in "ab"] for _ in "cd"]; p = [r.randint(2, 9), r.randint(2, 9)]; i = r.randrange(2); return ask(f"Hats are ${p[0]} and mugs ${p[1]}. How many dollars does {['A', 'B'][i]} take in?", a[i][0] * p[0] + a[i][1] * p[1], f"{a[i][0]} × {p[0]} + {a[i][1]} × {p[1]}", wrong={sum(a[i]) * sum(p): "Added before multiplying", a[1 - i][0] * p[0] + a[1 - i][1] * p[1]: "Read the wrong row", a[0][i] * p[0] + a[1][i] * p[1]: "Read a column, not a row"}, figure=table(("sold", "hats", "mugs"), ("A", *a[0]), ("B", *a[1])))


@template("HSN-VM.C.6", "e0b9fa", "A matrix of real things")
def m_model(r):
    R, w = r.choice([(("cat", "dog"), "toys"), (("red", "blue"), "pens"), (("green", "black"), "hats")]); a = [[r.randint(2, 40) for _ in "ab"] for _ in "cd"]; (i, j), say = entry(r); return ask(f"Shop A sells {a[0][0]} {R[0]} {w} and {a[0][1]} {R[1]} {w}. Shop B sells {a[1][0]} and {a[1][1]} respectively. Each row is a shop and each column a kind. What is the {say} number?", a[i][j], "Find the row, then the column", wrong={a[j][i] if i != j else a[1 - i][1 - j]: "Swapped rows and columns" if i != j else "Read the opposite corner", a[i][1 - j]: "Read the wrong column"})


@template("HSN-VM.C.9", "75c742", "Order matters when multiplying")
def m_comm(r):
    a, c = [[1, r.randint(1, 5)], [0, 1]], [[1, 0], [r.randint(1, 5), 1]]; p, q = mmul(a, c), mmul(c, a); w, z = r.random() < .5, r.randrange(2); return ask(f"A has rows {mat(a)}. B has rows {mat(c)}. What is the {('top left', 'bottom right')[z]} number of {'A × B' if w else 'B × A'}?", (p if w else q)[z][z], f"The other order gives {(q if w else p)[z][z]}", wrong={(q if w else p)[z][z]: "Multiplied in the other order", a[z][z] + c[z][z]: "Added"})


@template("HSN-VM.C.9", "f8f559", "Group a product of matrices")
def m_assoc(r):
    a, c = rmat(r, 1, 4), rmat(r, 1, 4); x, y = signed(r, 1, 3), signed(r, 1, 3); p = mmul(a, c); v = mmul(p, [[x], [y]]); k = r.randrange(2); return ask(f"A × B has rows {mat(p)}. v = {vec(x, y)}. What is the {['first', 'second'][k]} number of A × (B × v)?", s(v[k][0]), "It is the same as (A × B) × v", wrong={s(v[1 - k][0]): "Gave the other number", s(p[0][k] * x + p[1][k] * y): "Used a column, not a row"})


@template("HSN-VM.C.9", "855181", "Share out a product of matrices")
def m_dist(r):
    p, q = _two_m(r); (i, j), say = entry(r); return ask(f"A × B has rows {mat(p)}. A × C has rows {mat(q)}. What is the {say} number of A × (B + C)?", s(p[i][j] + q[i][j]), "A × B + A × C", wrong={s(p[i][j] * q[i][j]): "Multiplied instead of adding", s(p[i][j]): "Left out A × C", s(p[i][j] - q[i][j]): "Subtracted"})


@template("HSN-VM.C.10", "418cd2", "A number that tells if there is an inverse")
def m_det(r):
    a = rmat(r)
    if r.random() < .5:
        return ask(f"What is the determinant (ad – bc) of the matrix with rows {mat(a)}?", s(det(a)), f"{s(a[0][0] * a[1][1])} – {b(a[0][1] * a[1][0])}", wrong={s(a[0][0] * a[1][1] + a[0][1] * a[1][0]): "Added instead of subtracting", s(-det(a)): "Subtracted the wrong way round", s(a[0][0] * a[0][1] - a[1][0] * a[1][1]): "Multiplied along the rows"})
    x, y, k = r.randint(1, 6), r.randint(1, 6), r.randint(2, 5); return ask(f"The matrix with rows {vec(x, y)} and ({k * x}, __) has no inverse. What goes in the blank?", k * y, "ad – bc must be 0", wrong={y: "Copied the number above", 0: "Put 0", y + (k - 1) * x: "Added the same amount"})


@template("HSN-VM.C.10", "cab9e5", "The identity matrix")
def m_id(r):
    a = rmat(r); (i, j), say = entry(r); k = r.random() < .5; return ask(f"A has rows {mat(a)}. I has rows (1, 0) and (0, 1). What is the {say} number of A × I?", s(a[i][j]), "Multiplying by I changes nothing", wrong={s(a[i][j] + (i == j)): "Added I", s(a[i][j] if i == j else 0) if i != j else s(-a[i][j]): "Multiplied the matching numbers" if i != j else "Wrong sign"}) if k else ask(f"A times its inverse is a 2 by 2 matrix. What is its {say} number?", int(i == j), "It is the identity: 1s on the diagonal", wrong={1 - int(i == j): "Mixed up the 1s and 0s", -1: "Wrong sign"})


@template("HSN-VM.C.10", "b5a62c", "The zero matrix")
def m_zero(r):
    a = rmat(r); (i, j), say = entry(r); k = r.random() < .5; return ask(f"A has rows {mat(a)}. A + B has only 0s. What is the {say} number of B?", s(-a[i][j]), "B is the opposite of A", wrong={s(a[i][j]): "Did not change the sign", 0: "Put 0"}) if k else ask(f"A has rows {mat(a)}. Z has only 0s. What is the {say} number of A + Z?", s(a[i][j]), "Adding 0 changes nothing", wrong={0: "Multiplied instead of adding", s(a[j][i]) if i != j else s(-a[i][j]): "Read the wrong number"})


@template("HSN-VM.C.10", "47208d", "Zero and identity together")
def m_idzero(r):
    a = rmat(r); (i, j), say = entry(r); k = r.randint(2, 6); return ask(f"A has rows {mat(a)}. I is the identity matrix. What is the {say} number of A + {k}I?", s(a[i][j] + k * (i == j)), f"{k}I has {k} on the diagonal and 0 elsewhere", wrong={s(a[i][j] + k * (i != j)): "Put the numbers off the diagonal", s(k * a[i][j]): "Multiplied A"})


@template("HSN-VM.C.11", "ec0917", "A matrix times a vector")
def m_vec(r):
    a = rmat(r); x, y = signed(r, 1, 5), signed(r, 1, 5); v = [a[0][0] * x + a[0][1] * y, a[1][0] * x + a[1][1] * y]; return ask(f"A has rows {mat(a)}. What is A × {vec(x, y)}? Write (x, y).", vec(*v), "Each row times the vector", wrong={vec(a[0][0] * x + a[1][0] * y, a[0][1] * x + a[1][1] * y): "Used the columns", vec(v[1], v[0]): "Swapped the two numbers"})


MOVE = {"turns it 90° counterclockwise": [[0, -1], [1, 0]], "turns it 180°": [[-1, 0], [0, -1]], "reflects it across the x-axis": [[1, 0], [0, -1]], "reflects it across the y-axis": [[-1, 0], [0, 1]], "swaps its x and y": [[0, 1], [1, 0]], "makes it twice as long": [[2, 0], [0, 2]]}


@template("HSN-VM.C.11", "a60768", "What a matrix does to a vector")
def m_trans(r):
    w, *o = r.sample(list(MOVE), 3); return pick(r, f"What does the matrix with rows {mat(MOVE[w])} do to a vector?", w, {x: "Try it on (1, 0) and (0, 1)" for x in o})


@template("HSN-VM.C.12", "882e3e", "Move a point with a matrix")
def m_plane(r):
    w = r.choice(list(MOVE)); m = MOVE[w]; x, y = signed(r, 1, 8), signed(r, 1, 8); v = [m[0][0] * x + m[0][1] * y, m[1][0] * x + m[1][1] * y]; return ask(f"The matrix with rows {mat(m)} moves every point. Where does {vec(x, y)} go?", vec(*v), w[0].upper() + w[1:], wrong={vec(-v[0], -v[1]): "Wrong signs", vec(v[1], v[0]): "Swapped the two numbers"})


@template("HSN-VM.C.12", "f5556c", "Area and the determinant")
def m_area(r):
    m = [[r.randint(1, 5), r.randint(0, 4)], [r.randint(0, 4), r.randint(1, 5)]]; d = det(m)
    if not d:
        return m_area(r)
    A = r.randint(2, 12); return ask(f"The matrix with rows {mat(m)} moves a shape with an area of {A}. What is the area of the new shape?", abs(d) * A, f"|{s(d)}| × {A}", wrong={s(d * A) if d < 0 else A: "An area is not negative" if d < 0 else "Thought the area does not change", abs(d): "Gave only the determinant", (m[0][0] * m[1][1] + m[0][1] * m[1][0]) * A: "Added in ad – bc"})


# ---- Studies and normal curves
KIND = {"survey": ["200 voters picked at random are asked how they will vote", "50 students picked at random are asked what they read", "Every 20th shopper is asked how far they drove"], "experiment": ["Half of 40 patients, picked at random, get a new pill", "20 plots, picked at random, get a new plant food", "Half a class, picked at random, studies with music"], "observation": ["Researchers compare coffee drinkers with other people", "Someone counts birds in two parks for a year", "Doctors follow smokers and non-smokers for 20 years"]}


@template("HSS-IC.B.3", "1797f8", "Survey, experiment or just watching")
def study_kind(r):
    k = r.choice(list(KIND)); nm = {"survey": "a sample survey", "experiment": "an experiment", "observation": "an observational study"}; return pick(r, f"{r.choice(KIND[k])}. What is this?", nm[k], {nm[x]: "Ask who decides what happens to each person" for x in nm if x != k})


@template("HSS-IC.B.3", "a89723", "Why use that kind of study")
def study_why(r):
    t = r.choice([("find out if a new pill works", "an experiment", "a sample survey", "only an experiment can show a cause"), ("find out what share of a city likes a plan", "a sample survey", "an experiment", "you want to know what people think"), ("find out if smoking harms people", "an observational study", "an experiment", "you cannot make people smoke"), ("find out if plants grow faster with music", "an experiment", "a sample survey", "you can decide which plants get music")]); o = [x for x in ("an experiment", "a sample survey", "an observational study") if x != t[1]]; return pick(r, f"You want to {t[0]}. What is the best way?", t[1], {x: "That cannot answer the question, or would be wrong to do" for x in o}, t[3][0].upper() + t[3][1:])


@template("HSS-IC.B.4", "feff0e", "Estimate a whole group")
def est_pop(r):
    n, p, e = r.choice([100, 200, 400, 500]), r.choice([20, 30, 35, 45, 60]), r.choice([2, 3, 4, 5]); N = 1000 * r.randint(2, 40); k = r.randrange(2); return ask(f"{n * p // 100} of {n} people picked at random say yes. About how many of all {big(N)} would?", big(N * p // 100), f"{p}% of {big(N)}", wrong={big(N - n + n * p // 100): "Added the same number to both", big(N * (100 - p) // 100): "Found those who say no"}) if k else ask(f"A sample says {p}% plus or minus {e}%. What is the {'least' if (lo := r.random() < .5) else 'greatest'} percent it suggests for everyone?", p - e if lo else p + e, f"{p} {'–' if lo else '+'} {e}", accept=[f"{p - e if lo else p + e}%"], wrong={p + e if lo else p - e: "Went the other way", p: "Left out the plus or minus"})


@template("HSS-ID.A.4", "71ba38", "Percents under a normal curve")
def normal(r):
    m, sd = r.choice([(100, 15), (70, 3), (50, 10), (500, 100), (64, 2), (80, 5)]); Z = r.choice([((-1, 1), "68"), ((-2, 2), "95"), ((0, 1), "34"), ((0, 2), "47.5"), ((1, 9), "16"), ((2, 9), "2.5"), ((-9, -1), "16"), ((-9, 1), "84"), ((-1, 2), "81.5")]); (a, c), v = Z; w = {"68": "Used one deviation each way", "95": "Used two deviations each way", "34": "Used one side only", "50": "Took half"}; w.pop(v, None); kw = {"below": m + c * sd} if a == -9 else {"above": m + a * sd} if c == 9 else {"between": (m + a * sd, m + c * sd)}
    return ask("The marks are 1 standard deviation apart. About what percent is shaded?", f"{v}%", "Half of 68% is 34%, and half of 95% is 47.5%", accept=[v], wrong={f"{k}%": x for k, x in w.items()}, figure=pictures.normal_curve(m, sd, **kw))


@template("HSS-ID.A.4", "8bfad8", "Does it look normal")
def is_normal(r):
    g = r.choice(["heights of 1,000 women", "weights of 500 eggs of one kind", "errors in measuring a table"]); bad = r.sample(["incomes in a city", "rolls of one number cube", "ages of children in one school", "house prices in a country"], 2); return pick(r, "Which is most likely to be bell-shaped (normal)?", g, {x: "That is lopsided or flat" for x in bad})


@template("HSS-ID.A.4", "708cc1", "Steps from the mean")
def zscore(r):
    m, sd = r.choice([(100, 15), (70, 4), (50, 10), (500, 100), (64, 2), (80, 5)]); z = r.choice([-2, -1, 1, 2, 3, F(1, 2), F(3, 2), F(-3, 2)]); x = m + z * sd; k = r.random() < .6; return ask(f"Scores have a mean of {m} and a standard deviation of {sd}. How many standard deviations from the mean is {s(x)}? Use a minus sign if it is below.", s(z), f"({s(x)} – {m}) ÷ {sd}", wrong={s(-z): "Wrong sign", s(z * sd): "Did not divide", s(F(x) / sd): "Did not take off the mean"}) if k else ask(f"Scores have a mean of {m} and a standard deviation of {sd}. What score is {s(abs(z))} standard deviations {'above' if z > 0 else 'below'} the mean?", s(x), f"{m} {'+' if z > 0 else '–'} {s(abs(z) * sd)}", wrong={s(m - z * sd): "Went the wrong way", s(m + z): "Added the number of deviations only"})


# ---- Expected value
@template("HSS-MD.A.1", "371055", "A number for each result")
def rv(r):
    n = r.choice([2, 3]); k = r.randrange(0, n + 1); v = math.comb(n, k); return ask(f"{'Two' if n == 2 else 'Three'} coins are flipped, and X is the number of heads. How many of the {2 ** n} results give X = {k}?", v, f"Choose which {k} are heads", wrong={k: "Gave X", 1 if v != 1 else 2: "Did not count the different orders", 2 ** n: "Counted every result"}) if r.random() < .5 else ask(f"Two number cubes are rolled, and X is the {'greater' if (g := r.random() < .5) else 'smaller'} number (or the number, if they match). What is X for {(a := r.randint(1, 6))} and {(c := r.randint(1, 6))}?", max(a, c) if g else min(a, c), "Read how X is defined", wrong={min(a, c) if g else max(a, c): "Gave the other one", a + c: "Added them"})


def _dist(r, n=3):
    while True:
        p = [r.randint(1, 6) for _ in range(n)]
        if sum(p) == 10:
            x = sorted(r.sample(range(0, 11), n)); return x, p


def _ev_t(r, text, say):
    x, p = _dist(r); v = F(sum(a * c for a, c in zip(x, p)), 10); return ask(text, d_(v), " + ".join(f"{a} × 0.{c}" for a, c in zip(x, p)), accept=[s(v)], wrong={s(F(sum(x), 3)): "Took each as equally likely", x[p.index(max(p))]: "Gave the most likely value", sum(x): "Added the values"}, figure=table((say, "chance"), *[(a, f"0.{c}") for a, c in zip(x, p)]))


@template("HSS-MD.A.2", "e33706", "Expected value")
def ev_calc(r):
    return _ev_t(r, "What is the expected value of X?", "X")


@template("HSS-MD.A.2", "ebc432", "Expected value as a long-run average")
def ev_mean(r):
    e, n = D(r.randint(5, 60)) / 10, r.choice([10, 20, 50, 100]); return ask(f"The expected number of calls in a day is {dec(e)}. About how many calls would you expect in {n} days?", dec(e * n), f"{dec(e)} × {n}", wrong={dec(e): "Gave one day", dec(e + n): "Added instead of multiplying"})


def _theory(r, ev):
    n = r.choice([4, 5, 6, 8]); k = r.randint(1, n - 1); w = r.randint(2, 10) * n // math.gcd(n, n); p = F(k, n); t = r.choice([(f"A spinner has {n} equal parts and {k} {'is' if k == 1 else 'are'} red.", "red")])
    if ev:
        return ask(f"{t[0]} You get {w} points for red and 0 for the rest. What is the expected number of points for one spin?", s(p * w), f"{frac(p)} × {w}", wrong={w: "Thought you always win", s(F(w, 2)): "Took it as half and half", s((1 - p) * w): "Used the chance of not red"})
    q = r.randint(0, 2); v = math.comb(2, q) * p ** q * (1 - p) ** (2 - q); return ask(f"{t[0]} It is spun twice. X is the number of reds. What is the chance that X = {q}?", frac(v), {0: "Not red, then not red", 1: "Red then not, or not then red", 2: "Red, then red"}[q], wrong={frac(v / 2) if q == 1 else frac(p if q == 2 else 1 - p) if q else frac(1 - p): "Counted only one order" if q == 1 else "Used one spin", "1/3": "Took each X as equally likely"})


reg("HSS-MD.A.3", "d0d041", "Chances worked out by thinking", "th_dist")(lambda r: _theory(r, False))
reg("HSS-MD.A.3", "74f5d1", "Expected value worked out by thinking", "th_ev")(lambda r: _theory(r, True))


@template("HSS-MD.A.4", "418ee3", "Chances from data")
def emp_dist(r):
    n = [r.randint(2, 30) for _ in range(4)]; i = r.randrange(4); T = sum(n); return ask(f"What is the chance a home has {i} {'TV' if i == 1 else 'TVs'}?", frac(F(n[i], T)), f"{n[i]} of {T}", accept=[f"{n[i]}/{T}"], wrong={"1/4": "Took each as equally likely", frac(F(n[i], T - n[i])): "Compared it with the other homes"}, figure=table(("TVs", "homes"), *enumerate(n)))


@template("HSS-MD.A.4", "3b465d", "Expected value from data")
def emp_ev(r):
    while True:
        n = [r.randint(2, 30) for _ in range(4)]; T = sum(n)
        if T in (20, 40, 50, 100):
            break
    v = F(n[1] + 2 * n[2] + 3 * n[3], T); return ask("What is the mean number of TVs in a home?", d_(v), f"{n[1] + 2 * n[2] + 3 * n[3]} ÷ {T}", accept=[s(v)], wrong={d_(F(3, 2)): "Took each as equally likely", s(F(T, 4)): "Found the mean number of homes", n[1] + 2 * n[2] + 3 * n[3]: "Did not divide"}, figure=table(("TVs", "homes"), *enumerate(n)))


@template("HSS-MD.B.5.a", "cd8369", "What a game pays on average")
def payoff(r):
    n, w, c = _ev(r); x = r.randint(1, 4) * n; v = F(w + x, n) - c; return ask(f"A spinner has {n} equal parts. One pays ${w}, one pays ${x} and the rest pay nothing. A spin costs ${c}. On average, how many dollars do you gain or lose? Use a minus sign for a loss.", s(v), f"({w} + {x}) ÷ {n} – {c}", wrong={s(v + c): "Left out the cost", s(-v): "Wrong sign", w + x - c: "Did not divide by the number of parts"})


def _plan(r, cmp_):
    c, n, d = 10 * r.randint(5, 30), r.choice([10, 20, 50, 100]), r.randint(5, 60) * 100; loss = F(d, n)
    if cmp_:
        if loss == c:
            return _plan(r, cmp_)
        return ask(f"Insurance costs ${c} a year. Without it, 1 person in {n} loses ${big(d)} a year. On average, how many dollars a year apart are the two choices?", s(abs(loss - c)), f"{big(d)} ÷ {n} = {s(loss)}", wrong={s(loss): "Gave only the average loss", d - c: "Left out the chance", c: "Gave only the insurance"})
    return ask(f"1 car in {n} breaks down in a year, and a repair costs ${big(d)}. What is the average repair cost for each car, in dollars?", s(loss), f"{big(d)} ÷ {n}", wrong={d * n: "Multiplied instead of dividing", d: "Thought every car breaks down"})


reg("HSS-MD.B.5.b", "247481", "Compare two choices on average", "plan_cmp")(lambda r: _plan(r, True))
reg("HSS-MD.B.5.b", "1d180a", "What a risk costs on average", "plan_one")(lambda r: _plan(r, False))
