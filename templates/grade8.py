"""Grade 8. Answers are a number, a point or letters, so a question about a form asks for a missing part of it."""
import math
from decimal import Decimal as D
from fractions import Fraction as F

import pictures
from templates import *
from templates import nb
from templates.grade4 import an, which
from templates.grade6 import LETTERS, big, equations, listed, ordered, pick_letters, pt, up
from templates.grade7 import _pi, b, cash, d_, lin, s, signed

dec, frac, mixed = lib.dec, lib.frac, lib.mixed
UNIT = {"cm": "cm", "in": "inches", "m": "meters"}
SCI = lambda a, n: f"{a} × {up(10, n if n >= 0 else f'–{-n}')}"
plain = lambda x: f"{x:,f}" if x >= 1 else f"{x:f}"


# ---- Exponents and roots
@template("8.EE.A.1", "95a652", "Rules for exponents")
def exp_rules(r):
    a = r.randint(2, 9); m, n = r.sample(range(2, 9), 2); k = r.randrange(5); q = "Write the missing exponent."
    if k == 0:
        return ask(f"{q} {nb(f'{up(a, m)} × {up(a, n)} = {up(a, chr(63))}')}", m + n, f"{m} + {n}", wrong={m * n: "Multiplied the exponents", abs(m - n): "Subtracted the exponents"})
    if k == 1:
        return ask(f"{q} {nb(f'{up(a, m)} ÷ {up(a, n)} = {up(a, chr(63))}')}", s(m - n), f"{m} – {n}", wrong={m + n: "Added the exponents", s(n - m): "Subtracted the wrong way round", s(F(m, n)): "Divided the exponents"})
    if k == 2:
        return ask(f"{q} {nb(f'({up(a, m)}{up(')', n)} = {up(a, chr(63))}')}", m * n, f"{m} × {n}", wrong={m + n: "Added the exponents", m ** n if m ** n < 1000 else m: "Raised one exponent to the other"})
    a = r.randint(2, 5); n = r.choice([1, 2, 3])
    if k == 3:
        return ask(f"Write {nb(up(a, f'–{n}'))} as a fraction.", f"1/{a ** n}", f"1 over {up(a, n)}".replace("<super>", "^").replace("</super>", ""), wrong={f"–{a ** n}": "Took the minus sign as a negative answer", a ** n: "Left out the minus sign", f"1/{a * n}" if n > 1 else f"–{a}": "Multiplied by the exponent" if n > 1 else "Took the minus sign as a negative answer"})
    c = r.randint(2, 60); return ask(f"Work out {nb(f'{up(c, 0)} + {up(a, 2)}')}", 1 + a * a, f"Anything but 0 to the power 0 is 1", wrong={a * a: "Took a power of 0 as 0", c + a * a: "Left the number as it was"})


@template("8.EE.A.2", "619c55", "Square roots to 15")
def root15(r):
    n = r.randint(2, 15); return ask(f"What is √{n * n}?", n, f"{n} × {n} = {n * n}", wrong={mixed(F(n * n, 2)): "Halved the number", n ** 4: "Squared the number", n + 1: "One too many", n - 1: "One too few"})


@template("8.EE.A.2", "62ce89", "Square roots to 25")
def root25(r):
    n = r.randint(11, 25)
    if r.random() < .5:
        return ask(f"A square has an area of {n * n} cm². How many cm is one side?", n, f"√{n * n}", wrong={mixed(F(n * n, 4)): "Divided by 4 sides", mixed(F(n * n, 2)): "Halved the number", n + 1: "One too many", n - 1: "One too few"})
    a = r.randint(2, 9); return ask(f"Work out {nb(f'√{n * n} – {a}')}", n - a, f"{n} – {a}", wrong={n: f"Left out the {a}", n + a: "Added", mixed(F(n * n, 2) - a): "Halved instead of taking the root"})


@template("8.EE.A.2", "a0e956", "Cube roots")
def cube_root(r):
    n = r.randint(2, 10)
    if r.random() < .5:
        return ask(f"What is the cube root of {big(n ** 3)}?", n, f"{n} × {n} × {n} = {n ** 3}", wrong={mixed(F(n ** 3, 3)): "Divided by 3", n * n: "Stopped after dividing once", n + 1: "One too many"})
    return ask(f"A cube has a volume of {big(n ** 3)} cm³. How many cm is one edge?", n, f"{n} × {n} × {n} = {n ** 3}", wrong={mixed(F(n ** 3, 3)): "Divided by 3", mixed(F(n ** 3, 6)): "Divided by 6 faces", n * n: "Found the area of a face"})


@template("8.EE.A.2", "4e8760", "Roots of fractions")
def root_frac(r):
    a, c = r.sample(range(1, 11), 2)
    while math.gcd(a, c) > 1 or c == 1:
        a, c = r.sample(range(1, 11), 2)
    if r.random() < .6:
        return ask(f"What is the square root of {a * a}/{c * c}?", f"{a}/{c}", "Take the root of the top and of the bottom", wrong={f"{a * a}/{c}": "Took the root of the bottom only", f"{a}/{c * c}": "Took the root of the top only", mixed(F(a * a, 2 * c * c)): "Halved the fraction"})
    a, c = r.choice([(1, 2), (1, 3), (2, 3), (3, 4), (1, 4), (2, 5), (1, 5), (3, 2), (4, 3)]); return ask(f"What is the cube root of {a ** 3}/{c ** 3}?", f"{a}/{c}", "Take the cube root of the top and of the bottom", wrong={frac(F(a ** 3, 3 * c ** 3)): "Divided by 3", f"{a}/{c ** 3}": "Took the root of the top only", f"{a ** 3}/{c}": "Took the root of the bottom only"})


@template("8.EE.A.2", "1c9b3e", "Solve with a root")
def solve_root(r):
    v = r.choice("npxy"); k = r.randrange(3)
    if k == 0:
        n = r.randint(3, 15); return ask(f"{nb(f'{up(v, 2)} = {n * n}')}. What is the negative solution?", f"–{n}", f"{n} and –{n} both work", wrong={n: "Gave the positive solution", f"–{n * n}": "Did not take the root"})
    if k == 1:
        n = r.randint(2, 10); sg = r.choice([1, -1]); return ask(f"Solve {nb(f'{up(v, 3)} = {s(sg * n ** 3)}')}", s(sg * n), f"{b(sg * n)} three times", accept=[f"{v} = {s(sg * n)}"], wrong={s(-sg * n): "Wrong sign", s(F(sg * n ** 3, 3)): "Divided by 3", s(sg * n * n): "Stopped after dividing once"})
    n = r.choice([x for x in range(2, 60) if math.isqrt(x) ** 2 != x]); return ask(f"{nb(f'{up(v, 2)} = {n}')}. The positive solution is √__. What goes in the blank?", n, f"√{n} × √{n} = {n}", wrong={n * n: "Squared the number", mixed(F(n, 2)): "Halved the number"})


@template("8.EE.A.2", "5c1fe4", "Roots that never end")
def root2(r):
    sq = r.sample([4, 9, 16, 25, 36, 49, 64, 81, 100], 2); k = r.choice([1, 2]); no = r.sample([2, 3, 5, 6, 7, 8, 10, 12, 15, 18, 20], 2); good = [f"√{x}" for x in no[:k]]; bad = [f"√{x}" for x in sq] + ["1.41"][:2 - k]
    if "√2" not in good and r.random() < .6:
        good[0] = "√2"
    good = list(dict.fromkeys(good)); bad = (bad + ["0.333..."])[:4 - len(good)]
    return which(r, "Which have decimals that go on forever without repeating?", good, bad, "Only the root of a perfect square comes out exactly", "Those end or repeat")


# ---- Scientific notation
def _a(r):
    return D(r.randint(11, 99)) / 10 if r.random() < .6 else D(r.randint(2, 9))


@template("8.EE.A.3", "36effa", "Large and small numbers as powers of 10")
def sci_est(r):
    a = r.randint(2, 9); n = r.choice([4, 5, 6, 7, 8, -3, -4, -5]); near = D(a).scaleb(n) * (D(1) + D(r.choice([-1, 1]) * r.randint(1, 4)) / 100)
    if r.random() < .5:
        return ask(f"Write the missing exponent. {plain(near.normalize())} is about {nb(f'{a} × {up(10, chr(63))}')}", s(n), f"The decimal point moves {abs(n)} places", wrong={s(-n): "Wrong sign on the exponent", s(n + 1): "Counted one place too many", s(n - 1): "Counted one place too few"})
    return ask(f"Write {nb(SCI(a, n))} as an ordinary number.", plain(D(a).scaleb(n)), f"The decimal point moves {abs(n)} places", wrong={plain(D(a).scaleb(n + 1)): "One place too many" if n > 0 else "One place too few", plain(D(a).scaleb(n - 1)): "One place too few" if n > 0 else "One place too many", plain(D(a).scaleb(-n)): "Moved the point the wrong way"})


@template("8.EE.A.3", "97d917", "Order numbers in scientific notation")
def sci_order(r):
    n = r.choice([4, 5, 6, -4, -5]); a = [r.randint(6, 9), r.randint(2, 5), r.randint(2, 9)]; e = [n, n + 1, n + r.choice([1, 2])]
    if (a[1], e[1]) == (a[2], e[2]):
        a[2] = a[2] % 8 + 2
    o = list(zip(a, e)); r.shuffle(o); v = [D(x).scaleb(y) for x, y in o]
    return ordered(r, "Order from least to greatest.", [SCI(x, y) for x, y in o], v, "Compare the exponents first", "Ordered from greatest to least", ([x + y / 100 for x, y in o], "Compared the first numbers, not the exponents"))


@template("8.EE.A.3", "525996", "How many times as large")
def sci_times(r):
    k = r.randint(2, 9); c = r.choice([x for x in (1, 2, 3, 4) if x * k < 10] or [1]); m = r.randint(3, 8); d = r.choice([1, 2, 3]); t = r.choice([("One star is", "km away. Another is"), ("One city has", "people. Another has")])
    if t[0] == "One city has":
        m, d = r.choice([4, 5]), r.choice([1, 2])
    if r.random() < .4:
        m = -d - r.randint(3, 5); t = ("One grain is", "m wide. Another is")
    end = {"One star is": "km away. The first is how many times as far?", "One city has": "people. The first has how many times as many?", "One grain is": "m wide. The first is how many times as wide?"}[t[0]]
    return ask(f"{t[0]} {nb(SCI(c * k, m + d))} {t[1]} {nb(SCI(c, m))} {end}", big(k * 10 ** d), f"{c * k} ÷ {c} = {k}, and the exponents differ by {d}", wrong={k: "Compared only the first numbers", 10 ** d: "Compared only the exponents", k * 10 ** (d + 1): "One zero too many", k * d: "Multiplied by the difference in exponents"})


def _sum(r, sub, same):
    n = r.randint(3, 9) * r.choice([1, 1, -1]); p, q = D(r.randint(45, 69)) / 10, D(r.randint(11, 29)) / 10
    if same:
        v = p - q if sub else p + q; t = f"{SCI(p, n)} {'–' if sub else '+'} {SCI(q, n)}"
        return ask(f"Write the missing number. {nb(f'({SCI(p, n)}) {chr(8211) if sub else chr(43)} ({SCI(q, n)})')} = __ × {up(10, n if n > 0 else f'–{-n}')}", dec(v), f"{dec(p)} {'–' if sub else '+'} {dec(q)}", wrong={dec(p + q if sub else p - q): "Added instead of subtracting" if sub else "Subtracted instead of adding", dec(p * q): "Multiplied the first numbers", dec(v * 10): "One place too big"})
    n = abs(n); q = D(r.randint(2, 9)); v = p - q / 10 if sub else p + q / 10
    return ask(f"Write the missing number. {nb(f'({SCI(p, n)}) {chr(8211) if sub else chr(43)} ({SCI(q, n - 1)})')} = __ × {up(10, n)}", dec(v), f"{SCI(q, n - 1)} is {SCI(q / 10, n)}".replace("<super>", "^").replace("</super>", ""), wrong={dec(abs(p - q) if sub else p + q): "Did not make the exponents the same", dec(p + q / 10 if sub else p - q / 10): "Used the wrong operation"})


@template("8.EE.A.4", "d4f29a", "Add with the same exponent")
def sci_add_same(r):
    return _sum(r, False, True)


@template("8.EE.A.4", "d6c129", "Add with different exponents")
def sci_add(r):
    return _sum(r, False, False)


