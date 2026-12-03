"""Algebra I. Answers are a number, a point or letters, so a question about a form asks for a missing part of it."""
from templates.hs import *
from templates import grade8


# ---- Polynomials
def _psum(r, deg, sub, two=False):
    k = -1 if sub else 1; sg = "–" if sub else "+"; w = "Added where it says subtract" if sub else "Subtracted instead of adding"
    if two:
        a, c, d, e = [signed(r, 2, 9) for _ in range(4)]; f = lambda p, q: poly([p, 0]) + (" + " if q > 0 else " – ") + term(q, "y", 1); x, y = a + k * d, c + k * e
        if not x or not y:
            return _psum(r, deg, sub, two)
        return fill(f"({f(a, c)}) {sg} ({f(d, e)}) = {poly([x, 0])} + __y", s(y), f"{s(c)} {sg} {b(e)}", {s(c - k * e): w, s(x): "Gave the x coefficient", s(-y): "Wrong sign"})
    p, q = [signed(r, 1, 9) for _ in range(deg + 1)], [signed(r, 1, 9) for _ in range(deg + 1)]; t = padd(p, q, k); i = r.randrange(1, deg + 1)
    if not all(t):
        return _psum(r, deg, sub, two)
    return fill(f"({poly(p)}) {sg} ({poly(q)}) = {poly(t, blank=i)}", s(t[i]), f"{s(p[i])} {sg} {b(q[i])}", {s(p[i] - k * q[i]): w, s(-t[i]): "Wrong sign", s(t[i - 1]): "Joined the wrong terms"})


for k, (a1, a2, sub) in {"add": ("ecbff8", "c50a71", False), "sub": ("44d0b5", "9b6090", True)}.items():
    W = k.capitalize() if k == "add" else "Subtract"
    reg("HSA-APR.A.1", a1, f"{W} quadratics", f"{k}_quad")(lambda r, sub=sub: _psum(r, 2, sub))
    reg("HSA-APR.A.1", a2, f"{W} polynomials", f"{k}_poly")(lambda r, sub=sub: _psum(r, 3, sub))
    reg("HSA-APR.A.1", {"add": "3156b1", "sub": "bef8da"}[k], f"{W} with two letters", f"{k}_two")(lambda r, sub=sub: _psum(r, 1, sub, True))


def _pprod(r, p, q):
    t = pmul(p, q); i = r.randrange(1, len(t) - 1)
    if not t[i]:
        return None
    return fill(f"({poly(p)})({poly(q)}) = {poly(t, blank=i)}", s(t[i]), "Multiply every term by every term", {s(-t[i]): "Wrong sign", 0: "Multiplied only first by first and last by last", s(p[-1] * q[-1]): "Gave the last number", s(p[-1] + q[-1]): "Added the last numbers without their coefficients"})


def _retry(f, r):
    while (q := f(r)) is None:
        pass
    return q


@template("HSA-APR.A.1", "5e04d1", "Multiply two brackets")
def mul_lin(r):
    return _retry(lambda r: _pprod(r, [r.randint(1, 4), signed(r, 1, 9)], [r.randint(1, 4), signed(r, 1, 9)]), r)


@template("HSA-APR.A.1", "c7ae6e", "Multiply a bracket by a quadratic")
def mul_lin_quad(r):
    return _retry(lambda r: _pprod(r, [1, signed(r, 1, 6)], [r.randint(1, 3), signed(r, 1, 6), signed(r, 1, 6)]), r)


@template("HSA-APR.A.1", "964f36", "Multiply polynomials")
def mul_poly(r):
    return _retry(lambda r: _pprod(r, [1, signed(r, 1, 4), signed(r, 1, 4)], [1, signed(r, 1, 4), signed(r, 1, 4)]), r)


@template("HSA-APR.A.1", "a780b4", "Multiply with two letters")
def mul_two(r):
    a, c, d, e = r.randint(1, 4), signed(r, 1, 5), r.randint(1, 4), signed(r, 1, 5); m = a * e + c * d; f = lambda p, q: poly([p, 0]) + (" + " if q > 0 else " – ") + term(q, "y", 1)
    if not m:
        return mul_two(r)
    return fill(f"({f(a, c)})({f(d, e)}) = {poly([a * d, 0, 0])} + __xy {'+' if c * e > 0 else '–'} {term(c * e, 'y', 2)}", s(m), f"{s(a * e)} + {b(c * d)}", {s(a * e): "Left out one product", s(c * d): "Left out one product", s(-m): "Wrong sign", s(c + e): "Added the numbers without their coefficients"})


@template("HSA-APR.A.1", "dddcd2", "When the result is a polynomial")
def still_poly(r):
    a, c = r.randint(2, 9), r.randint(1, 9); X = up("x", 2); good = [f"(x + {a}) + ({X} – {c})", f"({X} + {a}) – (x + {c})", f"(x + {a})({X} + {c})", f"{a}x × {X}"]; bad = [f"(x + {a}) ÷ ({X} + {c})", f"{a} ÷ x", f"({X} + {a}) ÷ (x + {c})", f"√x + {c}"]; k = r.choice([1, 2])
    return which(r, "Which give a polynomial?", r.sample(good, k), r.sample(bad, 3 - k), "Adding, subtracting and multiplying polynomials always gives one", "Those divide by x or take a root")


@template("HSA-APR.A.1", "e51a93", "Polynomials work like numbers")
def like_numbers(r):
    a, c = r.randint(1, 9), r.randint(1, 9); p = pmul([1, a], [1, c]); return ask(f"{nb(f'(x + {a})(x + {c}) = {poly(p)}')}. Use x = 10 to work out {nb(f'{10 + a} × {10 + c}')}.", (10 + a) * (10 + c), f"100 + {10 * (a + c)} + {a * c}", wrong={100 + a * c: "Left out the middle term", 100 + a + c + a * c: "Did not multiply the middle term by 10", 100 + 10 * a * c + a + c: "Swapped the sum and the product"})


