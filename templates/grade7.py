"""Grade 7. Short wording, and nothing that only asks for a definition."""
import math
from decimal import Decimal as D
from fractions import Fraction as F
from itertools import product
from math import gcd

import pictures
from templates import *
from templates import nb
from templates.grade6 import LETTERS, _area_fig, big, equations, listed, ordered, pick_letters

dec, frac, mixed = lib.dec, lib.frac, lib.mixed


def s(x):
    """A number with its sign, as a mixed number: –2 1/2."""
    x = F(x)
    return ("–" if x < 0 else "") + mixed(abs(x))


def b(x):
    """The same, in brackets when it is negative and not first."""
    return f"({s(x)})" if x < 0 else s(x)


def d_(x):
    """A fraction that ends as a decimal, with its sign."""
    x = F(x)
    return ("–" if x < 0 else "") + dec(D(abs(x).numerator) / abs(x).denominator)


def lin(a, v, c):
    """a·v + c written the usual way."""
    t = {1: v, -1: f"–{v}"}.get(a, f"{s(a)}{v}" if F(a).denominator == 1 else f"{s(a)} {v}")
    return t if c == 0 else f"{t} {'+' if c > 0 else '–'} {mixed(abs(F(c)))}"


def signed(r, lo, hi):
    return r.choice([-1, 1]) * r.randint(lo, hi)


def cash(x):
    """A price: $12 or $4.50."""
    x = F(x)
    return f"${x}" if x.denominator == 1 else f"${D(x.numerator) / x.denominator:.2f}"


# ---- Expressions
@template("7.EE.A.1", "6b8e01", "Add expressions")
def add_expr(r):
    v = r.choice(LETTERS); a, c = signed(r, 2, 9), signed(r, 2, 9); p, q = signed(r, 2, 12), signed(r, 2, 12)
    while a + c in (0,) or p + q == 0:
        c, q = signed(r, 2, 9), signed(r, 2, 12)
    return ask(f"Simplify {nb(f'({lin(a, v, p)}) + ({lin(c, v, q)})')}", lin(a + c, v, p + q), f"{v}: {s(a)} + {b(c)}. Numbers: {s(p)} + {b(q)}", wrong={lin(a + c, v, p - q): "Wrong sign on the numbers", lin(a - c, v, p + q): f"Wrong sign on the {v} terms", lin(a + c + p + q, v, 0): "Joined terms that are not alike"})


@template("7.EE.A.1", "c2fa88", "Subtract expressions")
def sub_expr(r):
    v = r.choice(LETTERS); a, c = r.randint(2, 9), signed(r, 2, 9); p, q = signed(r, 2, 12), signed(r, 2, 12)
    while a == c or p == q:
        c, q = signed(r, 2, 9), signed(r, 2, 12)
    return ask(f"Simplify {nb(f'({lin(a, v, p)}) – ({lin(c, v, q)})')}", lin(a - c, v, p - q), f"{v}: {s(a)} – {b(c)}. Numbers: {s(p)} – {b(q)}", wrong={lin(a - c, v, p + q): "Took away the first term but not the second", lin(a + c, v, p + q): "Added instead of subtracting"})


@template("7.EE.A.1", "4ef42a", "Expand an expression")
def expand_expr(r):
    v = r.choice(LETTERS); k = r.choice([F(-2), F(-3), F(-4), F(-5), F(1, 2), F(-1, 2), F(1, 3), F(3, 4)]); m = k.denominator
    a, c = m * r.randint(1, 5), m * signed(r, 1, 6)
    if abs(k) > 1 and a == 1:
        a = 2
    return ask(f"Expand {nb(f'{s(k)}({lin(a, v, c)})')}", lin(k * a, v, k * c), f"{s(k)} times each part", wrong={lin(k * a, v, c): "Multiplied only the first part", lin(k * a, v, -k * c): "Wrong sign on the second part"})


@template("7.EE.A.1", "56e59b", "Factor out the greatest common factor")
def factor_int(r):
    v = r.choice(LETTERS); g = r.randint(3, 9); a, c = r.sample(range(2, 9), 2)
    while gcd(a, c) > 1:
        a, c = r.sample(range(2, 9), 2)
    sg = r.choice("+–")
    if r.random() < .5:
        return ask(f"Write the missing number. {nb(f'{g * a}{v} {sg} {g * c} = __({a}{v} {sg} {c})')}", g, f"Greatest common factor of {g * a} and {g * c}", wrong={g * a: "Gave the first coefficient", -g: "Wrong sign", g * g: "Multiplied the factors"})
    return ask(f"Write the missing number. {nb(f'{g * a}{v} {sg} {g * c} = {g}({a}{v} {sg} __)')}", c, f"{g * c} ÷ {g}", wrong={g * c: "Did not divide the last number", g * c - g: "Subtracted instead of dividing"})


@template("7.EE.A.1", "cde129", "Factor with fractions")
def factor_frac(r):
    v = r.choice(LETTERS); m = r.choice([2, 3, 4, 5]); a, c = r.randint(2, 7), r.choice([x for x in range(1, 12) if x % m]); sg = r.choice("+–")
    if r.random() < .5:
        return ask(f"Write the missing number. {nb(f'1/{m} {v} {sg} {c}/{m} = 1/{m}({v} {sg} __)')}", c, f"{c}/{m} is {c} times 1/{m}", wrong={f"{c}/{m}": "Did not divide the last number", c * m: "Multiplied by the bottom number"})
    return ask(f"Write the missing number. {nb(f'{a}{v} {sg} {c}/{m} = 1/{m}(__{v} {sg} {c})')}", a * m, f"{a} ÷ 1/{m}", wrong={a: "Kept the same coefficient", f"{a}/{m}": "Divided by the bottom number instead of multiplying"})


@template("7.EE.A.2", "41261d", "Write a percent change as one number")
def one_factor(r):
    p = r.choice([4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40]); up_ = r.random() < .5; v = r.choice("pcn"); k = D(100 + p if up_ else 100 - p) / 100; q = D(p) / 100
    return ask(f"A price is {v} dollars. It goes {'up' if up_ else 'down'} by {p}%. The new price is __ × {v}. Write the missing number.", dec(k), f"1 {'+' if up_ else '–'} {dec(q)}", accept=[f"{100 + p if up_ else 100 - p}%", frac(F(100 + p if up_ else 100 - p, 100))],
               wrong={dec(q): "Gave only the change", dec(2 - k): "Went the wrong way", **({dec(1 + D(p) / 10): "Put the percent one place too far left"} if p < 10 else {})})


@template("7.EE.A.2", "75924f", "Read a percent change from an expression")
def read_factor(r):
    p = r.choice([5, 8, 10, 15, 20, 25, 30, 35, 40]); up_ = r.random() < .5; v = r.choice("pcn"); k = dec(D(100 + p if up_ else 100 - p) / 100)
    return ask(f"The old price is {v} dollars and the new price is {k}{v}. By what percent did the price go {'up' if up_ else 'down'}?", p, f"{k} is {100 + p if up_ else 100 - p}%", accept=[f"{p}%"], wrong={100 + p if up_ else 100 - p: "Gave the new price as a percent of the old", f"0.{p:02d}": "Gave a decimal, not a percent"})


# ---- Multi-step numbers
@template("7.EE.B.3", "35c2f5", "Mix fractions, decimals and percents")
def any_form(r):
    n = 20 * r.randint(2, 12); k = r.randrange(3)
    if k == 0:
        a, c = r.choice([("1/4", "0.5"), ("3/4", "0.25"), ("1/2", "0.2"), ("3/5", "0.4"), ("1/5", "0.3")])
        x, y = F(a), F(c)
        return ask(f"Work out {nb(f'{a} × {n} + {c} × {n}')}", mixed(n * (x + y)), f"{mixed(x + y)} × {n}", wrong={mixed(n * x): "Left out the second part", mixed(n * x * y): "Multiplied the two fractions", mixed(2 * n * (x + y)): f"Counted {n} twice"})
    if k == 1:
        p, f = r.choice([(25, F(1, 2)), (50, F(1, 4)), (20, F(1, 2)), (10, F(1, 2)), (75, F(1, 3))]); n = n * f.denominator
        return ask(f"What is {p}% of {frac(f)} of {n}?", mixed(F(p, 100) * f * n), f"{frac(f)} of {n} is {mixed(f * n)}", wrong={mixed(f * n): "Left out the percent", mixed(F(p, 100) * n): "Left out the fraction", mixed((F(p, 100) + f) * n): "Added the fraction and the percent"})
    x, y = r.choice([("1/2", "0.3"), ("3/4", "0.5"), ("1/4", "0.7"), ("2/5", "0.15"), ("1/8", "0.25")]); z = r.randint(2, 6)
    v = F(x) + F(y) + z
    return ask(f"Work out {nb(f'{z} {x} + {y}')}", mixed(v), f"Make both decimals or both fractions", accept=[d_(v)], wrong={mixed(z + F(x)): "Left out the decimal", d_(z + F(x.split('/')[0]) / 10 + F(y)): "Wrote the fraction's top number as tenths"})


@template("7.EE.B.3", "e26b66", "Check with an estimate")
def estimate(r):
    k = r.randrange(3)
    if k == 0:
        a, c = r.randint(3, 9), r.randint(3, 9); t = f"{10 * a - 1}.{r.randint(5, 9)} × {c}.0{r.randint(1, 9)}"; v = 10 * a * c
    elif k == 1:
        n = 100 * r.randint(2, 9); p, f = r.choice([(24, 4), (51, 2), (9.8, 10), (19, 5), (33, 3)]); t = f"{p}% of {n + r.choice([-3, 2, 4])}"; v = round(n / f)
    else:
        a, c = r.randint(4, 12), r.randint(3, 8); t = f"{a * c}.{r.randint(1, 4)} ÷ {c - 1}.9{r.randint(5, 9)}"; v = a
    return choose(r, f"Which is closest to {nb(t)}?", v, {v * 10: "Ten times too big", v * c * c: "Multiplied instead of dividing"} if k == 2 else {v * 10: "Ten times too big", round(v / 10): "Ten times too small"}, "Round each number first")


@template("7.EE.B.3", "ec2a48", "Several steps with negative numbers")
def steps_math(r):
    a, c, e = signed(r, 2, 9), signed(r, 2, 9), signed(r, 2, 12); k = r.randrange(3)
    if k == 0:
        return ask(f"Work out {nb(f'{s(a)} × {b(c)} + {b(e)}')}", s(a * c + e), f"{s(a * c)} + {b(e)}", wrong={s(-a * c + e): "Wrong sign on the multiplication", s(a * (c + e)): "Added before multiplying", s(a * c - e): "Subtracted the last number"})
    if k == 1:
        f = F(signed(r, 1, 3), 4); n = 4 * r.randint(2, 8)
        return ask(f"Work out {nb(f'{n} × {b(f)} – {b(e)}')}", s(n * f - e), f"{s(n * f)} – {b(e)}", wrong={s(n * f + e): "Added the last number", s(-n * f - e): "Wrong sign on the multiplication"})
    x = F(r.choice([-25, -15, -5, 5, 15]), 10)
    return ask(f"Work out {nb(f'({d_(x)} + {b(e)}) × {b(a)}')}", d_((x + e) * a), f"{d_(x + e)} × {b(a)}", accept=[s((x + e) * a)], wrong={d_(-(x + e) * a): "Wrong sign on the multiplication", d_(x + e * a): "Multiplied only the second number", d_((x - e) * a): "Subtracted instead of adding"})


@template("7.EE.B.3", "a314cb", "Several steps in a story")
def steps_story(r):
    who = r.choice(KIDS); k = r.randrange(4)
    if k == 0:
        a, h, x = r.randint(9, 18), r.randint(4, 9), r.choice([10, 20, 25, 50]); t = F(a * h); v = t * (100 + x) / 100
        return ask(f"{who} earns ${a} an hour for {h} hours, then gets {x}% more as a bonus. How many dollars is that?", d_(v), f"{a * h} × {d_(F(100 + x, 100))}", accept=[mixed(v)], wrong={a * h: "Left out the bonus", a * h + x: "Added the percent as dollars", d_(t * x / 100): "Gave only the bonus"})
    if k == 1:
        t, d, n = signed(r, 2, 10), r.randint(2, 5), r.randint(3, 6)
        return ask(f"It is {s(t)}° at noon. The temperature falls {d}° an hour for {n} hours. What is it then?", f"{s(t - d * n)}°", f"{s(t)} – {d * n}", accept=[s(t - d * n)], wrong={s(t + d * n): "Added instead of subtracting", s(t - d): "Counted one hour only", s(-d * n): "Left out the starting temperature"})
    if k == 2:
        L, n = r.randint(6, 12), r.randint(3, 6); p = F(r.choice([3, 5, 7]), 4); left = L - n * p
        if left <= 0:
            L, left = L + 8, left + 8
        return ask(f"A board is {L} feet long. {who} cuts off {n} pieces of {mixed(p)} feet. How many feet are left?", mixed(left), f"{L} – {mixed(n * p)}", accept=[d_(left)], wrong={mixed(n * p): "Gave how much was cut off", mixed(L - p): "Took off only one piece"})
    c, n, o = r.randint(3, 9), r.randint(3, 7), r.randint(2, 9); pay = (c * n + o) // 10 * 10 + 10
    return ask(f"{who} buys {n} tickets at ${c} each and a ${o} drink, and pays with ${pay}. How many dollars change is that?", pay - c * n - o, f"{pay} – {c * n} – {o}", wrong={c * n + o: "Gave the cost, not the change", pay - c * n: "Left out the drink", pay - c - o: "Counted one ticket"})