@template("8.EE.A.4", "cad5a8", "Subtract with the same exponent")
def sci_sub_same(r):
    return _sum(r, True, True)


@template("8.EE.A.4", "52ad9e", "Subtract with different exponents")
def sci_sub(r):
    return _sum(r, True, False)


def _neg(n):
    return f"–{-n}" if n < 0 else n


@template("8.EE.A.4", "d44072", "Multiply in scientific notation")
def sci_mul(r):
    a, c = r.choice([(2, 3), (2, 4), (3, 3), (2, 2), (1.5, 4), (2.5, 2), (1.2, 3)]); a = D(str(a)); m, n = r.randint(2, 8), r.randint(2, 8) * r.choice([1, -1]); e = nb(f"({SCI(a, m)}) × ({SCI(c, n)})")
    if r.random() < .6:
        return ask(f"Write the missing exponent. {e} = {nb(f'{dec(a * c)} × {up(10, chr(63))}')}", s(m + n), f"{m} + {b(n)}", wrong={s(m * n): "Multiplied the exponents", s(m - n): "Subtracted the exponents", s(m + n + 1): "One place too many"})
    return ask(f"Write the missing number. {e} = {nb(f'__ × {up(10, _neg(m + n))}')}", dec(a * c), f"{dec(a)} × {c}", wrong={dec(a + c): "Added the first numbers", dec(a * c * 10): "One place too big"})


@template("8.EE.A.4", "93a842", "Divide in scientific notation")
def sci_div(r):
    q, c = r.choice([(2, 3), (2, 4), (3, 3), (4, 2), (1.5, 4), (2.5, 2), (1.2, 5)]); q = D(str(q)); m, n = r.sample(range(2, 10), 2); e = nb(f"({SCI(dec(q * c), m)}) ÷ ({SCI(c, n)})")
    if r.random() < .6:
        return ask(f"Write the missing exponent. {e} = {nb(f'{dec(q)} × {up(10, chr(63))}')}", s(m - n), f"{m} – {n}", wrong={s(m + n): "Added the exponents", s(n - m): "Subtracted the wrong way round", s(F(m, n)): "Divided the exponents"})
    return ask(f"Write the missing number. {e} = {nb(f'__ × {up(10, _neg(m - n))}')}", dec(q), f"{dec(q * c)} ÷ {c}", wrong={dec(q * c - c): "Subtracted instead of dividing", dec(q * c * c): "Multiplied"})