# ---- Writing equations and inequalities from a story
# Each family gives an equation or an inequality: the story, what the letter is, both sides and the
# sign, the question, its answer, the likely mistakes, and two other left sides that are wrong.
def f_linear(r, q):
    a, c, n = r.randint(3, 15), r.randint(16, 60), r.randint(4, 15); T = a * n + c; e = r.randint(1, a - 1) if q else 0
    return dict(s=f"A gym costs ${c} to join and ${a} a visit. {'You can spend up to' if q else 'You spend'} ${T + e}.", n="n is the number of visits", L=f"{a}n + {c}", R=T + e, g=LE, q="What is the greatest number of visits?" if q else "How many visits is that?", v=n, w={s(F(T + e, a)) if (T + e) % a == 0 else (T + e) // a: f"Left out the ${c}", n + 1: "One too many", **({} if q else {a * n: "Did not divide"})}, bad=[f"{c}n + {a}", f"{a}n – {c}"])


def f_abs(r, q):
    m, t = r.randint(20, 90), r.randint(2, 9); lo = r.random() < .5
    return dict(s=f"A bolt should be {m} mm long. It {'can be' if q else 'is'} {'at most' if q else 'exactly'} {t} mm off.", n="x is its length in mm", L=f"|x – {m}|", R=t, g=LE, q=f"What is the {'shortest' if lo else 'longest'} it can be, in mm?", v=m - t if lo else m + t, w={m + t if lo else m - t: "Went the other way", t: "Gave the amount it is off", m: "Gave the right length"}, bad=[f"|x – {t}|", f"|x + {m}|"])


def f_exp(r, q):
    a, k, n = r.choice([10, 20, 50, 100, 200]), r.choice([2, 3]), r.randint(3, 6); T = a * k ** n; u = r.choice([("bacteria", "hour"), ("followers", "week")]); e = 0
    return dict(s=f"{a} {u[0]} {'double' if k == 2 else 'triple'} every {u[1]}.", n=f"t is the {u[1]}s until there are {'at least ' if q else ''}{big(T)}", L=f"{a} × {up(k, 't')}", R=big(T), g=GE, q=f"After how many {u[1]}s are there {'at least ' if q else ''}{big(T)}?", v=n, w={s(F(T, a * k)): "Multiplied by the number of times instead of raising to a power", n + 1: "Counted the start as one", T // a: "Did not turn it into a power"}, bad=[f"{a} + {up(k, 't')}", f"{a} × {k}t"])


def f_inv(r, q):
    p, n = r.randint(4, 20), r.randint(5, 15); T = p * n
    return dict(s=f"A ${T} gift is shared equally. Each person pays {'at most ' if q else ''}${p}.", n="n is the number of people", L=f"{T} ÷ n", R=p, g=LE, q=f"What is the {'smallest ' if q else ''}number of people?", v=n, w={T - p: "Subtracted instead of dividing", T * p: "Multiplied instead of dividing", n - 1: "One too few"}, bad=[f"n ÷ {T}", f"{T} – n"])


def f_poly(r, q):
    x, h = r.randint(2, 6), r.randint(1, 5); V = x * x * (x + h)
    return dict(s=f"A box has a square base. It is {h} cm taller than it is wide. It holds {'at least ' if q else ''}{V} cm³.", n="x is its width in cm", L=f"{up('x', 2)}(x + {h})", R=V, g=GE, q=f"What is its {'least ' if q else ''}width in cm?", v=x, w={x + h: "Gave the height", x * x: "Gave the area of the base", x + 1: "One too many"}, bad=[f"x(x + {h})", f"{up('x', 2)} + {h}"])


def f_quad(r, q):
    x, h = r.randint(3, 12), r.randint(1, 9); A = x * (x + h); t = r.choice(["garden", "rug", "room"])
    return dict(s=f"A {t} is {h} feet longer than it is wide. Its area is {'at most ' if q else ''}{A} square feet.", n="x is its width in feet", L=f"x(x + {h})", R=A, g=LE, q=f"What is its {'greatest ' if q else ''}width in feet?", v=x, w={x + h: "Gave the length", s(F(A - h, 2)): "Treated it as a linear equation", s(F(A, h)): "Divided by the difference"}, bad=[f"x + x + {h}", f"{h}{up('x', 2)}"])


def f_root(r, q):
    t = r.randint(2, 10); d = 16 * t * t
    return dict(s=f"A stone takes √d ÷ 4 seconds to fall d feet. It falls for {'at most ' if q else ''}{t} seconds.", n="", L="√d ÷ 4", R=t, g=LE, q=f"What is the {'greatest ' if q else ''}number of feet it falls?", v=d, w={4 * t: "Did not square", t * t: "Squared without multiplying by 4", 16 * t: "Did not square the time"}, bad=["√(d ÷ 4)", "d ÷ 4"])


def f_cbrt(r, q):
    e = r.randint(2, 9); V = e ** 3; k = r.choice([4, 12])
    return dict(s=f"The edge of a cube of V cm³ is the cube root of V. The edge is {'at most ' if q else ''}{e} cm.", n="", L=up("V", "1/3"), R=e, g=LE, q=f"What is the {'greatest ' if q else ''}volume in cm³?", v=V, w={3 * e: "Multiplied by 3 instead of cubing", e * e: "Squared instead of cubing", 6 * e * e: "Found the surface area"}, bad=["V ÷ 3", up("V", 3)])


def f_rat(r, q):
    p, n, c = r.randint(4, 20), r.randint(5, 15), r.randint(2, 9); T = p * n
    return dict(s=f"A ${T} bus is shared equally by n people. Each also buys a ${c} ticket and pays {'at most ' if q else ''}${p + c} in all.", n="", L=f"{T} ÷ n + {c}", R=p + c, g=LE, q=f"What is the {'smallest ' if q else ''}number of people?", v=n, w={s(F(T, p + c)): f"Left out the ${c} ticket", s(F(T + c, p + c)): "Added the ticket to the bus", p: "Gave each share of the bus"}, bad=[f"({T} + {c}) ÷ n", f"{T}n + {c}"])


def f_trig(r, q):
    a, v = 30, "0.5"; n = r.randint(3, 20); R_ = 2 * n
    return dict(s=f"A ramp {R_} feet long makes {'an angle of at most' if q else 'an angle of'} {a}° with the ground.", n="h is how many feet it rises", L=f"h ÷ {R_}", R=f"sin {a}°", g=LE, q=f"sin {a}° = {v}. {'What is the most it can rise' if q else 'How far does it rise'}, in feet?", v=n, w={4 * n: "Divided by the sine instead of multiplying", s(F(R_, a)): "Divided by the angle", R_: "Gave the length of the ramp"}, bad=[f"{R_} ÷ h", f"h × {R_}"])


CED1 = {"linear": (f_linear, "acfc00", "168bf4", "e1ea4b", "dcebba", "Linear"), "abs": (f_abs, "7fa26e", "2494e2", "e5c2ed", "572e9c", "Absolute value"), "exp": (f_exp, "44f954 4c5acf", "72042a", "cc64bb", "7a685f", "Exponential"),
        "inv": (f_inv, "247500", "a1229c", "6f8360", "341ea5", "Inverse variation"), "poly": (f_poly, "acd78d", "7e4d37", "4a4e10", "3abd1a", "Polynomial"), "quad": (f_quad, "aea86a", "2e2913", "9f41ca", "c77048", "Quadratic"),
        "root": (f_root, "9a11be", "e903ca", "201f5a", "bf1f3c", "Square root"), "cbrt": (f_cbrt, "959c65", "bdbd40", "20caf1", "25ceb6", "Radical"), "rat": (f_rat, "0b6078", "2ffc0d", "7bb726", "7714f4", "Rational"), "trig": (f_trig, "726259", "381baa", "4ebd83", "6e118b", "Right triangle")}


def _create(f, q):
    def make_(r):
        d = f(r, q); g = d["g"] if q else "="; e = lambda L, sg: f"{L} {sg} {d['R']}"
        stem = f"{d['s']} {d['n'] + '. ' if d['n'] else ''}Which fits?"
        return pick(r, stem, e(d["L"], g), {e(d["bad"][0], g): "Put the numbers together wrongly", (e(d["L"], OPP[g]) if q else e(d["bad"][1], g)): "Sign the wrong way round" if q else "Put the numbers together wrongly"})
    return make_


def _solve1(f, q):
    def make_(r):
        d = f(r, q); return ask(f"{d['s']} {d['q']}", d["v"], f"{d['L']} {'=' if not q else {LE: '≤', GE: '≥'}[d['g']]} {d['R']}".replace("<super>", "^").replace("</super>", ""), wrong=d["w"])
    return make_


for k, (f, ce, ci, se, si, nm) in CED1.items():
    reg("HSA-CED.A.1", ce, f"{nm}: choose the equation", f"{k}_eq")(_create(f, False))
    reg("HSA-CED.A.1", ci, f"{nm}: choose the inequality", f"{k}_ineq")(_create(f, True))
    reg("HSA-CED.A.1", se, f"{nm}: solve the story", f"{k}_solve")(_solve1(f, False))
    reg("HSA-CED.A.1", si, f"{nm}: solve the story with a limit", f"{k}_limit")(_solve1(f, True))


def _two(r, k):
    a, c = r.sample(range(2, 10), 2); n = a * r.randint(5, 12); X = up("x", 2)
    return {"abs": (f"A temperature should be {10 * c}°. x is the real one and y is how far off it is.", f"y = |x – {10 * c}|", [f"y = x – {10 * c}", f"y = |x| – {10 * c}"]),
            "exp": (f"{10 * a} cells double every hour. y is how many there are after x hours.", f"y = {10 * a} × {up(2, 'x')}", [f"y = {10 * a} + 2x", f"y = {20 * a}x"]),
            "inv": (f"A {n}-mile trip takes y hours at x miles an hour.", f"y = {n} ÷ x", [f"y = {n}x", f"y = x ÷ {n}"]),
            "lin": (f"A taxi costs ${c} plus ${a} a mile. y is the cost of x miles.", f"y = {a}x + {c}", [f"y = {c}x + {a}", f"y = {a + c}x"]),
            "poly": (f"A box is x cm wide, x cm tall and {a} cm longer than that. y is its volume.", f"y = {X}(x + {a})", [f"y = {a}{up('x', 3)}", f"y = 2x + (x + {a})"]),
            "quad": (f"A garden is x feet wide and {a} feet longer than that. y is its area.", f"y = x(x + {a})", [f"y = {a}{X}", f"y = 2x + {a}"]),
            "cbrt": (f"{a} equal cubes have a total volume of x cm³. y is the edge of one.", f"y = {up(f'(x ÷ {a})', '1/3')}", [f"y = {up('x', '1/3')} ÷ {a}", f"y = {up(f'(x ÷ {a})', 3)}"]),
            "rat": (f"x people share a ${n} bus. Each also pays ${c} for lunch. y is what one person pays.", f"y = {n} ÷ x + {c}", [f"y = ({n} + {c}) ÷ x", f"y = {n}x + {c}"]),
            "sqrt": (f"{a} equal squares have a total area of x cm². y is the side of one.", f"y = √(x ÷ {a})", [f"y = √x ÷ {a}", f"y = x ÷ {2 * a}"])}[k]


for k, p, nm in [("abs", "07d9aa", "absolute value"), ("exp", "89b787", "exponential"), ("inv", "aa9879", "inverse variation"), ("lin", "14b00a", "linear"), ("poly", "ed44c7", "polynomial"), ("quad", "6bf679", "quadratic"), ("cbrt", "8f3e3e", "radical"), ("rat", "accfd2", "rational"), ("sqrt", "ef5a2f", "square root")]:
    def two_var(r, k=k):
        t, v, bad = _two(r, k); return pick(r, f"{t} Which equation fits?", v, {x: "Put the numbers together wrongly" for x in bad})
    reg("HSA-CED.A.2", p, f"Two letters: {nm}", f"two_{k}")(two_var)


@template("HSA-CED.A.3", "fb4797 a8ea88 0cf802", "Choose two equations for a story")
def sys_eq(r):
    a, c = r.sample(range(3, 15), 2); x, y = r.randint(5, 30), r.randint(5, 30); t = r.choice([("adult", "child"), ("front", "back")])
    return pick(r, f"{x + y} tickets cost ${a * x + c * y}. {t[0].capitalize()} tickets (x) are ${a} and {t[1]} tickets (y) are ${c}. {nb(f'x + y = {x + y}')} and", f"{a}x + {c}y = {a * x + c * y}", {f"{c}x + {a}y = {a * x + c * y}": "Swapped the prices", f"{a}x + {c}y = {x + y}": "Used the number of tickets, not the money"})


@template("HSA-CED.A.3", "603077 770f05 857eb8", "Choose an inequality for a limit")
def sys_ineq(r):
    a, c = r.sample(range(3, 15), 2); T = 10 * r.randint(8, 30); least = r.random() < .4
    return pick(r, f"x pens cost ${a} each and y pads cost ${c} each. You {'must spend at least' if least else 'can spend up to'} ${T}. Which fits?", f"{a}x + {c}y {GE if least else LE} {T}", {f"{a}x + {c}y {LE if least else GE} {T}": "Sign the wrong way round", f"{c}x + {a}y {GE if least else LE} {T}": "Swapped the prices"})


@template("HSA-CED.A.3", "11bce5", "Write an equation with a limit")
def con_eq(r):
    p = 2 * r.randint(15, 60); a = r.randint(3, p // 2 - 3); return ask(f"A rectangle is x cm by y cm. It is {p} cm all the way round and x is {a}. What is y?", p // 2 - a, f"2x + 2y = {p}", wrong={p - a: "Took away only one side", p - 2 * a: "Did not halve what was left", p // 2: "Found both sides together"})


@template("HSA-CED.A.3", "356780", "Count what a limit allows")
def con_ineq(r):
    w, p, n = r.choice([30, 40, 50]), r.choice([60, 70, 80, 90]), r.randint(5, 12); e = r.randint(1, w - 1); T = p * r.randint(2, 3); m = T + w * n + e
    return ask(f"A lift holds up to {big(m)} kg. {T // p} people of {p} kg get in with boxes of {w} kg each. What is the greatest number of boxes?", n, f"{T} + {w}n ≤ {m}", wrong={n + 1: "Rounded up, which is too heavy", m // w: "Left out the people"})


@template("HSA-CED.A.3", "43db98", "Does the answer make sense")
def viable(r):
    c, n, e = r.choice([24, 30, 36, 40, 45]), r.randint(3, 9), r.randint(3, 20); T = c * n + e
    if r.random() < .5:
        return ask(f"{T} students go by bus. Each bus holds {c}, so {nb(f'{c}n = {T}')}. How many buses are needed?", n + 1, f"n is a little more than {n}, and buses are whole", wrong={n: "Rounded down, so some are left behind", e: "Gave the number left over"})
    x, h = r.randint(4, 12), r.randint(2, 9); return ask(f"A room is x feet wide. {nb(f'x(x + {h}) = {x * (x + h)}')} gives x = {x} or x = –{x + h}. How many feet wide is it?", x, "A width cannot be negative", wrong={f"–{x + h}": "Chose the one that cannot be a width", x + h: "Dropped the minus sign"})


# ---- Rearranging formulas
@template("HSA-CED.A.4", "e54f08", "Which formula gives what you want")
def want(r):
    t = r.choice([("You know the distance d and the time t. Which gives the speed r?", "r = d ÷ t", ["r = d × t", "r = t ÷ d"]), ("You know the area A and the width w of a rectangle. Which gives the length?", "l = A ÷ w", ["l = A – w", "l = A × w"]), ("You know the volume V and the base area B of a prism. Which gives the height?", "h = V ÷ B", ["h = V × B", "h = V – B"]), ("You know the cost c of n equal tickets. Which gives the price p of one?", "p = c ÷ n", ["p = c × n", "p = n ÷ c"]), ("You know the perimeter P of a square. Which gives its side s?", "s = P ÷ 4", ["s = 4P", "s = √P"])]); return pick(r, t[0], t[1], {x: "Undid the formula the wrong way" for x in t[2]})


def _re(r, items):
    f, v, right, bad = r.choice(items); return pick(r, f"Solve for {v}. {nb(f)}", right, {x: "Undid a step the wrong way" for x in bad})


@template("HSA-CED.A.4", "573b35", "Solve a linear formula for a letter")
def re_lin(r):
    return _re(r, [("y = mx + b", "x", "x = (y – b) ÷ m", ["x = y ÷ m – b", "x = (y + b) ÷ m"]), ("P = 2l + 2w", "w", "w = (P – 2l) ÷ 2", ["w = P – l", "w = (P + 2l) ÷ 2"]), ("ax + by = c", "y", "y = (c – ax) ÷ b", ["y = c – ax – b", "y = (c + ax) ÷ b"]), ("F = 1.8C + 32", "C", "C = (F – 32) ÷ 1.8", ["C = F ÷ 1.8 – 32", "C = (F + 32) ÷ 1.8"]), ("T = p + pr", "r", "r = (T – p) ÷ p", ["r = T – 2p", "r = (T + p) ÷ p"])])


@template("HSA-CED.A.4", "f52a67", "Solve a formula with a square")
def re_quad(r):
    R2, v2, t2 = up("r", 2), up("v", 2), up("t", 2); return _re(r, [(f"A = π{R2}", "r", "r = √(A ÷ π)", ["r = √A ÷ π", "r = A ÷ 2π"]), (f"d = 16{t2}", "t", "t = √(d ÷ 16)", ["t = √d ÷ 16", "t = d ÷ 32"]), (f"V = π{R2}h", "r", "r = √(V ÷ πh)", ["r = √V ÷ πh", "r = V ÷ 2πh"]), (f"E = m{v2} ÷ 2", "v", "v = √(2E ÷ m)", ["v = √(E ÷ 2m)", "v = 2E ÷ m"]), (f"a = {up('b', 2)} + c", "b", "b = √(a – c)", ["b = √a – c", "b = √(a + c)"])])


@template("HSA-CED.A.4", "6b6ac5", "Solve a formula with a power")
def re_exp(r):
    k, t = up("b", "t"), up("2", "t"); return _re(r, [(f"A = P × {k}", "P", f"P = A ÷ {k}", [f"P = A – {k}", f"P = A × {k}"]), (f"y = c + a × {k}", "a", f"a = (y – c) ÷ {k}", [f"a = y ÷ {k} – c", f"a = (y + c) ÷ {k}"]), (f"N = M × {t} + d", "M", f"M = (N – d) ÷ {t}", [f"M = N ÷ {t} – d", f"M = (N + d) ÷ {t}"]), (f"A = P × {up('(1 + r)', 2)}", "r", "r = √(A ÷ P) – 1", ["r = √(A ÷ P – 1)", "r = A ÷ P – 1"])])


@template("HSA-CED.A.4", "0e57ed", "Solve a formula with several letters")
def re_any(r):
    return _re(r, [("V = lwh", "h", "h = V ÷ (lw)", ["h = V – lw", "h = V × lw"]), ("A = bh ÷ 2", "b", "b = 2A ÷ h", ["b = A ÷ (2h)", "b = 2A – h"]), ("m = (a + b) ÷ 2", "b", "b = 2m – a", ["b = m – a ÷ 2", "b = 2(m – a)"]), ("I = Prt", "t", "t = I ÷ (Pr)", ["t = I – Pr", "t = IPr"]), ("V = Bh ÷ 3", "h", "h = 3V ÷ B", ["h = V ÷ (3B)", "h = 3V – B"])])


@template("HSA-CED.A.4", "48b766", "Solve when the letter is in two places")
def re_hard(r):
    return _re(r, [("ax = bx + c", "x", "x = c ÷ (a – b)", ["x = c ÷ (a + b)", "x = (c + b) ÷ a"]), ("A = P + Prt", "P", "P = A ÷ (1 + rt)", ["P = A – rt", "P = A ÷ (2rt)"]), ("y = x ÷ (x + 1)", "x", "x = y ÷ (1 – y)", ["x = y ÷ (1 + y)", "x = y – 1"]), ("ab + ac = d", "a", "a = d ÷ (b + c)", ["a = d – b – c", "a = d ÷ (bc)"]), ("S = 2lw + 2lh + 2wh", "h", "h = (S – 2lw) ÷ (2l + 2w)", ["h = S – 2lw – 2l – 2w", "h = (S – 2lw) ÷ (4lw)"])])


# ---- Solving in one letter
@template("HSA-REI.B.3", "1d352a", "Solve linear equations")
def lin_eq(r):
    if r.random() < .4:
        c, d = r.randint(2, 9), r.randint(10, 30); return pick(r, f"a is not 0. Solve for x. {nb(f'ax + {c} = {d}')}", f"x = {d - c} ÷ a", {f"x = {d - c} – a": "Subtracted a instead of dividing", f"x = {d + c} ÷ a": f"Added {c} instead of subtracting"})
    return grade8.both_sides(r)


@template("HSA-REI.B.3", "9d4e71", "Solve linear inequalities")
def lin_ineq(r):
    v = r.choice("xny"); a, c = r.sample(range(1, 9), 2); x = signed(r, 1, 9); p = signed(r, 1, 12); q = a * x + p - c * x; g = r.choice([LT, GT]); o = g if a > c else OPP[g]; sy = {LT: "<", GT: ">"}
    if not q:
        return lin_ineq(r)
    f = [f"{v} {sy[o]} {s(x)}", f"{s(x)} {sy[OPP[o]]} {v}"]; return ask(f"Solve {nb(f'{lin(a, v, p)} {g} {lin(c, v, q)}')}", f[0], f"{s(a - c)}{v} {sy[g]} {s(q - p)}", accept=f[1:], wrong={f"{v} {sy[OPP[o]]} {s(x)}": "Did not turn the sign round when dividing by a negative" if a < c else "Turned the sign round", f"{v} = {s(x)}": "Solved it as an equation", f"{v} {sy[o]} {s(-x)}": "Wrong sign on the number"})


@template("HSA-REI.B.3.1", "aedfc7", "Solve with absolute value")
def abs_eq(r):
    m, t = signed(r, 1, 9), r.randint(2, 9); k = r.choice([1, 1, 2, 3]); e = r.choice([0, 0, r.randint(1, 9)]); g = r.random() < .5; R_ = k * t + e
    return ask(f"{nb(('' if k == 1 else str(k)) + f'|{lin(1, chr(120), -m)}|' + (f' + {e}' if e else '') + f' = {R_}')}. What is the {'greater' if g else 'smaller'} solution?", s(m + t if g else m - t), f"{lin(1, 'x', -m)} = {t} or –{t}", wrong={s(m - t if g else m + t): "Gave the other solution", s(-m + t if g else -m - t): "Wrong sign inside the bars", s(R_ + m): "Did not undo the numbers outside the bars first" if k > 1 or e else "Gave the wrong one"})


@template("HSA-REI.B.3.1", "8243fe", "Solve absolute value inequalities")
def abs_ineq(r):
    m, t = signed(r, 1, 9), r.randint(2, 8)
    if r.random() < .5:
        return ask(f"How many whole numbers, positive or negative, make {nb(f'|{lin(1, chr(120), -m)}| {LT} {t}')} true?", 2 * t - 1, f"From {s(m - t + 1)} to {s(m + t - 1)}", wrong={2 * t + 1: "Counted the two ends", t - 1: "Counted only one side", 2 * t: "Counted one end"})
    X = f"|{lin(1, 'x', -m)}|"; return pick(r, f"Solve {nb(f'{X} {GT} {t}')}", f"x {LT} {s(m - t)} or x {GT} {s(m + t)}", {f"{s(m - t)} {LT} x {LT} {s(m + t)}": "Solved it as “less than”", f"x {GT} {s(m + t)}": "Left out one side"})


# ---- Quadratics
@template("HSA-REI.B.4.a", "a970bd", "Complete the square")
def comp_sq(r):
    h = signed(r, 1, 8); c = signed(r, 1, 12); q = h * h - c; e = nb(f"{poly([1, 2 * h, c])} = 0")
    if r.random() < .5:
        return ask(f"{e} is the same as {nb(up(f'({lin(1, chr(120), h)})', 2) + ' = __')}. What goes in the blank?", s(q), f"{h * h} – {b(c)}", wrong={s(-c): "Did not add the square to the right side", s(h * h + c): f"Wrong sign on {abs(c)}", h * h: "Left out the last number"})
    return ask(f"{e} is the same as {nb(up('(x + __)', 2) + f' = {s(q)}')}. What goes in the blank?", s(h), f"Half of {s(2 * h)}", wrong={s(2 * h): "Did not halve", s(-h): "Wrong sign", h * h: "Gave the square"})


def _roots(r, lo=-9, hi=9):
    p, q = r.sample([x for x in range(lo, hi + 1) if x], 2); return max(p, q), min(p, q)


def _which_root(r, p, q, eq, work, wrong):
    g = r.random() < .5; v, o = (p, q) if g else (q, p); return ask(f"{nb(eq)}. What is the {'greater' if g else 'smaller'} solution?", s(v), work, wrong={s(o): "Gave the other solution", **wrong})


@template("HSA-REI.B.4.b", "54aff3", "Solve by taking roots")
def by_roots(r):
    h, t, k = r.choice([0, signed(r, 1, 9), signed(r, 1, 9)]), r.randint(2, 11), r.choice([1, 1, 2, 3]); X = up("x", 2) if not h else up(f"({lin(1, 'x', -h)})", 2); return _which_root(r, h + t, h - t, f"{'' if k == 1 else k}{X} = {k * t * t}", f"√{t * t} is {t} or –{t}", {s(h + t * t): "Did not take the square root", s(-h + t): "Wrong sign on the number inside"})


@template("HSA-REI.B.4.b", "a3676b", "How many real solutions")
def no_real(r):
    a, c = r.randint(2, 12), r.randint(2, 12); X = up("x", 2); k = r.randrange(3)
    if k == 0:
        return ask(f"How many real numbers solve {nb(f'{X} + {a * a} = 0')}?", 0, "A square is never negative", accept=["none"], wrong={2: "Took the root of a negative number", 1: "Left out the minus sign"})
    if k == 1:
        return ask(f"How many real numbers solve {nb(up(f'(x – {a})', 2) + ' = 0')}?", 1, f"Only {a}", wrong={2: "Counted it twice", 0: "Thought 0 means none"})
    return ask(f"How many real numbers solve {nb(f'{X} = {a}')}?", 2, f"√{a} and –√{a}", wrong={1: "Left out the negative root", 0: "Thought it must be a perfect square"})


@template("HSA-REI.B.4.b", "310098", "Solve by completing the square")
def by_square(r):
    h, t = signed(r, 1, 7), r.randint(1, 9); c = h * h - t * t
    if not c:
        return by_square(r)
    return _which_root(r, -h + t, -h - t, f"{poly([1, 2 * h, c])} = 0", f"(x {'+' if h > 0 else '–'} {abs(h)})² = {t * t}", {s(h + t): "Wrong sign on the number inside", s(-h + t * t): "Did not take the square root"})


@template("HSA-REI.B.4.b", "b79f70", "Solve by factoring")
def by_factor(r):
    p, q = _roots(r); k = r.random()
    if p == -q:
        return by_factor(r)
    if k < .65:
        c = [1, -p - q, p * q]; return _which_root(r, p, q, f"{poly(c)} = 0", f"(x – {b(p)})(x – {b(q)})", {s(-p): "Gave the number in the bracket, not the solution", s(-q): "Gave the number in the bracket, not the solution"})
    a = r.randint(2, 3); m = r.choice([x for x in range(-7, 8) if x % a]); c = pmul([a, -m], [1, -q]); x, y = F(m, a), F(q); return _which_root(r, max(x, y), min(x, y), f"{poly(c)} = 0", f"({poly([a, -m])})({poly([1, -q])})", {s(m): f"Did not divide by {a}", s(-x): "Wrong sign"}) if x != y else by_factor(r)


def _abc(r, real=True):
    while True:
        a, b_, c = r.randint(1, 4), signed(r, 1, 9), signed(r, 1, 6); d = b_ * b_ - 4 * a * c
        if (d > 0) == real and (not real or math.isqrt(d) ** 2 != d) and d:
            return a, b_, c, d


@template("HSA-REI.B.4.b", "ce439b", "Use the quadratic formula")
def formula(r):
    a, B, c, d = _abc(r)
    if r.random() < .6:
        return ask(f"{nb(f'{poly([a, B, c])} = 0')}. In the quadratic formula, what number is under the square root?", d, f"{b(B)}² – 4 × {a} × {b(c)}", wrong={B * B + 4 * a * c: "Added 4ac instead of subtracting", s(-B * B - 4 * a * c): "Squared to a negative", s(B * B - a * c): "Left out the 4"})
    x = round((-B + d ** .5) / (2 * a), 1); return ask(f"{nb(f'{poly([a, B, c])} = 0')}. What is the greater solution, to the nearest tenth?", d_(F(str(x))), f"({s(-B)} + √{d}) ÷ {2 * a}", wrong={d_(F(str(round((-B - d ** .5) / (2 * a), 1)))): "Gave the smaller one", d_(F(str(round((B + d ** .5) / (2 * a), 1)))): "Wrong sign on b", d_(F(str(round(-B + d ** .5, 1)))): "Did not divide by 2a"})


@template("HSA-REI.B.4.b", "545af8", "Choose the solutions from the formula")
def formula_pick(r):
    a, B, c, d = _abc(r); f = lambda p, q, m: f"({s(p)} ± √{q}) ÷ {m}"; return pick(r, f"Solve {nb(f'{poly([a, B, c])} = 0')}", f(-B, d, 2 * a), {f(B, d, 2 * a): "Wrong sign on b", f(-B, abs(B * B + 4 * a * c) if B * B + 4 * a * c != d else d + 4, 2 * a): "Wrong number under the root", f(-B, d, a): "Divided by a, not 2a"})


@template("HSA-REI.B.4.b", "b02f70", "Which have no real solutions")
def non_real(r):
    f = lambda t: poly(list(t[:3])) + " = 0"; k = r.choice([1, 2]); g = set(); n = set()
    while len(g) < k:
        g.add(f(_abc(r, False)))
    while len(n) < 3 - k:
        n.add(f(_abc(r, True)))
    return which(r, "Which have no real solutions?", sorted(g), sorted(n), "The number under the root is negative", "The number under the root is positive in those")


@template("HSA-REI.B.4.b", "4de94e", "Solutions with i")
def with_i(r):
    h, t = signed(r, 1, 6), r.randint(1, 7); return ask(f"The solutions of {nb(f'{poly([1, -2 * h, h * h + t * t])} = 0')} are {nb(f'{s(h)} ± __i')}. What goes in the blank?", t, f"√–{4 * t * t} ÷ 2", wrong={2 * t: "Did not divide by 2", t * t: "Did not take the square root", 4 * t * t: "Gave the number under the root"})


@template("HSA-REI.B.4.b", "4a5864", "Solve a quadratic story")
def quad_story(r):
    if r.random() < .5:
        t = r.randint(2, 6); return ask(f"A ball is dropped from {16 * t * t} feet. Its height after t seconds is {nb(f'{16 * t * t} – 16{up(chr(116), 2)}')}. After how many seconds does it land?", t, f"{up('t', 2)} = {t * t}".replace("<super>", "^").replace("</super>", ""), wrong={t * t: "Did not take the square root", 16 * t: "Divided only once", 4 * t: "Took the root too soon"})
    x, h = r.randint(3, 12), r.randint(2, 9); return ask(f"One number is {h} more than another. They multiply to {x * (x + h)}. Both are positive. What is the smaller one?", x, f"x(x + {h}) = {x * (x + h)}", wrong={x + h: "Gave the greater one", s(F(x * (x + h), h)): "Divided by the difference"})


# ---- Systems
template("HSA-REI.C.6", "1407e5", "Solve two equations")(grade8.solve_alg)
template("HSA-REI.C.6", "ca6b19", "Two unknowns in a story")(grade8.two_story)
template("HSA-REI.C.6", "b38442", "Solve two equations from a graph")(grade8.solve_graph)


@template("HSA-REI.C.6", "c238ec", "Two plans on a graph")
def plans_graph(r):
    x = r.choice([2, 3, 4, 5]); m, n = r.choice([(3, 1), (4, 2), (2, 1), (4, 1), (3, 2)]); c = r.choice([0, 2, 4]); d = c + (m - n) * x; hi = 5 * -(-(m * 8 + c) // 10) * 2; st = hi // 10
    if r.random() < .5:
        return ask("Two plans cost c dollars for m months. After how many months is it the same?", x, "Where the lines cross", wrong={m * x + c: "Gave the cost", d: "Gave where a line starts"}, figure=graph([f"{m}*x + {c}", f"{n}*x + {d}"], (0, 8), (0, hi), ystep=st, names=["m", "c"]))
    return ask(f"Two plans cost c dollars for m months. What is the least cost of {x + 2} months?", n * (x + 2) + d, "Read the lower line", wrong={m * (x + 2) + c: "Read the higher line", m * x + c: "Read where they cross"}, figure=graph([f"{m}*x + {c}", f"{n}*x + {d}"], (0, 8), (0, hi), ystep=st, names=["m", "c"]))


def _line_par(r):
    """y = x² + c and y = mx + k, crossing at whole numbers p > q."""
    while True:
        p, q = _roots(r, -5, 6); c = signed(r, 0, 4); m = p + q; k = c - p * q
        if m and abs(k) < 30:
            return p, q, m, k, c


@template("HSA-REI.C.7", "02ba3c 159c60", "A line and a curve")
def line_curve(r):
    if r.random() < .35:
        a, c, e = r.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13)]); a, c = r.choice([(a, c), (c, a)]); return ask(f"{nb(f'{poly([1, 0, 0])} + {up(chr(121), 2)} = {e * e}')} and {nb(f'x = {a}')}. What is the positive value of y?", c, f"{e * e} – {a * a} = {c * c}", wrong={c * c: "Did not take the square root", e - a: "Subtracted before squaring", e: "Gave the radius"})
    p, q, m, k, c = _line_par(r); g = r.random() < .5; return ask(f"{nb(f'y = {poly([1, 0, c])}')} and {nb(f'y = {lin(m, chr(120), k)}')}. What is the {'greater' if g else 'smaller'} x where they meet?", s(p if g else q), f"{poly([1, -m, c - k])} = 0".replace("<super>", "^").replace("</super>", ""), wrong={s(q if g else p): "Gave the other one", s(-p): "Wrong sign", s(p * p + c): "Gave y"})


@template("HSA-REI.C.7", "9b6eff 111c4c", "A line and a curve on a graph")
def line_curve_graph(r):
    if r.random() < .5:
        a, c = r.choice([(3, 4), (4, 3)]); k = r.choice([1, -1]); return ask("The circle and the line meet at two points. Write the one with the greater x.", f"({a}, {s(k * c)})", "Read across, then up", wrong={f"({s(-a)}, {s(-k * c)})": "Gave the other point", f"({s(k * c)}, {a})": "Wrote y first"}, figure={**graph([f"{k * c / a}*x"], (-6, 6), (-6, 6)), "circles": [[0, 0, 5]], "square": True})
    p, q = r.choice([(2, -1), (1, -2), (2, 0), (1, -1), (2, -2), (0, -2), (1, 0)]); m = p + q; k = -p * q + 0; c = r.choice([0, -2, -3]); k += c; g = r.random() < .5; x = p if g else q
    return ask(f"Where do they meet? Write the point with the {'greater' if g else 'smaller'} x.", f"({s(x)}, {s(x * x + c)})", "Read across, then up", wrong={f"({s(q if g else p)}, {s((q if g else p) ** 2 + c)})": "Gave the other point", f"({s(x * x + c)}, {s(x)})": "Wrote y first"}, figure=graph([f"x*x + {c}", f"{m}*x + {k}"], (-4, 4), (-4, 4)))


@template("HSA-REI.D.10", "9f5c09", "Points on the graph of an equation")
def on_graph(r):
    k = r.randrange(2); c = signed(r, 1, 5); f, e = r.choice([(lambda x: x * x + c, f"y = {poly([1, 0, c])}"), (lambda x: 3 * x + c, f"y = {poly([3, c])}"), (lambda x: 2 ** x, f"y = {up(2, 'x')}")]); xs = r.sample(range(0, 5), 3)
    if k:
        return ask(f"({xs[0]}, __) is on the graph of {nb(e)}. What goes in the blank?", s(f(xs[0])), f"Put {xs[0]} in for x", wrong={s(-f(xs[0])): "Wrong sign", s(2 * xs[0] + c): "Multiplied by 2 instead of squaring", xs[0]: "Gave x"})
    g = [pt(x, f(x)) for x in xs[:r.choice([1, 2])]]; bad = [pt(x, f(x) + r.choice([-2, 1, 3])) for x in xs[len(g):]] + [pt(5, f(5) - 1)]; return which(r, f"Which points are on the graph of {nb(e)}?", g, bad[:4 - len(g)], "x and y must make the equation true", "Those do not make the equation true")


@template("HSA-REI.D.11", "def58a 11ab91", "Where two graphs agree")
def fg_graph(r):
    p, q = r.choice([(2, -1), (1, -2), (2, 0), (1, -1), (0, -2), (1, 0)]); c = r.choice([0, -2, -3]); m, k = p + q, -p * q + c; g = r.random() < .5
    return ask(f"f is the curve and g is the line. What is the {'greater' if g else 'smaller'} solution of {nb('f(x) = g(x)')}?", s(p if g else q), "The x where they cross", wrong={s(q if g else p): "Gave the other one", s((p if g else q) ** 2 + c): "Gave y"}, figure=graph([f"x*x + {c}", f"{m}*x + {k}"], (-4, 4), (-4, 4)))


@template("HSA-REI.D.11", "98280f 33c8c3", "Find a solution from a table")
def fg_table(r):
    x0 = r.randint(1, 4); f = lambda x: x * x; L = [x0 + i for i in range(4)]; k = r.choice([1, 2]); X = L[k]; m = r.randint(1, 3); n = X * X - m * X; g = lambda x: m * x + n
    if r.random() < .5:
        return ask("What x in the table solves f(x) = g(x)?", X, "The row where they are equal", wrong={X * X: "Gave the value, not x", L[0]: "Gave the first row", L[3]: "Gave the last row"} if X != L[0] else {}, figure=table(("x", "f(x)", "g(x)"), *[(x, f(x), g(x)) for x in L]))
    d = r.randint(1, 2 * X); h = lambda x: g(x) + d; lo = max(x for x in range(0, 40) if x * x < h(x)); L = [lo - 1 + i for i in range(4)] if lo else [0, 1, 2, 3]
    if any(x * x == h(x) for x in L) or lo < 1:
        return fg_table(r)
    return ask("f(x) = g(x) between two rows. What is the smaller x of the two?", lo, "f goes from below g to above it", wrong={lo + 1: "Gave the greater x", lo - 1: "One row too early"}, figure=table(("x", "f(x)", "g(x)"), *[(x, f(x), h(x)) for x in L]))


@template("HSA-REI.D.11", "9c7b2e", "What f(x) = g(x) means in a story")
def fg_mean(r):
    x = r.randint(3, 12); t = r.choice([("cost of x months at gym A and gym B", "months", "the gyms cost the same"), ("height of plant A and plant B after x weeks", "weeks", "the plants are the same height"), ("money two friends have after x weeks", "weeks", "they have the same money")])
    return pick(r, f"f(x) and g(x) are the {t[0]}. f(x) = g(x) has the solution x = {x}. What does that tell you?", f"After {x} {t[1]} {t[2]}", {f"Both are {x}": "Took x as the value", f"They differ by {x}": "Took x as the difference"})


# ---- What parts of an expression mean
def _part(items):
    def make_(r):
        a, c = r.sample(range(2, 10), 2); e, q, v, bad = r.choice(items(a, c, r)); return pick(r, f"{e} What is {q}?", v, {x: "Read a different part of the expression" for x in bad})
    return make_


PARTS = {"linear": ("5e82e2", lambda a, c, r: [(f"A taxi ride of n miles costs {a}n + {c} dollars.", f"{a}n", "the cost of the miles", ["the cost of one mile", "the whole cost"]), (f"A tank has {20 * c} – {a}t liters left after t minutes.", f"{a}t", "the liters gone after t minutes", ["the liters left", "the liters gone in one minute"])]),
         "piece": ("5b5011", lambda a, c, r: [(f"A part should be {10 * a} mm. Its error is |x – {10 * a}|.", "x", "the real length", ["the error", "the length it should be"]), (f"Pay is {10 + a} dollars an hour for 40 hours, then {15 + a}(h – 40) more.", "h – 40", "the hours over 40", ["the extra pay", "all the hours"])]),
         "poly": ("5ea237", lambda a, c, r: [(f"A box has a volume of x(x + {a})(x + {a + c}).", f"x + {a + c}", "the longest edge", ["the volume", "the shortest edge"]), (f"A cube of edge x has a hole cut out. {up('x', 3)} – {a}x is left.", f"{a}x", "the volume of the hole", ["the edge of the cube", "the volume left"])]),
         "quad": ("7d3576", lambda a, c, r: [(f"A ball's height after t seconds is –16{up('t', 2)} + {16 * a}t + {c}.", c, "its height at the start", ["its greatest height", "the seconds it flies"]), (f"A rug has an area of x(x + {a}).", f"x + {a}", "its longer side", ["its area", "its shorter side"])]),
         "rat": ("5e5511", lambda a, c, r: [(f"n people share a bus. Each pays {60 * a} ÷ n + {c} dollars.", f"{60 * a} ÷ n", "each share of the bus", ["the price of the bus", "what each person pays in all"]), (f"After n more wins a team has won ({a} + n) ÷ ({a + c} + n) of its games.", f"{a + c} + n", "the games played", ["the games won", "the games lost"])]),
         "trig": ("d94b39", lambda a, c, r: [(f"A {10 * a}-foot ramp rises {10 * a} × sin 20° feet.", f"{10 * a}", "the length of the ramp", ["the height it rises", "its angle"]), (f"A tree's shadow is {10 * c} feet. The tree is {10 * c} × tan 40° feet tall.", "40°", "the angle of the sun", ["the height of the tree", "the length of the shadow"])]),
         "sqrt": ("1b15c3", lambda a, c, r: [(f"A square garden of A square feet has a fence {4}√A feet long.", "√A", "one side of the garden", ["the length of the fence", "the area"]), (f"A stone falls d feet in √d ÷ 4 seconds.", "d", "how far it falls", ["how long it falls", "how fast it falls"])]),
         "exp": ("10f998", lambda a, c, r: [(f"After t years a town has {100 * a} × {up('1.0' + str(c), 't')} people.", f"{100 * a}", "the people at the start", ["the people added each year", "the people after t years"]), (f"After t years a car is worth {1000 * a} × {up('0.8', 't')} dollars.", "0.8", "the share of its value kept each year", ["the share of its value lost each year", "its value at the start"])]),
         "any": ("3eb0f3", lambda a, c, r: [(f"x adult and y child tickets cost {a}x + {c}y dollars.", f"{c}y", "the cost of the child tickets", ["the price of one child ticket", "the number of child tickets"]), (f"A shirt costs p dollars. With tax it is p + 0.0{a}p.", f"0.0{a}p", "the tax", ["the price with tax", "the tax rate"])]),
         "inv": ("33226d", lambda a, c, r: [(f"A trip takes {60 * a} ÷ r hours at r miles an hour.", f"{60 * a}", "the miles in the trip", ["the hours", "the speed"]), (f"{12 * a} cookies are shared by n children. Each gets {12 * a} ÷ n.", "n", "the number of children", ["the cookies each gets", "all the cookies"])])}
for k, (p, f) in PARTS.items():
    reg("HSA-SSE.A.1.a", p, f"Read part of an expression: {dict(piece='piecewise', poly='polynomial', quad='quadratic', rat='rational', trig='right triangle', sqrt='square root', exp='exponential', any='two letters', inv='inverse variation').get(k, k)}", f"part_{k}")(_part(f))

DEC = {"exp": ("878b41", lambda a, c, r: [(f"${100 * a} grows to {100 * a} × {up(f'1.0{c}', 'n')} after n years.", f"1.0{c}", f"it grows {c}% a year", [f"it grows ${c} a year", f"it grows 1.0{c}% a year"]), (f"{100 * a} × {up('0.9', 't')} grams are left after t hours.", "0.9", "10% goes each hour", ["90% goes each hour", "0.9 grams go each hour"])]),
       "any": ("e1bd7d", lambda a, c, r: [(f"A shop sells {100 * a} – {c}p mugs at p dollars each. It takes in p({100 * a} – {c}p).", f"{100 * a} – {c}p", "the mugs sold", ["the money taken in", "the price of a mug"]), (f"A cylinder's volume is π{up('r', 2)}h.", f"π{up('r', 2)}", "the area of its base", ["its height", "the distance around its base"])]),
       "lin": ("b829c1", lambda a, c, r: [(f"{a} friends each buy a ticket for t dollars and a ${c} snack. They pay {a}(t + {c}).", f"t + {c}", "what one friend pays", ["what they all pay", "the price of a ticket"]), (f"You work h hours and rest for {c}. You are paid {10 + a}(h – {c}).", f"h – {c}", "the hours you are paid for", ["your pay", "the hours you rest"])]),
       "quad": ("f69306", lambda a, c, r: [(f"A ball's height is –16{up(f'(t – {a})', 2)} + {20 * c}.", f"{20 * c}", "its greatest height", ["its height at the start", "when it is highest"]), (f"A frame {c} cm wide goes round a picture x cm square. The whole is {up(f'(x + {2 * c})', 2)}.", f"x + {2 * c}", "the side of the whole thing", ["the area of the frame", "the side of the picture"])]),
       "sqrt": ("d9cf4e", lambda a, c, r: [(f"Two walls are x and {a} feet. The line between their ends is √({up('x', 2)} + {a * a}).", f"{a * a}", f"the square of the {a}-foot wall", ["the length of a wall", "the area of the room"]), (f"A square holds {a} equal tiles of area A. Its side is √({a}A).", f"{a}A", "the area of the square", ["the side of the square", "the side of a tile"])])}
for k, (p, f) in DEC.items():
    reg("HSA-SSE.A.1.b", p, f"See a part as one thing: {dict(exp='exponential', any='products', lin='linear', quad='quadratic', sqrt='square root')[k]}", f"whole_{k}")(_part(f))


# ---- Rewriting and factoring
def _fac(r, p, q, work="", lead=1):
    """Find a missing number in the factored form (p)(q), each given as coefficients."""
    t = [lead * x for x in pmul(p, q)]; L = "" if lead == 1 else str(lead); i = r.choice([0, 1]); h = [p, q][i]; o = [p, q][1 - i]; show = lambda c, bl: f"({poly(c, blank=len(c) - 1 if bl else None)})"
    return ask(f"Write the missing number. {nb(poly(t))} = {nb(L + show(o, False) + show(h, True))}", s(h[-1]), work or f"{s(p[-1])} and {s(q[-1])}", wrong={s(-h[-1]): "Wrong sign", s(o[-1]): "Used the same number twice", s(t[-1]): "Gave the last number", s(t[1]): "Gave the middle number"})


@template("HSA-SSE.A.2", "6809d1", "Factor a quadratic")
def fac1(r):
    p, q = _roots(r); return _fac(r, [1, p], [1, q], f"They multiply to {s(p * q)} and add to {s(p + q)}") if p + q else fac1(r)


@template("HSA-SSE.A.2", "ac82dd", "Factor with a number in front")
def fac2(r):
    a = r.randint(2, 4); p, q = _roots(r, -6, 6); return _fac(r, [a, p], [1, q]) if math.gcd(a, p) == 1 and p + a * q else fac2(r)


@template("HSA-SSE.A.2", "748e0b", "Factor a difference of squares")
def fac_sq(r):
    a, c = r.choice([1, 1, 2, 3, 5]), r.randint(2, 12)
    while math.gcd(a, c) > 1:
        c = r.randint(2, 12)
    return ask(f"Write the missing number. {nb(poly([a * a, 0, -c * c]))} = {nb(f'({poly([a, c])})({poly([a, 0])} – __)')}", c, f"√{c * c}", wrong={c * c: "Did not take the square root", mixed(F(c * c, 2)): "Halved instead of taking the root", -c: "Wrong sign"})


@template("HSA-SSE.A.2", "b4cd88", "A quadratic in x²")
def fac_quart(r):
    p, q = _roots(r, -9, 9)
    if p + q == 0:
        return fac_quart(r)
    X = lambda n: f"({poly([1, 0, n])})"; return ask(f"Write the missing number. {nb(poly([1, 0, p + q, 0, p * q]))} = {nb(X(p))}{nb('(' + poly([1, 0, q], blank=2) + ')')}", s(q), f"They multiply to {s(p * q)} and add to {s(p + q)}", wrong={s(-q): "Wrong sign", s(p): "Used the same number twice", s(p + q): "Gave the middle number"})


@template("HSA-SSE.A.2", "b0ef50", "Take out a common factor")
def fac_common(r):
    g, k = r.randint(2, 9), r.randint(1, 2); a, c = r.sample([1, 2, 3, 5, 7], 2); sg = r.choice([1, -1]); t = [g * a, g * c * sg] + [0] * k; return ask(f"Write the missing number. {nb(poly(t))} = {nb(term(g, 'x', k) + '(' + poly([a, c * sg], blank=1) + ')')}", s(c * sg), f"{s(g * c * sg)} ÷ {g}", wrong={s(g * c * sg): "Did not divide the second term", s(-c * sg): "Wrong sign", s(g * c * sg - g): "Subtracted instead of dividing"})


@template("HSA-SSE.A.2", "77749c", "Factor cubes")
def fac_cube(r):
    c, sg = r.randint(2, 6), r.choice([1, -1]); e = poly([1, 0, 0, sg * c ** 3])
    if r.random() < .5:
        return ask(f"Write the missing number. {nb(e)} = {nb(f'({poly([1, sg * c])})')}{nb('(' + poly([1, -sg * c, c * c], blank=1) + ')')}", s(-sg * c), "The middle sign is the opposite one", wrong={s(sg * c): "Kept the same sign", s(-2 * sg * c): "Doubled it, as in a perfect square"})
    return ask(f"Write the missing number. {nb(e)} = {nb(f'({poly([1, sg * c])})')}{nb('(' + poly([1, -sg * c, c * c], blank=2) + ')')}", c * c, f"{c} squared", wrong={c ** 3: "Gave the cube", -c * c: "Wrong sign", c: "Did not square"})


@template("HSA-SSE.A.2", "9e18d5", "Factor by grouping")
def fac_group(r):
    a, c = signed(r, 2, 7), signed(r, 1, 7); t = pmul([1, a], [1, 0, c]); return ask(f"Write the missing number. {nb(poly(t))} = {nb(f'({poly([1, a])})')}{nb('(' + poly([1, 0, c], blank=2) + ')')}", s(c), f"{s(a * c)} ÷ {b(a)}", wrong={s(-c): "Wrong sign", s(a * c): "Gave the last number", s(a): "Used the same number twice"})


@template("HSA-SSE.A.2", "d7f930", "Expand a bracket")
def ex_lin(r):
    k, a, c = signed(r, 2, 9), r.randint(2, 6), signed(r, 1, 9); return fill(f"{k if k > 0 else s(k)}({poly([a, c])}) = {poly([k * a, k * c], blank=1)}", s(k * c), f"{s(k)} × {b(c)}", {s(-k * c): "Wrong sign", s(c): "Multiplied only the first term", s(k + c): "Added instead of multiplying"})


@template("HSA-SSE.A.2", "91324b", "Expand a square")
def ex_sq(r):
    a, c = r.choice([1, 1, 2, 3]), signed(r, 2, 9); return ask(f"Write the missing number. {nb(up(f'({poly([a, c])})', 2))} = {nb(poly([a * a, 2 * a * c, c * c], blank=1))}", s(2 * a * c), f"2 × {a} × {b(c)}", wrong={0: "Squared only the two ends", s(a * c): "Counted the middle product once", s(-2 * a * c): "Wrong sign"})


@template("HSA-SSE.A.2", "187cf0", "Simplify with brackets")
def simp(r):
    k, m = r.randint(2, 5), r.randint(2, 5); a, c, d, e = r.randint(1, 4), signed(r, 1, 6), r.randint(1, 4), signed(r, 1, 6); sg = r.choice([1, -1]); t = [k * a + sg * m * d, k * c + sg * m * e]
    if not all(t):
        return simp(r)
    i = r.randrange(2); return ask(f"Write the missing number. {nb(f'{k}({poly([a, c])}) {chr(43) if sg > 0 else chr(8211)} {m}({poly([d, e])})')} = {nb(poly(t, blank=i))}", s(t[i]), "Multiply out, then join like terms", wrong={s([k * a - sg * m * d, k * c - sg * m * e][i]): "Used the wrong sign on the second bracket", s([a + sg * d, c + sg * e][i]): "Did not multiply the brackets out", s(-t[i]): "Wrong sign"})


@template("HSA-SSE.A.2", "0c77d0", "Factor all the way")
def fac_full(r):
    k = r.randint(2, 5); p, q = _roots(r, -6, 6)
    if r.random() < .5:
        c = r.randint(2, 7); return ask(f"Write the missing number. {nb(poly([k, 0, -k * c * c]))} = {nb(f'{k}(x + {c})(x – __)')}", c, f"{k * c * c} ÷ {k} = {c * c}", wrong={c * c: "Did not take the square root", k * c * c: f"Did not take out the {k}"})
    return _fac(r, [1, p], [1, q], lead=k) if p + q else fac_full(r)


@template("HSA-SSE.A.2", "fd2719", "Group, then factor again")
def fac_full2(r):
    a, c = signed(r, 1, 7), r.randint(2, 6)
    if abs(a) == c:
        return fac_full2(r)
    return ask(f"Write the missing number. {nb(poly(pmul([1, a], [1, 0, -c * c])))} = {nb(f'({poly([1, a])})(x + {c})(x – __)')}", c, f"({poly([1, a])})(x² – {c * c})", wrong={c * c: "Did not take the square root", s(a): "Used the same number twice", s(abs(a) * c * c): "Gave the last number"})


@template("HSA-SSE.B.3.a", "89674c", "Factor to find where it is 0")
def zero_fac(r):
    p, q = _roots(r); g = r.random() < .5
    if p + q == 0:
        return zero_fac(r)
    return ask(f"{nb(f'f(x) = {poly([1, -p - q, p * q])}')}. What is the {'greatest' if g else 'least'} x where f(x) is 0?", s(p if g else q), f"({poly([1, -p])})({poly([1, -q])})", wrong={s(q if g else p): "Gave the other one", s(-(p if g else q)): "Gave the number in the bracket", s(p * q): "Gave where it crosses the y-axis"})


@template("HSA-SSE.B.3.a", "53b239", "Read zeros from factors")
def zero_read(r):
    a, m, q = r.choice([1, 2, 3, 4]), signed(r, 1, 9), signed(r, 1, 9); x = F(-m, a)
    if x == -q:
        return zero_read(r)
    k = r.choice([1, 2, 3]); g = r.random() < .5; v, o = (max(x, -q), min(x, -q)) if g else (min(x, -q), max(x, -q)); return ask(f"{nb(f'f(x) = {k if k > 1 else str()}({poly([a, m])})({poly([1, q])})')}. What is the {'greater' if g else 'smaller'} zero?", s(v), "Make each bracket 0", wrong={s(o): "Gave the other zero", s(-v): "Wrong sign", s(m if v == x else q): "Gave the number in the bracket"})


def _vertex(r, a=None):
    return a or r.choice([1, 1, 2, -1, -2]), signed(r, 1, 6), signed(r, 1, 9)


@template("HSA-SSE.B.3.b", "79f1f2", "Complete the square to find the least or greatest value")
def extreme(r):
    a, h, k = _vertex(r); c = [a, -2 * a * h, a * h * h + k]
    if not c[2]:
        return extreme(r)
    return ask(f"What is the {'least' if a > 0 else 'greatest'} value of {nb(poly(c))}?", s(k), f"{'' if a == 1 else '–' if a == -1 else s(a)}(x {'–' if h > 0 else '+'} {abs(h)})² {'+' if k > 0 else '–'} {abs(k)}", wrong={s(h): "Gave x, not the value", s(c[2]): "Gave the last number", s(-k): "Wrong sign"})


@template("HSA-SSE.B.3.b", "d94c62", "Read the lowest or highest point")
def vertex_read(r):
    a, h, k = _vertex(r); e = ("" if a == 1 else "–" if a == -1 else s(a)) + up(f"({poly([1, -h])})", 2) + (f" + {k}" if k > 0 else f" – {-k}"); return ask(f"What is the {'lowest' if a > 0 else 'highest'} point on the graph of {nb(f'y = {e}')}?", f"({s(h)}, {s(k)})", "The bracket is 0 there", wrong={f"({s(-h)}, {s(k)})": "Wrong sign on x", f"({s(k)}, {s(h)})": "Wrote y first", f"({s(h)}, {s(-k)})": "Wrong sign on y"})


@template("HSA-SSE.B.3.c", "edec9d", "Rewrite a power")
def pow_re(r):
    a, k, m = r.choice([2, 3, 5]), r.choice([2, 3]), r.randint(1, 4); t = r.randrange(3)
    if t == 0:
        return ask(f"Write the missing number. {nb(f'{up(a ** k, chr(120))} = {up(a, chr(95) * 2 + chr(120))}')}", k, f"{a ** k} = {a}^{k}", wrong={a ** (k - 1): "Divided instead of using a power", a ** k: "Copied the base"})
    if t == 1:
        return ask(f"Write the missing number. {nb(up(a, f'x + {m}') + ' = __ × ' + up(a, 'x'))}", a ** m, f"{a}^{m}", wrong={a * m: "Multiplied instead of using a power", m: "Gave the number in the exponent"})
    return ask(f"Write the missing number. {nb(f'{up(a, str(k) + chr(120))} = {up(chr(95) * 2, chr(120))}')}", a ** k, f"{a}^{k}", wrong={a * k: "Multiplied instead of using a power", a: "Copied the base"})


@template("HSA-SSE.B.3.c", "e9caad", "Rewrite growth for another length of time")
def grow_re(r):
    g, n = r.choice([(D("1.1"), 2), (D("1.2"), 2), (D("1.05"), 2), (D("0.9"), 2), (D("0.8"), 2), (D("1.1"), 3), (D("2"), 3), (D("0.5"), 2), (D("1.3"), 2)]); P = 100 * r.randint(1, 9); u = r.choice([("month", "months"), ("year", "years"), ("day", "days")])
    return ask(f"{nb(f'{P} × {up(dec(g), chr(116))}')} is an amount after t {u[1]}. By what number is it multiplied every {n} {u[1]}?", dec(g ** n), f"{dec(g)}^{n}", wrong={dec(g * n): "Multiplied instead of using a power", dec(g): f"Gave the number for one {u[0]}", dec(1 + (g - 1) * n): "Added the changes"})


@template("HSA-SSE.B.3.c", "b1b23b", "Rewrite growth with a fraction in the exponent")
def grow_frac(r):
    n = r.choice([2, 3, 4, 5, 10]); k = r.choice([2, 3]); P = 10 * r.randint(2, 9); m = r.randint(2, 4); u = r.choice(["hours", "days", "years"])
    return ask(f"{nb(f'{P} × ' + up(k, f't/{n}'))} is how many there are after t {u}. How many after {m * n} {u}?", big(P * k ** m), f"The exponent is {m}", wrong={big(P * k * m): "Multiplied instead of using a power", big(P * k): "Used the exponent 1", big(P * k * m * n): "Did not divide the exponent"})