# ---- Equations and inequalities
def _pq(r):
    """(p, q, x) with whole-number, negative or fraction values."""
    k = r.random()
    if k < .45:
        return r.randint(2, 9), signed(r, 2, 15), r.randint(2, 12)
    if k < .8:
        return signed(r, 2, 9), signed(r, 2, 15), signed(r, 2, 9)
    m = r.choice([2, 3, 4, 5]); return F(r.choice([1, 1, -1]), m), signed(r, 2, 9), m * signed(r, 1, 6)


@template("7.EE.B.4.a", "9d36a7", "Solve a two-step equation")
def solve2(r):
    v = r.choice(LETTERS); p, q, x = _pq(r)
    if r.random() < .6:
        n = p * x + q
        return ask(f"Solve {nb(f'{lin(p, v, q)} = {s(n)}')}", s(x), f"{s(n - q)} ÷ {b(p)}", accept=[f"{v} = {s(x)}"], wrong={s(F(n + q) / p): f"Moved {mixed(abs(F(q)))} to the other side with the wrong sign", s(-x): "Wrong sign at the end", s(n - q): "Stopped before dividing"})
    n = p * (x + q)
    return ask(f"Solve {nb(f'{s(p)}({lin(1, v, q)}) = {s(n)}')}", s(x), f"{s(F(n) / p)} – {b(q)}", accept=[f"{v} = {s(x)}"], wrong={s(F(n) / p + q): f"Moved {mixed(abs(F(q)))} to the other side with the wrong sign", s(F(n - q) / p): "Did not multiply the number in the brackets", s(F(n) / p): "Stopped after dividing"})


def _story2(r):
    """(story, question, p, q, x, what the letter is, equation, wrong answers)"""
    who, v = r.choice(KIDS), r.choice("nhkd"); k = r.randrange(4); p, q, x = r.randint(3, 12), r.randint(5, 40), r.randint(3, 12)
    if k == 0:
        return f"A gym costs ${q} to join and ${p} a class. {who} has paid ${p * x + q}.", "How many classes is that?", v, p, q, x, f"{who} took {v} classes", f"{p}{v} + {q} = {p * x + q}", {s(F(p * x + q, p)): "Left out the cost to join", p * x: "Stopped before dividing"}
    if k == 1:
        q = r.randint(5, p * x - 2) if p * x > 8 else 5
        return f"{who} buys {p} equal packs of cards and gives away {q}. {p * x - q} are left.", "How many were in each pack?", v, p, -q, x, f"a pack has {v} cards", f"{p}{v} – {q} = {p * x - q}", {s(F(p * x - q, p)): "Left out the cards given away", s(F(p * x - 2 * q, p)): "Subtracted instead of adding back"}
    if k == 2:
        q = r.randint(2, 9)
        return f"{p} friends each buy a ticket and a ${q} snack. They pay ${p * (x + q)} in all.", "How many dollars is a ticket?", v, p, q, x, f"a ticket is {v} dollars", f"{p}({v} + {q}) = {p * (x + q)}", {x + q: "Left in the price of a snack", s(F(p * (x + q) - q, p)): "Took away only one snack"}
    w = x + r.randint(2, 20)
    return f"A rectangle is {w} cm long. Its perimeter is {2 * (w + x)} cm.", "How many cm wide is it?", v, 2, 2 * w, x, f"it is {v} cm wide", f"2{v} + {2 * w} = {2 * (w + x)}", {2 * x: "Did not halve", 2 * (w + x) - w: "Took away only one side"}


@template("7.EE.B.4.a", "6dd78f", "Solve a two-step story")
def story2(r):
    st, q_, v, p, q, x, _, e, w = _story2(r)
    return ask(f"{st} {q_}", x, e, wrong=w)


@template("7.EE.B.4.a", "aad9e3", "Write a two-step equation")
def write2(r):
    st, _, v, p, q, x, what, e, w = _story2(r); l, n = e.split(" = ")
    bad = {"+": e.replace("+", "–"), "–": e.replace("–", "+")}["+" if "+" in l else "–"]
    forms = [e]
    if "(" in l:
        forms += [f"{p}{v} + {p * q} = {n}", f"{p * q} + {p}{v} = {n}", f"{p}({q} + {v}) = {n}"]; bad2 = f"{p}{v} + {q} = {n}"; why2 = "Counted the second price only once"
    else:
        forms += [f"{q} + {p}{v} = {n}"] if q > 0 else []; bad2 = f"{abs(q)}{v} {'+' if q > 0 else '–'} {p} = {n}"; why2 = "Swapped the two numbers"
    if p == 2 and "rectangle" in st:
        forms += [f"2({v} + {q // 2}) = {n}", f"2({q // 2} + {v}) = {n}"]
    f = equations(*forms)
    return ask(f"{st} {what[0].upper() + what[1:]}. Write an equation.", f[0], "", accept=f[1:], wrong={bad: "Wrong sign", bad2: why2, x: "Solved it instead of writing the equation"})


SIGN = {">": "&gt;", "<": "&lt;", "≥": "&ge;", "≤": "&le;"}
FLIP = {">": "<", "<": ">", "≥": "≤", "≤": "≥"}


def ineq(v, sg, n):
    """An inequality and the other ways to write it."""
    plain = {"≥": ">=", "≤": "<="}
    out = [f"{v} {sg} {n}", f"{n} {FLIP[sg]} {v}"]
    return out + [x.replace(k, w) for x in out for k, w in plain.items() if k in x]


@template("7.EE.B.4.b", "4d78d9", "Solve an inequality")
def solve_ineq(r):
    v = r.choice(LETTERS); p = r.choice([2, 3, 4, 5, 6, -2, -3, -4]); q, x = signed(r, 2, 12), signed(r, 1, 9); sg = r.choice("<>≥≤"); n = p * x + q; out = sg if p > 0 else FLIP[sg]
    f = ineq(v, out, s(x))
    strict = {"≥": ">", "≤": "<", ">": "≥", "<": "≤"}
    return ask(f"Solve {nb(f'{lin(p, v, q)} {SIGN[sg]} {s(n)}')}", f[0], f"{s(n - q)} ÷ {b(p)}" + ("; dividing by a negative turns the sign round" if p < 0 else ""), accept=f[1:],
               wrong={f"{v} {FLIP[out]} {s(x)}": "Did not turn the sign round when dividing by a negative" if p < 0 else "Turned the sign round", f"{v} = {s(x)}": "Solved it as an equation", f"{v} {out} {s(F(n + q) / p)}": "Moved the number with the wrong sign", f"{v} {strict[out]} {s(x)}": "Mixed up “or equal to”"})