@template("8.EE.A.4", "c34d17", "Multiply a decimal and scientific notation")
def mix_mul(r):
    k = r.choice([20, 30, 200, 300, 400, 2000, 3000]); lead = int(str(k)[0]); z = len(str(k)) - 1; a = r.randint(2, 9 // lead); n = r.randint(3, 8)
    return ask(f"Write the missing exponent. {nb(f'{big(k)} × ({SCI(a, n)})')} = {nb(f'{lead * a} × {up(10, chr(63))}')}", n + z, f"{big(k)} is {lead} × 10^{z}", wrong={n: f"Left out the zeros of {big(k)}", n * z: "Multiplied the exponents", n + z + 1: "Counted one zero too many"})


@template("8.EE.A.4", "0c7583", "Divide scientific notation by a decimal")
def mix_div(r):
    k = r.choice([20, 30, 200, 300, 400, 2000]); lead = int(str(k)[0]); z = len(str(k)) - 1; a = r.randint(2, 9 // lead); n = r.randint(z + 2, 9)
    return ask(f"Write the missing exponent. {nb(f'({SCI(lead * a, n)}) ÷ {big(k)}')} = {nb(f'{a} × {up(10, chr(63))}')}", n - z, f"{big(k)} is {lead} × 10^{z}", wrong={n: f"Left out the zeros of {big(k)}", n + z: "Added the exponents", n - z + 1: "Counted one zero too few"})


@template("8.EE.A.4", "2687e8", "Scientific notation in a story")
def sci_story(r):
    a, c = r.choice([(2, 3), (2, 4), (3, 2), (4, 2), (3, 3)]); m, n = r.randint(3, 6), r.randint(2, 5)
    q, v, w = r.choice([(f"Light goes about {nb(SCI(3, 5))} km in a second. How many km is that in {nb(SCI(a, n))} seconds?", 3 * a * 10 ** (5 + n), (3 + a) * 10 ** (5 + n)), (f"A factory makes {nb(SCI(a, m))} bolts a day. How many is that in {nb(SCI(c, 2))} days?", a * c * 10 ** (m + 2), (a + c) * 10 ** (m + 2)), (f"{nb(SCI(a * c, m + n))} grains fill {nb(SCI(c, n))} equal bags. How many grains are in each bag?", a * 10 ** m, a * c * 10 ** m)])
    return ask(q, big(v), "First numbers, then exponents", wrong={big(v * 10): "One zero too many", big(v // 10): "One zero too few", big(w): "Added the first numbers" if "bags" not in q else "Did not divide the first numbers"})


@template("8.EE.A.4", "dc8db4", "Choose a unit that fits")
def sci_unit(r):
    a = r.randint(2, 9); t, u, v, bad = r.choice([("The distance between two cities is {} mm.", "km", a * 100, 8), ("A hair is {} km wide.", "mm", None, None), ("A bag of rice weighs {} mg.", "kg", a, 6), ("A swimming pool holds {} mL.", "liters", a * 100000, 8), ("A nap lasts {} milliseconds.", "seconds", a * 1000, 6)])
    if v is None:
        return ask(f"An ant is {nb(SCI(a, -6))} km long. How many mm is that?", a, "1 km is 10^6 mm", wrong={a * 10: "One place too big", f"0.{a}": "One place too small", a * 1000: "Used 10^9 mm in a km"})
    return ask(f"{t.format(nb(SCI(a, bad)))} How many {u} is that?", big(v), f"Divide by {big(a * 10 ** bad // v)}", wrong={big(v * 10): "One zero too many", big(v * 1000): "Changed the unit only part of the way", dec(D(v) / 10): "One zero too few"})


@template("8.EE.A.4", "4cc192", "Read a calculator")
def calc(r):
    a = _a(r); n = r.choice([4, 5, 6, 7, -3, -4, -5]); v = a.scaleb(n)
    return ask(f"A calculator shows {dec(a)}E{n if n > 0 else f'–{-n}'}. Write this as an ordinary number.", plain(v), f"{dec(a)} × 10^{n}", wrong={plain(a.scaleb(n + 1)): "Moved the point one place wrong", plain(a.scaleb(n - 1)): "Moved the point one place wrong", plain(a.scaleb(-n)): "Moved the point the wrong way", dec(a * abs(n)): f"Multiplied by {abs(n)}"})


# ---- Slope and lines
def _line(m, c, r, pts=True, names=None, lo=-5):
    """A graph of y = mx + c on a square-ish grid, with two whole-number points P and Q."""
    y = [lo, 5]; good = [(x, int(m * x + c)) for x in range(-5, 6) if (m * x + c).denominator == 1 and lo <= m * x + c <= 5]
    return good, {"kind": "graph", "x": [-5, 5], "y": y, "curves": [f"{float(m)}*x + {float(c)}"], **({"names": names} if names else {})}


def _mc(r, through0=False):
    while True:
        m = F(r.choice([-3, -2, -1, 1, 2, 3, F(1, 2), F(-1, 2), F(3, 2), F(-3, 2)])); c = F(0 if through0 else signed(r, 1, 4)); good, fig = _line(m, c, r)
        if len(good) >= 3:
            return m, c, good, fig


def _slope_wrong(m, c=None):
    return {s(1 / m): "Divided across by up", s(-m): "Wrong sign", **({s(c): "Gave where it crosses the y-axis"} if c is not None else {})}


@template("8.EE.B.5", "c7ca6f", "Slope as the amount for one")
def unit_slope(r):
    k = r.choice([F(1, 2), F(3, 2), F(2), F(3), F(5, 2), F(4)]); st = 1 if k <= 1 else 2 if k <= F(5, 2) else 3 if k == 3 else 4; hi = int(-(-6 * k // st)) * st; u = r.choice([("t", "w", "liters", "minute"), ("h", "d", "miles", "hour"), ("n", "c", "dollars", "ticket")])
    fig = {"kind": "graph", "x": [0, 6], "y": [0, hi], "ystep": st, "curves": [f"{float(k)}*x"], "names": [u[0], u[1]]}
    return ask(f"{u[1]} is {u[2]} and {u[0]} is {u[3]}s. How many {u[2]} for one {u[3]}?", mixed(k), f"The slope: up {k.numerator}, across {k.denominator}", accept=[d_(k)], wrong={mixed(1 / k): "Divided across by up", mixed(6 * k): "Read the end of the line"}, figure=fig)


@template("8.EE.B.5", "fbbff3", "Compare a graph and an equation")
def compare_prop(r):
    k = r.choice([F(1), F(2), F(3)]); e = r.choice([x for x in (F(1, 2), F(3, 2), F(5, 2), F(7, 2), F(4), F(5)) if x != k]); hi = int(6 * k); st = int(k); x = r.choice([2, 4, 6, 8])
    fig = {"kind": "graph", "x": [0, 6], "y": [0, hi], "ystep": st, "curves": [f"{int(k)}*x"], "names": ["h", "m"]}; v = abs(k - e) * x
    return ask(f"Car A is graphed. For car B, {nb(f'm = {d_(e)}h')}. How many miles apart after {x} hours?", d_(v), f"{d_(k)} and {d_(e)} miles an hour", wrong={d_(abs(k - e)): "Found the gap after one hour", d_((k + e) * x): "Added the distances", d_(k * x): "Found only car A"}, figure=fig)


@template("8.EE.B.6", "c931c4", "Equation of a line through the origin")
def eq_mx(r):
    m, _, g, fig = _mc(r, True); return ask(f"Write the missing number. {nb('y = __x')}", s(m), f"Up {m.numerator}, across {m.denominator}" if m > 0 else f"Down {-m.numerator}, across {m.denominator}", accept=[d_(m)], wrong=_slope_wrong(m), figure=fig)


@template("8.EE.B.6", "3e7feb", "Equation of any line")
def eq_mxb(r):
    m, c, g, fig = _mc(r)
    if r.random() < .5:
        return ask(f"Write the missing number. {nb(lin(m, 'x', 0) + ' + __').join(['y = ', ''])}", s(c), "Where the line crosses the y-axis", wrong={s(-c / m): "Gave where it crosses the x-axis", s(-c): "Wrong sign", s(m): "Gave the slope"}, figure=fig)
    return ask(f"Write the missing number. {nb(f'y = __x ' + (f'+ {s(c)}' if c > 0 else f'– {s(-c)}'))}", s(m), "The slope: up over across", accept=[d_(m)], wrong=_slope_wrong(m, c), figure=fig)


# ---- Linear equations
@template("8.EE.C.7.a", "9ad64d", "Make an equation true for every number")
def make_many(r):
    a, c = r.randint(2, 9), r.randint(2, 9); v = r.choice("xny")
    if r.random() < .5:
        return ask(f"{nb(f'{a}({v} + {c}) = {a}{v} + __')} is true for every {v}. What goes in the blank?", a * c, f"{a} × {c}", wrong={c: "Multiplied only the first part", a + c: "Added instead of multiplying"})
    return ask(f"{nb(f'{a}{v} + {c} = __{v} + {c + r.randint(1, 5)}')} has no solution. What goes in the blank?", a, f"The same number of {v}, so the {v} terms cancel", wrong={c: "Matched the numbers, not the letters", 0: "Took away the letter", 1: "Left one letter over"})


def _kinds(r, v):
    a, c, d = r.randint(2, 6), r.randint(1, 9), r.randint(1, 9)
    while c == d:
        d = r.randint(1, 9)
    return {"one": r.choice([f"{a}{v} + {c} = {a + 1}{v} + {d}", f"{a}{v} = {v} + {d}", f"{a}{v} + {c} = {c}"]), "none": r.choice([f"{a}{v} + {c} = {a}{v} + {d}", f"{v} + {c} = {v} + {d}", f"{v} – {c} = {v} + {c}"]), "many": r.choice([f"{a}{v} + {c} = {c} + {a}{v}", f"{a}({v} + {c}) = {a}{v} + {a * c}", f"{v} + {v} = 2{v}"])}


@template("8.EE.C.7.a", "d9f1f2", "One solution, none or many")
def how_many_sol(r):
    v = r.choice("xny"); k = _kinds(r, v); w = r.choice(list(k)); q = {"one": "exactly one solution", "none": "no solution", "many": "every number as a solution"}[w]; say = {"one": "That one has exactly one solution", "none": "That one has no solution", "many": "Every number works in that one"}
    return choose(r, f"Which equation has {q}?", k[w], {k[x]: say[x] for x in k if x != w}, "")


@template("8.EE.C.7.a", "c219ca", "Read the last line of working")
def last_line(r):
    v = r.choice("xny"); a, c, d = r.randint(2, 9), r.randint(1, 9), r.randint(1, 9); d = d if d != c else c + 1
    if r.random() < .5:
        g, e = r.choice([(f"{nb(f'{c} = {c}')}", "every number"), (nb(f"{c} = {d}"), "no number"), (nb(f"{v} = 0"), "only 0")])
        return choose(r, f"You solve an equation and the last line is {g}. Which numbers make the equation true?", e, {x: "Read the last line wrongly" for x in ("every number", "no number", "only 0") if x != e}, "")
    n = signed(r, 1, 9); return ask(f"Solve {nb(f'{a + 2}{v} + {c} = {a}{v} + {c + 2 * n}' if c + 2 * n > 0 else f'{a + 2}{v} + {c} = {a}{v} – {-(c + 2 * n)}' if c + 2 * n else f'{a + 2}{v} + {c} = {a}{v}')}", s(n), f"2{v} = {s(2 * n)}", accept=[f"{v} = {s(n)}"], wrong={s(2 * n): "Stopped before dividing", s(-n): "Wrong sign", s(F(2 * n, 2 * a + 2)): f"Added the {v} terms instead of subtracting"})


@template("8.EE.C.7.b", "47943e", "Solve with fractions or decimals")
def solve_rat(r):
    v = r.choice("xny"); m = r.choice([2, 3, 4, 5]); a = r.choice([k for k in range(1, 2 * m) if math.gcd(k, m) == 1 and k != m]); x = m * signed(r, 1, 5); c = signed(r, 1, 9); q = F(a, m)
    if r.random() < .6:
        return ask(f"Solve {nb(f'{lin(q, v, c)} = {s(q * x + c)}')}", s(x), f"{s(q * x)} ÷ {mixed(q)}", accept=[f"{v} = {s(x)}"], wrong={s(q * x * q): "Multiplied by the fraction instead of dividing", s((q * x + 2 * c) / q): "Moved the number with the wrong sign", s(-x): "Wrong sign"})
    p = F(r.choice([2, 4, 5, 12, 15, 25]), 10); x = signed(r, 2, 9) * 2; return ask(f"Solve {nb(f'{d_(p)}({v} + {abs(c)}) = {d_(p * (x + abs(c)))}')}", s(x), f"{d_(p * (x + abs(c)))} ÷ {d_(p)} = {s(x + abs(c))}", accept=[f"{v} = {s(x)}"], wrong={s(x + abs(c)): "Stopped after dividing", s(x + 2 * abs(c)): "Added instead of subtracting"})


@template("8.EE.C.7.b", "18ca84", "Solve with the letter on both sides")
def both_sides(r):
    v = r.choice("xny"); a, c = r.sample(range(2, 10), 2); x = signed(r, 1, 9); p = signed(r, 1, 12); q = a * x + p - c * x
    if q == 0 or a < c and r.random() < .5:
        a, c = max(a, c), min(a, c); q = a * x + p - c * x
    q = q or 0
    if r.random() < .6:
        return ask(f"Solve {nb(f'{lin(a, v, p)} = {lin(c, v, q)}')}", s(x), f"{s(a - c)}{v} = {s(q - p)}", accept=[f"{v} = {s(x)}"], wrong={s(F(q - p, a + c)): f"Added the {v} terms instead of subtracting", s(F(q + p, a - c)): "Moved the number with the wrong sign", s(-x): "Wrong sign"})
    k = r.choice([2, 3, 4]); a = r.randint(1, 4); c = k * a + r.choice([-1, 1, 2]); c = c if c not in (0, k * a) else k * a + 1; p = signed(r, 1, 5); q = k * (a * x + p) - c * x
    return ask(f"Solve {nb(f'{k}({lin(a, v, p)}) = {lin(c, v, q)}')}", s(x), f"{lin(k * a, v, k * p)} = {lin(c, v, q)}", accept=[f"{v} = {s(x)}"], wrong={s(F(q - p, k * a - c)): "Multiplied only the first part", s(F(q - k * p, k * a + c)) if k * a + c else s(-x): f"Added the {v} terms instead of subtracting", s(-x): "Wrong sign"})


# ---- Two equations
def _two_lines(r):
    while True:
        x, y = signed(r, 0, 4), signed(r, 0, 4); m, n = r.sample([-2, -1, 1, 2, 3, -3], 2); c, d = y - m * x, y - n * x
        if abs(c) <= 6 and abs(d) <= 6 and (x, y) != (0, 0) and x != y:
            return x, y, m, c, n, d


def _xy(x, y):
    return {"answer": f"({s(x)}, {s(y)})", "wrong": {f"({s(y)}, {s(x)})": "Wrote y first", **({f"({s(-x)}, {s(y)})": "Wrong sign on x"} if x else {})}}


@template("8.EE.C.8.a", "b68955", "What a crossing point means")
def cross_means(r):
    x, y, m, c, n, d = _two_lines(r); e = r.choice([m * x + c + r.choice([-2, 1, 3])]); good = f"({s(x)}, {s(y)})"; x2 = x + 1
    return choose(r, f"Which point is on both lines? {nb(f'y = {lin(m, chr(120), c)}')} and {nb(f'y = {lin(n, chr(120), d)}')}", good, {f"({s(x2)}, {s(m * x2 + c)})": "On the first line only", f"({s(x2 + 1)}, {s(n * (x2 + 1) + d)})": "On the second line only"}, "It makes both equations true")


@template("8.EE.C.8.b", "7477f1", "Solve from a graph")
def solve_graph(r):
    while True:
        x, y, m, c, n, d = _two_lines(r)
        if abs(x) <= 4 and abs(y) <= 4:
            break
    k = _xy(x, y); return ask("Where do the two lines cross? Write the point.", k["answer"], "Read across, then up", wrong={**k["wrong"], f"({s(0)}, {s(c)})": "Gave where a line crosses the y-axis"}, figure={"kind": "graph", "x": [-5, 5], "y": [-5, 5], "curves": [f"{m}*x + {c}", f"{n}*x + {d}"]})


@template("8.EE.C.8.b", "9cdd3a", "Solve by looking")
def solve_look(r):
    k = r.randrange(3)
    if k == 0:
        a, c = r.randint(3, 15), r.randint(1, 9); return choose(r, f"How many solutions do these have together? {nb(f'x + y = {a}')} and {nb(f'x + y = {a + c}')}", "none", {"one": "The same sum cannot be two numbers", "infinitely many": "The two equations are different"}, f"x + y cannot be both {a} and {a + c}")
    x, y = r.randint(2, 9), r.randint(2, 9)
    if k == 1:
        return ask(f"{nb(f'y = {y}')} and {nb(f'x + y = {x + y}')}. What is x?", x, f"{x + y} – {y}", wrong={y: "Gave y", x + 2 * y: "Added instead of subtracting"})
    m = r.randint(2, 4); return ask(f"{nb(f'y = {m}x')} and {nb(f'x + y = {(m + 1) * x}')}. What is x?", x, f"{m + 1}x = {(m + 1) * x}", wrong={m * x: "Gave y", s(F((m + 1) * x, m)): f"Divided by {m}, not by {m + 1}"})


@template("8.EE.C.8.b", "c7a430", "Solve two equations")
def solve_alg(r):
    x, y = signed(r, 1, 7), signed(r, 1, 7)
    while x == y:
        y = signed(r, 1, 7)
    a, c = r.randint(1, 4), r.choice([-3, -2, -1, 1, 2, 3]); d, e = r.randint(1, 4), r.choice([-3, -2, -1, 1, 2, 3])
    while a * e - c * d == 0:
        d, e = r.randint(1, 4), r.choice([-3, -2, -1, 1, 2, 3])
    f = lambda p, q: lin(p, "x", 0) + (" + " if q > 0 else " – ") + lin(abs(q), "y", 0); k = _xy(x, y)
    return ask(f"Solve. Write the answer as (x, y). {nb(f'{f(a, c)} = {s(a * x + c * y)}')} and {nb(f'{f(d, e)} = {s(d * x + e * y)}')}", k["answer"], f"x = {s(x)}, y = {s(y)}", wrong={**k["wrong"], f"({s(x)}, {s(-y)})": "Wrong sign on y"})


@template("8.EE.C.8.c", "d77eb6", "Where two rules agree")
def agree(r):
    x = r.randint(2, 9); m, n = r.sample(range(1, 7), 2); m, n = max(m, n), min(m, n); c = r.randint(1, 9); d = c + (m - n) * x
    return ask(f"For what x do {nb(f'y = {lin(m, chr(120), c)}')} and {nb(f'y = {lin(n, chr(120), d)}')} give the same y?", x, f"{lin(m - n, 'x', 0)} = {d - c}", wrong={m * x + c: "Gave y", s(F(d + c, m - n)): "Added the numbers instead of subtracting", d - c: "Did not divide" if m - n > 1 else "Gave y"})


@template("8.EE.C.8.c", "c7120f", "Two unknown numbers")
def two_numbers(r):
    x, y = r.sample(range(3, 30), 2); x, y = max(x, y), min(x, y)
    if r.random() < .5:
        return ask(f"Two numbers add to {x + y}. One is {x - y} more than the other. What is the greater number?", x, f"({x + y} + {x - y}) ÷ 2", wrong={y: "Gave the smaller number", s(F(x + y, 2)): "Halved the total", 2 * y: "Took off the difference and did not halve"})
    return ask(f"Two numbers add to {x + y}. Twice the greater plus the other is {2 * x + y}. What is the greater number?", x, f"{2 * x + y} – {x + y}", wrong={y: "Gave the smaller number", s(F(2 * x + y, 3)): "Divided by 3"})


@template("8.EE.C.8.c", "237c92", "When two plans cost the same")
def same_cost(r):
    x = r.randint(3, 12); m, n = r.sample(range(2, 12), 2); m, n = max(m, n), min(m, n); c = r.randint(0, 10); d = c + (m - n) * x; t = r.choice([("Gym", "visit", "visits"), ("Pool", "swim", "swims"), ("Club", "class", "classes")])
    a = f"${c} to join and ${m} a {t[1]}" if c else f"${m} a {t[1]}"
    return ask(f"{t[0]} A costs {a}. {t[0]} B costs ${d} to join and ${n} a {t[1]}. For how many {t[2]} do they cost the same?", x, f"{d - c} ÷ {m - n}", wrong={m * x + c: "Gave the cost", d - c: "Did not divide" if m - n > 1 else "Gave the cost", s(F(d - c, m + n)): "Added the prices instead of subtracting"})


@template("8.EE.C.8.c", "158e02", "Two unknowns in a story")
def two_story(r):
    a, c = r.randint(4, 25), r.randint(4, 25)
    if r.random() < .5:
        p, q = r.choice([(8, 5), (10, 6), (7, 4), (12, 9), (6, 4)]); return ask(f"{a + c} tickets are sold for ${p * a + q * c}. Adults pay ${p} and children ${q}. How many adult tickets are sold?", a, f"({p * a + q * c} – {q} × {a + c}) ÷ {p - q}", wrong={c: "Gave the child tickets", s(F(a + c, 2)): "Took them as equal", s(F(p * a + q * c, p)): "Took every ticket as an adult one"})
    p, q = r.randint(2, 8), r.randint(2, 8); p = p if p != q else q + 1; return ask(f"2 pens and 1 notebook cost ${2 * p + q}. 1 pen and 1 notebook cost ${p + q}. How many dollars is a notebook?", q, f"A pen is {2 * p + q} – {p + q} = {p}", wrong={p: "Gave the price of a pen", s(F(2 * p + q, 3)): "Took the prices as equal", p + q: "Gave the price of both"})


# ---- Functions
@template("8.F.A.1", "f50b9f", "One output for each input")
def is_function(r):
    xs = sorted(r.sample(range(1, 10), 4)); ys = [r.randint(1, 20) for _ in xs]; i = r.choice([1, 2, 3]); old = xs[i]; xs[i] = xs[i - 1]; ys[i] = ys[i - 1] + r.randint(1, 6)
    o = list(zip(xs, ys)); k = r.randrange(2)
    if k:
        return ask("This is not a function. Which input has two outputs?", xs[i], f"{xs[i]} gives {ys[i - 1]} and {ys[i]}", wrong={y: "Gave an output" for y in (ys[i], ys[i - 1])} | {x: "That input has one output" for x in xs if x != xs[i]}, figure={"kind": "table", "rows": [["input", "output"]] + [list(x) for x in o]})
    f = lambda L: ", ".join(f"({x}, {y})" for x, y in L); a, c, d = r.sample(range(1, 9), 3)
    good = f([(a, 4), (c, 4), (d, 7)]); return choose(r, "Which set of (input, output) pairs is a function?", good, {f([(a, 4), (a, 5), (d, 7)]): f"The input {a} has two outputs", f([(c, 1), (d, 3), (c, 6)]): f"The input {c} has two outputs"}, "Two inputs may share an output, but not the other way round")


@template("8.F.A.1", "d37fc1", "Points on a function's graph")
def fn_point(r):
    m, c, x = r.randint(2, 6), signed(r, 1, 9), r.randint(2, 9); y = m * x + c
    if r.random() < .5:
        return ask(f"A function multiplies the input by {m} and {'adds' if c > 0 else 'subtracts'} {abs(c)}. Its graph goes through ({x}, __). What goes in the blank?", s(y), f"{m} × {x} {'+' if c > 0 else '–'} {abs(c)}", wrong={m * x: f"Left out the {abs(c)}", s(m * x - c): "Used the wrong sign", s(m * (x + c)): "Added before multiplying"})
    return ask(f"The output of a function is {s(y)} when the input is {x}. Write the point on its graph.", f"({x}, {s(y)})", "Input first, then output", wrong={f"({s(y)}, {x})": "Wrote the output first"})


@template("8.F.A.2", "74b65c", "Compare two functions")
def compare_fn(r):
    m, n = r.sample(range(2, 8), 2); c, d = r.randint(1, 9), r.randint(1, 9); k = r.randrange(2); rows = [["x", "y"]] + [[x, m * x + c] for x in (1, 2, 3, 4)]
    if k == 0:
        return ask(f"A is the table. B is {nb(f'y = {lin(n, chr(120), d)}')}. What is the greater slope?", max(m, n), f"A goes up {m}, B goes up {n}", wrong={min(m, n): "Gave the smaller slope", max(c, d): "Compared the starting values", m + c: "Gave the first y"}, figure={"kind": "table", "rows": rows})
    v = abs(c - d); return ask(f"A is the table. B is {nb(f'y = {lin(n, chr(120), d)}')}. When x is 0, how far apart are they?", v, f"{c} and {d}", wrong={abs(m + c - d): "Used the first row, where x is 1", abs(m - n): "Compared the slopes"}, figure={"kind": "table", "rows": rows})


def _lin_eq(r):
    a, c = r.randint(2, 9), r.randint(1, 9); return r.choice([f"y = {a}x + {c}", f"y = {a}x – {c}", f"y = {c} – x", f"y = x/{a}", f"y = –{a}x", f"x + y = {c}"])


def _non_eq(r):
    a, c = r.randint(2, 9), r.randint(1, 9); return r.choice([f"y = {up('x', 2)}", f"y = {up('x', 2)} + {c}", f"y = {a}/x", f"y = {up('x', 3)}", f"y = {up(a, 'x')}", f"y = {a}{up('x', 2)}"])


@template("8.F.A.3", "646a03", "Use y = mx + b")
def use_mxb(r):
    m, c = signed(r, 2, 8), signed(r, 1, 9); e = nb(f"y = {lin(m, 'x', c)}"); k = r.randrange(3)
    if k == 0:
        return ask(f"{e}. How much does y change when x goes up by 1?", s(m), "The slope", accept=[f"+{m}"] if m > 0 else [], wrong={s(c): "Gave the starting value", s(m + c): "Gave y when x is 1"})
    if k == 1:
        d = r.randint(2, 6); return ask(f"{e}. How much does y change when x goes up by {d}?", s(m * d), f"{d} × {b(m)}", accept=[f"+{m * d}"] if m > 0 else [], wrong={s(m): "Found the change for 1", s(m * d + c): f"Gave y when x is {d}"})
    return ask(f"{e}. Where does its graph cross the y-axis? Write the point.", f"(0, {s(c)})", "x is 0 there", wrong={f"({s(c)}, 0)": "Wrote y first", f"(0, {s(m)})": "Gave the slope"})


@template("8.F.A.3", "19cec1", "Points on a straight line")
def straight(r):
    m, c = r.choice([-2, -1, 1, 2, 3]), signed(r, 1, 6); x = [r.randint(-2, 1)]; x += [x[0] + 1, x[0] + 2]; y = [m * t + c for t in x]; z = r.randint(4, 8)
    return ask(f"The graph of a function is a line through {pt(x[0], y[0])} and {pt(x[1], y[1])}. What is y when x is {z}?", s(m * z + c), f"y = {lin(m, 'x', c)}", wrong={s(m * z): "Left out the starting value", s(y[1] + m): "Went only one step", s(-m * z + c): "Wrong sign on the slope"})


@template("8.F.A.3", "469afc", "Linear or not")
def linear_or(r):
    k = r.choice([1, 2]); g = set(); n = set()
    while len(g) < k:
        g.add(_lin_eq(r))
    while len(n) < 4 - k:
        n.add(_non_eq(r))
    return which(r, "Which are linear?", sorted(g), sorted(n), "y changes by the same amount each time", "Those curve: y does not change by the same amount each time")


# Starting value and rate of change, with and without a story.
def _tab(m, c, xs, names):
    return {"kind": "table", "rows": [list(names)] + [[x, s(m * x + c)] for x in xs]}


def _rate_table(r, story):
    m = r.randint(2, 12) if story else signed(r, 2, 9); c = r.randint(5, 40) if story else signed(r, 1, 12); d = r.choice([1, 2, 2, 3]); x0 = r.randint(1, 3); xs = [x0 + d * i for i in range(4)]; return m, c, d, xs


STORY = [("weeks", "savings ($)", "dollars", "week"), ("hours", "cost ($)", "dollars", "hour"), ("minutes", "water (L)", "liters", "minute"), ("miles", "fare ($)", "dollars", "mile")]


@template("8.F.B.4", "e1ce98", "Slope from a table or graph")
def slope_math(r):
    if r.random() < .5:
        m, c, g, fig = _mc(r); return ask("What is the slope of this line?", s(m), "Up over across", accept=[d_(m)], wrong=_slope_wrong(m, c), figure=fig)
    m, c, d, xs = _rate_table(r, False); return ask("How much does y change for each 1 that x goes up?", s(m), f"{s(m * d)} ÷ {d}", accept=[f"+{m}"] if m > 0 else [], wrong={s(m * d): "Did not divide by the change in x", s(-m): "Wrong sign", s(F(d, m * d)): "Divided x by y"}, figure=_tab(m, c, xs, ("x", "y")))


@template("8.F.B.4", "5f3a92", "Starting value from a table or graph")
def start_math(r):
    if r.random() < .4:
        m, c, g, fig = _mc(r); return ask("What is y when x is 0?", s(c), "Where the line crosses the y-axis", wrong={s(-c / m): "Gave where it crosses the x-axis", s(m): "Gave the slope"}, figure=fig)
    m, c, d, xs = _rate_table(r, False); return ask("The table is linear. What is y when x is 0?", s(c), f"Go back {qty(xs[0], 'steps')} of {s(m)}", wrong={s(m * xs[0] + c): "Gave the first y in the table", s(m * xs[0] + c - m * d): "Went back one row, not to x = 0", s(m): "Gave the slope"}, figure=_tab(m, c, xs, ("x", "y")))


@template("8.F.B.4", "c6f074", "Rate from a table in a story")
def slope_story(r):
    m, c, d, xs = _rate_table(r, True); n = r.choice(STORY); return ask(f"How many {n[2]} more for each {n[3]}?", m, f"{m * d} ÷ {d}", wrong={m * d: f"Did not divide by the change in {n[0]}", m * xs[0] + c: "Gave the first value", s(F(m * xs[0] + c, xs[0])): "Divided the first row"}, figure=_tab(m, c, xs, n[:2]))


@template("8.F.B.4", "443d08", "Starting amount from a table in a story")
def start_story(r):
    m, c, d, xs = _rate_table(r, True); n = r.choice(STORY); return ask(f"The change is steady. How many {n[2]} at 0 {n[0]}?", c, f"Go back {qty(xs[0], 'steps')} of {m}", wrong={m * xs[0] + c: "Gave the first value in the table", m: "Gave the rate", m * xs[0] + c - m * d: "Went back one row, not to 0"}, figure=_tab(m, c, xs, n[:2]))


@template("8.F.B.4", "1944c5", "Slope from two points")
def slope_words(r):
    m = r.choice([F(x) for x in (-3, -2, 2, 3, 4)] + [F(1, 2), F(-1, 2), F(2, 3), F(3, 4), F(-3, 2)]); x, d = signed(r, 0, 5), m.denominator * r.choice([1, 2]); y = signed(r, 1, 8); X, Y = x + d, int(y + m * d)
    return ask(f"What is the slope of the line through {pt(x, y)} and {pt(X, Y)}?", s(m), f"{s(Y - y)} ÷ {d}", accept=[d_(m)] if m.denominator in (1, 2, 4) else [], wrong=_slope_wrong(m))


@template("8.F.B.4", "411f2a", "Starting value from a slope and a point")
def start_words(r):
    m, x = signed(r, 2, 6), r.randint(1, 6); c = signed(r, 1, 12); return ask(f"A line has a slope of {s(m)} and goes through {pt(x, m * x + c)}. What is y when x is 0?", s(c), f"{s(m * x + c)} – {b(m * x)}", wrong={s(2 * m * x + c): "Added instead of subtracting", s(m * x + c): "Gave the y of the point", s(c + m * x - m): "Went back one step only" if x > 1 else "Wrong step"})


@template("8.F.B.4", "dd4d95", "Rate from two amounts in a story")
def rate_words(r):
    m, d, x, c = r.randint(2, 15), r.randint(2, 6), r.randint(1, 5), r.randint(5, 40); X = x + d
    t = r.choice([f"After {x} {'week' if x == 1 else 'weeks'} {r.choice(KIDS)} has ${m * x + c}. After {X} weeks it is ${m * X + c}. How many dollars are saved each week?", f"{an(x).capitalize()}-mile taxi ride costs ${m * x + c}. {an(X).capitalize()}-mile ride costs ${m * X + c}. How many dollars is each extra mile?", f"A plant is {m * x + c} cm tall after {x} {'month' if x == 1 else 'months'} and {m * X + c} cm after {X}. How many cm does it grow a month?"])
    return ask(t, m, f"({m * X + c} – {m * x + c}) ÷ {d}", wrong={m * d: "Did not divide by the change", s(F(m * X + c, X)): "Divided the last amount", s(F(m * x + c, x)): "Divided the first amount"})


@template("8.F.B.4", "c8e759", "Starting amount from a rate in a story")
def start_rate(r):
    m, x, c = r.randint(3, 15), r.randint(3, 9), r.randint(5, 40); who = r.choice(KIDS)
    t = r.choice([f"{who} saves ${m} a week. After {x} weeks {who} has ${m * x + c}. How many dollars did {who} start with?", f"A plumber charges ${m * 5} an hour plus a fee. {x} hours cost ${m * 5 * x + c}. How many dollars is the fee?", f"A plant grows {m} cm a month. After {x} months it is {m * x + c} cm tall. How tall was it at the start, in cm?"]); M = m * 5 if "plumber" in t else m
    return ask(t, c, f"{M * x + c} – {M * x}", wrong={M * x: "Gave the part that was added", M * x + c - M: "Took away only one", 2 * M * x + c: "Added instead of subtracting"})


def _model(r):
    m, c = r.randint(2, 15), r.randint(5, 60); return r.choice([(f"A gym charges {{}}. The cost in dollars for v visits is {nb(f'c = {m}v + {c}')}.", m, c, "the cost of each visit", "the cost to join"), (f"The height of a plant in cm after w weeks is {nb(f'h = {m}w + {c}')}.", m, c, "how many cm it grows a week", "its height at the start"), (f"The liters in a tank after t minutes are {nb(f'w = {m}t + {c}')}.", m, c, "how many liters go in a minute", "the liters at the start"), (f"A taxi ride of n miles costs {nb(f'c = {m}n + {c}')} dollars.", m, c, "the cost of each mile", "the cost before any miles")])


def _meaning(r, slope):
    t, m, c, a, d = _model(r); t = t.replace("A gym charges {}. The", "The"); v = m if slope else c
    while m == c:
        c += 1
    right, other = (a, d) if slope else (d, a)
    return choose(r, f"{t} What does {v} mean?", right, {other: "Mixed up the rate and the starting amount", "the total": "That is the other letter"}, "")


@template("8.F.B.4", "b2a943", "What the rate means")
def mean_rate(r):
    return _meaning(r, True)


@template("8.F.B.4", "6c340f", "What the starting value means")
def mean_start(r):
    return _meaning(r, False)


@template("8.F.B.4", "dab9e9", "Write a linear rule")
def write_rule(r):
    m, c = r.randint(2, 15), r.randint(5, 60); t, y, x, up_ = r.choice([(f"A bike costs ${c} to rent and ${m} an hour.", "c", "h", 1), (f"A tank has {c + 10 * m} liters and loses {m} liters a minute.", "w", "t", -1), (f"A plant is {c} cm tall and grows {m} cm a week.", "h", "w", 1)]); c = c if up_ > 0 else c + 10 * m
    what = {"c": f"c is the cost for h hours", "w": "w is the liters left after t minutes", "h": "h is the height after w weeks"}[y]; e = f"{c} + {m}{x}" if up_ > 0 else f"{c} – {m}{x}"
    return ask(f"{t} {what}. Write an equation that starts {nb(f'{y} =')}", f"{y} = {e}", "Start, then change", accept=[e, f"{y} = {m}{x} + {c}" if up_ > 0 else f"{y} = –{m}{x} + {c}"], wrong={f"{y} = {m} + {c}{x}": "Swapped the two numbers", f"{y} = {c} {'–' if up_ > 0 else '+'} {m}{x}": "Wrong sign", f"{y} = {c + m}{x}": "Joined the two numbers"})


@template("8.F.B.5", "13cc40", "Read the story of a graph")
def graph_story(r):
    a, p, d = r.randint(1, 3), r.randint(1, 3), r.randint(1, 2); h = r.choice([4, 6]); T = a + p + d; fig = {"kind": "graph", "x": [0, 8], "y": [0, 8], "names": ["h", "d"], "curves": [f"{h}/{a}*x if x < {a} else {h} if x < {a + p} else {h} - {h}/{d}*(x - {a + p}) if x <= {T} else 1/0"]}
    k = r.randrange(3)
    if k == 0:
        return ask("d is miles from home after h hours. For how many hours is the bike stopped?", p, "Where the graph is flat", wrong={a: "Gave the time going away", a + p: "Gave when it starts back", d: "Gave the time coming back"}, figure=fig)
    if k == 1:
        return ask("d is miles from home after h hours. After how many hours is the bike home again?", T, "Where the graph comes back to 0", wrong={a + p: "Gave when it starts back", h: "Gave the distance", d: "Gave the time coming back"}, figure=fig)
    return ask("d is miles from home after h hours. How many miles does the bike go in all?", 2 * h, f"{h} out and {h} back", wrong={h: "Counted only the way out", 0: "Gave how far from home it ends", T: "Gave the time"}, figure=fig)


# ---- Moving shapes
@template("8.G.A.1.a", "715f7b", "Lengths after a move")
def keep_len(r):
    x, y = signed(r, 1, 5), signed(r, 1, 5); L = r.randint(3, 9); h = r.random() < .5; q = (x + L, y) if h else (x, y + L); dx, dy = r.randint(2, 6), r.randint(2, 6)
    return ask(f"A segment from {pt(x, y)} to {pt(*q)} is turned 90° and then moved {dx} right and {dy} up. How long is it now?", L, "Turning and moving do not change lengths", wrong={L + dx: "Added the move", L + dx + dy: "Added the moves", L + dy: "Added the move"})


@template("8.G.A.1.b", "2d077e", "Angles after a move")
def keep_angle(r):
    a = r.choice([x for x in range(25, 160) if x != 90]); t = r.choice([90, 180]); m = r.choice(["flipped over", "reflected"]); return ask(f"An angle of {a}° is {m}, then turned {t}°. How many degrees is it now?", a, "Flipping and turning do not change angles", accept=[f"{a}°"], wrong={a + t: "Added the turn", abs(t - a): "Took it from the turn", 180 - a: "Thought a flip changes the angle"})


@template("8.G.A.1.c", "d3571b", "Parallel sides after a move")
def keep_parallel(r):
    d, t = r.randint(3, 12), r.choice([40, 60, 90, 120]); u = r.randint(2, 9)
    if r.random() < .5:
        return ask(f"Two parallel sides of a shape are {d} cm apart. The shape is turned {t}° and moved {u} cm. How many cm apart are the two sides now?", d, "They stay parallel and the same distance apart", wrong={d + u: "Added the move", 0: "Thought they meet after the turn"})
    return ask(f"Two sides of a shape are parallel. The shape is turned {t}°. How many degrees is the angle between them now?", 0, "They are still parallel", accept=["0°"], wrong={t: "Gave the turn", 180 - t: "Took the turn from 180°", 90: "Thought they become perpendicular"})


TRI = [[(1, 1), (4, 1), (1, 3)], [(2, 1), (5, 1), (5, 3)], [(1, 2), (3, 2), (3, 6)], [(2, 1), (6, 2), (3, 4)]]


@template("8.G.A.2", "07f4ca", "Which move was it")
def which_move(r):
    p = r.choice(TRI); M = {"reflect across the x-axis": ("reflect", "x"), "reflect across the y-axis": ("reflect", "y"), "turn 180° about the origin": ("rotate", 180), "move 6 left": ("translate", -6, 0), "move 5 down": ("translate", 0, -5)}; w, *o = r.sample(list(M), 3); q = pictures.move(p, M[w]); f = lambda L: ", ".join(pt(*map(int, x)) for x in L)
    return choose(r, f"Triangle {f(p)} goes to {f(q)}. How?", w, {x: "That gives other corners" for x in o}, "")


@template("8.G.A.2", "f56c2e", "Moved shapes keep their size")
def congruent(r):
    a, p = r.randint(20, 60), r.randint(18, 40); x, y = r.sample(["turned", "flipped", "moved"], 2); w = r.random() < .5
    return ask(f"Shape A has an area of {a} cm² and is {p} cm around. Shape B is shape A {x} and then {y}. How many {'square cm is the area' if w else 'cm is the perimeter'} of B?", a if w else p, "B is the same size and shape as A", wrong={p if w else a: "Gave the other measurement", 2 * (a if w else p): "Doubled it for two moves"})


def _corner(r, steps, text, work, extra=None, pos=True):
    x, y = (r.randint(1, 7), r.randint(1, 7)) if pos else (signed(r, 1, 7), signed(r, 1, 7))
    while x == y or x == -y:
        y = signed(r, 1, 7)
    v = [int(k) if k == int(k) else k for k in map(F, pictures.move([(x, y)], *steps)[0])]; w = {pt(x, y): "Did not move it"}
    for k, q in (extra(x, y) if extra else {}).items():
        w[pt(*q)] = k
    return ask(f"A shape has a corner at {pt(x, y)}. {text} Where does that corner go?", pt(*v), work, wrong=w)


def _shift(r, h, v):
    dx, dy = (signed(r, 2, 8) if h else 0), (signed(r, 2, 8) if v else 0); t = " and ".join(([f"{abs(dx)} {'right' if dx > 0 else 'left'}"] if h else []) + ([f"{abs(dy)} {'up' if dy > 0 else 'down'}"] if v else []))
    return _corner(r, [("translate", dx, dy)], f"The shape moves {t}.", "Left and right change x. Up and down change y", lambda x, y: {"Moved the wrong way": (x - dx, y - dy), "Mixed up x and y": (x + dy, y + dx)}, False)


@template("8.G.A.3", "c01f36", "Move left or right")
def shift_h(r):
    return _shift(r, True, False)


@template("8.G.A.3", "c78dca", "Move up or down")
def shift_v(r):
    return _shift(r, False, True)


@template("8.G.A.3", "0efc27", "Move both ways")
def shift_both(r):
    return _shift(r, True, True)


@template("8.G.A.3", "5816f6", "Read a move as a rule")
def shift_rule(r):
    a, c = signed(r, 2, 8), signed(r, 2, 8); x, y = signed(r, 1, 7), signed(r, 1, 7); e = nb(f"({lin(1, 'x', a)}, {lin(1, 'y', c)})")
    if r.random() < .5:
        return ask(f"A move takes (x, y) to {e}. Where does it take {pt(x, y)}?", pt(x + a, y + c), f"Add {s(a)} to x and {s(c)} to y", wrong={pt(x - a, y - c): "Moved the wrong way", pt(x + c, y + a): "Mixed up x and y"})
    return ask(f"A move takes (x, y) to {e}. It takes a point to {pt(x + a, y + c)}. Where was the point before?", pt(x, y), "Go back the other way", wrong={pt(x + 2 * a, y + 2 * c): "Moved it again instead of back", pt(x + a - c, y + c - a): "Mixed up x and y"})


def _flip(r, ax):
    return _corner(r, [("reflect", ax)], f"The shape is reflected across the {ax}-axis.", f"The {'y' if ax == 'x' else 'x'}-coordinate changes sign", lambda x, y: {"Reflected across the other axis": (-x, y) if ax == "x" else (x, -y), "Changed both signs": (-x, -y), "Swapped the coordinates": (y, x)}, False)


@template("8.G.A.3", "0af11e", "Reflect across the x-axis")
def flip_x(r):
    return _flip(r, "x")


@template("8.G.A.3", "44df92", "Reflect across the y-axis")
def flip_y(r):
    return _flip(r, "y")


@template("8.G.A.3", "9483c9", "Which axis was it")
def flip_axis(r):
    x, y = signed(r, 1, 8), signed(r, 1, 8)
    while abs(x) == abs(y):
        y = signed(r, 1, 8)
    k = r.randrange(3); L = [("the x-axis", (x, -y)), ("the y-axis", (-x, y)), ("the x-axis, then the y-axis", (-x, -y))]; v, q = L[k]
    return choose(r, f"{pt(x, y)} goes to {pt(*q)}. What was it reflected across?", v, {t: "That changes the other sign" if k < 2 else "That changes only one sign" for t, _ in L if t != v}, "")


@template("8.G.A.3", "682761", "Reflect across a line like x = 3")
def flip_line(r):
    ax, n = r.choice("xy"), signed(r, 1, 4); return _corner(r, [("reflect", (ax, n))], f"The shape is reflected across the line {nb(f'{ax} = {s(n)}')}.", "Go to the line, then the same distance past it", lambda x, y: {"Reflected across an axis": (-x, y) if ax == "x" else (x, -y), "Stopped at the line": (n, y) if ax == "x" else (x, n), "Reflected the other way": (x, 2 * n - y) if ax == "x" else (2 * n - x, y)}, False)


@template("8.G.A.3", "402e7e", "Reflect across y = x")
def flip_diag(r):
    return _corner(r, [("reflect", "y=x")], f"The shape is reflected across the line {nb('y = x')}.", "x and y change places", lambda x, y: {"Changed both signs": (-x, -y), "Swapped them and changed the signs": (-y, -x), "Reflected across the x-axis": (x, -y)}, False)


@template("8.G.A.3", "61d837", "Turn about the origin")
def turn(r):
    a = r.choice([90, 180, 270]); cw = r.random() < .5; deg = 360 - a if cw else a; say = f"{a}° {'clockwise' if cw else 'counterclockwise'}"
    return _corner(r, [("rotate", deg)], f"The shape is turned {say} about the origin.", "x and y change places at 90°" if a != 180 else "Both signs change. Clockwise and counterclockwise end at the same point", lambda x, y: {"Turned the other way" if a != 180 else "Turned 90°, not 180°": tuple(pictures.move([(x, y)], ("rotate", 360 - deg if a != 180 else 90))[0]), "Turned the wrong amount" if a != 180 else "Changed only the sign of x": (-x, -y) if a != 180 else (-x, y), "Swapped x and y but not the sign": (y, x), **({"Changed only the sign of y": (x, -y)} if a == 180 else {})}, False)


@template("8.G.A.3", "b12819", "Turn about another point")
def turn_about(r):
    h, k = r.randint(1, 4), r.randint(1, 4); d = r.randint(2, 6); p = (h + d, k); a = r.choice([90, 180, 270]); q = {90: (h, k + d), 180: (h - d, k), 270: (h, k - d)}[a]
    return ask(f"{pt(*p)} is turned {a}° counterclockwise about {pt(h, k)}. Where does it go?", pt(*q), f"It stays {d} from {pt(h, k)}", wrong={pt(*pictures.move([p], ("rotate", a))[0]): "Turned about the origin", pt(*{90: (h, k - d), 180: (h, k + d), 270: (h, k + d)}[a]): "Turned the wrong way or amount"})


@template("8.G.A.3", "4815a9", "Turns that are not a right angle")
def turn_odd(r):
    if r.random() < .5:
        d = r.randint(2, 9); a = r.choice([30, 40, 60, 25, 45]); p, v = ((d, 0), (0, d)); return ask(f"{pt(*p)} is turned {a}° counterclockwise about the origin, then {90 - a}° more. Where does it go?", pt(*v), f"{a}° and {90 - a}° make 90°", wrong={pt(0, -d): "Turned clockwise", pt(-d, 0): "Turned 180°", pt(d, d): "Moved it instead of turning it"})
    n, name = r.choice([(3, "triangle"), (5, "pentagon"), (6, "hexagon"), (8, "octagon"), (10, "decagon")]); return ask(f"A regular {name} is turned about its center. What is the smallest turn, in degrees, that makes it look the same?", 360 // n, f"360 ÷ {n}", accept=[f"{360 // n}°"], wrong={180 // n if 180 % n == 0 else 180: "Used 180°, not 360°", 360: "Gave a full turn", 180 - 360 // n: "Gave the angle at a corner"})


def _mult(r):
    return r.choice([F(2), F(3), F(4), F(1, 2), F(1, 3), F(3, 2)])


def times(k, word):
    """"3 times as far", but "1/2 as far"."""
    return f"{mixed(k)} {'times ' if k > 1 else ''}as {word}"


@template("8.G.A.3", "b6e6ec", "Enlarge from the origin")
def dilate0(r):
    k = _mult(r); x, y = 6 * r.randint(-2, 2) or 6, 6 * r.randint(1, 2); x, y = (x, y) if k < 1 or k.denominator > 1 else (signed(r, 1, 6), signed(r, 1, 6)); w = {pt(*[int(t + k) if (t + k) == int(t + k) else t for t in (x, y)]): "Added the scale factor"} if k.denominator == 1 else {}
    v = [int(x * k), int(y * k)]; return ask(f"A dilation makes every point {times(k, 'far')} from the origin. Where does {pt(x, y)} go?", pt(*v), f"Multiply both by {mixed(k)}", wrong={**w, pt(v[0], y): "Multiplied only x", pt(x, v[1]): "Multiplied only y"})


@template("8.G.A.3", "c169f8", "Enlarge from another point")
def dilate_pt(r):
    h, k = r.randint(1, 4), r.randint(1, 4); dx, dy = r.sample(range(1, 5), 2); m = r.choice([2, 3]); p = (h + dx, k + dy); return ask(f"A dilation makes every point {m} times as far from {pt(h, k)}. Where does {pt(*p)} go?", pt(h + m * dx, k + m * dy), f"It is {dx} right and {dy} up from {pt(h, k)}. Multiply those by {m}", wrong={pt(m * p[0], m * p[1]): "Dilated from the origin", pt(m * dx, m * dy): f"Did not start from {pt(h, k)}", pt(p[0] + m, p[1] + m): "Added the scale factor"})


@template("8.G.A.3", "e8c6b8", "Which changes the size")
def dilate_size(r):
    k, L = r.choice([F(2), F(3), F(1, 2), F(5, 2)]), 2 * r.randint(2, 9); t = r.randint(2, 9)
    return ask(f"A side is {L} cm long. The shape is turned 90°, dilated (resized) by a scale factor of {mixed(k)} and moved {t} cm. How many cm is that side now?", mixed(L * k), f"{L} × {mixed(k)}. Only the dilation changes it", wrong={L: "Left out the dilation", mixed(L * k + t): "Added the move", mixed(L + k): "Added the scale factor"})


def _two(r, steps, text):
    """Two moves, one after the other; doing them in the other order, or stopping early, are the slips."""
    x, y = signed(r, 1, 6), signed(r, 1, 6)
    while abs(x) == abs(y):
        y = signed(r, 1, 6)
    f = lambda *st: pt(*map(int, pictures.move([(x, y)], *st)[0])); return ask(f"A shape has a corner at {pt(x, y)}. {text} Where does that corner go?", f(*steps), f"{f(steps[0])} after the first", wrong={f(steps[0]): "Stopped after the first move", f(*steps[::-1]): "Did the moves in the other order", f(steps[1]): "Left out the first move"})


def _tr(r):
    a, c = signed(r, 2, 6), signed(r, 2, 6); return ("translate", a, c), f"{abs(a)} {'right' if a > 0 else 'left'} and {abs(c)} {'up' if c > 0 else 'down'}"


@template("8.G.A.3", "128d2c", "Reflect, then move")
def flip_shift(r):
    ax = r.choice("xy"); t, say = _tr(r); return _two(r, [("reflect", ax), t], f"It is reflected across the {ax}-axis, then moved {say}.")


@template("8.G.A.3", "2d10f5", "Move, then reflect")
def shift_flip(r):
    ax = r.choice("xy"); t, say = _tr(r); return _two(r, [t, ("reflect", ax)], f"It is moved {say}, then reflected across the {ax}-axis.")


@template("8.G.A.3", "dd9fa6", "Turn and reflect")
def turn_flip(r):
    ax = r.choice("xy"); a = r.choice([90, 180]); A, B = (("rotate", a), f"turned {a}°{' counterclockwise' if a == 90 else ''} about the origin"), (("reflect", ax), f"reflected across the {ax}-axis"); L = [A, B]; r.shuffle(L); return _two(r, [L[0][0], L[1][0]], f"It is {L[0][1]}, then {L[1][1]}.")


@template("8.G.A.3", "4c98d1", "Enlarge and move")
def dilate_shift(r):
    k = r.choice([2, 3]); t, say = _tr(r); L = [(("dilate", k), f"dilated to be {k} times as far from the origin"), (t, f"moved {say}")]; r.shuffle(L); return _two(r, [L[0][0], L[1][0]], f"It is {L[0][1]}, then {L[1][1]}.")


@template("8.G.A.4", "655932", "Find the scale factor")
def scale_factor(r):
    k = r.choice([F(2), F(3), F(1, 2), F(3, 2), F(5, 2), F(2, 3)]); L = 6 * r.randint(1, 3); t = r.choice(["turned", "flipped"]); return ask(f"A shape is {t} and then dilated (resized). A side of {L} cm becomes {mixed(L * k)} cm. What is the scale factor?", mixed(k), f"{mixed(L * k)} ÷ {L}", accept=[d_(k)] if k.denominator in (1, 2) else [], wrong={mixed(1 / k): "Divided the wrong way round", mixed(abs(L * k - L)): "Subtracted instead of dividing"})


@template("8.G.A.4", "92a7fb", "Sides and angles of similar shapes")
def similar(r):
    a, c, m = r.randint(3, 6), r.randint(3, 6), r.choice([2, 3, F(3, 2)]); c = c + 1 if c == a else c; a, c = (2 * a, 2 * c) if m == F(3, 2) else (a, c); h = max(3, min(a, c) - 1)
    if r.random() < .4:
        g = r.randint(25, 80); return ask(f"A shape with a {g}° angle is dilated (resized) by a scale factor of {mixed(F(m))} and turned. How many degrees is that angle now?", g, "Dilating changes lengths, not angles", accept=[f"{g}°"], wrong={mixed(g * F(m)): "Multiplied the angle", mixed(g + F(m)): "Added the scale factor"})
    pts = [(0, 0), (a, 0), (a * .35, h)]; v = int(c * m) if c * m == int(c * m) else c * m
    L = [(0, 0), (a, 0), (0, c)]; fig = pictures.similar_pair(L, float(m) if float(m) < 1.8 else 1.7, [a, None, c], [int(a * m), None, "x"], note=None)
    return ask("The triangles are similar. What is x?", mixed(F(c * m)), f"{mixed(F(m))} times {c}", wrong={mixed(F(c + a * m - a)): "Added the same amount to both", mixed(F(c) / m): "Divided instead of multiplying"}, figure={**fig, "note": "not drawn to scale"} if float(m) > 1.8 else fig)


@template("8.G.A.5", "2b003d", "Angles with parallel lines")
def parallel_angle(r):
    a = r.choice([x for x in range(50, 131) if abs(x - 90) > 9]); p = r.randrange(8); q = r.choice([x for x in range(8) if x // 4 != p // 4]); f = lambda k: a if k % 2 == 0 else 180 - a; fig = pictures.parallels(a, {p: f"{f(p)}°", q: "x"}); v = f(q)
    return ask("The two lines are parallel. How many degrees is x?", v, "Matching angles are equal. Angles on a straight line add to 180°", accept=[f"{v}°"], wrong={180 - v: "Mixed up equal angles and angles that add to 180°", abs(90 - v): "Used 90°"}, figure=fig)


@template("8.G.A.5", "b93255", "Angles of a triangle")
def tri_angle(r):
    a, c = r.randint(35, 75), r.randint(35, 75); t = 180 - a - c
    if r.random() < .5:
        return ask(f"Two angles inside a triangle are {a}° and {c}°. One side is made longer past the third corner. How many degrees is the angle outside the triangle there?", a + c, f"180 – {t}", accept=[f"{a + c}°"], wrong={t: "Gave the angle inside", 180 - a: "Used only one angle", 360 - a - c: "Used 360°"})
    k = r.randint(2, 4); x = r.choice([n for n in range(15, 45) if (180 - (1 + k) * n) > 15]); w = 180 - (1 + k) * x; return ask(f"The angles of a triangle are x°, {k}x° and {w}°. What is x?", x, f"{k + 1}x = {180 - w}", wrong={k * x: "Gave the other angle", mixed(F(180, k + 1)): f"Left out the {w}°", mixed(F(180 - w, k)): f"Divided by {k}, not {k + 1}"})


@template("8.G.A.5", "6f4e50", "Triangles with the same angles")
def aa(r):
    a, c = r.sample(range(30, 80, 5), 2); t = 180 - a - c
    while t in (a, c) or t < 25:
        a, c = r.sample(range(30, 80, 5), 2); t = 180 - a - c
    g = r.sample([f"{a}° and {t}°", f"{c}° and {t}°"], r.choice([1, 2])); bad = [f"{a}° and {c + 10}°", f"{a + 5}° and {c + 5}°", f"{t}° and {t}°"]; return which(r, f"A triangle has angles of {a}° and {c}°. Which triangles are similar to it?", g, bad[:4 - len(g)], f"The third angle is {t}°", "Did not find the third angle")


@template("8.G.A.5", "b4b423", "Parallel lines and triangles")
def angles_both(r):
    a, c = r.sample(range(40, 61), 2); t = 180 - a - c; x = 6 * math.tan(math.radians(c)) / (math.tan(math.radians(a)) + math.tan(math.radians(c))); h = x * math.tan(math.radians(a)); tri = [(0, 0), (6, 0), (x, h)]
    e = [{"seg": [(x - 3, h), (x + 3, h)], "arrow": 2}, {"arc": [(x, h), 180, 180 + a], "label": "x", "r": 9}]; fig = pictures.polygon(tri, angles=[f"{a}°", f"{c}°", None], extra=e, note="The top line is parallel to the base.")
    return ask("How many degrees is x?", a, "It matches the angle at the bottom left", accept=[f"{a}°"], wrong={c: "Matched the wrong angle", t: "Gave the top angle of the triangle", 180 - a: "Took it from 180°"}, figure=fig)


# ---- Right triangles
TRIP = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (7, 24, 25), (12, 16, 20), (20, 21, 29), (10, 24, 26), (15, 20, 25)]


@template("8.G.B.6", "09bd90", "Is it a right triangle")
def is_right(r):
    g = r.sample(TRIP, r.choice([1, 2])); bad = set()
    while len(bad) < 4 - len(g):
        a, c, e = r.choice(TRIP); t = r.choice([(a, c, e + 1), (a + 1, c, e), (a, c + 1, e)]); t = tuple(sorted(t))
        if t[0] ** 2 + t[1] ** 2 != t[2] ** 2 and t[0] + t[1] > t[2]:
            bad.add(t)
    f = lambda t: ", ".join(map(str, t)); return which(r, "Which sides make a right triangle?", [f(x) for x in g], [f(x) for x in sorted(bad)], "The squares of the two short sides add to the square of the longest", "Their squares do not add up")


def _pyth(a, c, e, leg):
    """(answer, working, wrong answers) for the long side, or for side c."""
    if leg:
        return c, f"√({e * e} – {a * a})", {e - a: "Subtracted the sides", c * c: "Did not take the square root", round((e * e + a * a) ** .5, 1): "Added the squares instead of subtracting"}
    return e, f"√({a * a} + {c * c})", {a + c: "Added the sides", e * e: "Did not take the square root", mixed(F(a * a + c * c, 2)): "Halved instead of taking the root"}


@template("8.G.B.7", "cac68b", "Find a side of a right triangle")
def pyth(r):
    if r.random() < .25:
        l, w, h, d = r.choice([(2, 3, 6, 7), (1, 4, 8, 9), (4, 4, 7, 9), (2, 6, 9, 11), (6, 6, 7, 11), (3, 4, 12, 13), (2, 10, 11, 15), (8, 9, 12, 17)]); return ask(f"A box is {l} by {w} by {h} cm. How many cm is it from one corner to the opposite corner, through the middle?", d, f"√({l * l} + {w * w} + {h * h})", wrong={l + w + h: "Added the edges", d * d: "Did not take the square root", round((l * l + w * w) ** .5, 1): "Found the diagonal of the bottom only"})
    a, c, e = r.choice([t for t in TRIP if t[1] / t[0] < 3.6]); leg = r.random() < .5; u = r.choice(["cm", "m", "in"]); v, work, w = _pyth(a, c, e, leg)
    return ask(f"How many {UNIT[u]} is x?", v, work, wrong=w, figure=pictures.right_triangle(c, a, ("x" if leg else f"{c} {u}", f"{a} {u}", f"{e} {u}" if leg else "x")))


@template("8.G.B.7", "b92239", "Right triangles in a story")
def pyth_story(r):
    a, c, e = r.choice(TRIP); who = r.choice(KIDS); k = r.randrange(4)
    if k == 0:
        v, work, w = _pyth(a, c, e, True); return ask(f"A {e}-foot ladder leans on a wall. Its foot is {a} feet from the wall. How many feet up the wall does it reach?", v, work, wrong=w)
    v, work, w = _pyth(a, c, e, False); t = [f"{who} walks {a} blocks east and {c} blocks north. How many blocks is it in a straight line back to the start?", f"A TV screen is {c} inches wide and {a} inches tall. How many inches is it from corner to corner?", f"A rope is stretched tight from the top of {an(c)}-foot pole to the ground, {a} feet away from the bottom of the pole. How many feet long is the rope?"][k - 1]; return ask(t, v, work, wrong=w)


@template("8.G.B.8", "9a8231", "Distance between two points")
def dist(r):
    a, c, e = r.choice([t for t in TRIP if t[1] <= 16]); a, c = r.choice([(a, c), (c, a)]); x, y = signed(r, 1, 6), signed(r, 1, 6); q = (x + r.choice([-1, 1]) * a, y + r.choice([-1, 1]) * c); _, work, w = _pyth(a, c, e, False)
    return ask(f"How far is it from {pt(x, y)} to {pt(*q)}?", e, f"{a} across and {c} up: {work}", wrong=w)


@template("8.G.B.8", "de09df", "Distance on a map")
def dist_map(r):
    a, c, e = r.choice([(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10)]); x, y = r.randint(0, 10 - a), r.randint(0, 10 - c); k = r.choice([1, 2, 5]); n = ["P", "Q"]; r.shuffle(n); p, q = ((x, y), (x + a, y + c)) if r.random() < .5 else ((x, y + c), (x + a, y)); _, work, w = _pyth(a, c, e, False)
    return ask(f"Each square is {k} {'mile' if k == 1 else 'miles'} wide. How many miles is it from P to Q in a straight line?", e * k, f"{a} across and {c} up: {e} squares", wrong={(a + c) * k: "Went along the grid lines", **({e: "Counted squares, not miles"} if k > 1 else {e * e: "Did not take the square root"})}, figure={"kind": "graph", "x": [0, 10], "y": [0, 10], "square": True, "blank": True, "points": {n[0]: list(p), n[1]: list(q)}})


def _vol(r, kind, story, radius=False):
    """Volume of a cylinder, cone or sphere, using 3.14."""
    R, h = r.randint(2, 9), r.randint(3, 12); R = r.choice([3, 6, 9, 12]) if kind == "sphere" else R
    if kind == "cone":
        h = 3 * r.randint(1, 4)
    base = R * R * h; k = {"cylinder": F(1), "cone": F(1, 3), "sphere": F(4, 3)}[kind]; n = R ** 3 * k if kind == "sphere" else base * k; v = _pi(int(n)); work = {"cylinder": f"3.14 × {R} × {R} × {h}", "cone": f"3.14 × {R} × {R} × {h} ÷ 3", "sphere": f"4/3 × 3.14 × {R} × {R} × {R}"}[kind]
    w = {"cylinder": {_pi(2 * R * h): "Used the distance around, not the area of the circle", _pi(4 * base): "Used the diameter as the radius", _pi(R * R): "Left out the height"}, "cone": {_pi(base): "Did not divide by 3", _pi(int(4 * base * k)): "Used the diameter as the radius", _pi(R * R): "Left out the height"}, "sphere": {_pi(R ** 3): "Left out 4/3", _pi(4 * R * R): "Found the surface area", _pi(int(8 * n)): "Used the diameter as the radius"}}[kind]
    if radius:
        h = r.randint(2, 12); return ask(f"A cylinder has a volume of {_pi(R * R * h)} cm³ and is {h} cm tall. How many cm is its radius? Use 3.14 for pi.", R, f"{_pi(R * R * h)} ÷ 3.14 ÷ {h} = {R * R}", wrong={R * R: "Did not take the square root", 2 * R: "Gave the diameter", mixed(F(R * R, 2)): "Halved instead of taking the root"})
    if story:
        d = r.random() < .5; across = f"{2 * R} {{}} across" if d else f"a radius of {R} {{}}"
        t = {"cylinder": [f"A can is {across.format('cm')} and {h} cm tall. How many cubic cm does it hold?" if d else f"A can has {across.format('cm')} and is {h} cm tall. How many cubic cm does it hold?", f"A round pool is {2 * R} feet across and {h} feet deep. How many cubic feet of water fill it?"], "cone": [f"A paper cup is a cone {2 * R} cm across and {h} cm deep. How many cubic cm does it hold?", f"A pile of sand is a cone {2 * R} feet across and {h} feet tall. How many cubic feet of sand is that?"], "sphere": [f"A ball is {2 * R} inches across. How many cubic inches of air fill it?", f"A round tank is a sphere with a radius of {R} feet. How many cubic feet does it hold?"]}[kind]
        return ask(f"{r.choice(t)} Use 3.14 for pi.", v, work, wrong=w)
    u = r.choice(["cm", "in", "m"]); dims = {"r": f"{R} {u}"} | ({} if kind == "sphere" else {"h": f"{h} {u}"}); return ask(f"How many cubic {UNIT[u]} is the volume? Use 3.14 for pi.", v, work, wrong=w, figure={"kind": "solids", "items": [{"solid": kind, "dims": dims}]})


@template("8.G.C.9", "2249c3", "Volume of a cylinder")
def vol_cyl(r):
    return _vol(r, "cylinder", False)


@template("8.G.C.9", "ba4daa", "Find the radius of a cylinder")
def cyl_radius(r):
    return _vol(r, "cylinder", False, True)


@template("8.G.C.9", "6d9c6f", "Cylinders in a story")
def vol_cyl_story(r):
    return _vol(r, "cylinder", True)


@template("8.G.C.9", "731403", "Find the depth or width of a cylinder in a story")
def cyl_back(r):
    R, h = r.randint(2, 9), r.randint(2, 12)
    if r.random() < .5:
        return ask(f"{_pi(R * R * h)} cm³ of juice is poured into a glass {2 * R} cm across. How many cm deep is it? Use 3.14 for pi.", h, f"{_pi(R * R * h)} ÷ {_pi(R * R)}", wrong={mixed(F(h, 4)): "Used the diameter as the radius", R * R: "Divided by the wrong number", mixed(F(R * h, 2)): "Divided by the distance around"})
    return ask(f"A round tank {h} feet tall holds {_pi(R * R * h)} cubic feet. How many feet across is it? Use 3.14 for pi.", 2 * R, f"The radius is √{R * R}", wrong={R: "Gave the radius", R * R: "Did not take the square root", 2 * R * R: "Doubled before taking the root"})


@template("8.G.C.9", "74823f", "Volume of a cone")
def vol_cone(r):
    return _vol(r, "cone", False)


@template("8.G.C.9", "d28ceb", "Cones in a story")
def vol_cone_story(r):
    return _vol(r, "cone", True)


@template("8.G.C.9", "8e127d", "Volume of a sphere")
def vol_sphere(r):
    return _vol(r, "sphere", False) if r.random() < .6 else _sphere_cyl(r)


def _sphere_cyl(r):
    R = r.choice([3, 6, 9]); v = 4 * R ** 3 // 3; return ask(f"A sphere has a radius of {R} cm. Its volume is how many times pi, in cubic cm?", v, f"4/3 × {R} × {R} × {R}", wrong={R ** 3: "Left out 4/3", 4 * R * R: "Found the surface area", 8 * v: "Used the diameter as the radius"})


@template("8.G.C.9", "77fac7", "Spheres in a story")
def vol_sphere_story(r):
    return _vol(r, "sphere", True)


# ---- Rational and irrational numbers
@template("8.NS.A.1", "7608d2", "A repeating decimal as a fraction")
def repeat_frac(r):
    if r.random() < .5:
        n = r.choice([1, 2, 4, 5, 7, 8, 3, 6]); return ask(f"Write 0.{str(n) * 4}... as a fraction.", frac(F(n, 9)), f"{n}/9", accept=[f"{n}/9"], wrong={frac(F(n, 10)): "Stopped after one digit", frac(F(11 * n, 100)): "Stopped after two digits", f"1/{n}" if n > 1 else "1/11": "Put the digit on the bottom"})
    n = r.choice([x for x in range(12, 98) if x % 11]); return ask(f"Write 0.{str(n) * 3}... as a fraction.", frac(F(n, 99)), f"{n}/99", accept=[f"{n}/99"], wrong={frac(F(n, 100)): "Stopped after two digits", frac(F(n, 90)): "Used 90, not 99", frac(F(n, 9)): "Used 9, not 99"})


@template("8.NS.A.1", "796584", "Digits of a repeating decimal")
def digit_at(r):
    a, m = r.choice([(5, 11), (3, 11), (2, 11), (7, 11), (4, 33), (5, 33), (1, 7), (2, 7), (3, 7), (4, 37), (5, 27)]); d, n = "", a
    while not d or n != a:
        n *= 10; d += str(n // m); n %= m
    k = r.choice([20, 25, 30, 40, 50, 100]) if len(d) == 2 else r.choice([10, 12, 15, 20, 25]); v = d[(k - 1) % len(d)]
    return ask(f"{a}/{m} = 0.{d * (2 if len(d) > 3 else 3)}... What is digit number {k} after the decimal point?", v, f"{d} repeats, and {k} ÷ {len(d)} leaves {k % len(d)}", wrong={x: "Counted the wrong place in the repeat" for x in d if x != v})


@template("8.NS.A.1", "a622aa", "Find the irrational numbers")
def irrational(r):
    good = r.sample(["√2", "√3", "√5", "√10", "√15", "pi", "2 × pi", "√20", "√7"], r.choice([1, 2])); bad = r.sample(["√9", "√49", "√100", "0.272727...", "22/7", "3.14", "–5", "0.6666...", "√(1/4)", "1.0001"], 4 - len(good)); return which(r, "Which are irrational?", good, bad, "Their decimals never end and never repeat", "Those can be written as fractions")


@template("8.NS.A.1", "1de871", "Write a number as a fraction of whole numbers")
def rational(r):
    k = r.randrange(3)
    if k == 0:
        n = r.choice([x for x in range(11, 400) if x % 10]); p = r.choice([1, 2, 3]); v = D(n).scaleb(-p); f = F(n, 10 ** p); return ask(f"Write {dec(v)} as a fraction.", frac(f), f"{n}/{10 ** p}", accept=[f"{n}/{10 ** p}", mixed(f)], wrong={frac(F(n, 10 ** (p + 1))): "One zero too many on the bottom", frac(F(n, 10 ** (p - 1))): "One zero too few on the bottom"})
    if k == 1:
        a, c = r.choice([(a, c) for a in range(2, 10) for c in range(2, 10) if a % c]); return ask(f"Write √({a * a}/{c * c}) as a fraction.", frac(F(a, c)), "Take the root of the top and of the bottom", accept=[f"{a}/{c}"], wrong={frac(F(a * a, c)): "Took the root of the bottom only", frac(F(a, c * c)): "Took the root of the top only"})
    w, a, m = r.randint(1, 6), r.randint(1, 4), 5; return ask(f"{w} {a}/{m} = __/{m}. What goes in the blank?", w * m + a, f"{w} × {m} + {a}", wrong={w + a: "Added the whole number to the top", w * a: "Multiplied the whole number by the top", w * m: "Left out the top number"})


@template("8.NS.A.2", "bac2ef", "Estimate a square root")
def est_root(r):
    n = r.choice([x for x in range(5, 150) if math.isqrt(x) ** 2 != x]); w = math.isqrt(n)
    if r.random() < .5:
        return ask(f"√{n} is between two whole numbers that are next to each other. What is the smaller one?", w, f"{w}² = {w * w} and {w + 1}² = {(w + 1) ** 2}", wrong={w + 1: "Gave the larger one", n // 2: "Halved the number", w - 1: "One too small"})
    n = r.choice([x for x in range(5, 60) if math.isqrt(x) ** 2 != x]); w = math.isqrt(n); v = D(str(round(n ** .5, 1))); return ask(f"What is √{n} to the nearest tenth?", dec(v), f"{dec(v)} × {dec(v)} = {dec(v * v)}", wrong={dec(v + D('0.1')): "One tenth too much", dec(v - D('0.1')): "One tenth too little", mixed(F(n, 2)): "Halved the number"})


@template("8.NS.A.2", "e96d59", "Roots on a number line")
def root_line(r):
    lo = r.choice([1, 2, 3, 4]); c = [x for x in range(lo * lo + 1, (lo + 3) ** 2) if math.isqrt(x) ** 2 != x]
    while True:
        n = r.sample(c, 3); t = [round(10 * x ** .5) - 10 * lo for x in n]
        if min(abs(p - q) for i, p in enumerate(t) for q in t[:i]) >= 5:
            break
    L = r.sample("PQR", 3); i = r.randrange(3); return ask(f"Which letter is at √{n[i]}?", L[i], f"√{n[i]} is about {n[i] ** .5:.1f}", wrong={L[k]: f"That is about {n[k] ** .5:.1f}" for k in range(3) if k != i}, figure={"kind": "numberline", "parts": 10, "min": lo, "max": lo + 3, "points": dict(zip(L, t))})


# ---- Scatter plots and two-way tables
def _cloud(r, m, c, n=9, noise=1, top=10):
    out = []
    for x in r.sample(range(1, 11), n):
        y = round(m * x + c) + r.randint(-noise, noise); out.append([x, max(0, min(top, y))])
    return out


@template("8.SP.A.1", "bfb322", "Find the odd point out")
def outlier(r):
    m, c = r.choice([(1, 0), (-1, 11), (.5, 2), (-.5, 8)]); d = [p for p in _cloud(r, m, c, 9, 0)]; x = r.choice([2, 3, 8, 9]); y0 = m * x + c; y = round(y0 + 5 if y0 < 5 else y0 - 5); d = [p for p in d if p[0] != x] + [[x, y]]
    return ask("One point does not fit the pattern. Write its coordinates.", f"({x}, {y})", "It is far from the line the others follow", wrong={f"({y}, {x})": "Wrote y first", **{f"({a}, {q})": "That point fits the pattern" for a, q in d[:-1]}}, figure={"kind": "graph", "x": [0, 11], "y": [0, 11], "dots": d})


@template("8.SP.A.1", "f33327", "Describe a scatter plot")
def scatter_kind(r):
    k = r.choice(["up", "down"]); t = r.choice([("age of a car", "its price"), ("hours of study", "test score"), ("outside temperature", "cost of heating"), ("a child's age", "their height"), ("distance driven", "gas left")]); way = {"age of a car": "down", "hours of study": "up", "outside temperature": "down", "a child's age": "up", "distance driven": "down"}[t[0]]
    if r.random() < .4:
        return choose(r, f"x is {t[0]} and y is {t[1]}. As x goes up, what does y mostly do?", f"goes {way}", {f"goes {'down' if way == 'up' else 'up'}": "Expected the opposite", "stays the same": "Did not see the link"}, "")
    m, c = r.choice([(1, 0), (.8, 1)]) if k == "up" else r.choice([(-1, 11), (-.8, 10)]); d = _cloud(r, m, c, 9, 1); v = 12 if k == "up" else 0
    x = r.choice([3, 8]); want = round(m * x + c); opts = sorted({want, (want + 5) % 10, 5 if abs(want - 5) > 2 else 10}); opts = opts if len(opts) == 3 else [want, want + 4 if want < 5 else want - 4, want + 8 if want < 2 else max(want - 8, 0) + 1]
    return ask(f"Which y would best fit the pattern when x is {x}: {', '.join(map(str, opts[:-1]))} or {opts[-1]}?", want, f"The points go {k}", wrong={o: "That is far from the other points" for o in opts if o != want}, figure={"kind": "graph", "x": [0, 11], "y": [0, 11], "dots": [p for p in d if p[0] != x]})


def _fit(r):
    m, c = r.choice([(1, 0), (1, 1), (-1, 11), (-1, 10)]); d = []
    for x in range(1, 10):
        d.append([x, max(0, min(11, m * x + c + r.choice([-1, 0, 0, 1])))])
    return m, c, d


@template("8.SP.A.2", "04223c", "Choose the best line")
def best_line(r):
    m, c, d = _fit(r); L = r.sample("ABC", 3); o = [(m, c), (m * .35, c + (-.5 if m > 0 else -5)), (m, c + (4 if m > 0 else -4))]; o[1] = (.3, 1) if m > 0 else (-.3, 10)
    return ask("Which line fits the points best?", L[0], "It has points close by on both sides", wrong={L[1]: "Wrong slope: the points pull away from it", L[2]: "Right slope, but the points are all on one side"}, figure={"kind": "graph", "x": [0, 11], "y": [0, 11], "dots": d, "curves": [{"y": f"{a}*x + {q}", "label": l} for (a, q), l in zip(o, L)], "on_line": True})


@template("8.SP.A.2", "1d2c00", "Use a line through points")
def use_line(r):
    m, c, d = _fit(r); x = r.choice([2, 4, 6, 8]); v = m * x + c; actual = dict(map(tuple, d))[x]
    return ask(f"Use the line. What y does it predict when x is {x}?", v, "Read the line, not a point", wrong={**({actual: "Read a point, not the line"} if actual != v else {}), x: "Gave x", v + 2: "Read across wrongly"}, figure={"kind": "graph", "x": [0, 11], "y": [0, 11], "dots": d, "curves": [f"{m}*x + {c}"]})


# (what the line predicts, the unit of x, the unit of y, what the slope is, what the starting value is, y when x is 1)
FIT = [("a plant's height in cm after x weeks", "weeks", "cm", "the growth each week", "the height at the start", "the height after 1 week"), ("a test score after x hours of study", "hours", "points", "the points for each hour", "the score with no study", "the score after 1 hour"), ("the cost in dollars of x miles in a taxi", "miles", "dollars", "the cost of each mile", "the cost before any miles", "the cost of 1 mile")]


@template("8.SP.A.3", "68c644", "What the slope of the line tells")
def fit_slope(r):
    t, u, y, sl, st, one = r.choice(FIT); m, c = r.randint(2, 9), r.randint(10, 60); k = r.randint(2, 6); return ask(f"The line {nb(f'y = {m}x + {c}')} predicts {t}. By how many {y} does y go up for {k} more {u}?", m * k, f"{m} × {k}", wrong={m: f"Found the change for one of the {u}", m * k + c: "Added the starting value", c: "Gave the starting value"})


@template("8.SP.A.3", "5b2c45", "What the line says at 0")
def fit_start(r):
    t, u, y, sl, st, one = r.choice(FIT); m, c = r.randint(2, 9), r.randint(10, 60); return choose(r, f"The line {nb(f'y = {m}x + {c}')} predicts {t}. What is {c}?", st, {sl: "That is the slope", one: "That is y when x is 1"}, "")


@template("8.SP.A.3", "31ebd1", "Predict with a line")
def fit_use(r):
    t, u, y, sl, st, one = r.choice(FIT); m, c, x = r.randint(2, 9), r.randint(10, 60), r.randint(3, 12)
    if r.random() < .5:
        return ask(f"The line {nb(f'y = {m}x + {c}')} predicts {t}. What does it predict for {x} {u}?", m * x + c, f"{m} × {x} + {c}", wrong={m * x: f"Left out the {c}", (m + c) * x: "Added before multiplying", m + x + c: "Added all the numbers"})
    a = m * x + c + signed(r, 2, 9); d = abs(a - m * x - c); return ask(f"The line {nb(f'y = {m}x + {c}')} predicts {t}. The real value for {x} {u} is {a}. How far off is the line?", d, f"The line says {m * x + c}", wrong={m * x + c: "Gave the prediction", abs(a - m * x): f"Left out the {c}"})


def _tw(r):
    """A two-way table with totals: (rows, columns, the four counts)."""
    R, C = r.choice([(("boys", "girls"), ("soccer", "tennis")), (("grade 7", "grade 8"), ("bus", "walk")), (("adults", "children"), ("tea", "juice")), (("cats", "dogs"), ("small", "large"))]); n = [[2 * r.randint(2, 15) for _ in C] for _ in R]; return R, C, n


@template("8.SP.A.4", "bf6318", "Read a two-way table")
def two_way(r):
    R, C, n = _tw(r); i, j = r.randrange(2), r.randrange(2); hide = r.random() < .5; tot = [sum(x) for x in n]
    if hide:
        rows = [["", *C, "total"]] + [[R[k], *[("?" if (k, q) == (i, j) else n[k][q]) for q in (0, 1)], tot[k]] for k in (0, 1)]; return ask("What number should be at the question mark?", n[i][j], f"{tot[i]} – {n[i][1 - j]}", wrong={tot[i] + n[i][1 - j]: "Added instead of subtracting", tot[i]: "Gave the total", n[1 - i][j]: "Copied the number beside it"}, figure={"kind": "table", "rows": rows})
    rows = [["", *C]] + [[R[k], *n[k]] for k in (0, 1)]; v = n[0][j] + n[1][j]; return ask(f"How many are in the {C[j]} column in all?", v, f"{n[0][j]} + {n[1][j]}", wrong={tot[0]: "Added a row", tot[0] + tot[1]: "Added everything", n[i][j]: "Read only one box"}, figure={"kind": "table", "rows": rows})


def _easy(r):
    R, C, _ = _tw(r); t = [r.choice([20, 25, 40, 50]), r.choice([20, 25, 40, 50])]; n = [[0, 0], [0, 0]]
    for k in (0, 1):
        p = r.choice([20, 40, 60, 80]); n[k] = [t[k] * p // 100, t[k] - t[k] * p // 100]
    return R, C, n, t


@template("8.SP.A.4", "13103f", "Percents from a two-way table")
def rel_freq(r):
    R, C, n, t = _easy(r); i, j = r.randrange(2), r.randrange(2); v = 100 * n[i][j] // t[i]; col = n[0][j] + n[1][j]
    return ask(f"What percent of the “{R[i]}” row is {C[j]}?", f"{v}%", f"{n[i][j]} of {t[i]}", accept=[str(v), d_(F(n[i][j], t[i]))], wrong={f"{n[i][j]}%": "Gave the count", f"{round(100 * n[i][j] / sum(t))}%": "Divided by everyone", f"{round(100 * n[i][j] / col)}%": "Divided by the column, not the row"}, figure={"kind": "table", "rows": [["", *C, "total"]] + [[R[k], *n[k], t[k]] for k in (0, 1)]})


@template("8.SP.A.4", "49eb9d", "No link in a two-way table")
def no_link(r):
    R, C, _ = _tw(r); p, q = r.choice([(1, 2), (2, 3), (1, 3), (3, 4), (1, 4)]); a, c = r.sample(range(4, 13), 2); return ask("Both rows have the same ratio. What number is at the question mark?", c * q, f"The same share in each row: {a * p} to {a * q}", wrong={a * q: "Copied the number above", c * p + a * q - a * p: "Added the same amount to both", c * p: "Copied the number beside it"}, figure={"kind": "table", "rows": [["", *C], [R[0], a * p, a * q], [R[1], c * p, "?"]]})