def _ineq_story(r):
    who = r.choice(KIDS); v = r.choice("nhk"); p, q, x = r.randint(3, 12), r.randint(5, 40), r.randint(4, 12); extra = r.randint(0, p - 1)
    if r.random() < .5:
        T = p * x + q + extra
        return f"{who} has ${T} to spend. Entry is ${q} and each ride is ${p}.", f"What is the greatest number of rides {who} can take?", v, f"{who} takes {v} rides", p, q, T, "≤", x, {x + 1: "Rounded up, which costs too much", T // p: "Left out the entry price"}
    T = p * x + q - (r.randint(0, p - 1))
    return f"{who} has ${q} and saves ${p} a week. A bike costs ${T}.", f"What is the smallest number of weeks {who} has to save?", v, f"{who} saves for {v} weeks", p, q, T, "≥", x, {x - 1: "Rounded down, which is not enough", -(-T // p): "Left out the money already saved"}


@template("7.EE.B.4.b", "e21b23", "Use an inequality in a story")
def ineq_use(r):
    st, q_, v, what, p, q, T, sg, x, w = _ineq_story(r)
    return ask(f"{st} {q_}", x, f"{p}{v} + {q} {sg} {T}", wrong=w)


@template("7.EE.B.4.b", "3cdfa0", "Choose an inequality for a story")
def ineq_write(r):
    st, _, v, what, p, q, T, sg, x, _ = _ineq_story(r); e = lambda a, c, g: f"{a}{v} + {c} {SIGN[g]} {T}"
    return choose(r, f"{st} {what}. Which is right?", e(p, q, sg), {e(p, q, FLIP[sg]): "Sign the wrong way round", e(q, p, sg): "Swapped the two prices"} if p != q else {e(p, q, FLIP[sg]): "Sign the wrong way round"}, "")


# ---- Scale, triangles, slices, circles
@template("7.G.A.1", "9ffdee", "Lengths from a scale drawing")
def scale_len(r):
    a, k = r.choice([1, 1, 2]), r.choice([3, 4, 5, 8, 10, 12]); n = F(r.randint(3, 19), r.choice([1, 2])); u = r.choice(["feet", "meters", "miles"]); d = "cm" if u == "meters" else "inches"; t = "map" if u == "miles" else r.choice(["plan", "scale drawing"])
    if r.random() < .6:
        v = n * k / a
        return ask(f"On a {t}, {a} {d if a > 1 else d.replace('inches', 'inch')} is {k} {u}. A line is {mixed(n)} {d} long. How many {u} is that?", mixed(v), f"{mixed(n)} × {frac(F(k, a))}", accept=[d_(v)], wrong={mixed(n * a / k): "Divided instead of multiplying", mixed(n + k): "Added", **({mixed(n * k): f"Used {k} {u} for every {d.replace('inches', 'inch')}"} if a > 1 else {})})
    m = r.randint(2, 12)
    return ask(f"On a {t}, {a} {d if a > 1 else d.replace('inches', 'inch')} is {k} {u}. How many {d} long is a line for {k * m} {u}?", a * m, f"{k * m} ÷ {k}" + (f" × {a}" if a > 1 else ""), wrong={k * m * k: "Multiplied instead of dividing", k * m - k: "Subtracted", **({m: "Used 1, not 2"} if a > 1 else {})})


@template("7.G.A.1", "f75552", "Areas from a scale drawing")
def scale_area(r):
    k = r.choice([2, 3, 4, 5, 10]); a, c = r.randint(2, 8), r.randint(2, 6)
    return ask(f"On a plan, 1 inch is {k} feet. A room is {a} by {c} inches on the plan. How many square feet is the real room?", a * c * k * k, f"{a * k} × {c * k}", wrong={a * c * k: "Used the scale once, not for both sides", a * c: "Found the area on the plan", 2 * (a + c) * k: "Found the perimeter"})


@template("7.G.A.2", "9ddaee", "Which triangles can be made")
def can_make(r):
    if r.random() < .55:
        sets = []
        for ok in r.choice([(1, 1, 0), (1, 0, 0)]):
            x, y = r.randint(3, 9), r.randint(3, 9); z = r.randint(max(x, y), x + y - 1) if ok else x + y + r.choice([0, 1, 2, 4]); sets.append((f"{x}, {y}, {z}", ok))
        r.shuffle(sets)
        if len({t[0] for t in sets}) < 3:
            return can_make(r)
        good = pick_letters([a for a, t in zip("ABC", sets) if t[1]]); rest = pick_letters([a for a, t in zip("ABC", sets) if not t[1]])
        return ask(f"Which sets of side lengths can make a triangle? Write all the letters. {listed([t[0] for t in sets])}", good, "The two shorter sides must add to more than the longest", wrong={"ABC": "Thought any three lengths make a triangle", rest: "Chose the ones that cannot"})
    # The third angle of a triangle (the angles add to 180°) is 8.G.A.5, not this
    # standard: the grade 8 template "Angles of a triangle" asks it
    x, y = r.sample(range(4, 13), 2)
    return ask(f"Two sides of a triangle are {x} cm and {y} cm. What is the longest whole number in cm that the third side can be?", x + y - 1, f"Less than {x} + {y}", wrong={x + y: "The sides would lie flat", max(x, y): "Gave the longer side", abs(x - y) + 1: "Gave the shortest it can be"})


def _slice_q(r, solids, cuts=("across", "down")):
    so, cut = r.choice(solids), r.choice(cuts); v = pictures.slice_shape(so, cut); names = ["square", "rectangle", "triangle", "circle"]
    if so == "cube" and cut == "down":
        v = "square"
    acc = ["rectangle"] if v == "square" and so in ("cube",) else []
    bad = {x: "Named a face of the solid, not the cut" if x in ("square", "circle", "triangle") else "Did not picture the cut" for x in names if x != v and x not in acc}
    return ask("What flat shape does the shaded cut make?" + (" The base is a square." if so == "pyramid" else ""), v, f"A {so} cut {'level with its base' if cut == 'across' else 'straight down'}", accept=acc, wrong=bad, figure={"kind": "solids", "items": [{"solid": so, "slice": cut}]})


@template("7.G.A.3", "851942", "Cut a solid level or straight down")
def slice_any(r):
    return _slice_q(r, ["cylinder", "cone", "sphere", "cylinder", "cone"])


@template("7.G.A.3", "feecfb", "Cut a box or pyramid")
def slice_prism(r):
    return _slice_q(r, ["box", "pyramid", "pyramid"])


@template("7.G.A.3", "08434f 4fa7e2", "Size of a cut through a box")
def slice_size(r):
    l, w, h = r.sample(range(3, 13), 3)
    q, x, y = r.choice([("level, parallel to the base", l, w), ("straight down, parallel to the front", l, h), ("straight down, parallel to the side", w, h)])
    return ask(f"A box is {l} cm long, {w} cm wide and {h} cm tall. It is cut {q}. What is the area of the cut face in square cm?", x * y, f"The cut is a {x} by {y} rectangle", wrong={k: "Used the wrong two edges" for k in {l * w, l * h, w * h} - {x * y}} | {l * w * h: "Found the volume"})


@template("7.G.A.3", "4c2907", "Slanted cuts")
def slice_slant(r):
    t, v, bad = r.choice([("A cut slices one corner off a cube.", "triangle", ["square", "circle"]), ("A cut slices one corner off a box.", "triangle", ["rectangle", "circle"]), ("A slanted cut goes through the four upright edges of a square box.", "parallelogram", ["triangle", "circle"]),
                          ("A slanted cut goes through all four side faces of a square pyramid, above its base.", "four-sided shape", ["triangle", "circle"]), ("A slanted cut goes through a corner, and through two edges that meet at the opposite end of a box.", "triangle", ["circle", "pentagon"])][:4])
    return choose(r, f"{t} What shape is the cut face?", v, {x: "Did not count how many faces the cut goes through" for x in bad}, "One side for each face it cuts")


def _pi(x):
    return dec(D("3.14") * D(str(x)))


def _circle(r):
    R = r.randint(2, 12); dia = r.random() < .5; u = r.choice(["cm", "in", "m", "ft"]); return R, dia, u


@template("7.G.B.4", "a6134b", "Area of a circle")
def circle_area(r):
    R, dia, u = _circle(r); v = R * R; w = {_pi(2 * R): "Found the circumference", _pi(4 * R * R): "Used the diameter as the radius", str(v): "Left out pi", _pi(R): "Did not square the radius"}
    if r.random() < .5:
        fig = pictures.circle(diameter=f"{2 * R} {u}") if dia else pictures.circle(radius=f"{R} {u}")
        return ask("What is the area? Use 3.14 for pi.", f"{_pi(v)} {u}²", f"3.14 × {R} × {R}", unit=f"{u}²", need_unit=True, wrong={f"{k} {u}²": x for k, x in w.items()} | {f"{_pi(v)} {u}": "Right number, but area needs square units"}, figure=fig)
    t = r.choice({"cm": ["plate", "clock"], "in": ["pizza", "clock"], "m": ["pond", "garden"], "ft": ["rug", "pond"]}[u])
    return ask(f"A round {t} is {2 * R if dia else R} {u} {'across' if dia else 'from the center to the edge'}. What is its area? Use 3.14 for pi.", f"{_pi(v)} {u}²", f"3.14 × {R} × {R}", unit=f"{u}²", need_unit=True, wrong={f"{k} {u}²": x for k, x in w.items()} | {f"{_pi(v)} {u}": "Right number, but area needs square units"})


@template("7.G.B.4", "3e117e", "Distance around a circle")
def circumference(r):
    R, dia, u = _circle(r); w = {_pi(R * R): "Found the area", _pi(4 * R) if dia else _pi(R): "Used the diameter as the radius" if dia else "Used the radius as the diameter", str(2 * R): "Left out pi"}
    if r.random() < .5:
        fig = pictures.circle(diameter=f"{2 * R} {u}") if dia else pictures.circle(radius=f"{R} {u}")
        return ask("What is the circumference? Use 3.14 for pi.", f"{_pi(2 * R)} {u}", f"3.14 × {2 * R}", unit=u, need_unit=True, wrong={f"{k} {u}": x for k, x in w.items()}, figure=fig)
    n = r.choice([5, 10, 20, 100]); U = {"cm": "centimeters", "in": "inches", "m": "centimeters", "ft": "inches"}[u]
    return ask(f"A wheel is {2 * R} {U} across. How many {U} does it roll in {n} turns? Use 3.14 for pi.", _pi(2 * R * n), f"3.14 × {2 * R} × {n}", wrong={_pi(2 * R): "Found one turn only", _pi(R * R * n): "Used the area", _pi(R * n): "Used the radius as the diameter"})


# ---- Angles
def _deg(x):
    return [f"{x}°"]


@template("7.G.B.5", "119fd2", "Angles that make a right angle")
def complementary(r):
    a = r.randint(15, 75)
    return ask("How many degrees is x?", 90 - a, f"90 – {a}", accept=_deg(90 - a), wrong={180 - a: "Used 180°, not 90°", a: "Took the angles as equal"}, figure=_mark90(pictures.angles([0, a, 90], labels=[f"{a}°", "x"])))


def _mark90(fig):
    """Say that the outside rays make a right angle."""
    fig["note"] = "The whole angle is a right angle."
    return fig


@template("7.G.B.5", "34879e", "Angles on a straight line")
def supplementary(r):
    a = r.choice([x for x in range(25, 156) if abs(x - 90) > 4])
    return ask("How many degrees is x?", 180 - a, f"180 – {a}", accept=_deg(180 - a), wrong={360 - a: "Used 360°, not 180°", a: "Took the angles as equal", **({90 - a: "Used 90°, not 180°"} if a < 90 else {})}, figure=pictures.angles([0, a, 180], labels=[f"{a}°", "x"]))


@template("7.G.B.5", "c7406a", "Angles across from each other")
def vertical(r):
    a = r.choice([x for x in range(35, 146) if abs(x - 90) > 6]); k = r.choice([0, 1]); v = a if k == 0 else 180 - a
    return ask("How many degrees is x?", v, "Angles across from each other are equal", accept=_deg(v), wrong={180 - v: "Used a straight line: that is the angle next to it", **({90 - v: "Used a right angle"} if v < 90 else {})}, figure=pictures.crossing(a, {k: f"{v}°", k + 2: "x"}, r.choice([0, 10, 20])))


@template("7.G.B.5", "5da130", "Angles side by side")
def adjacent(r):
    a, c = r.randint(25, 65), r.randint(25, 65)
    if r.random() < .5:
        return ask("How many degrees are the two angles together?", a + c, f"{a} + {c}", accept=_deg(a + c), wrong={abs(a - c): "Subtracted", 180 - a - c: "Took them away from 180°"}, figure=pictures.angles([0, a, a + c], labels=[f"{a}°", f"{c}°"]))
    f = pictures.angles([0, a, a + c], labels=[f"{a}°", "x"], note=f"The whole angle is {a + c}°.")
    return ask("How many degrees is x?", c, f"{a + c} – {a}", accept=_deg(c), wrong={2 * a + c: "Added instead of subtracting", 180 - a: "Used a straight line", 90 - a: "Used a right angle"}, figure=f)


@template("7.G.B.5", "ee27fa", "Two angle facts together")
def angle_mix(r):
    a = r.randint(25, 70); c = r.randint(25, 150 - a)
    if r.random() < .5:
        return ask("How many degrees is x?", 180 - a - c, f"180 – {a} – {c}", accept=_deg(180 - a - c), wrong={180 - a: "Left out one angle", 360 - a - c: "Used 360°, not 180°", a + c: "Added the angles given"}, figure=pictures.angles([0, a, a + c, 180], labels=[f"{a}°", f"{c}°", "x"]))
    t = r.choice([x for x in range(40, 141) if abs(x - 90) > 8])
    return ask("How many degrees is x?", 180 - t, f"180 – {t}", accept=_deg(180 - t), wrong={t: "Took it as the angle across", 360 - t: "Used 360°, not 180°"}, figure=pictures.crossing(t, {0: f"{t}°", r.choice([1, 3]): "x"}, r.choice([0, 15])))


@template("7.G.B.5", "82575a 779be2", "Angles with an unknown")
def angle_eq(r):
    x = r.randint(8, 25); k, m = r.choice([(2, 3), (1, 2), (1, 3), (2, 4), (1, 4), (3, 4)]); c = signed(r, 2, 20); T = r.choice([90, 180])
    if r.random() < .5:
        x = T // (k + m) if T % (k + m) == 0 else None
        if x:
            return ask(f"Two angles make a {'right angle' if T == 90 else 'straight line'}. They are {k if k > 1 else ''}x and {m}x degrees. What is x?", x, f"{k + m}x = {T}", wrong={270 - T and F(270 - T, k + m) if (270 - T) % (k + m) == 0 else T: f"Used the wrong total", k * x: "Gave the first angle", m * x: "Gave the second angle"})
    k, m = r.choice([(2, 1), (3, 1), (4, 2), (5, 3)]); x = r.randint(8, 25); c = (k - m) * x; v = k * x
    return ask(f"Two lines cross. Angles across from each other are {k}x and {'' if m == 1 else m}x + {c} degrees. What is x?", x, f"{k}x = {'' if m == 1 else m}x + {c}", wrong={F(180 - c, k + m) if (180 - c) % (k + m) == 0 else 180 - c: "Made them add to 180°", v: "Gave the angle, not x", c: "Gave the number added"})


@template("7.G.B.5", "ed6ec5", "Right angles in a story")
def comp_story(r):
    a = r.randint(15, 75); t = r.choice([f"A ladder leans on a wall that is straight up. It makes {a}° with the ground. How many degrees does it make with the wall?", f"A square corner of a tile is cut into two angles. One is {a}°. How many degrees is the other?", f"A ramp makes {a}° with the floor. How many degrees does it make with a post that stands straight up?"])
    return ask(t, 90 - a, f"90 – {a}", accept=_deg(90 - a), wrong={180 - a: "Used 180°, not 90°", a: "Took the angles as equal"})


@template("7.G.B.5", "10c315", "Straight lines in a story")
def supp_story(r):
    a = r.choice([x for x in range(20, 161) if x != 90]); t = r.choice([f"A road meets a straight street at {a}°. How many degrees is the angle on the other side of the road?", f"A straight board rests on a post. The angle on one side of the post is {a}°. How many degrees is the angle on the other side?", f"A branch grows from a straight trunk. The angle above it is {a}°. How many degrees is the angle below it?"])
    return ask(t, 180 - a, f"180 – {a}", accept=_deg(180 - a), wrong={a: "Took the angles as equal", 360 - a: "Used 360°, not 180°", **({90 - a: "Used 90°, not 180°"} if a < 90 else {})})


@template("7.G.B.5", "ab32cf", "Crossing lines in a story")
def vert_story(r):
    a = r.choice([x for x in range(20, 161) if x != 90]); t = r.choice(["Two straight roads cross.", "Scissors open to make an X.", "Two straight sticks cross."])
    return ask(f"{t} One angle is {a}°. How many degrees is the angle across from it?", a, "Angles across from each other are equal", accept=_deg(a), wrong={180 - a: "Gave the angle next to it", 360 - a: "Used 360°"})


@template("7.G.B.5", "df953f", "Side-by-side angles in a story")
def adj_story(r):
    a, c = r.randint(20, 70), r.randint(20, 70); t = r.choice([("A fan opens", "then"), ("A door opens", "then"), ("A camera turns", "then")])
    if r.random() < .5:
        return ask(f"{t[0]} {a}° and {t[1]} {c}° more. How many degrees is that in all?", a + c, f"{a} + {c}", accept=_deg(a + c), wrong={abs(a - c): "Subtracted", 180 - a - c: "Took it away from 180°"})
    return ask(f"{t[0]} {a + c}° in two moves. The first is {a}°. How many degrees is the second?", c, f"{a + c} – {a}", accept=_deg(c), wrong={2 * a + c: "Added instead of subtracting", 180 - a: "Used a straight line"})


@template("7.G.B.5", "ae7691", "Several angles in a story")
def mix_story(r):
    n = r.choice([3, 4, 5, 6]); a = r.randint(20, 60); T = 180
    if r.random() < .5:
        while (T - a) % (n - 1):
            a += 1
        v = (T - a) // (n - 1)
        return ask(f"{n} angles meet at one point on a straight line and fill one side of it. One is {a}° and the others are equal. How many degrees is each of the others?", v, f"({T} – {a}) ÷ {n - 1}", accept=_deg(v), wrong={T - a: "Did not share it out", s(F(T - a, n)): f"Shared by {n}, not {n - 1}", s(F(T, n)): "Took them all as equal"})
    a, c = r.randint(20, 60), r.randint(20, 60)
    return ask(f"Two straight paths cross. One angle is split into {a}° and {c}°. How many degrees is the whole angle across from it?", a + c, "Angles across from each other are equal", accept=_deg(a + c), wrong={180 - a - c: "Gave the angle next to it", a: "Used only one part"})


# ---- Area, surface area and volume
def _box_fig(l, w, h, u):
    return {"kind": "solids", "items": [{"solid": "box", "l": min(l, 8), "w": min(w, 6), "h": min(h, 7), "dims": {"l": f"{l} {u}", "w": f"{w} {u}", "h": f"{h} {u}"}}]}


def _units(a, u, p, wrong):
    """Answer a in u² or u³, with the same number in the wrong unit as a mistake."""
    other = {2: f"{a} {u}³", 3: f"{a} {u}²"}[p]; sup = {2: "²", 3: "³"}[p]
    return f"{a} {u}{sup}", {**{f"{k} {u}{sup}": v for k, v in wrong.items()}, other: "Right number, but the wrong kind of unit", f"{a} {u}": "Right number, but the wrong kind of unit"}


@template("7.G.B.6", "370f42", "Area of a joined shape")
def joined_area(r):
    fig, a, u, w, work = _area_fig("poly", r)
    v, bad = _units(mixed(a), u, 2, {mixed(F(k)): x for k, x in w.items()})
    return ask("What is the area?", v, work, unit=f"{u}²", need_unit=True, wrong=bad, figure=fig)


@template("7.G.B.6", "3bc46c", "Area of a joined shape in a story")
def joined_story(r):
    a, c = r.randint(8, 16), r.randint(5, 10); t, h = 2 * r.randint(2, 4), r.randint(2, 5); k = r.randint(2, 6); A = a * c + t * h // 2
    if r.random() < .5:
        return ask(f"A floor is a rectangle, {a} by {c} feet, joined to a triangle with a base of {t} feet and a height of {h} feet. Tile costs ${k} a square foot. How many dollars is it all?", A * k, f"({a * c} + {t * h // 2}) × {k}", wrong={A: "Found the area, not the cost", a * c * k: "Left out the triangle", (a * c + t * h) * k: "Did not halve the triangle"})
    return ask(f"A wall is {a} feet by {c} feet. A triangular window in it has a base of {t} feet and a height of {h} feet. How many square feet of wall are there to paint?", a * c - t * h // 2, f"{a * c} – {t * h // 2}", wrong={a * c: "Did not take away the window", a * c - t * h: "Did not halve the triangle", A: "Added the window"})


@template("7.G.B.6", "42c0d6", "Surface area of a box")
def box_sa(r):
    l, w, h = r.randint(5, 12), r.randint(2, 6), r.randint(3, 8); u = r.choice(["cm", "in"]); A = 2 * (l * w + l * h + w * h); v, bad = _units(A, u, 2, {A // 2: "Counted each face once, not twice", l * w * h: "Found the volume", A - l * w: "Left out one face"})
    return ask("What is the surface area?", v, f"2 × ({l * w} + {l * h} + {w * h})", unit=f"{u}²", need_unit=True, wrong=bad, figure=_box_fig(l, w, h, u))


@template("7.G.B.6", "854e33", "Surface area of a box in a story")
def box_story(r):
    l, w, h = r.randint(5, 12), r.randint(3, 8), r.randint(2, 6); A = 2 * (l * w + l * h + w * h); who = r.choice(KIDS)
    if r.random() < .5:
        return ask(f"{who} paints the outside of an open box with no lid. It is {l} in long, {w} in wide and {h} in tall. How many square inches is that?", A - l * w, f"{A} – {l * w}", wrong={A: "Painted a lid that is not there", l * w * h: "Found the volume", A // 2: "Counted each face once"})
    return ask(f"{who} wraps a gift box that is {l} by {w} by {h} inches, with no overlaps. How many square inches of paper is that?", A, f"2 × ({l * w} + {l * h} + {w * h})", wrong={A // 2: "Counted each face once, not twice", l * w * h: "Found the volume", A - l * w: "Left out one face"})


# Trapezoids with whole-number sides: long side, short side, the two slanted sides, height.
TRAP = [(12, 6, 5, 4), (10, 4, 5, 4), (16, 4, 10, 8), (14, 8, 5, 4), (18, 8, 13, 12), (20, 8, 10, 8)]


def _trap(r):
    a, c, e, h = r.choice(TRAP); return a, c, e, h, (a + c) * h // 2, a + c + 2 * e


@template("7.G.B.6", "28ec15", "Surface area of a prism with four-sided ends")
def quad_prism(r):
    a, c, e, h, A, P = _trap(r); L = r.randint(5, 15); S = 2 * A + P * L
    return ask(f"The ends of a prism are trapezoids with an area of {A} cm² and a perimeter of {P} cm. The prism is {L} cm long. How many square cm is its surface area?", S, f"2 × {A} + {P} × {L}", wrong={A + P * L: "Counted only one end", P * L: "Left out the ends", A * L: "Found the volume"})


@template("7.G.B.6", "896b37", "Four-sided prisms in a story")
def quad_prism_story(r):
    a, c, e, h, A, P = _trap(r); L = r.randint(10, 30); t = r.choice(["planter", "metal trough", "wooden ramp"])
    return ask(f"A closed {t} has two ends of {A} square inches each. It is {P} inches around an end and {L} inches long. How many square inches is the outside?", 2 * A + P * L, f"2 × {A} + {P} × {L}", wrong={A + P * L: "Counted only one end", P * L: "Left out the ends", A * L: "Found the volume"})


RIGHT = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17)]


@template("7.G.B.6", "29cfa6", "Surface area of a triangular prism")
def tri_prism(r):
    a, c, e = r.choice(RIGHT[:3]); L = r.randint(4, 15); S = a * c + (a + c + e) * L; v, bad = _units(S, "cm", 2, {(a + c + e) * L: "Left out the triangles", 2 * a * c + (a + c + e) * L: "Did not halve the triangles", a * c * L // 2: "Found the volume"})
    return ask("What is the surface area of the solid this net makes?", v, f"{a * c} + {a + c + e} × {L}", unit="cm²", need_unit=True, wrong=bad, figure={"kind": "net", "solid": "wedge", "a": a, "b": c, "c": e, "length": L, "unit": "cm"})


@template("7.G.B.6", "168f85", "Triangular prisms in a story")
def tri_prism_story(r):
    e, (half, h) = r.choice([(5, (3, 4)), (5, (4, 3)), (10, (6, 8)), (10, (8, 6))]); w = 2 * half; L = r.randint(6, 12); S = w * h + 2 * e * L + w * L
    fig = pictures.prism([(0, 0), (w, 0), (half, h)], (w * .75, w * .28), sides=[f"{w} ft", None, f"{e} ft"], length=f"{L} ft", extra=[{"seg": [(half, 0), (half, h)], "dash": True}, {"text": (half, h * .2), "label": f"{h} ft", "at": 0}])
    return ask("How many square feet of cloth are in this tent and its floor?", S, f"{w * h} + {2 * e * L} + {w * L}", wrong={S - w * L: "Left out the floor", S - w * h: "Left out the ends", S + w * h: "Did not halve the triangles", w * h * L // 2: "Found the volume"}, figure=fig)


@template("7.G.B.6", "22098a", "Surface area of a prism")
def any_prism(r):
    e = r.randint(3, 12)
    if r.random() < .5:
        return ask(f"The surface area of a cube is {6 * e * e} cm². How many cm is each edge?", e, f"{6 * e * e} ÷ 6 = {e * e}", wrong={e * e: "Gave the area of one face", 6 * e: "Divided by the edge", s(F(6 * e * e, 4)): "Divided by 4 faces"})
    n, B, side = r.choice([(5, 43, 5), (5, 62, 6), (6, 65, 5), (6, 94, 6), (6, 42, 4)]); L = r.randint(side + 2, 14); x = [math.radians(270 - 180 / n + 360 * k / n) for k in range(n)]
    fig = pictures.prism([(math.cos(a), math.sin(a)) for a in x], (1.7, .55), sides=[f"{side} cm"], length=f"{L} cm", note=f"Each end is about {B} cm².")
    return ask("The sides of each end are equal. About how many square cm is the surface area?", 2 * B + n * side * L, f"2 × {B} + {n} × {side * L}", wrong={n * side * L: "Left out the ends", B + n * side * L: "Counted only one end", B * L: "Found the volume"}, figure=fig)


@template("7.G.B.6", "8b731d", "Cost to cover a prism")
def prism_cost(r):
    l, w, h, k = r.randint(4, 9), r.randint(3, 6), r.randint(2, 5), r.randint(2, 6); A = 2 * (l * w + l * h + w * h)
    return ask(f"A box is {l} by {w} by {h} feet. Paint costs ${k} a square foot. How many dollars does it cost to paint every side?", A * k, f"{A} × {k}", wrong={A: "Found the area, not the cost", A * k // 2: "Counted each face once, not twice", l * w * h * k: "Used the volume"})


@template("7.G.B.6", "c9233a", "Volume of a prism or joined boxes")
def prism_vol(r):
    if r.random() < .5:
        a, c, e = r.choice(RIGHT[:3]); L = r.randint(5, 12); V = a * c * L // 2
        return ask(f"The ends of a prism are right triangles. The sides that meet at the right angle are {a} cm and {c} cm. It is {L} cm long. How many cubic cm is its volume?", V, f"{a} × {c} ÷ 2 × {L}", wrong={a * c * L: "Did not halve the triangle", a * c // 2: "Found the area of the end only", a * c + (a + c + e) * L: "Found the surface area"})
    e, (l, w, h) = r.randint(2, 4), (r.randint(5, 10), r.randint(4, 8), r.randint(3, 6))
    return ask(f"A cube with {e} cm edges sits on a box that is {l} by {w} by {h} cm. How many cubic cm is the volume of both?", e ** 3 + l * w * h, f"{e ** 3} + {l * w * h}", wrong={l * w * h: "Left out the cube", 3 * e + l * w * h: "Multiplied the edge by 3", 6 * e * e + l * w * h: "Used the surface area of the cube"})


@template("7.G.B.6", "414ec1", "Volume in a story")
def vol_story(r):
    if r.random() < .5:
        w, h, L = 2 * r.randint(2, 5), r.randint(3, 7), r.randint(6, 14)
        return ask(f"A tent is {L} feet long. Each end is a triangle {w} feet wide and {h} feet tall. How many cubic feet are inside?", w * h * L // 2, f"{w} × {h} ÷ 2 × {L}", wrong={w * h * L: "Did not halve the triangle", w * h // 2: "Found the area of the end only"})
    l, w, h, d = r.randint(10, 25), r.randint(5, 10), r.randint(3, 4), r.randint(1, 2)
    return ask(f"A pool is {l} m long, {w} m wide and {h} m deep. The water stops {d} m below the top. How many cubic meters of water are in it?", l * w * (h - d), f"{l} × {w} × {h - d}", wrong={l * w * h: "Filled it to the top", l * w * d: "Gave the empty part"})


# ---- Adding and subtracting with signs
@template("7.NS.A.1.a", "b9271b", "Changes that cancel")
def cancel(r):
    n = r.randint(3, 60); t, v = r.choice([(f"An elevator goes up {n} floors. Write the change, with its sign, that brings it back to the original floor.", -n), (f"A player loses {n} points. Write the change, with its sign, that brings the score back to its original value.", n), (f"The temperature falls {n}°. Write the change, with its sign, that brings it back to its original value.", n),
                                          (f"A bank balance goes up by ${n}. Write the change, with its sign, that brings it back to its original value.", -n)])
    return ask(t, f"+{n}" if v > 0 else f"–{n}", "Opposite changes add to 0", accept=[str(n)] if v > 0 else [], wrong={f"–{n}" if v > 0 else str(n): "Repeated the change instead of undoing it", "0": "Gave the total, not the change"})


@template("7.NS.A.1.b", "bffbcf", "Adding as a move on a number line")
def add_move(r):
    p, q = signed(r, 1, 9), signed(r, 2, 9)
    if min(p, q) > 0:
        q = -q
    if r.random() < .5:
        return ask(f"Start at {s(p)} on a number line. Add {s(q)}. Where do you land?", s(p + q), f"{abs(q)} to the {'right' if q > 0 else 'left'}", wrong={s(p - q): "Moved the wrong way", s(abs(p) + abs(q)): "Left out the signs"})
    return ask(f"Write the missing number. {nb(f'{s(p)} + __ = {s(p + q)}')}", s(q), f"{abs(q)} to the {'right' if q > 0 else 'left'}", wrong={s(-q): "Right distance, wrong direction", s(2 * p + q): "Added the two numbers"})


@template("7.NS.A.1.b", "67ca75", "A number and its opposite")
def inverse(r):
    x = r.choice([F(signed(r, 2, 40)), F(signed(r, 1, 9), 2), F(signed(r, 1, 11), 4), F(signed(r, 11, 99), 10)]); f = d_ if x.denominator == 10 else s
    return ask(f"What number added to {f(x)} makes 0?", f(-x), "Its opposite", accept=[s(-x)], wrong={f(x): "Gave the same number", s(1 / x): "Turned it upside down", "0": "Gave the total"})


def _rat(r, kinds="idf"):
    k = r.choice(kinds)
    if k == "i":
        return F(signed(r, 2, 15))
    if k == "d":
        return F(signed(r, 11, 95), 10)
    m = r.choice([2, 3, 4, 5, 6, 8]); n = r.choice([x for x in range(1, 4 * m) if gcd(x, m) == 1]); return F(r.choice([-1, 1]) * n, m)


def _same_kind(r):
    k = r.choice("iidf"); x, y = _rat(r, k), _rat(r, k)
    while x == y or x == -y or min(x, y) > 0:
        x, y = _rat(r, k), _rat(r, k)
    return x, y, (d_ if k == "d" else s)


def _br(f, x):
    return f"({f(x)})" if x < 0 else f(x)


@template("7.NS.A.1.c", "5bb0a9", "Distance between two numbers")
def distance(r):
    x, y, f = _same_kind(r)
    if x * y > 0 and r.random() < .6:
        y = -y
    return ask(f"How far apart are {f(x)} and {f(y)} on a number line?", f(abs(x - y)), f"|{f(x)} – {_br(f, y)}|", accept=[s(abs(x - y))], wrong={f(abs(abs(x) - abs(y))) if x * y < 0 else f(abs(x) + abs(y)): "Subtracted without using the signs" if x * y < 0 else "Added, though both are on the same side of 0", f(x + y): "Added the numbers", f(-abs(x - y)): "A distance is not negative"})


@template("7.NS.A.1.c", "348632", "Distance in a story")
def distance_story(r):
    x, y = r.randint(3, 60), r.randint(3, 60); t = r.choice([f"A bird is {x} feet above the water. A fish is {y} feet below the water. How many feet apart are they?", f"It was –{y}° at night and {x}° by day. How many degrees did it rise?", f"One town is {x} m above sea level. Another is {y} m below sea level. How many meters higher is the first?"])
    return ask(t, x + y, f"{x} – (–{y})", wrong={abs(x - y): "Subtracted without using the signs", -(x + y): "A distance is not negative"})


@template("7.NS.A.1.c", "ee4931", "Subtract by adding the opposite")
def add_opposite(r):
    x, y, f = _same_kind(r)
    return ask(f"Write the missing number. {nb(f'{f(x)} – {_br(f, y)} = {f(x)} + __')}", f(-y), "Subtracting is adding the opposite", accept=[s(-y)], wrong={f(y): "Kept the sign the same", f(x - y): "Gave the answer to the subtraction"})


def _sum_wrong(x, y, f):
    v = x + y; w = {f(-v): "Wrong sign", f(abs(x) + abs(y)): "Added without using the signs", f(x - y): "Subtracted instead of adding"}
    return w


@template("7.NS.A.1.d", "685131", "Add numbers with signs")
def add_rat(r):
    if r.random() < .6:
        m = r.choice([3, 4, 5, 7, 8]); a = r.randint(1, m - 1); z = F(signed(r, 1, 9), 2); x, y = F(a, m), F(m - a, m); e = r.choice([1, -1]); z = -abs(z) if e > 0 else z; parts = [e * x, z, e * y]
        return ask(f"Work out {nb(' + '.join([s(parts[0])] + [b(p) for p in parts[1:]]))}", s(sum(parts)), f"{s(e * x)} and {s(e * y)} make {s(e)}", wrong={s(-sum(parts)): "Wrong sign", s(z - e): "Added the whole the wrong way", s(abs(z) + 1): "Added without using the signs", s(z): "Left out the fractions that make a whole"})
    x, y, f = _same_kind(r)
    return ask(f"Work out {nb(f'{f(x)} + {_br(f, y)}')}", f(x + y), "", accept=[s(x + y)], wrong=_sum_wrong(x, y, f))


@template("7.NS.A.1.d", "7aa5ed", "Subtract numbers with signs")
def sub_rat(r):
    x, y, f = _same_kind(r)
    return ask(f"Work out {nb(f'{f(x)} – {_br(f, y)}')}", f(x - y), f"{f(x)} + {_br(f, -y)}", accept=[s(x - y)], wrong={f(x + y): "Added instead of subtracting", f(y - x): "Wrong sign", f(abs(x) - abs(y)): "Subtracted without using the signs"})


@template("7.NS.A.1.d", "ce4afd", "Add and subtract with signs")
def addsub_rat(r):
    k = r.choice("idf"); x, y, z = _rat(r, k), _rat(r, k), _rat(r, k); f = d_ if k == "d" else s
    if k == "f":
        m = x.denominator; y, z = F(signed(r, 1, 2 * m), m), F(signed(r, 1, 3), 2)
    if min(x, y, z) > 0:
        y = -y
    v = x - y + z
    return ask(f"Work out {nb(f'{f(x)} – {_br(f, y)} + {_br(f, z)}')}", f(v), f"{f(x)} + {_br(f, -y)} + {_br(f, z)}", accept=[s(v)], wrong={f(x + y + z): "Added where it says subtract", f(x - y - z): "Subtracted the last number", f(-v): "Wrong sign", f(x - (y + z)): "Added before subtracting"})


# ---- Multiplying and dividing with signs
@template("7.NS.A.2.a", "056c6b", "Signs when multiplying")
def mul_sign(r):
    n = [signed(r, 2, 9) for _ in range(r.choice([2, 2, 3]))]
    if all(x > 0 for x in n):
        n[0] = -n[0]
    v = 1
    for x in n:
        v *= x
    if r.random() < .25:
        k = r.randint(3, 8); e = r.choice([2, 3, 4]) if k < 5 else 2
        return ask(f"Work out {nb(f'(–{k})<super>{e}</super>')}", s((-k) ** e), f"{e} negatives", wrong={s(-((-k) ** e)): "Wrong sign", s(-k * e): "Multiplied by the exponent"})
    return ask(f"Work out {nb(' × '.join([s(n[0])] + [b(x) for x in n[1:]]))}", s(v), f"{qty(sum(x < 0 for x in n), 'negative numbers')}, so the answer is {'negative' if sum(x < 0 for x in n) % 2 else 'positive'}", wrong={s(-v): "Wrong sign", s(sum(n)): "Added instead of multiplying"})


@template("7.NS.A.2.b", "9dd248", "Signs when dividing")
def div_sign(r):
    q, d = signed(r, 2, 12), signed(r, 2, 9)
    if q > 0 and d > 0:
        d = -d
    if r.random() < .4:
        return ask(f"Write the missing number. {nb(f'{s(q * d)} ÷ __ = {s(q)}')}", s(d), f"{s(q * d)} ÷ {b(q)}", wrong={s(-d): "Wrong sign", s(q * d * q): "Multiplied"})
    return ask(f"Work out {nb(f'{s(q * d)} ÷ {b(d)}')}", s(q), f"{b(d)} × {b(q)} = {s(q * d)}", wrong={s(-q): "Wrong sign", s(q * d - d): "Subtracted instead of dividing"})


@template("7.NS.A.2.b", "17876f", "A division as a fraction")
def div_frac(r):
    while True:
        a, d = r.randint(2, 30), r.randint(2, 9)
        if gcd(a, d) == 1 and a != d:
            break
    x, y = r.choice([(-a, d), (a, -d), (-a, -d)]); v = F(x, y)
    if r.random() < .6:
        return ask(f"Write {nb(f'{s(x)} ÷ {b(y)}')} as a fraction or mixed number.", s(v), f"{a} over {d}, {'negative' if v < 0 else 'positive'}", wrong={s(-v): "Wrong sign", s(1 / v): "Turned it upside down"})
    opts = [(f"–{a}/{d}", -1), (f"{a}/(–{d})", -1), (f"(–{a})/(–{d})", 1)]; r.shuffle(opts)
    good = pick_letters([c for c, o in zip("ABC", opts) if o[1] < 0])
    return ask(f"Which are equal to {nb(f'(–{a})/{d}')}? Write all the letters. {listed([o[0] for o in opts])}", good, "One negative sign, anywhere, makes it negative", wrong={"ABC": "Included the one with two negatives", pick_letters([c for c, o in zip('ABC', opts) if o[0].startswith('–')]): "Did not see that the sign can go on the bottom"})


@template("7.NS.A.2.c", "54a463", "Multiply fractions and decimals with signs")
def mul_rat(r):
    if r.random() < .5:
        m = r.choice([3, 4, 5, 6, 7, 8]); a = r.choice([x for x in range(1, m) if gcd(x, m) == 1]); x = F(r.choice([-1, 1]) * a, m); n = F(signed(r, 2, 9)); z = F(m * r.choice([-1, 1]))
        ps = [x, n, z]; v = x * n * z; w = {s(-v): "Wrong sign", s(x * n): "Left out the last number", s(x * n + z): "Added the last number"}
        return ask(f"Work out {nb(' × '.join([s(x), b(n), b(z)]))}", s(v), f"{b(x)} × {b(z)} = {s(x * z)} first", wrong=w)
    x, y = (_rat(r, "f"), _rat(r, "f")) if r.random() < .5 else (F(signed(r, 2, 25), 10), F(signed(r, 2, 12))); f = d_ if y.denominator == 1 else s
    if x > 0 and y > 0:
        x = -x
    return ask(f"Work out {nb(f'{f(x)} × {_br(f, y)}')}", f(x * y), "", accept=[s(x * y)], wrong={f(-x * y): "Wrong sign", f(x + y): "Added instead of multiplying", **({d_(x * y * 10): "Decimal point one place too far right"} if f is d_ else {s(x / y): "Divided instead of multiplying"})})


@template("7.NS.A.2.c", "c48c1c", "Divide fractions and decimals with signs")
def div_rat(r):
    if r.random() < .6:
        x, y = _rat(r, "f"), _rat(r, "f")
        while (x / y).denominator > 12 or abs(x) == abs(y):
            x, y = _rat(r, "f"), _rat(r, "f")
        if x > 0 and y > 0:
            y = -y
        return ask(f"Work out {nb(f'{s(x)} ÷ {b(y)}')}", s(x / y), f"{s(x)} × {b(1 / y)}", wrong={s(-x / y): "Wrong sign", s(x * y): "Multiplied without turning the second fraction over", s(y / x): "Turned over the first fraction instead"})
    v, y = F(signed(r, 11, 99), 10), F(signed(r, 2, 9)); v = -abs(v) if y > 0 else v
    return ask(f"Work out {nb(f'{d_(v * y)} ÷ {b(y)}')}", d_(v), f"{b(y)} × {_br(d_, v)} = {d_(v * y)}", accept=[s(v)], wrong={d_(-v): "Wrong sign", d_(v * 10): "Decimal point one place too far right", d_(v / 10): "Decimal point one place too far left"})


ENDS = [(a, m) for m in (4, 5, 8, 16, 20, 25, 40) for a in range(1, m) if gcd(a, m) == 1]


def _bar(a, m):
    """A repeating decimal as it is printed and the ways to write it, for a one-digit repeat."""
    n, seen, out = a % m, [], ""
    while n and n not in seen:
        seen.append(n); n *= 10; out += str(n // m); n %= m
    i = seen.index(n) if n else len(out)
    return out[:i], out[i:]


@template("7.NS.A.2.d", "2ab6ac", "Write a fraction as a decimal")
def to_dec(r):
    if r.random() < .6:
        a, m = r.choice(ENDS); x = F(a, m); w = r.choice([0, 0, r.randint(1, 5)])
        return ask(f"Write {mixed(w + x)} as a decimal.", d_(w + x), f"{a} ÷ {m}", wrong={dec(w + D(f"0.{a}")): "Wrote the top number after the point", d_(w + x / 10): "Decimal point one place too far left", **({f"{w}.{m // a}" if m % a == 0 else f"{w}.{m}": "Divided the bottom by the top"})})
    a, m = r.choice([(1, 3), (2, 3), (1, 6), (5, 6), (1, 9), (2, 9), (4, 9), (5, 9), (7, 9), (8, 9), (1, 12), (5, 12), (7, 12)]); h, t = _bar(a, m)
    return ask(f"Write {a}/{m} as a decimal. Use “...” if it goes on forever.", f"0.{h}{t * 3}...", f"The {t} repeats", accept=[f"0.{h}{t}̅", f"0.{h}{t * 2}...", f"0.{h}{t * 4}...", f"0.{h}{t}...", f"0.{h}{t * 2}̅"], wrong={f"0.{h}{t}": "Stopped before showing that it repeats", f"0.{a}": "Wrote the top number after the point", f"0.{h}{t * 2}": "Stopped before showing that it repeats"})


@template("7.NS.A.2.d", "0bd082", "Decimals that end and decimals that repeat")
def end_repeat(r):
    e = [(frac(F(a, m)), 1) for a, m in r.sample(ENDS, 2)]; p = [(frac(F(a, m)), 0) for a, m in r.sample([(1, 3), (2, 3), (1, 6), (5, 6), (4, 7), (2, 9), (5, 11), (5, 12), (2, 15), (7, 18)], 2)]; o = e + p; r.shuffle(o); ends = r.random() < .5
    good = pick_letters([c for c, x in zip("ABCD", o) if x[1] == ends]); rest = pick_letters([c for c, x in zip("ABCD", o) if x[1] != ends])
    return ask(f"Which fractions become decimals that {'stop' if ends else 'never stop'}? Write all the letters. {listed([x[0] for x in o])}", good, "Divide, or look at the bottom number: only 2s and 5s in it means the decimal ends", wrong={rest: "Chose the opposite ones", "ABCD": "Chose all of them"})


@template("7.NS.A.2.d", "ffd9dc", "Fractions as decimals in a story")
def dec_story(r):
    a, m = r.choice(ENDS); t = r.choice([f"A drill bit is {a}/{m} inch wide. A label shows it as a decimal. What does it say?", f"{r.choice(KIDS)} makes {a} of {m} shots. Write that as a decimal.", f"A scale shows decimals. {a}/{m} pound of cheese is on it. What does it show?"])
    return ask(t, d_(F(a, m)), f"{a} ÷ {m}", wrong={f"0.{a}": "Wrote the top number after the point", d_(F(a, m) / 10): "Decimal point one place too far left", f"{a}.{m}": "Wrote the two numbers with a point between"})


@template("7.NS.A.3", "2f8040", "Add three numbers with signs")
def add3_math(r):
    x, y, z = F(signed(r, 2, 15)), F(signed(r, 2, 15)), F(signed(r, 1, 9), 2); v = x + y + z
    if min(x, y, z) > 0:
        x = -x; v = x + y + z
    return ask(f"Work out {nb(f'{s(x)} + {b(y)} + {b(z)}')}", s(v), "Add the positives, add the negatives, then join them", accept=[d_(v)], wrong={s(abs(x) + abs(y) + abs(z)): "Added without using the signs", s(-v): "Wrong sign", s(x + y - z): "Wrong sign on the last number"})


@template("7.NS.A.3", "1781e5", "Subtract to find a missing number")
def sub_math(r):
    x, y, f = _same_kind(r)
    return ask(f"How much more is {f(max(x, y))} than {f(min(x, y))}?", f(abs(x - y)), f"{f(max(x, y))} – {_br(f, min(x, y))}", accept=[s(abs(x - y))], wrong={f(x + y): "Added the numbers", f(abs(abs(x) - abs(y))): "Subtracted without using the signs", f(-abs(x - y)): "Subtracted the wrong way round"})


@template("7.NS.A.3", "8c3bf1", "Multiply to find a number")
def mul_math(r):
    m = r.choice([2, 3, 4, 5]); x = F(-r.choice([k for k in range(1, 2 * m) if gcd(k, m) == 1]), m); n = m * signed(r, 2, 9)
    return ask(f"What is {s(x)} times {s(n)}?", s(x * n), f"{s(x)} × {b(n)}", wrong={s(-x * n): "Wrong sign", s(x + n): "Added instead of multiplying", s(F(n) / x): "Divided instead of multiplying"})


@template("7.NS.A.3", "d69891", "Divide to find a number")
def div_math(r):
    x, v = F(signed(r, 2, 9)), F(signed(r, 3, 25), 2)
    if x > 0 and v > 0:
        x = -x
    return ask(f"{s(x)} times a number is {s(x * v)}. What is the number?", s(v), f"{s(x * v)} ÷ {b(x)}", accept=[d_(v)], wrong={s(-v): "Wrong sign", s(x * v - x): "Subtracted instead of dividing", s(x * x * v): "Multiplied instead of dividing"})


@template("7.NS.A.3", "1bff66", "Adding changes in a story")
def add_chg(r):
    a, c, e = r.randint(5, 40), r.randint(5, 50), r.randint(5, 40); who = r.choice(KIDS); t, v = r.choice([(f"{who}'s account is at –${a}. {who} puts in ${c} and then ${e}. What is the balance in dollars?", -a + c + e), (f"A submarine is at –{a} m. It rises {c} m and sinks {e} m. At what depth is it, as a number with a sign?", -a + c - e), (f"A team loses {a} yards, gains {c} and loses {e}. What is the change in all, as a number with a sign?", -a + c - e)])
    return ask(t, s(v), "", accept=[f"–${-v}", f"-${-v}"] if v < 0 else [f"${v}", f"+{v}"], wrong={s(-v): "Wrong sign", a + c + e: "Added without using the signs", s(a + c + e if v == -a + c + e else a + c - e): "Left out the first negative sign"})


@template("7.NS.A.3", "39612e", "Subtracting in a story")
def sub_chg(r):
    a, c = r.randint(2, 25), r.randint(2, 30)
    if r.random() < .5:
        return ask(f"It was {a}° at noon. By midnight it was {a + c}° colder. What was the temperature at midnight?", f"–{c}°", f"{a} – {a + c}", accept=[f"–{c}"], wrong={str(c): "Left out the negative sign", 2 * a + c: "Added instead of subtracting"})
    x, y = (D(n).scaleb(-2) for n in (r.randint(105, 990), r.randint(1005, 2890)))
    return ask(f"{r.choice(KIDS)} has ${x} in an account and spends ${y}. What is the balance in dollars?", f"–{y - x}", f"{x} – {y}", accept=[f"–${y - x}", f"-${y - x}"], wrong={str(y - x): "Left out the negative sign", str(x + y): "Added instead of subtracting"})


@template("7.NS.A.3", "29a985", "Multiplying in a story")
def mul_chg(r):
    n = r.randint(3, 9); x = F(r.randint(3, 15), 2)
    t, v = r.choice([(f"A diver sinks {mixed(x)} feet a minute for {n} minutes. What is the change in the diver's height, as a number with a sign?", -x * n), (f"The temperature changes by –{mixed(x)}° an hour for {n} hours. What is the change in all?", -x * n), (f"A stock loses ${d_(x) if x.denominator > 1 else x}{'0' if x.denominator > 1 else ''} a day for {n} days. What is the change in dollars, as a number with a sign?", -x * n)])
    return ask(t, s(v), f"–{mixed(x)} × {n}", accept=[d_(v), f"{s(v)}°"], wrong={s(-v): "Left out the negative sign", s(-(x + n)): "Added instead of multiplying", s(-x): "Counted only one"})


@template("7.NS.A.3", "d28fda", "Dividing in a story")
def div_chg(r):
    n = r.randint(3, 9); x = F(r.randint(3, 25), 2)
    if (x * n).denominator > 1:
        n += 1
    t = r.choice([f"The temperature falls {x * n}° in {n} hours, the same each hour. What is the change each hour, as a number with a sign?", f"A submarine goes from 0 to –{x * n} meters in {n} equal moves. What is each move, as a number with a sign?", f"A player loses {x * n} points in {n} equal penalties. What is the change each time, as a number with a sign?"])
    return ask(t, f"–{mixed(x)}", f"–{x * n} ÷ {n}", accept=[f"–{d_(x)}", f"–{mixed(x)}°"], wrong={mixed(x): "Left out the negative sign", s(-(x * n - n)): "Subtracted instead of dividing", s(-x * n * n): "Multiplied instead of dividing"})


# ---- Rates and proportions
def _frates(r):
    while True:
        x, y = F(r.randint(1, 9), r.choice([2, 3, 4, 5, 8])), F(r.randint(1, 5), r.choice([2, 3, 4, 6]))
        if x.denominator > 1 and y.denominator > 1 and y < 3 and (x / y).denominator <= 6 and x != y and y != 1:
            return x, y


@template("7.RP.A.1", "84257a 5b1f72", "Unit rates with fractions")
def frac_rate(r):
    x, y = _frates(r)
    return ask(f"Write the missing number. {nb(f'{mixed(x)} : {mixed(y)} = __ : 1')}", mixed(x / y), f"{mixed(x)} ÷ {mixed(y)}", accept=[d_(x / y)] if (x / y).denominator in (1, 2, 4, 5) else [], wrong={mixed(y / x): "Divided the wrong way round", mixed(x * y): "Multiplied instead of dividing"})


@template("7.RP.A.1", "863028", "Unit rates with fractions in a story")
def frac_rate_story(r):
    x, y = _frates(r); who = r.choice(KIDS); e = "" if x <= 1 else "s"; t = r.choice([f"{who} walks {mixed(x)} mile{e} in {mixed(y)} {'hour' if y < 1 else 'hours'}. How many miles is that in one hour?", f"{mixed(x)} cup{e} of flour make{"s" if x <= 1 else ""} {mixed(y)} {'of a batch' if y < 1 else 'batches'}. How many cups make one batch?", f"A tap fills {mixed(x)} gallon{e} in {mixed(y)} {'minute' if y < 1 else 'minutes'}. How many gallons is that in one minute?"])
    return ask(t, mixed(x / y), f"{mixed(x)} ÷ {mixed(y)}", accept=[d_(x / y)] if (x / y).denominator in (1, 2, 4, 5) else [], wrong={mixed(y / x): "Divided the wrong way round", mixed(x * y): "Multiplied instead of dividing"})


@template("7.RP.A.2.a", "539cab", "Find the proportional one")
def which_prop(r):
    a = r.randint(3, 9); q = r.randint(2, 8); n = r.sample(range(2, 9), 2)
    o = [(f"{n[0]} pens ${a * n[0]}, {n[1]} pens ${a * n[1]}", 1), (f"{n[0]} pens ${a * n[0] + q}, {n[1]} pens ${a * n[1] + q}", "Adds a fixed amount, so the price of one changes"), (f"{n[0]} pens ${a * n[0]}, {n[1]} pens ${a * n[0] + n[1] - n[0] if a > 1 else 99}", "Added the same number to both")]
    return choose(r, "In which is the cost of the pens proportional to the number of pens?", o[0][0], {x: w for x, w in o[1:]}, f"${a} each time")


@template("7.RP.A.2.a", "e979a2", "Find the proportional graph")
def prop_graph(r):
    m, lift, bend_y = r.choice([(1, 6, "x*x/3"), (1, 5, "x*x/3"), (2, 2, "x*x/4"), (2, 1, "x*x/4")]); L = ["A", "B", "C"]; r.shuffle(L); right, up_, bend = L
    fig = {"kind": "graph", "x": [0, 6], "y": [0, 12], "ystep": 2, "curves": [{"y": f"{m}*x", "label": right}, {"y": f"0.5*x + {lift}", "label": up_}, {"y": bend_y, "label": bend}], "on_line": True}
    return ask("Which graph shows y proportional to x?", right, "A straight line through (0, 0)", wrong={up_: "A straight line, but it does not start at (0, 0)", bend: "Starts at (0, 0), but it is not straight"}, figure=fig)


@template("7.RP.A.2.a", "dad359", "Find what breaks a proportion")
def prop_table(r):
    k = r.randint(3, 9); xs = sorted(r.sample(range(2, 12), 4)); ys = [k * x for x in xs]; i = r.randrange(4); bad = ys[i] + r.choice([-2, -1, 1, 2]); ys[i] = bad
    return ask("y should be proportional to x. Which value of y is wrong?", bad, f"The others are all {k} times x", wrong={y: "Did not divide y by x in each row" for j, y in enumerate(ys) if j != i} | {k * xs[i]: "Gave the right value instead of the wrong one"}, figure={"kind": "table", "rows": [["x", "y"]] + [[x, y] for x, y in zip(xs, ys)]})


def _k(r):
    return r.choice([F(r.randint(2, 12)), F(r.choice([3, 5, 7, 9]), 2), F(r.choice([1, 3]), 4)])


def _kw(k, x):
    return {mixed(1 / k): "Divided x by y instead of y by x", mixed(k * x): "Gave a value of y", mixed(abs(k * x - x)): "Subtracted instead of dividing"}


@template("7.RP.A.2.b", "3c7dcf", "Unit rate in an equation")
def k_eq(r):
    k = _k(r); t = r.choice([("d", "t", "miles", "hour"), ("c", "n", "dollars", "ticket"), ("w", "m", "liters", "minute")])
    return ask(f"{nb(f'{t[0]} = {mixed(k)}{t[1]}' if k.denominator == 1 else f'{t[0]} = {mixed(k)} × {t[1]}')}, where {t[0]} is {t[2]} and {t[1]} is the number of {t[3]}s. How many {t[2]} for one {t[3]}?", mixed(k), f"Put 1 in for {t[1]}", accept=[d_(k)], wrong={mixed(1 / k): "Turned it upside down", "1": "Gave the number of " + t[3] + "s"})


@template("7.RP.A.2.b", "a205a8", "Unit rate in a table")
def k_table(r):
    k = _k(r); xs = sorted(r.sample([x * k.denominator for x in range(2, 9)], 3)); c = r.choice([("hours", "miles"), ("bags", "pounds"), ("x", "y")])
    q = "y is proportional to x. What is y when x is 1?" if c[0] == "x" else f"How many {c[1]} for one {c[0][:-1]}?"
    return ask(q, mixed(k), f"{mixed(k * xs[0])} ÷ {xs[0]}", accept=[d_(k)], wrong=_kw(k, xs[0]), figure={"kind": "table", "rows": [list(c)] + [[x, mixed(k * x)] for x in xs]})


@template("7.RP.A.2.b", "5ec9f6", "Unit rate in a graph")
def k_graph(r):
    k = r.choice([F(1, 2), F(2), F(3), F(4), F(5), F(3, 2), F(5, 2)]); top = 6 * k; st = max(1, int(-(-top // 8))); hi = int(-(-top // st)) * st; x = r.choice([t for t in (2, 4) if (k * t) % st == 0] or [4])
    while (k * x) % st:
        x += 1
        if x > 6:
            return k_graph(r)
    fig = {"kind": "graph", "x": [0, 6], "y": [0, hi], "ystep": st, "curves": [f"{float(k)}*x"], "points": {"P": [x, float(k * x) if (k * x).denominator > 1 else int(k * x)]}}
    return ask("What is y when x is 1?", mixed(k), f"P is ({x}, {mixed(k * x)}), and {mixed(k * x)} ÷ {x}", accept=[d_(k)], wrong=_kw(k, x), figure=fig)


@template("7.RP.A.2.b", "8c8b40", "Unit rate in words")
def k_words(r):
    k = _k(r); n = k.denominator * r.randint(2, 6); t, q = r.choice([(f"{n} pounds of apples cost {cash(k * n)}", "How many dollars is one pound"), (f"A printer makes {mixed(k * n)} pages in {n} seconds", "How many pages is that in one second"), (f"A snail goes {mixed(k * n)} cm in {n} minutes", "How many cm is that in one minute")])
    return ask(f"{t}. {q}?", mixed(k), f"{mixed(k * n)} ÷ {n}", accept=[d_(k)], wrong=_kw(k, n))


@template("7.RP.A.2.b", "e92764", "Unit rate in a diagram")
def k_diag(r):
    a = r.randint(2, 5); k = r.choice([F(x, a) for x in range(1, 20) if x != a and gcd(x, a) == 1]); p = int(k * a); u = r.choice([("cups", "grams"), ("cans", "dollars"), ("steps", "feet")])
    rows = [[u[0], 0, a, 2 * a, 3 * a], [u[1], 0, p, 2 * p, 3 * p]]
    return ask(f"How many {u[1]} for one {u[0][:-1]}?", mixed(k), f"{p} ÷ {a}", accept=[d_(k)] if a in (2, 4, 5) else [], wrong={mixed(1 / k): "Divided the wrong way round", p: "Gave the first value", **({p - a: "Subtracted"} if p > a else {})}, figure={"kind": "table", "rows": rows})


@template("7.RP.A.2.c", "0070d7", "Write a proportional equation")
def prop_eq(r):
    k = _k(r); n = k.denominator * r.randint(2, 6); st, y, x, yn, xn = r.choice([(f"{n} tickets cost {cash(k * n)}.", "c", "t", "dollars", "tickets"), (f"A pump moves {mixed(k * n)} liters in {n} minutes.", "w", "m", "liters", "minutes"), (f"A snail goes {mixed(k * n)} inches in {n} minutes.", "d", "m", "inches", "minutes")])
    e = f"{y} = {mixed(k)}{x}" if k.denominator == 1 else f"{y} = {d_(k)}{x}"; fr = [] if k.denominator == 1 else [f"{y} = {frac(k)}{x}"]
    return ask(f"{st} {y} is the {yn} for {x} {xn}. Write an equation that starts {nb(f'{y} =')}", e, f"{mixed(k * n)} ÷ {n} = {mixed(k)}", accept=[e.split(" = ")[1], " = ".join(e.split(" = ")[::-1])] + fr, wrong={f"{x} = {d_(k)}{y}": "Swapped the two letters", f"{y} = {mixed(k * n)}{x}": "Did not find the amount for one", f"{y} = {x} + {mixed(k * n - n)}" if k * n > n else f"{y} = {x}": "Added instead of multiplying"})


@template("7.RP.A.2.d", "7829e9", "What a point on the graph means")
def point_means(r):
    k = r.randint(4, 30); x = r.randint(2, 9); t = r.choice([("hours", "miles driven"), ("tickets", "dollars"), ("minutes", "liters")])
    return choose(r, f"On a graph, x is {t[0]} and y is {t[1]}. What does ({x}, {k * x}) mean?", f"{x} {t[0]} go with {k * x} {t[1]}", {f"{k * x} {t[0]} go with {x} {t[1]}": "Swapped the two coordinates", f"{x} {t[1]} for each {t[0][:-1]}": "Took it as the amount for one"}, "")


@template("7.RP.A.2.d", "db5f10", "The point where x is 1")
def point_one(r):
    k = r.randint(3, 25); x, n = r.randint(2, 9), r.randint(3, 9); t = r.choice([("hours", "miles", "hour"), ("tickets", "dollars", "ticket"), ("minutes", "liters", "minute")])
    if r.random() < .5:
        return ask(f"A graph of {t[1]} (y) against {t[0]} (x) is a straight line from (0, 0) through (1, {k}). How many {t[1]} go with {n} {t[0]}?", k * n, f"{k} for each {t[2]}", wrong={k + n - 1: "Added the same number to both", k + n: "Added", k: "Gave the amount for one"})
    return ask(f"A graph of {t[1]} (y) against {t[0]} (x) is a straight line from (0, 0) through ({x}, {k * x}). What is y at the point (1, y)?", k, f"{k * x} ÷ {x}", wrong={k * x - x + 1: "Subtracted the same number from both", k * x: "Gave the y of the other point", 1: "Gave x"})


@template("7.RP.A.2.d", "9ff22c", "The point (0, 0)")
def point_zero(r):
    t, right, bad = r.choice([("x is hours worked and y is dollars earned", "0 hours earns $0", ["$0 is earned every hour", "the work took 0 hours to find"]), ("x is gallons of gas and y is the cost", "0 gallons costs $0", ["gas is free", "1 gallon costs $0"]), ("x is minutes and y is liters in a tub", "the tub is empty at the start", ["no water goes in each minute", "the tub is empty after 1 minute"]),
                              ("x is seconds and y is meters run", "0 meters are run in 0 seconds", ["the runner never moves", "1 second is 0 meters"]), ("x is boxes and y is pens", "0 boxes hold 0 pens", ["each box is empty", "1 box holds 0 pens"])])
    return choose(r, f"On a graph, {t}. What does (0, 0) mean?", right, {x: "Took it as the amount for one" for x in bad}, "")


@template("7.RP.A.3", "da9fc2", "Ratio problems with more than one step")
def ratio_steps(r):
    a, c = r.sample(range(2, 8), 2)
    while gcd(a, c) > 1:
        a, c = r.sample(range(2, 8), 2)
    k = r.randint(3, 9); x, y = r.choice([("red", "blue"), ("green", "white"), ("gold", "silver")])
    if r.random() < .6:
        return ask(f"There are {a} {x} beads for every {c} {y} beads, and {k * (a + c)} beads in all. How many are {y}?", k * c, f"{k * (a + c)} ÷ {a + c} = {k} groups", wrong={k * a: f"Found the {x} beads", k: "Found the number of groups and stopped", s(F(k * (a + c), c)): f"Divided by {c}, not by {a + c}"})
    d = abs(a - c); more, less = (x, y) if a > c else (y, x)
    return ask(f"There are {a} {x} beads for every {c} {y} beads, and {d * k} more {more} than {less}. How many beads are there in all?", k * (a + c), f"{d * k} ÷ {d} = {k} groups", wrong={k * max(a, c): f"Found only the {more} beads", k: "Found the number of groups and stopped", d * k + a + c: "Added the numbers"})


@template("7.RP.A.3", "fda5f0", "Percent problems with more than one step")
def pct_steps(r):
    P = 20 * r.randint(2, 15); p, q = r.choice([10, 15, 20, 25, 30, 40, 50]), r.choice([5, 10, 20, 25]); k = r.randrange(4)
    f = lambda x: d_(x)
    if k == 0:
        v = F(P) * (100 + p) * (100 - q) / 10000; one = F(P) * (100 + p) / 100
        return ask(f"A ${P} game goes up {p}% in price. Then the new price is cut by {q}%. How many dollars is it now?", f(v), f"{f(one)} × {f(F(100 - q, 100))}", wrong={f(F(P) * (100 + p - q) / 100): "Took both percents of the first price", f(one): "Stopped after the first change", f(one - q): "Took the percent as dollars"})
    if k == 1:
        v = F(P) * (100 - p) * (100 + q) / 10000; one = F(P) * (100 - p) / 100
        return ask(f"A ${P} coat is {p}% off. Then {q}% tax is added. How many dollars is that in all?", f(v), f"{f(one)} × {f(F(100 + q, 100))}", wrong={f(F(P) * (100 - p + q) / 100): "Took both percents of the first price", f(one): "Left out the tax", f(one + q): "Took the percent as dollars"})
    if k == 2:
        n = P * (100 + p) // 100 if P * (100 + p) % 100 == 0 else None
        if n:
            return ask(f"A club grows from {P} members to {n}. What percent did it go up?", p, f"{n - P} ÷ {P}", accept=[f"{p}%"], wrong={n - P: "Gave the number of members, not the percent", 100 + p: "Compared the new number with the old, not the change", s(F(100 * (n - P), n)): "Divided by the new number"})
    v = F(P) * (100 - p) / 100
    return ask(f"After {p}% off, a bike costs {cash(v)}. How many dollars was it before?", P, f"{f(v)} ÷ {f(F(100 - p, 100))}", wrong={f(v * (100 + p) / 100): f"Added {p}% of the lower price", f(v + p): "Took the percent as dollars", f(F(v) * 100 / p): f"Took it as {p}% of the price"})


# ---- Samples
# (who is asked and why, groups that are not like everyone)
# (what you want to know, who is asked, who "everyone" is, groups that lean one way)
POP = [("which lunch students at your school like best", "students", "the whole school", ["in the pizza line", "in the cooking club", "from one class"]),
       ("how people in your town get to work", "people", "the whole town", ["at the train station", "from one store", "in a parking lot"]),
       ("which sport students at your school like best", "students", "the whole school", ["on the soccer team", "at a tennis match", "on the swim team"])]


@template("7.SP.A.1", "3b3c20", "A fair sample")
def fair_sample(r):
    (goal, who, whole, bad), n = r.choice(POP), r.choice([20, 25, 30, 40, 50])
    return choose(r, f"You want to know {goal}. Who should you ask?", f"{n} at random from {whole}", {f"{n} {x}": "That group is not like everyone, so its answers would lean one way" for x in r.sample(bad, 2)}, "Everyone has the same chance of being picked")


@template("7.SP.A.1", "f26b66", "Random samples")
def random_sample(r):
    n = r.choice([200, 300, 400, 500]); k = n // 10; g = r.choice([4, 5, 6, 7])
    return ask(f"A school has {n} students. {g} in every 10 ride the bus. {k} students are picked at random. About how many of them ride the bus?", k * g // 10, f"{g}/10 of {k}", wrong={n * g // 10: "Used the whole school, not the sample", g: "Gave the number in every 10", k - k * g // 10: "Found those who do not ride"})


@template("7.SP.A.2", "c5ae0d", "Use a sample to estimate")
def use_sample(r):
    n = r.choice([20, 25, 40, 50]); a = r.randint(3, n - 5); N = n * r.randint(6, 30)
    # (who, what the sample shows, what you would expect of everyone)
    t = r.choice([("students", "walk to school", "to walk to school"), ("bulbs", "do not work", "not to work"),
                  ("fish", "are trout", "to be trout"), ("voters", "want a new park", "to want a new park")])
    return ask(f"In a random sample of {n} {t[0]}, {a} {t[1]}. How many of all {big(N)} {t[0]} would you expect {t[2]}?", a * N // n, f"{a}/{n} × {N}", wrong={a + N - n: "Added the same number to both", (n - a) * N // n: "Found the others", N // n: "Found how many samples fit"})


@template("7.SP.A.2", "78dd86", "Samples differ")
def samples_vary(r):
    n = r.choice([20, 25, 50]); m = r.randint(6, n - 8); d = r.randint(1, 3); v = [m - d, m, m + d]; r.shuffle(v); k = r.randint(8, 20)
    return ask(f"Three samples of {n} seeds have {v[0]}, {v[1]} and {v[2]} that grow. Use their mean. About how many of {n * k} seeds would grow?", m * k, f"The mean is {m} of {n}", wrong={m: "Found the mean and stopped", v[0] * k if v[0] != m else v[1] * k: "Used only one sample", sum(v) * k: "Added the samples together"})


# ---- Comparing two groups
@template("7.SP.B.3", "5f41fb", "Compare a gap with the spread")
def gap_mad(r):
    d = r.randint(2, 6); k = r.choice([F(1, 2), 1, F(3, 2), 2, F(5, 2), 3, 4]); a = r.randint(20, 60); g = F(d) * k; t = r.choice(["heights in inches", "quiz scores", "minutes"])
    return ask(f"Two groups have means of {a} and {mixed(a + g)} ({t}). Each has a mean absolute deviation of {d}. The gap between the means is how many times {d}?", mixed(F(k)), f"{mixed(g)} ÷ {d}", accept=[d_(k)], wrong={mixed(g): "Found the gap and stopped", mixed(g * d): "Multiplied instead of dividing", mixed(F(d) / g) if g else 0: "Divided the wrong way round"})


def _two_dots(r, gap):
    lo = r.randint(0, 5); base = [0, 1, 1, 2, 2, 2, 3, 3, 4]; p, q = [lo + x for x in base], [lo + gap + x for x in base]
    return lo, p, q, {"kind": "dotplots", "data": {"A": p, "B": q}, "min": lo, "max": lo + 12 if gap > 5 else lo + 9, "step": 1}


@template("7.SP.B.3", "5f4341", "How much two groups overlap")
def overlap(r):
    gap = r.choice([1, 2, 2, 3, 3, 4, 5]); lo, p, q, fig = _two_dots(r, gap); hi = max(p); v = sum(x <= hi for x in q)
    return ask("How many dots in B are at or below the greatest dot in A?", v, f"The greatest in A is {hi}", wrong={sum(x < hi for x in q): f"Left out the dots at {hi}", len(q) - v: "Counted the dots past A", len(q) if v != len(q) else 0: "Counted every dot in B"}, figure=fig)


@template("7.SP.B.3", "a6f3f9", "Which data are more spread out")
def spread_out(r):
    m = r.randint(20, 40); ds = r.sample(range(1, 9), 3); sets = [f"{m - d}, {m}, {m + d}" for d in ds]; most = r.random() < .5; i = ds.index(max(ds) if most else min(ds)); j = ds.index(min(ds) if most else max(ds))
    return ask(f"Which data have the {'greatest' if most else 'least'} mean absolute deviation? {listed(sets)}", "ABC"[i], f"Each mean is {m}. Mean of the distances from it: " + ", ".join(f"{'ABC'[k]} ({d} + 0 + {d}) ÷ 3 = {mixed(F(2 * d, 3))}" for k, d in enumerate(ds)), wrong={"ABC"[j]: "Chose the opposite", **{"ABC"[k]: "Did not compare the distances from the mean" for k in range(3) if k not in (i, j)}})


@template("7.SP.B.4", "60a652", "Compare two groups")
def compare_groups(r):
    m1, m2 = r.sample([10, 15, 20, 25], 2); p, q = [m1 - 8, m1 - 4, m1, m1 + 3, m1 + 7], [m2 - 6, m2 - 3, m2, m2 + 4, m2 + 9]
    fig = {"kind": "boxplots", "data": {"A": p, "B": q}, "min": 0, "max": 35, "step": 5, "median": True}
    return ask("How much greater is the greater median?", abs(m1 - m2), f"{max(m1, m2)} – {min(m1, m2)}", wrong={max(m1, m2): "Gave the greater median", abs(p[4] - q[4]): "Compared the greatest values", m1 + m2: "Added the medians"}, figure=fig)


# ---- Chance
@template("7.SP.C.5", "f9c7d9", "Order chances")
def order_chance(r):
    pool = [("1/10", F(1, 10)), ("0.5", F(1, 2)), ("3/4", F(3, 4)), ("90%", F(9, 10)), ("0.05", F(1, 20)), ("1/3", F(1, 3)), ("60%", F(3, 5)), ("0.2", F(1, 5)), ("7/8", F(7, 8)), ("45%", F(9, 20))]; o = r.sample(pool, 3)
    return ordered(r, "These are chances of rain. Order them from least likely to most likely.", [x[0] for x in o], [x[1] for x in o], "Write them all as decimals", "Ordered from most likely to least")


@template("7.SP.C.5", "96be5b", "Numbers that can be a probability")
def can_be(r):
    ok = r.sample(["0.3", "7/8", "0", "1", "45%", "1/6", "0.99", "2/5"], 2); no = r.sample(["1.2", "5/4", "–0.5", "120%", "3", "–1/2"], 2); o = [(x, 1) for x in ok] + [(x, 0) for x in no]; r.shuffle(o); g = [c for c, x in zip("ABCD", o) if x[1]]
    w = {pick_letters([c for c in "ABCD" if c not in g]): "Chose the ones that cannot be", "ABCD": "Chose all of them"}
    ends = [c for c, x in zip("ABCD", o) if x[0] in "01" and x[1]]
    if len(ends) == 1:
        w[pick_letters([c for c in g if c not in ends])] = "Left out 0 or 1: those are impossible and certain"
    return ask(f"Which could be a probability? Write all the letters. {listed([x[0] for x in o])}", pick_letters(g), "From 0 to 1", wrong=w)


@template("7.SP.C.6", "0abcb1", "Predict how many times")
def predict(r):
    n = 60 * r.randint(1, 10); t, p = r.choice([("A number cube is rolled {} times. About how many times will it land on 5?", F(1, 6)), ("A coin is flipped {} times. About how many heads will there be?", F(1, 2)), ("A number cube is rolled {} times. About how many times will it land on 1 or 2?", F(1, 3)), ("A spinner with 5 equal parts is spun {} times. One part is red. About how many times will it land on red?", F(1, 5))])
    return ask(t.format(n), mixed(n * p), f"{frac(p)} × {n}", wrong={mixed(n * (1 - p)): "Found how many times it will not", **({mixed(n * p / 2): "Counted only one of the two numbers"} if p == F(1, 3) else {}), frac(p): "Gave the chance, not the number of times"} if p != F(1, 2) else {frac(p): "Gave the chance, not the number of times", n: "Gave the number of flips"})


@template("7.SP.C.6", "5069fa", "More tries give a better estimate")
def more_trials(r):
    n = r.choice([20, 40, 50]); big_ = n * r.choice([10, 20]); p = r.choice([F(1, 5), F(3, 10), F(2, 5), F(3, 5)]); a, c = int(n * p) + r.choice([-3, 3, 4]), int(big_ * p)
    return ask(f"A bent coin lands heads {a} times in {n} flips, then {c} times in {big_} flips. Use the better test. What is the chance of heads?", frac(p), f"{c}/{big_}: more flips give a better estimate", accept=[d_(p), f"{int(p * 100)}%"], wrong={frac(F(a, n)): "Used the test with fewer flips", "1/2": "Took it as a fair coin", frac(F(a + c, n + big_)): "Joined the two tests"})


COL = ["red", "blue", "green"]


def _spin(r):
    n = r.choice([5, 6, 8, 10]); a = r.randint(1, n - 3); c = r.randint(1, n - a - 1); parts = ["R"] * a + ["B"] * c + ["G"] * (n - a - c); r.shuffle(parts); return n, a, c, {"kind": "spinner", "parts": parts}


@template("7.SP.C.7.a", "7752d0", "Equal chances")
def equal_chance(r):
    n = r.choice([4, 5, 6, 8, 10, 12]); fig = {"kind": "spinner", "parts": list(range(1, n + 1))}
    return ask("The parts are equal. What is the chance of landing on each one?", f"1/{n}", f"{n} equal parts", accept=[d_(F(1, n))] if n in (4, 5, 8, 10) else [], wrong={n: "Counted the parts", f"1/{n - 1}": "Compared one part with the others", "1/2": "Took it as half and half"}, figure=fig)


@template("7.SP.C.7.a", "f578a7", "Chance with equal parts")
def chance(r):
    if r.random() < .5:
        n, a, c, fig = _spin(r); v = F(a, n)
        return ask("What is the chance of landing on R?", frac(v), f"{a} of {n} parts", accept=[f"{a}/{n}"], wrong={frac(F(a, n - a)): "Compared R with the other parts", "1/3": "Counted the letters, not the parts", frac(1 - v): "Found the chance of missing R"}, figure=fig)
    a, c, e = r.randint(2, 9), r.randint(2, 9), r.randint(1, 6); t = a + c + e; miss = r.random() < .4; v = F(a, t)
    return ask(f"A bag has {a} red, {c} blue and {e} green marbles. One is picked without looking. What is the chance it is {'not ' if miss else ''}red?", frac(1 - v if miss else v), f"{t - a if miss else a} of {t}", wrong={frac(v if miss else 1 - v): "Found the opposite chance", frac(F(a, t - a)): "Compared red with the others", "1/3": "Counted the colors, not the marbles"})


@template("7.SP.C.7.b", "ea0959", "Chance from what happened")
def observed(r):
    n = r.choice([20, 25, 40, 50, 80, 100]); a = r.randint(3, n // 2); c = r.randint(3, n - a - 3); N = n * r.randint(2, 10); t = r.choice([("cup", "lands on its side", "upside down", "right way up"), ("thumbtack", "lands point up", "point down", "on its side")])
    if r.random() < .5:
        return ask(f"A {t[0]} is tossed {n} times. It {t[1]} {a} times. Use this to estimate the chance that it {t[1]}.", frac(F(a, n)), f"{a} of {n}", accept=[d_(F(a, n)), f"{a}/{n}"], wrong={frac(1 - F(a, n)): "Found the opposite chance", "1/2": "Took the two results as equally likely", frac(F(a, n - a)): "Compared it with the other tosses"})
    return ask(f"A {t[0]} is tossed {n} times. It {t[1]} {a} times. About how many times would it do that in {N} tosses?", a * N // n, f"{a}/{n} × {N}", wrong={a: "Gave the number in the first test", (n - a) * N // n: "Found the other tosses", N // 2: "Took the two results as equally likely"})


@template("7.SP.C.7.b", "25cdf6", "Chances that are not equal")
def unequal(r):
    a, c = r.choice([5, 10, 15, 20, 25, 30, 35]), r.choice([10, 15, 20, 25, 30, 40]); e = 100 - a - c
    if r.random() < .6:
        return ask(f"A spinner lands on red {a}% of the time and on blue {c}%. The rest is green. What is the chance of green, as a percent?", f"{e}%", f"100 – {a} – {c}", accept=[str(e), d_(F(e, 100))], wrong={f"{a + c}%": "Found red or blue", "33%": "Took the colors as equally likely", f"{100 - a}%": "Left out blue"})
    k = r.choice([2, 3, 4]); return ask(f"A coin is bent so heads is {k} times as likely as tails. What is the chance of heads?", f"{k}/{k + 1}", f"{k} parts of {k + 1}", wrong={f"1/{k}": "Wrote the number of times as a fraction", f"1/{k + 1}": "Found the chance of tails", "1/2": "Took it as a fair coin", f"{k - 1}/{k}" if k > 2 else "1/4": "Used the wrong number of parts"})


@template("7.SP.C.8.a", "d4d78b", "Chance of two things together")
def both(r):
    k = r.randrange(4)
    if k == 0:
        return ask(r.choice(["Two coins are flipped. What is the chance of two heads?", "Two coins are flipped. What is the chance of two tails?"]), "1/4", "1 of 4 equally likely results", accept=["0.25", "25%"], wrong={"1/3": "Counted two heads, two tails and one of each as equally likely", "1/2": "Used one coin"})
    if k == 1:
        n = r.randint(1, 6)
        return ask(f"A coin is flipped and a number cube is rolled. What is the chance of heads and a {n}?", "1/12", "1 of 12 equally likely results", wrong={"1/8": "Added 2 and 6 instead of multiplying", "2/3": "Added the chances", "1/6": "Left out the coin"})
    if k == 2:
        t = r.randint(3, 11); w = 6 - abs(t - 7)
        return ask(f"Two number cubes are rolled. What is the chance that the total is {t}?", frac(F(w, 36)), f"{w} of 36 results", accept=[f"{w}/36"], wrong={"1/11": "Took every total as equally likely", "1/36": "Counted only one way" if w > 1 else "", frac(F((w + 1) // 2, 36)) if w > 1 else "1/12": "Counted each pair once, not both ways round"})
    n, a = r.choice([3, 4, 5]), r.randint(1, 2); v = F(a, n) ** 2
    return ask(f"A spinner has {n} equal parts, and {a} {'is' if a == 1 else 'are'} red. It is spun twice. What is the chance of red both times?", frac(v), f"{a}/{n} × {a}/{n}", wrong={frac(F(a, n)): "Used one spin", frac(min(2 * F(a, n), F(99, 100))): "Added the chances", frac(F(a, 2 * n)): "Multiplied only the bottom"})


ITEMS = [("shirts", "pairs of pants", "outfits"), ("soups", "sandwiches", "lunches"), ("cones", "flavors", "ice creams"), ("colors", "sizes", "kinds of hat")]


@template("7.SP.C.8.b", "2ee840", "Count all the results")
def count_space(r):
    if r.random() < .5:
        x, y, z = r.choice(ITEMS); a, c = r.randint(2, 6), r.randint(2, 6)
        return ask(f"There are {a} {x} and {c} {y}. How many different {z} with one of each are there?", a * c, f"{a} × {c}", wrong={a + c: "Added instead of multiplying", max(a, c): "Counted only one kind"})
    t, v, w = r.choice([("Three coins are flipped. Count every possible result, such as H, H, T.", 8, 6), ("A coin is flipped and a number cube is rolled. How many possible results are there?", 12, 8), ("Two number cubes are rolled, one red and one blue. How many possible results are there?", 36, 12), ("Four coins are flipped. Count every possible result, such as H, H, T, T.", 16, 8)])
    return ask(t, v, "Multiply the number of results of each", wrong={w: "Added instead of multiplying"})


@template("7.SP.C.8.b", "e4c730", "Finish a list of results")
def finish_list(r):
    a = r.sample("ABCD", 2); n = r.choice([2, 3]); full = [f"{x}{k}" for x in a for k in range(1, n + 1)]; m = r.choice(full); L = [x for x in full if x != m]; r.shuffle(L)
    if r.random() < .5:
        return ask(f"A spinner lands on {a[0]} or {a[1]}. A card shows {', '.join(map(str, range(1, n)))} or {n}. The results are {', '.join(L)} and one more. Which one is missing?", m, "Each letter goes with each number", accept=[m[::-1], f"{m[0]} {m[1]}"], wrong={L[0]: "That one is in the list", f"{a[0]}{a[1]}": "Joined two letters"})
    c = ["HH", "HT", "TH", "TT"]; m = r.choice(c); L = [x for x in c if x != m]; r.shuffle(L)
    return ask(f"A coin is flipped twice. H is heads and T is tails. The results are {', '.join(L)} and one more. Which one is missing?", m, "The order of the flips counts", accept=[f"{m[0]}, {m[1]}", f"{m[0]} {m[1]}"], wrong={L[0]: "That one is in the list", L[1]: "That one is in the list"})


@template("7.SP.C.8.b", "e7cdb7", "Pick out results")
def pick_results(r):
    t = r.randint(3, 10); w = 6 - abs(t - 7)
    if r.random() < .5:
        return ask(f"A red and a blue number cube are rolled. How many of the results have a total of {t}?", w, f"Such as {', '.join(f'{x} and {t - x}' for x in range(max(1, t - 6), min(6, t - 1) + 1))}", wrong={(w + 1) // 2: "Counted each pair once, not both ways round", t: "Gave the total", 1: "Found only one"})
    k = r.choice([1, 2]); c = {1: 3, 2: 3}[k]
    return ask(f"A coin is flipped three times. How many of the 8 results have exactly {k} head{'s' * (k > 1)}?", c, "HTT, THT, TTH" if k == 1 else "HHT, HTH, THH", wrong={1: "Did not count the different orders", k: "Gave the number of heads" if k == 2 else "Did not count the different orders", 4: "Included a result with a different number of heads"})


@template("7.SP.C.8.b", "8eb843", "Do the same thing twice")
def twice(r):
    n = r.randint(3, 8)
    if r.random() < .5:
        return ask(f"A spinner with {n} equal parts is spun twice. How many possible results are there, counting the order?", n * n, f"{n} × {n}", wrong={2 * n: "Added instead of multiplying", n: "Counted one spin", n * (n - 1): "Left out getting the same part twice"})
    return ask(f"A spinner has parts 1 to {n}. It is spun twice. How many of the {n * n} results have the same number both times?", n, "1 and 1, 2 and 2, and so on", wrong={1: "Counted only one", 2 * n: "Counted each one twice", n * n - n: "Counted the results that differ"})


@template("7.SP.C.8.c", "88b140", "Use a simulation")
def simulate(r):
    p = r.choice([2, 3, 4]); trials = [[r.randint(0, 9) for _ in range(2)] for _ in range(10)]; hit = lambda t: all(x < p * 2 for x in t); v = sum(map(hit, trials))
    while not 1 <= v <= 8:
        trials = [[r.randint(0, 9) for _ in range(2)] for _ in range(10)]; v = sum(map(hit, trials))
    L = ", ".join(f"{a}{c}" for a, c in trials); one = sum(any(x < p * 2 for x in t) for t in trials)
    return ask(f"In a list of random digits, 0 to {2 * p - 1} mean a goal. Each pair is two kicks: {L}. Use the 10 pairs to estimate the chance of two goals in two kicks.", frac(F(v, 10)), f"{v} of the 10 pairs {'has' if v == 1 else 'have'} two goals", accept=[f"{v}/10", d_(F(v, 10)), f"{10 * v}%"], wrong={frac(F(one, 10)): "Counted pairs with at least one goal", frac(F(sum(x < 2 * p for t in trials for x in t), 20)): "Counted single kicks, not pairs", frac(F(10 - v, 10)): "Counted the pairs that miss"})


# ---- Kinds of question from Illustrative Mathematics and Eureka Math (written here)
@template("7.EE.B.4.a", "9d36a7", "Solve p(x + q) = r from a tape diagram")
def tape_2step(r):
    k, x, c = r.randint(2, 5), r.randint(2, 12), r.randint(1, 9)
    t = k * (x + c)
    return ask("The tape diagram shows equal parts. What is x?", x, f"{t} ÷ {k} = {x + c}, then take away {c}",
               wrong={x + c: f"Found x + {c}, not x", **({(t - c) // k: f"Took away {c} before sharing"} if (t - c) % k == 0 else {})},
               figure={"kind": "tape", "bars": [[{"label": f"x + {c}", "w": 1} for _ in range(k)]], "total": str(t)})


@template("7.RP.A.3", "fda5f0", "Percent increase and decrease")
def pct_change(r):
    p = r.choice([10, 20, 25, 30, 40, 50, 75]); P = 20 * r.randint(2, 15); up = r.random() < .5 or p == 75
    n = P * (100 + p) // 100 if up else P * (100 - p) // 100
    if r.random() < .5:
        thing = r.choice(["bike", "game", "jacket", "lamp"])
        return ask(f"A ${P} {thing} {f'goes up in price by {p}%' if up else f'is on sale for {p}% off'}. What is the new price, in dollars?",
                   n, f"{P} × {d_(F(100 + p if up else 100 - p, 100))}", wrong={P * p // 100: "Gave the change, not the new price", (P + p if up else P - p): "Took the percent as dollars"})
    what = r.choice([("A team scored", "points"), ("A school had", "students"), ("A farm grew", "pumpkins")])
    wrong = {abs(n - P): "Gave the change, not the percent"}
    if 100 * abs(n - P) % n == 0 and 100 * abs(n - P) // n != p:
        wrong[100 * abs(n - P) // n] = "Divided by the new number, not the old one"
    return ask(f"{what[0]} {P} {what[1]} last year and {n} this year. By what percent did it go {'up' if up else 'down'}?", p, f"{abs(n - P)} ÷ {P}",
               accept=[f"{p}%"], wrong=wrong)
