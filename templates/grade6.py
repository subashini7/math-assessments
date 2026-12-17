"""Grade 6. Short wording, and nothing that only asks for a definition.

An answer with a letter in it is marked by its value, so "4n + 8" and "4(n + 2)" are the
same to the marker. Questions about the form itself ask for a missing number instead.
"""
from decimal import Decimal as D
from fractions import Fraction as F
from math import gcd, lcm

import pictures
from templates import *
from templates import nb

dec, frac, mixed = lib.dec, lib.frac, lib.mixed
LETTERS = "abcdkmnpt"


def big(n):
    return f"{n:,}"


def up(b, k):
    return f"{b}<super>{k}</super>"


def neg(n):
    return f"–{abs(n)}" if n < 0 else str(n)


def pt(x, y):
    return f"({neg(x)}, {neg(y)})"


def equations(*forms):
    """An equation both ways round, with the times sign written or not."""
    out = []
    for f in forms:
        l, r_ = f.split(" = ")
        out += [f"{l} = {r_}", f"{r_} = {l}"]
    return list(dict.fromkeys(out))


def pick_letters(good, n=4):
    return ", ".join(x for x in "ABCDEFGH"[:n] if x in good)


def listed(opts):
    return nb("  ").join(nb(f"{a}: {o}") for a, o in zip("ABCD", opts))


def ordered(r, stem, shown, values, why, mistake, alt=None):
    """Put three things in order; answered with letters P, Q, R."""
    o = [x for _, x in sorted(zip(values, "PQR"))]
    wrong = {", ".join(o[::-1]): mistake}
    if alt:
        w = [x for _, x in sorted(zip(alt[0], "PQR"))]
        if w != o:
            wrong[", ".join(w)] = alt[1]
    return ask(f"{stem} Write the letters. {nb('  ').join(nb(f'{a}: {s}') for a, s in zip('PQR', shown))}", ", ".join(o), why, accept=["".join(o), " < ".join(o)], wrong=wrong)


# ---- Exponents and expressions
@template("6.EE.A.1", "1f44c5", "Write with an exponent")
def write_exp(r):
    b, k = r.randint(2, 12), r.randint(3, 6); s = nb(" × ".join([str(b)] * k))
    if r.random() < .5:
        sup = "⁰¹²³⁴⁵⁶"[k]
        return ask(f"Write with an exponent: {s}", f"{b}^{k}", f"{b} is multiplied {k} times", accept=[f"{b}{sup}"], wrong={f"{k}^{b}": "Swapped the two numbers", f"{b} × {k}": "Wrote a multiplication, not a power", b ** k: "Worked it out instead of writing the power", **({k ** 1 * b: "Multiplied the two numbers"})})
    return ask(f"What is the missing exponent? {s} = {b}<super>?</super>", k, f"{b} is used {k} times", wrong={k - 1: "Counted the times signs", b * k: "Multiplied"})


@template("6.EE.A.1", "fe4702", "Work out a power")
def eval_exp(r):
    k = r.randrange(5)
    if k == 0:
        b, e = r.choice([(2, 3), (2, 4), (2, 5), (3, 3), (3, 4), (4, 3), (5, 3), (10, 4), (6, 3)])
        return ask(f"Work out {up(b, e)}", b ** e, " × ".join([str(b)] * e), wrong={b * e: "Multiplied the base by the exponent", b ** (e - 1): "Multiplied once too few", b ** (e + 1): "Multiplied once too many"})
    if k == 1:
        b = r.randint(3, 7); a = r.choice([x for x in range(1, b) if gcd(x, b) == 1]); e = r.choice([2, 2, 3])
        return ask(f"Work out {up(f'({a}/{b})', e)}", f"{a ** e}/{b ** e}", " × ".join([f"{a}/{b}"] * e), wrong={f"{a * e}/{b * e}": "Multiplied the top and bottom by the exponent", f"{a ** e}/{b}": "Used the exponent only on the top", f"{a * e}/{b}": "Multiplied by the exponent"})
    if k == 2:
        n = r.randint(2, 12); b = D(n) / 10
        return ask(f"Work out {up(dec(b), 2)}", dec(b * b), f"{dec(b)} × {dec(b)}", wrong={dec(b * 2): "Multiplied by 2", dec(b * b * 10): "Decimal point one place too far right"})
    a, b = r.randint(2, 6), r.randint(2, 5)
    if k == 3:
        return ask(f"Work out {nb(f'{a} × {up(b, 2)}')}", a * b * b, f"{b} × {b} = {b * b}, then × {a}", wrong={(a * b) ** 2: "Multiplied before using the exponent", a * b * 2: "Multiplied the base by the exponent"})
    c = r.randint(2, 9)
    return ask(f"Work out {nb(f'{up(b, 3)} + {up(c, 2)}')}", b ** 3 + c * c, f"{b ** 3} + {c * c}", wrong={3 * b + 2 * c: "Multiplied each base by its exponent", (b + c) ** 2: "Added the bases first"})


def _phrase(r):
    """(phrase, expression, {wrong expression: why}, letter)"""
    v = r.choice(LETTERS); a, b = r.sample(range(2, 10), 2); k = r.randrange(6)
    if k == 0:
        return f"{b} less than {a} times {v}", f"{a}{v} – {b}", {f"{b} – {a}{v}": "Wrote it in the order the words are said", f"{a}({v} – {b})": "Subtracted before multiplying"}, v
    if k == 1:
        return f"{a} times the sum of {v} and {b}", f"{a}({v} + {b})", {f"{a}{v} + {b}": "Multiplied only the first part", f"{a} + {v} + {b}": "Added instead of multiplying"}, v
    if k == 2:
        return f"divide {v} by {a}, then add {b}", f"{v} ÷ {a} + {b}", {f"({v} + {b}) ÷ {a}": "Added before dividing", f"{a} ÷ {v} + {b}": "Divided the wrong way round"}, v
    if k == 3:
        return f"{v} subtracted from {10 * a}", f"{10 * a} – {v}", {f"{v} – {10 * a}": "Wrote it in the order the words are said", f"{10 * a}{v}": "Multiplied"}, v
    if k == 4:
        return f"{a} times {v}, plus {b}", f"{a}{v} + {b}", {f"{a}({v} + {b})": "Added before multiplying", f"{a + b}{v}": "Joined terms that are not alike"}, v
    return f"the sum of {v} and {b}, divided by {a}", f"({v} + {b}) ÷ {a}", {f"{v} + {b} ÷ {a}": "Divided only the last number", f"{a} ÷ ({v} + {b})": "Divided the wrong way round"}, v


@template("6.EE.A.2.a", "115636", "Choose the expression")
def choose_expr(r):
    p, e, w, _ = _phrase(r)
    return choose(r, f"Which means “{p}”?", e, w, "")


@template("6.EE.A.2.a", "16e16c", "Write the expression")
def write_expr(r):
    p, e, w, _ = _phrase(r)
    return ask(f"Write an expression: {p}.", e, e, accept=[e.replace("÷", "/")], wrong=w)


@template("6.EE.A.2.a", "ced6fc", "Choose the words")
def choose_words(r):
    v = r.choice(LETTERS); a, b = r.sample(range(2, 10), 2)
    e, right, bad = r.choice([(f"{a}{v} – {b}", f"{b} less than {a} times {v}", [f"{a} times {v}, less than {b}", f"{a} more than {v}, minus {b}"]), (f"{a}({v} + {b})", f"{a} times the sum of {v} and {b}", [f"{a} times {v}, plus {b}", f"{a} more than {v} and {b}"]),
                              (f"{v} ÷ {a}", f"{v} split into {a} equal parts", [f"{a} split into {v} equal parts", f"{a} less than {v}"]), (f"{b} – {v}", f"{v} less than {b}", [f"{b} less than {v}", f"{b} times {v}"])])
    return choose(r, f"Which describes {nb(e)}?", right, {x: "Different order or operation" for x in bad}, "")


@template("6.EE.A.2.b", "1ca4a9", "See a bracket as one number")
def as_one(r):
    v = r.choice(LETTERS); a, b, t = r.randint(3, 9), r.randint(2, 9), r.randint(10, 20)
    if r.random() < .5:
        return ask(f"{nb(f'{v} + {b} = {t}')}. What is {nb(f'{a}({v} + {b})')}?", a * t, f"{a} × {t}", wrong={a + t: "Added instead of multiplying", a * (t - b): "Used only the letter", a * (t + b): "Added the number again"})
    c = r.randint(3, 15)
    return ask(f"{nb(f'{a}{v} = {t}')}. What is {nb(f'{a}{v} + {c}')}?", t + c, f"{t} + {c}", wrong={a * t + c: f"Multiplied by {a} again", t: "Left out the last number"})


@template("6.EE.A.2.b", "adfe05", "Parts of an expression")
def parts_expr(r):
    v, w = r.sample(LETTERS, 2); a, b, c = r.sample(range(2, 13), 3); k = r.randrange(3)
    if k == 0:
        return ask(f"What is the coefficient of {v} in {nb(f'{c} + {a}{v} + {b}{w}')}?", a, f"The number multiplying {v}", wrong={c: "Gave the number on its own", b: "Gave the other coefficient", 1: "Looked only at the letter"})
    if k == 1:
        n = r.choice([2, 3, 4]); terms = [f"{a}{v}", str(c), f"{b}{w}", f"{v}{w}"][:n]; r.shuffle(terms)
        return ask(f"How many terms are in {nb(' + '.join(terms))}?", n, "Terms are the parts that are added", wrong={n - 1: "Counted the plus signs", n + 1: "Counted a term twice", n + 2: "Counted numbers and letters separately"})
    return ask(f"{nb(f'{a}({v} + {b})')} is a product of two factors. One is {a}. What is the other?", f"{v} + {b}", "The whole bracket is one factor", accept=[f"({v} + {b})"], wrong={v: "Gave only part of the bracket", str(b): "Gave only part of the bracket"})


@template("6.EE.A.2.c", "068063", "Use a formula in a story")
def use_formula(r):
    a, b, n = r.randint(2, 9), r.randint(3, 20), r.randint(3, 12); k = r.randrange(4)
    if k == 0:
        return ask(f"A taxi costs {nb(f'{b} + {a}m')} dollars for m miles. How many dollars is a {n}-mile ride?", b + a * n, f"{b} + {a} × {n}", wrong={(a + b) * n: "Added before multiplying", a * n: "Left out the starting cost", b + int(f"{a}{n}"): "Wrote the numbers side by side"})
    if k == 1:
        return ask(f"The area of a square with sides of s cm is {up('s', 2)}. What is the area, in square cm, when s is {n}?", n * n, f"{n} × {n}", wrong={2 * n: "Multiplied by 2", 4 * n: "Found the perimeter"})
    if k == 2:
        t = b + 60
        return ask(f"A tank has {nb(f'{t} – {a}h')} liters left after h hours. How many liters are left after {n // 2 + 1} hours?", t - a * (n // 2 + 1), f"{t} – {a} × {n // 2 + 1}", wrong={(t - a) * (n // 2 + 1): "Subtracted before multiplying", a * (n // 2 + 1): "Gave what has gone"})
    s = r.randint(2, 5)
    return ask(f"The volume of a cube with edges of s cm is {up('s', 3)}. What is the volume, in cubic cm, when s is {s}?", s ** 3, f"{s} × {s} × {s}", wrong={3 * s: "Multiplied by 3", s * s: "Found the area of one face", 6 * s * s: "Found the surface area"})


@template("6.EE.A.2.c", "5702c4", "Put a number in for a letter")
def substitute(r):
    v = r.choice(LETTERS); a, b, n = r.randint(2, 6), r.randint(2, 12), r.randint(2, 6); k = r.randrange(4)
    if k == 0:
        return ask(f"{nb(f'{v} = {n}')}. What is {nb(f'{a}{v} + {b}')}?", a * n + b, f"{a} × {n} + {b}", wrong={int(f"{a}{n}") + b: "Wrote the numbers side by side", a * (n + b): "Added before multiplying", a + n + b: "Added everything"})
    if k == 1:
        return ask(f"{nb(f'{v} = {n}')}. What is {nb(f'{a}' + up(v, 2))}?", a * n * n, f"{a} × {n} × {n}", wrong={(a * n) ** 2: "Squared the coefficient too", a * n * 2: "Doubled instead of squaring"})
    if k == 2:
        return ask(f"{nb(f'{v} = {n}')}. What is {nb(f'{a}({v} + {b})')}?", a * (n + b), f"{a} × {n + b}", wrong={a * n + b: "Multiplied only the first part"})
    f = F(1, r.choice([2, 3, 4]))
    return ask(f"{nb(f'{v} = {frac(f)}')}. What is {nb(f'{a * 2}{v} + {b}')}?", mixed(a * 2 * f + b), f"{a * 2} × {frac(f)} + {b}", wrong={mixed(a * 2 + f + b): "Added instead of multiplying", mixed(a * 2 / f + b): "Divided instead of multiplying"})


@template("6.EE.A.2.c", "ceb07b", "Order of operations with powers")
def order_powers(r):
    a, b, c = r.randint(2, 6), r.randint(2, 5), r.randint(2, 9); k = r.randrange(4)
    if k == 0:
        return ask(f"Work out {nb(f'{c} + {a} × {up(b, 2)}')}", c + a * b * b, "Power, then multiply, then add", wrong={(c + a) * b * b: "Added before multiplying", c + (a * b) ** 2: "Multiplied before using the exponent", c + a * b * 2: "Multiplied the base by the exponent"})
    if k == 1:
        return ask(f"Work out {nb(f'({a} + {b})' + '<super>2</super>' + f' – {c}')}", (a + b) ** 2 - c, f"{a + b} × {a + b} – {c}", wrong={a * a + b * b - c: "Squared each number before adding", 2 * (a + b) - c: "Doubled instead of squaring"})
    if k == 2:
        x = D(c) / 10
        return ask(f"Work out {nb(f'{up(b, 2)} × {dec(x)} + {a}')}", dec(b * b * x + a), f"{b * b} × {dec(x)} + {a}", wrong={dec(b * 2 * x + a): "Multiplied the base by the exponent", dec(b * b * (x + a)): "Added before multiplying"})
    d = r.choice([2, 3, 4])
    return ask(f"Work out {nb(f'{d * a} × 1/{d} + {up(b, 2)}')}", a + b * b, f"{a} + {b * b}", wrong={a + 2 * b: "Multiplied the base by the exponent", d * a * d + b * b: f"Multiplied by {d} instead of 1/{d}"})


@template("6.EE.A.3", "8819fa", "Factor an expression")
def factor(r):
    v = r.choice(LETTERS); g = r.randint(3, 9); a, b = r.sample(range(2, 8), 2)
    while gcd(a, b) > 1:
        a, b = r.sample(range(2, 8), 2)
    if r.random() < .5:
        return ask(f"Write the missing number. {nb(f'{g * a}{v} + {g * b} = __ × ({a}{v} + {b})')}", g, f"The greatest common factor of {g * a} and {g * b}", wrong={g * a: "Gave the first coefficient", g * b - b: "Subtracted instead of dividing", g * g: "Multiplied the factors"})
    return ask(f"Write the missing number. {nb(f'{g * a}{v} + {g * b} = {g} × ({a}{v} + __)')}", b, f"{g * b} ÷ {g}", wrong={g * b: "Did not divide the last number", g * b - g: "Subtracted instead of dividing"})


@template("6.EE.A.3", "977bc6", "Expand an expression")
def expand(r):
    v = r.choice(LETTERS); g, a, b = r.randint(3, 9), r.randint(2, 6), r.randint(2, 9); s = r.choice(["+", "–"])
    if r.random() < .6:
        return ask(f"Write the missing number. {nb(f'{g}({a}{v} {s} {b}) = {g * a}{v} {s} __')}", g * b, f"{g} × {b}", wrong={b: "Multiplied only the first part", g + b: "Added instead of multiplying"})
    return choose(r, f"Which is equal to {nb(f'{g}({a}{v} {s} {b})')}?", f"{g * a}{v} {s} {g * b}", {f"{g * a}{v} {s} {b}": "Multiplied only the first part", f"{g + a}{v} {s} {g + b}": "Added instead of multiplying"}, "")


@template("6.EE.A.3", "a62910", "Join like terms")
def like_terms(r):
    v = r.choice(LETTERS); a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 12); one = r.random() < .3
    b = 1 if one else b
    return ask(f"Write the missing number. {nb(f'{a}{v} + {c} + {v if one else str(b) + v} = __{v} + {c}')}", a + b, f"{a} + {b}", wrong={a + b + c: "Joined terms that are not alike", a * b if not one else a: "Multiplied the coefficients" if not one else f"Counted {v} on its own as 0"})


@template("6.EE.A.3", "e1d1c5", "Regroup an expression")
def regroup(r):
    v = r.choice(LETTERS); a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 12)
    if r.random() < .5:
        return ask(f"Write the missing number. {nb(f'{a} × {b}{v} = __{v}')}", a * b, f"{a} × {b}", wrong={a + b: "Added instead of multiplying", int(f"{a}{b}"): "Wrote the numbers side by side"})
    return ask(f"Write the missing number. {nb(f'({a}{v} + {b}) + {c} = {a}{v} + __')}", b + c, f"{b} + {c}", wrong={b * c: "Multiplied instead of adding", a + b + c: "Joined terms that are not alike"})


@template("6.EE.A.4", "52a530", "Find an equivalent expression")
def equivalent(r):
    v = r.choice(LETTERS); a, b = r.sample(range(2, 9), 2); k = r.randrange(3)
    if k == 0:
        return choose(r, f"Which is always equal to {nb(f'{a}({v} + {b})')}?", f"{a}{v} + {a * b}", {f"{a}{v} + {b}": "Multiplied only the first part", f"{a * b}{v}": "Joined terms that are not alike"}, "")
    if k == 1:
        return choose(r, f"Which is always equal to {nb(f'{v} + {v} + {v} + {b}')}?", f"3{v} + {b}", {f"{up(v, 3)} + {b}": "Took adding as multiplying", f"{3 + b}{v}": "Joined terms that are not alike"}, "")
    return choose(r, f"Which is always equal to {nb(f'{a}{v} + {a * b}')}?", f"{a}({v} + {b})", {f"{a}({v} + {a * b})": "Did not divide the last number", f"{a + a * b}{v}": "Joined terms that are not alike"}, "")


@template("6.EE.A.4", "67cfaa", "Test two expressions with a number")
def test_expr(r):
    v = r.choice(LETTERS); a, b, n = r.randint(2, 6), r.randint(2, 9), r.randint(2, 9)
    return ask(f"{nb(f'{v} = {n}')}. How much more is {nb(f'{a}({v} + {b})')} than {nb(f'{a}{v} + {b}')}?", a * b - b, f"{a * (n + b)} – {a * n + b}", wrong={0: "Took them as the same", a * (n + b): "Gave the value of the first one", a * n + b: "Gave the value of the second one", a * b: "Left out the part they share"})


# ---- Equations and inequalities
@template("6.EE.B.5", "25259f 10b7ec", "Find the number that fits an equation")
def fits_eq(r):
    v = r.choice(LETTERS); a, n, b = r.randint(2, 9), r.randint(3, 9), r.randint(2, 12); k = r.randrange(3)
    e = [f"{a}{v} = {a * n}", f"{v} + {b} = {n + b}", f"{a}{v} + {b} = {a * n + b}"][k]
    opts = sorted(r.sample([x for x in range(1, 13) if x != n], 3) + [n])
    return ask(f"Which number makes {nb(e)} true: {opts[0]}, {opts[1]}, {opts[2]} or {opts[3]}?", n, f"Try each one in place of {v}", wrong={x: "Did not check the number in the equation" for x in opts if x != n})


@template("6.EE.B.5", "8fec2d a9e184", "Find the numbers that fit an inequality")
def fits_ineq(r):
    v = r.choice(LETTERS); b, n = r.randint(2, 9), r.randint(4, 9); a = r.randint(2, 5); s = r.choice(["&gt;", "&lt;"]); k = r.randrange(3)
    e = [f"{v} + {b} {s} {n + b}", f"{a}{v} {s} {a * n}", f"{a}{v} + {b} {s} {a * n + b}"][k]
    opts = [n, n + r.randint(1, 4), n - r.randint(1, 3)]; opts.append(r.choice([x for x in (n + 5, n + 6, max(n - 4, 0)) if x not in opts])); r.shuffle(opts)
    ok = lambda x: x > n if s == "&gt;" else x < n
    good = pick_letters([a_ for a_, x in zip("ABCD", opts) if ok(x)]); eq = "ABCD"[opts.index(n)]
    return ask(f"Which numbers make {nb(e)} true? Write all the letters. {listed(opts)}", good, f"{v} must be {'more' if s == '&gt;' else 'less'} than {n}",
               wrong={pick_letters(good + eq): f"Included {n}, which makes the sides equal", pick_letters([x for x in "ABCD" if x not in good and x != eq]) or eq: "Read the sign the wrong way round"})


@template("6.EE.B.6", "12b696", "What a letter stands for")
def letter_means(r):
    v = r.choice("cmpt"); n = r.randint(3, 9)
    t, right, bad = r.choice([(f"One ticket costs {v} dollars. What is {n}{v}?", f"the cost of {n} tickets", [f"{n} tickets", f"the cost of one ticket"]), (f"A box holds {v} pens. What is {nb(f'{v} – {n}')}?", f"the pens left when {n} are taken", [f"{n} boxes of pens", f"the pens taken"]),
                              (f"A rope is {v} meters long. What is {nb(f'{v} ÷ {n}')}?", f"one of {n} equal pieces", [f"{n} ropes", f"the rope with {n} meters cut off"]), (f"Ana is {v} years old. What is {nb(f'{v} + {n}')}?", f"Ana's age in {n} years", [f"Ana's age {n} years ago", f"{n} times Ana's age"])])
    return choose(r, t, right, {b: "Mixed up what the letter and the number stand for" for b in bad}, "")


def _story_expr(r):
    who = r.choice(KIDS); v = r.choice("dkmn"); a, b = r.randint(2, 9), r.randint(3, 20); k = r.randrange(4)
    return [(f"{who} has {b} cards and buys {v} more.", "How many cards now?", f"{b} + {v}", {f"{b}{v}": "Multiplied instead of adding"}), (f"A pen costs ${a}. {who} buys {v} pens.", "How many dollars is that?", f"{a}{v}", {f"{a} + {v}": "Added instead of multiplying"}),
            (f"A gym costs ${b} to join and ${a} a visit. {who} makes {v} visits.", "How many dollars is that?", f"{a}{v} + {b}", {f"{b}{v} + {a}": "Swapped the cost to join and the cost of a visit", f"{a + b}{v}": "Multiplied both costs by the visits"}),
            (f"{who} has {10 * b} beads and puts {a} on each of {v} strings.", "How many are left?", f"{10 * b} – {a}{v}", {f"{a}{v} – {10 * b}": "Subtracted the wrong way round", f"{10 * b - a}{v}": "Subtracted before multiplying"})][k]


@template("6.EE.B.6", "60a516", "Write an expression for a story")
def story_expr(r):
    s, q, e, w = _story_expr(r)
    return ask(f"{s} {q} Write an expression.", e, e, wrong=w)


def _eq_numbers(r, mul):
    """(coefficient or number added, solution), sometimes a fraction or decimal."""
    k = r.random()
    if k < .5:
        return F(r.randint(3, 12)), F(r.randint(4, 15))
    if k < .75:
        return (F(r.randint(2, 8)), F(r.randint(11, 59), 10)) if mul else (F(r.randint(11, 49), 10), F(r.randint(11, 99), 10))
    d = r.choice([2, 3, 4, 5]); x = F(r.randint(1, d - 1), d)
    return (x, F(d * r.randint(2, 6))) if mul else (x, F(r.randint(1, 4)) + F(1, r.choice([2, 4, 8])))


def show(x):
    """A fraction as a decimal when it is tenths, otherwise as a mixed number."""
    x = F(x)
    return dec(D(x.numerator) / x.denominator) if x.denominator in (5, 10) and x.denominator == 10 else mixed(x)


@template("6.EE.B.7", "198101", "Solve x + p = q")
def solve_add(r):
    v = r.choice(LETTERS); p, x = _eq_numbers(r, False); q = x + p
    return ask(f"Solve {nb(r.choice([f'{v} + {show(p)} = {show(q)}', f'{show(p)} + {v} = {show(q)}']))}", show(x), f"{show(q)} – {show(p)}", accept=[f"{v} = {show(x)}", mixed(x)], wrong={show(q + p): "Added instead of subtracting"})


@template("6.EE.B.7", "e50eda", "Solve px = q")
def solve_mul(r):
    v = r.choice(LETTERS); p, x = _eq_numbers(r, True); q = p * x
    return ask(f"Solve {nb((f'{show(p)}{v}' if p.denominator == 1 else f'{show(p)} × {v}') + f' = {show(q)}')}", show(x), f"{show(q)} ÷ {show(p)}", accept=[f"{v} = {show(x)}", mixed(x)],
               wrong={show(q * p): "Multiplied instead of dividing", **({show(q - p): "Subtracted instead of dividing"} if q > p else {})})


@template("6.EE.B.7", "099cec", "Write x + p = q")
def write_add(r):
    v = r.choice(LETTERS); p, x = r.randint(3, 20), r.randint(4, 30); q = p + x
    if r.random() < .6:
        f = equations(f"{v} + {p} = {q}", f"{p} + {v} = {q}")
        return ask(f"{v} plus {p} is {q}. Write this as an equation.", f[0], "", accept=f[1:], wrong={f"{p}{v} = {q}": "Multiplied instead of adding", x: "Solved it instead of writing the equation", f"{v} + {q} = {p}": "Swapped the numbers"})
    f = equations(f"{v} – {p} = {x}")
    return ask(f"{p} less than {v} is {x}. Write this as an equation.", f[0], "", accept=f[1:] + equations(f"{v} = {x} + {p}", f"{v} = {p} + {x}", f"{x} + {p} = {v}"), wrong={f"{p} – {v} = {x}": "Wrote it in the order the words are said", q: "Solved it instead of writing the equation"})


def _times(v, p, q):
    return equations(f"{p}{v} = {q}", f"{p} × {v} = {q}", f"{v} × {p} = {q}")


@template("6.EE.B.7", "e54e64", "Write px = q")
def write_mul(r):
    v = r.choice(LETTERS); p, x = r.randint(3, 12), r.randint(3, 12); q = p * x
    f = _times(v, p, q)
    return ask(f"{p} times {v} is {q}. Write this as an equation.", f[0], "", accept=f[1:], wrong={f"{v} + {p} = {q}": "Added instead of multiplying", x: "Solved it instead of writing the equation", f"{q}{v} = {p}": "Swapped the numbers"})


def _add_story(r):
    who, v = r.choice(KIDS), r.choice(LETTERS); p, x = r.randint(6, 40), r.randint(6, 40)
    if r.random() < .3:
        p, x = D(r.randint(125, 995)) / 100, D(r.randint(125, 995)) / 100
        return f"{who} has ${p} and needs ${p + x} for a book.", f"{who} needs {v} more dollars.", v, p, x, p + x
    return r.choice([f"{who} had some beads, got {p} more and now has {p + x}.", f"{who} has read some pages. After {p} more, the total is {p + x}."]), f"{who} started with {v}.", v, p, x, p + x


@template("6.EE.B.7", "ed92d2", "Choose x + p = q for a story")
def add_story_eq(r):
    s, what, v, p, x, q = _add_story(r)
    return choose(r, f"{s} {what} Which is right?", f"{v} + {p} = {q}", {f"{p} × {v} = {q}": "Multiplied instead of adding", f"{v} + {q} = {p}": "Swapped the total and the part"}, "")


@template("6.EE.B.7", "cd69a8", "Solve x + p = q in a story")
def add_story(r):
    s, what, v, p, x, q = _add_story(r)
    return ask(f"{s} {'How many more dollars are needed?' if isinstance(p, D) else 'How many at the start?'}", x, f"{q} – {p}", accept=[f"${x}"] if isinstance(x, D) else [], wrong={q + p: "Added instead of subtracting"})


def _mul_story(r):
    who, v = r.choice(KIDS), r.choice(LETTERS); p, x = r.randint(3, 12), r.randint(3, 12)
    return r.choice([(f"{p} tickets cost ${p * x}.", f"Each costs {v} dollars.", "How many dollars is each ticket?"), (f"{who} runs the same distance on {p} days, {p * x} miles in all.", f"It is {v} miles a day.", "How many miles is that a day?"),
                     (f"A rope of {p * x} feet is cut into {p} equal pieces.", f"Each is {v} feet.", "How many feet is each piece?")]) + (v, p, x)


@template("6.EE.B.7", "8d2919", "Choose px = q for a story")
def mul_story_eq(r):
    s, what, _, v, p, x = _mul_story(r); q = p * x
    return choose(r, f"{s} {what} Which is right?", f"{p}{v} = {q}", {f"{v} + {p} = {q}": "Added instead of multiplying", f"{q}{v} = {p}": "Swapped the total and the number of parts"}, "")


@template("6.EE.B.7", "fafaea", "Solve px = q in a story")
def mul_story(r):
    s, _, ask_, v, p, x = _mul_story(r); q = p * x
    return ask(f"{s} {ask_}", x, f"{q} ÷ {p}", wrong={q - p: "Subtracted instead of dividing", q * p: "Multiplied instead of dividing"})


@template("6.EE.B.8", "567122", "Write an inequality for a story")
def ineq_story(r):
    n = r.choice([12, 18, 40, 60, 90, 120, 140, 200]); v, t, s = r.choice([("h", f"Riders must be taller than {n} cm. h is a rider's height in cm.", ">"), ("w", f"A bag must weigh less than {n} pounds. w is its weight in pounds.", "<"), ("t", f"The cake must bake for more than {n} minutes. t is the time in minutes.", ">"),
                                                                              ("s", f"Cars must go slower than {n} miles an hour. s is a car's speed.", "<"), ("p", f"The room holds fewer than {n} people. p is the number of people.", "<")])
    o = {">": "<", "<": ">"}[s]
    return ask(f"{t} Write an inequality.", f"{v} {s} {n}", "", accept=[f"{n} {o} {v}"], wrong={f"{v} {o} {n}": "Sign the wrong way round", f"{v} = {n}": "Wrote an equation"})


@template("6.EE.B.8", "99fa4b", "Write an inequality")
def ineq_math(r):
    v = r.choice(LETTERS); n = r.choice([r.randint(2, 60), -r.randint(1, 12), F(r.randint(1, 9), 2)]); n = neg(n) if isinstance(n, int) else mixed(n)
    s, w = r.choice([(">", r.choice(["greater than", "more than"])), ("<", r.choice(["less than", "smaller than"]))]); o = {">": "<", "<": ">"}[s]
    return ask(f"{v} is {w} {n}. Write this as an inequality.", f"{v} {s} {n}", "", accept=[f"{n} {o} {v}"], wrong={f"{v} {o} {n}": "Sign the wrong way round", f"{v} = {n}": "Wrote an equation"})


@template("6.EE.B.8", "94bdf3", "Many numbers fit an inequality")
def ineq_many(r):
    v = r.choice(LETTERS); n = r.randint(3, 40); more = r.random() < .5
    opts = [(str(n), 0), (f"{n}.01", 1), (big(1000 * r.randint(1, 9)), 1), (f"{n - 1}.99", -1)]; r.shuffle(opts)
    good = pick_letters([a for a, o in zip("ABCD", opts) if o[1] == (1 if more else -1)]); eq = "ABCD"[[o[1] for o in opts].index(0)]
    rest = pick_letters([a for a, o in zip("ABCD", opts) if o[1] == (-1 if more else 1)])
    return ask(f"Which numbers fit {nb(f'{v} ' + ('&gt;' if more else '&lt;') + f' {n}')}? Write all the letters. {listed([o[0] for o in opts])}", good, f"Every number {'above' if more else 'below'} {n} fits, not only whole numbers",
               wrong={pick_letters(good + eq): f"Included {n} itself", rest: "Read the sign the wrong way round", **({"ABCD"[[o[0] for o in opts].index(f'{n}.01')]: "Stopped at the nearest number"} if more else {})})


@template("6.EE.C.9", "3435b2", "Use two quantities in a story")
def two_quantities(r):
    a, n = r.randint(4, 15), r.randint(4, 12); t = r.choice([(f"A job pays {a} dollars an hour.", "How many hours", f"earn ${a * n}?"), (f"Each box holds {a} pens.", "How many boxes", f"hold {a * n} pens?"), (f"A car goes {a * 5} miles an hour.", "How many hours", f"does {a * 5 * n} miles take?")])
    total = a * 5 * n if "car" in t[0] else a * n; rate = total // n
    return ask(f"{t[0]} {t[1]} {t[2]}", n, f"{total} ÷ {rate}", wrong={total * rate: "Multiplied instead of dividing", total - rate: "Subtracted instead of dividing"})


@template("6.EE.C.9", "cc56ee", "Write an equation for two quantities")
def write_relation(r):
    a = r.randint(3, 12); s, y, x, yn, xn = r.choice([(f"Each box holds {a} pens.", "p", "b", "pens", "boxes"), (f"A job pays ${a} an hour.", "d", "h", "dollars", "hours"), (f"Each car has {a} stickers.", "s", "c", "stickers", "cars"), (f"A tap gives {a} liters a minute.", "w", "m", "liters", "minutes"),
                                                      (f"Each row has {a} flowers.", "f", "r", "flowers", "rows")])
    return ask(f"{s} {y} is the number of {yn} and {x} is the number of {xn}. Write an equation that starts {nb(f'{y} =')}", f"{y} = {a}{x}", f"{a} {yn} for each of the {xn}", accept=[f"{a}{x} = {y}", f"{a}{x}"],
               wrong={f"{x} = {a}{y}": "Swapped the two letters", f"{y} = {x} + {a}": "Added instead of multiplying", f"{y} = {x} ÷ {a}": "Divided instead of multiplying"})


@template("6.EE.C.9", "d29c07", "Find the rule in a table")
def rule_table(r):
    mul = r.random() < .6; a = r.randint(3, 12); x0 = r.randint(1, 4); xs = [x0 + k * r.choice([1, 2]) for k in (0, 1, 2)]; f = (lambda x: a * x) if mul else (lambda x: x + a)
    xs = sorted(set(xs)); rows = [["x", "y"]] + [[x, f(x)] for x in xs]
    return ask(f"What is the missing number? {nb('y = __x' if mul else 'y = x + __')}", a, f"{f(xs[1])} {'÷' if mul else '–'} {xs[1]}", wrong={f(xs[0]) - xs[0] if mul else f(xs[0]): "Subtracted instead of dividing" if mul else "Gave a value from the table", f(xs[1]) - f(xs[0]): "Compared rows, not x with y"}, figure={"kind": "table", "rows": rows})


# ---- Area
def _area_fig(shape, r):
    """(figure, area, {wrong: why}, working)"""
    u = r.choice(["cm", "m", "in"])
    if shape == "triangle":
        b, h = r.randint(8, 14), r.randint(4, 8); b += (b * h) % 2
        p = r.choice([0, b, r.randint(1, b - 1), r.randint(1, b - 1)])
        ex = [] if p in (0, b) else [{"seg": [(p, 0), (p, h)], "dash": True}, {"text": (p, h * .4), "label": str(h), "at": 0}]
        sides = (b, h, None) if p == b else (b, None, h) if p == 0 else (b,)
        fig = pictures.polygon([(0, 0), (b, 0), (p, h)], sides=sides, right=[1] if p == b else [0] if p == 0 else [], extra=ex, note=u)
        return fig, F(b * h, 2), u, {b * h: "Multiplied base by height and did not halve it", b + h: "Added the base and height"}, f"{b} × {h} ÷ 2"
    if shape == "quad":
        b, h, s = r.randint(6, 12), r.randint(4, 8), r.randint(2, 4)
        if r.random() < .5:
            fig = pictures.polygon([(0, 0), (b, 0), (b + s, h), (s, h)], sides=(b,), extra=[{"seg": [(s, 0), (s, h)], "dash": True}, {"text": (s, h * .5), "label": str(h), "at": 0}], note=u)
            return fig, F(b * h), u, {F(b * h, 2): "Halved it, as for a triangle", (b + s) * h: "Used the outside width"}, f"{b} × {h}"
        t = b - 2 * (s // 2 + 1); k = (b - t) // 2
        if (b + t) * h % 2:
            h += 1
        fig = pictures.polygon([(0, 0), (b, 0), (b - k, h), (k, h)], sides=(b, None, t), extra=[{"seg": [(k, 0), (k, h)], "dash": True}, {"text": (k, h * .5), "label": str(h), "at": 0}], note=u)
        return fig, F((b + t) * h, 2), u, {b * h: "Used the longer side only", t * h: "Left out the two triangles", (b + t) * h: "Added the sides and did not halve"}, f"{t} × {h} + {(b - t) * h / 2:g}"
    w, h, t = 2 * r.randint(4, 6), r.randint(3, 6), r.randint(3, 5)
    fig = pictures.polygon([(0, 0), (w, 0), (w, h), (w / 2, h + t), (0, h)], sides=(w, h), right=[0, 1], extra=[{"seg": [(0, h), (w, h)], "dash": True}, {"seg": [(w / 2, h), (w / 2, h + t)], "dash": True}, {"text": (w / 2, h + t * .4), "label": str(t), "at": 0}], note=u)
    return fig, F(w * h + w * t // 2), u, {w * h: "Left out the triangle", w * h + w * t: "Did not halve the triangle", w * (h + t): "Used the outside rectangle"}, f"{w} × {h} + {w} × {t} ÷ 2"


def _area_q(r, shape):
    fig, a, u, w, work = _area_fig(shape, r)
    return ask("What is the area?", f"{mixed(a)} {u}²", work, accept=[f"{mixed(a)} sq {u}"], unit=f"{u}²", need_unit=True, wrong={**{f"{mixed(F(k))} {u}²": v for k, v in w.items()}, f"{mixed(a)} {u}": "Right number, but area needs square units"}, figure=fig)


@template("6.G.A.1", "c25090", "Area of a triangle")
def tri_area(r):
    return _area_q(r, "triangle")


@template("6.G.A.1", "0d09ac", "Area of a parallelogram or trapezoid")
def quad_area(r):
    return _area_q(r, "quad")


@template("6.G.A.1", "5a75b6", "Area of a shape made of parts")
def poly_area(r):
    return _area_q(r, "poly")


@template("6.G.A.1", "ae975d", "Area of a triangle in a story")
def tri_story(r):
    b, h = 2 * r.randint(3, 12), r.randint(3, 15); t, u = r.choice([("sail", "m"), ("flag", "ft"), ("garden", "m"), ("sign", "ft")]); U = {"m": "meters", "ft": "feet"}[u]
    if r.random() < .3:
        return ask(f"A triangular {t} covers {b * h // 2} square {U}. Its base is {b} {U}. How many {U} tall is it?", h, f"{b * h // 2} × 2 ÷ {b}", wrong={mixed(F(h, 2)): "Did not double the area first", b * h // 2 - b: "Subtracted the base"})
    return ask(f"A triangular {t} has a base of {b} {U} and a height of {h} {U}. How many square {U} is it?", b * h // 2, f"{b} × {h} ÷ 2", wrong={b * h: "Multiplied base by height and did not halve it", b + h: "Added the base and height"})


@template("6.G.A.1", "924ca9", "Area of a parallelogram or trapezoid in a story")
def quad_story(r):
    h = 2 * r.randint(2, 6); a, b = sorted(r.sample(range(5, 20), 2))
    if r.random() < .5:
        return ask(f"A parking space is a parallelogram with a base of {b} feet and a height of {h} feet. How many square feet is it?", b * h, f"{b} × {h}", wrong={b * h // 2: "Halved it, as for a triangle", 2 * (b + h): "Found a perimeter"})
    return ask(f"A field is a trapezoid. Its parallel sides are {a} m and {b} m, and they are {h} m apart. How many square meters is it?", (a + b) * h // 2, f"({a} + {b}) ÷ 2 × {h}", wrong={(a + b) * h: "Did not halve", b * h: "Used the longer side only", a * h: "Used the shorter side only"})


@template("6.G.A.1", "68e69e", "Area of a shape made of parts in a story")
def poly_story(r):
    w, h, t = 2 * r.randint(3, 6), r.randint(3, 6), r.randint(2, 5)
    return ask(f"The end wall of a barn is a rectangle {w} m wide and {h} m tall, with a triangle on top {t} m tall. How many square meters is the wall?", w * h + w * t // 2, f"{w * h} + {w * t // 2}", wrong={w * h: "Left out the triangle", w * h + w * t: "Did not halve the triangle", w * h * t: "Multiplied all three numbers"})


# ---- Volume with fractions, coordinates, nets
def _fprism(r):
    d = r.choice([2, 2, 3, 4]); a = F(r.choice([x for x in range(d + 1, 4 * d) if gcd(x, d) == 1]), d)
    return a, F(r.choice([1, 2, 3, 4, 5])), F(r.choice([1, 3, 5]), 2)


def _fv_wrong(a, b, c, u):
    return {f"{mixed(a + b + c)} {u}³": "Added the edges", f"{mixed(a * b)} {u}³": "Left out the height", f"{mixed(a * b * c / 2)} {u}³": "Halved the answer, as for a triangle", f"{mixed(int(a) * b * int(c) + (a - int(a)) * (c - int(c)))} {u}³": "Multiplied the whole numbers and the fractions separately"}


@template("6.G.A.2", "e270cd 2a84ab", "Volume with fraction edges")
def fvol(r):
    a, b, c = _fprism(r); u = r.choice(["in", "cm", "m"])
    return ask(f"A box is {mixed(a)} {u} long, {mixed(b)} {u} wide and {mixed(c)} {u} tall. What is its volume?", f"{mixed(a * b * c)} {u}³", f"{mixed(a)} × {mixed(b)} × {mixed(c)}", unit=f"{u}³", need_unit=True, wrong=_fv_wrong(a, b, c, u))


@template("6.G.A.2", "319c69 f873f3", "Volume with fraction edges in a story")
def fvol_story(r):
    a, b, c = _fprism(r); t = r.choice(["planter", "fish tank", "toy box", "sandbox"])
    return ask(f"A {t} is {mixed(a)} m long, {mixed(b)} m wide and {mixed(c)} m deep. How many cubic meters does it hold?", mixed(a * b * c), f"{mixed(a)} × {mixed(b)} × {mixed(c)}", wrong={k.rsplit(" ", 1)[0]: v for k, v in _fv_wrong(a, b, c, "m").items()})


def _base_h(r):
    d = r.choice([2, 3, 4]); b = F(r.randint(2 * d + 1, 9 * d), d); n = r.choice([2, 3, 4]); return b, F(r.choice([x for x in range(1, 3 * n) if gcd(x, n) == 1]), n)


@template("6.G.A.2", "1756ae", "Volume from a base area and height")
def fvol_bh(r):
    b, h = _base_h(r); u = r.choice(["in", "cm", "m"])
    return ask(f"The base of a box has an area of {mixed(b)} {u}². Its height is {mixed(h)} {u}. What is its volume?", f"{mixed(b * h)} {u}³", f"{mixed(b)} × {mixed(h)}", unit=f"{u}³", need_unit=True, wrong={f"{mixed(b + h)} {u}³": "Added instead of multiplying", f"{mixed(b / h)} {u}³": "Divided instead of multiplying", f"{mixed(b * h / 2)} {u}³": "Halved the answer, as for a triangle"})


@template("6.G.A.2", "0bbc73", "Volume from a base area in a story")
def fvol_bh_story(r):
    b, h = _base_h(r); t = r.choice([("The floor of a pool", "Water", "fills it"), ("The bottom of a tray", "Soil", "fills it"), ("The bottom of a tank", "Sand", "fills it")])
    return ask(f"{t[0]} has an area of {mixed(b)} square feet. {t[1]} {t[2]} to a depth of {mixed(h)} feet. How many cubic feet is that?", mixed(b * h), f"{mixed(b)} × {mixed(h)}", wrong={mixed(b + h): "Added instead of multiplying", mixed(b / h): "Divided instead of multiplying"})


def _corners(r):
    x1, x2 = r.randint(-8, -1), r.randint(1, 8); y1, y2 = r.choice([(r.randint(-7, -1), r.randint(1, 7)), (r.randint(1, 4), r.randint(5, 9))])
    return x1, x2, y1, y2


def _gap_wrong(a, b):
    return {abs(abs(a) - abs(b)): "Subtracted without using the signs"} if a * b < 0 else {abs(a) + abs(b): "Added, though both are on the same side of 0"}


@template("6.G.A.3", "418d3f", "Length of a side from coordinates")
def side_len(r):
    x1, x2, y1, y2 = _corners(r); a, b, p, q = r.choice([(x1, x2, (x1, y1), (x2, y1)), (y1, y2, (x1, y1), (x1, y2))])
    return ask(f"A side of a shape goes from {pt(*p)} to {pt(*q)}. How many units long is it?", abs(a - b), f"{neg(b)} – ({neg(a)})", wrong=_gap_wrong(a, b))


@template("6.G.A.3", "89c163", "Find a missing corner")
def corner(r):
    x1, x2, y1, y2 = _corners(r); c = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]; k = r.randrange(4); m = c.pop(k)
    return ask(f"Three corners of a rectangle are {pt(*c[0])}, {pt(*c[1])} and {pt(*c[2])}. Where is the fourth corner?", pt(*m), "It shares an x with one corner and a y with another", wrong={pt(m[1], m[0]): "Wrote the coordinates the wrong way round", pt(-m[0], m[1]): "Wrong sign on x", pt(m[0], -m[1]): "Wrong sign on y"})


@template("6.G.A.3", "9303ba", "Find a missing corner on a map")
def corner_story(r):
    x1, x2, y1, y2 = _corners(r); c = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]; k = r.randrange(4); m = c.pop(k); t = r.choice(["garden", "pool", "parking lot", "playground"])
    return ask(f"On a map, a rectangular {t} has corners at {pt(*c[0])}, {pt(*c[1])} and {pt(*c[2])}. Where is the last corner?", pt(*m), "It shares an x with one corner and a y with another", wrong={pt(m[1], m[0]): "Wrote the coordinates the wrong way round", pt(-m[0], m[1]): "Wrong sign on x", pt(m[0], -m[1]): "Wrong sign on y"})


@template("6.G.A.3", "d07119", "Distance on a map")
def map_len(r):
    x1, x2, y1, y2 = _corners(r); a, b, p, q = r.choice([(x1, x2, (x1, y1), (x2, y1)), (y1, y2, (x1, y1), (x1, y2))]); k = r.choice([1, 2, 5, 10]); s, t = r.sample(["school", "library", "park", "store", "pool"], 2)
    return ask(f"On a map, the {s} is at {pt(*p)} and the {t} is at {pt(*q)}. Each unit is {k} block{'s' * (k > 1)}. How many blocks apart are they?", abs(a - b) * k, f"{abs(a - b)} × {k}", wrong={**{w * k: t_ for w, t_ in _gap_wrong(a, b).items()}, **({abs(a - b): "Did not use the scale"} if k > 1 else {})})


@template("6.G.A.3", "fcb8e3", "Perimeter or area from coordinates")
def rect_coord(r):
    x1, x2, y1, y2 = _corners(r); w, h = x2 - x1, abs(y2 - y1); per = r.random() < .5
    return ask(f"A rectangle has corners {pt(x1, y1)}, {pt(x2, y1)}, {pt(x2, y2)} and {pt(x1, y2)}. What is its {'perimeter' if per else 'area'}?", 2 * (w + h) if per else w * h, f"{w} by {h}",
               wrong={w * h if per else 2 * (w + h): "Found the area" if per else "Found the perimeter", w + h: "Added only two sides", (2 * (abs(abs(x2) - abs(x1)) + h)) if per else abs(abs(x2) - abs(x1)) * h: "Subtracted without using the signs"})


def _net(r):
    k = r.randrange(3)
    if k == 0:
        l, w, h = r.randint(3, 8), r.randint(2, 5), r.randint(2, 5)
        fig = {"kind": "net", "solid": "box", "l": l, "w": w, "h": h, "unit": "cm"}; return fig, {l * w * h: "Found the volume", l * w + l * h + w * h: "Counted each face once, not twice"}
    if k == 1:
        a, b, c = r.choice([(3, 4, 5), (6, 8, 10)]); L = r.randint(4, 9)
        fig = {"kind": "net", "solid": "wedge", "a": a, "b": b, "c": c, "length": L, "unit": "cm"}; return fig, {(a + b + c) * L: "Left out the two triangles", (a + b + c) * L + 2 * a * b: "Did not halve the triangles"}
    s = r.randint(3, 8); t = r.randint(max(4, s // 2 + 1), 9); t += (s * t) % 2
    fig = {"kind": "net", "solid": "pyramid", "s": s, "slant": t, "unit": "cm"}; return fig, {2 * s * t: "Left out the square", s * s + 4 * s * t: "Did not halve the triangles", s * s + s * t // 2: "Counted only one triangle"}


def _net_q(r, text):
    fig, w = _net(r); a = lib.net_surface_area(fig)
    return ask(text, f"{mixed(a)} cm²", "Add the area of every face", accept=[f"{mixed(a)} sq cm"], unit="cm²", need_unit=True, wrong={**{f"{k} cm²": v for k, v in w.items()}, f"{mixed(a)} cm³": "Right number, but surface area is in square units"}, figure=fig)


@template("6.G.A.4", "20ceb7 eed1bb", "Surface area from a net")
def net_area(r):
    return _net_q(r, "This net folds into a solid. What is its surface area?")


@template("6.G.A.4", "6179a7", "Surface area in a story")
def net_story(r):
    if r.random() < .5:
        return _net_q(r, "How much card is needed to make this solid?")
    l, w, h = r.randint(4, 12), r.randint(3, 8), r.randint(2, 6); a = 2 * (l * w + l * h + w * h)
    return ask(f"{r.choice(KIDS)} covers every side of a box with paper. The box is {l} by {w} by {h} inches. How many square inches of paper is that?", a, f"2 × ({l * w} + {l * h} + {w * h})", wrong={a // 2: "Counted each face once, not twice", l * w * h: "Found the volume", a - l * w: "Left out one face"})


# ---- Dividing fractions and long calculations
def _fdiv(r):
    while True:
        b, d = r.randint(2, 8), r.randint(2, 6); x, y = F(r.randint(1, 3 * b), b), F(r.randint(1, d - 1), d)
        if x.denominator > 1 and y.denominator > 1 and x != y and (x / y).denominator <= 12:
            return x, y


def _fdiv_wrong(x, y):
    return {mixed(x * y): "Multiplied instead of dividing", mixed(y / x): "Turned over the first fraction instead of the second", **({mixed(x - y): "Subtracted"} if x > y else {})}


@template("6.NS.A.1", "bc5dfb", "Divide fractions")
def fdiv(r):
    x, y = _fdiv(r)
    return ask(f"Work out {nb(f'{mixed(x)} ÷ {frac(y)}')}", mixed(x / y), f"{frac(x)} × {frac(1 / y)}", wrong=_fdiv_wrong(x, y))


def _groups(r):
    d = r.choice([2, 3, 4, 5, 8]); y = F(r.choice([k for k in range(1, d) if gcd(k, d) == 1]), d); n = r.randint(3, 10); return y * n, y, n


@template("6.NS.A.1", "63c4ca", "How many fit")
def how_many_fit(r):
    x, y, n = _groups(r)
    if r.random() < .6:
        return ask(f"How many {frac(y)}s are in {mixed(x)}?", n, f"{mixed(x)} ÷ {frac(y)}", wrong=_fdiv_wrong(x, y))
    return ask(f"{nb(f'{n} × {frac(y)} = {mixed(x)}')}. What is {nb(f'{mixed(x)} ÷ {frac(y)}')}?", n, "Dividing undoes multiplying", wrong={frac(y): "Gave the fraction divided by", mixed(x): "Gave the total", mixed(x * y): "Multiplied"})


FST = [("feet of ribbon", "bow", "bows"), ("cups of rice", "serving", "servings"), ("pounds of nuts", "bag", "bags"), ("yards of cloth", "hat", "hats")]
ONE = {"feet": "foot", "cups": "cup", "pounds": "pound", "yards": "yard"}


@template("6.NS.A.1", "133abb", "Dividing stories with fractions")
def fdiv_story(r):
    x, y, n = _groups(r); t, one, many = r.choice(FST); who = r.choice(KIDS)
    return ask(f"{who} has {mixed(x)} {t}. Each {one} takes {frac(y)} {ONE[t.split()[0]]}. How many {many} is that?", n, f"{mixed(x)} ÷ {frac(y)}", wrong={**_fdiv_wrong(x, y), n + 1: "One too many", n - 1: "One too few"})


@template("6.NS.A.1", "b15981", "Choose the division for a story")
def fdiv_eq(r):
    x, y, n = _groups(r); t, one, many = r.choice(FST)
    return choose(r, f"There are {mixed(x)} {t}. Each {one} takes {frac(y)} {ONE[t.split()[0]]}. Which finds the number of {many}?", f"{mixed(x)} ÷ {frac(y)}", {f"{mixed(x)} × {frac(y)}": "Multiplied where the story divides", f"{frac(y)} ÷ {mixed(x)}": "Divided the wrong way round"}, "")


def _ldiv(r, lo, hi):
    while True:
        b, q = r.randint(12, 96), r.choice([r.randint(12, 999), r.randint(1, 9) * 100 + r.randint(1, 9)])
        if lo <= b * q <= hi:
            break
    z = int(str(q).replace("0", "")) if "0" in str(q) else None
    return ask(f"Work out {nb(f'{big(b * q)} ÷ {b}')}", q, f"{b} × {q} = {b * q}", wrong={**({z: "Left out a zero in the answer"} if z else {}), q + 1: "One too many in the last step", q - 1: "One too few in the last step", q * 10: "One zero too many"})


@template("6.NS.B.2", "019a93", "Long division")
def ldiv(r):
    return _ldiv(r, 400, 9999)


@template("6.NS.B.2", "fa745f", "Long division of big numbers")
def ldiv_big(r):
    return _ldiv(r, 10000, 69999)


def _d(r, lo, hi, places):
    n = r.randint(lo, hi); n += n % 10 == 0
    return D(n).scaleb(-places)


@template("6.NS.B.3", "d04b3e", "Add decimals")
def dadd(r):
    p, q = r.choice([(3, 2), (2, 3), (1, 3), (3, 1), (3, 0)]); a, b = _d(r, 1100, 49000, 3) if p == 3 else _d(r, 11 * 10 ** max(p - 1, 0), 49 * 10 ** p, p), _d(r, 1100, 49000, 3) if q == 3 else _d(r, 11 * 10 ** max(q - 1, 0), 49 * 10 ** q, q)
    x, y = int(a * 1000), int(b * 1000); e = D(int(a.scaleb(p)) + int(b.scaleb(q))).scaleb(-max(p, q))
    return ask(f"Work out {nb(f'{dec(a)} + {dec(b)}')}", dec(a + b), "Line up the decimal points", wrong={dec(e): "Lined up the last digits instead of the decimal points", dec(D(no_carry(x, y)).scaleb(-3)): "Added each column but did not carry"})


@template("6.NS.B.3", "a58918", "Subtract decimals")
def dsub(r):
    while True:
        p, q = r.choice([(1, 3), (2, 3), (0, 2), (0, 3), (3, 2), (1, 2)]); a, b = _d(r, 8 * 10 ** p, 90 * 10 ** p, p) if p else D(r.randint(6, 90)), _d(r, 10 ** q, 60 * 10 ** q, q)
        if a - b > 1:
            break
    x, y = int(a * 1000), int(b * 1000)
    return ask(f"Work out {nb(f'{dec(a)} – {dec(b)}')}", dec(a - b), f"{dec(b)} + {dec(a - b)} = {dec(a)}", wrong={dec(D(small_from_large(x, y)).scaleb(-3)): "Took the smaller digit from the larger in each column instead of regrouping", dec(a - b + 1): "Did not take 1 from the next column"})


@template("6.NS.B.3", "e14edd", "Multiply decimals")
def dmul(r):
    p, q = r.choice([(1, 2), (2, 1), (2, 2), (1, 1)]); a, b = _d(r, 12, 499, p), _d(r, 3, 89, q); v = a * b
    return ask(f"Work out {nb(f'{dec(a)} × {dec(b)}')}", dec(v), f"{p + q} decimal places in all", wrong={dec(v * 10): "Decimal point one place too far right", dec(v / 10): "Decimal point one place too far left", dec(v.scaleb(p + q)): "Left out the decimal point"})


def _ddiv(r, a, b, v):
    return ask(f"Work out {nb(f'{dec(a)} ÷ {dec(b)}')}", dec(v), f"{dec(b)} × {dec(v)} = {dec(a)}", wrong={dec(v * 10): "Decimal point one place too far right", dec(v / 10): "Decimal point one place too far left", dec(a * b): "Multiplied instead of dividing"})


@template("6.NS.B.3", "0c3f03", "Divide a decimal by a whole number")
def ddiv_whole(r):
    b, v = D(r.randint(3, 18)), _d(r, 105, 2895, 2)
    return _ddiv(r, b * v, b, v)


@template("6.NS.B.3", "957007", "Divide a whole number by a decimal")
def ddiv_int(r):
    while True:
        b, v = _d(r, 2, 95, r.choice([1, 2])), D(r.randint(4, 400))
        if (b * v) % 1 == 0 and 2 <= b * v < 900:
            return _ddiv(r, b * v, b, v)


@template("6.NS.B.3", "3b40f2", "Divide decimals")
def ddiv(r):
    b, v = _d(r, 12, 98, r.choice([1, 2])), _d(r, 12, 98, 1)
    return _ddiv(r, b * v, b, v)


@template("6.NS.B.4", "926bf4", "Least common multiple")
def find_lcm(r):
    while True:
        a, b = r.sample(range(3, 13), 2)
        if lcm(a, b) not in (a, b):
            break
    m = lcm(a, b); w = {a * b: "Multiplied the numbers: a common multiple, but not the least", gcd(a, b): "Found the greatest common factor", 2 * m: "A common multiple, but not the least"}
    if r.random() < .5:
        return ask(f"What is the least common multiple of {a} and {b}?", m, f"First number in both lists", wrong=w)
    return ask(f"One light flashes every {a} seconds and another every {b} seconds. They flash together now. How many seconds until they next flash together?", m, f"Least common multiple of {a} and {b}", wrong={**w, a + b: "Added"})


@template("6.NS.B.4", "9bf544", "Greatest common factor")
def find_gcf(r):
    g = r.choice([4, 6, 8, 9, 12, 14, 15, 16, 18]); a, b = r.sample([k for k in range(2, 100 // g + 1)], 2)
    while gcd(a, b) > 1:
        a, b = r.sample([k for k in range(2, 100 // g + 1)], 2) if 100 // g > 2 else (2, 3)
    x, y = g * a, g * b; small = [k for k in range(2, g) if g % k == 0]
    w = {**{k: "A common factor, but not the greatest" for k in small}, 1: "Missed the common factors", lcm(x, y): "Found the least common multiple"}
    if r.random() < .5:
        return ask(f"What is the greatest common factor of {x} and {y}?", g, f"{x} = {g} × {a}, {y} = {g} × {b}", wrong=w)
    return ask(f"{x} pens and {y} notebooks go into bags, all the same, with none left over. What is the greatest number of bags?", g, f"Greatest common factor of {x} and {y}", wrong=w)


@template("6.NS.B.4", "c587f7", "Take out a common factor")
def take_out(r):
    g = r.randint(4, 15); a, b = r.sample([2, 3, 4, 5, 6, 7], 2)
    while gcd(a, b) > 1 or g * max(a, b) > 100:
        a, b = r.sample([2, 3, 4, 5, 6, 7], 2); g = r.randint(4, 14)
    if r.random() < .5:
        return ask(f"Write the missing number. {nb(f'{g * a} + {g * b} = {g} × ({a} + __)')}", b, f"{g * b} ÷ {g}", wrong={g * b: "Did not divide the last number", g * b - g: "Subtracted instead of dividing"})
    return ask(f"Write the missing number. {nb(f'{g * a} + {g * b} = __ × ({a} + {b})')}", g, f"The greatest common factor of {g * a} and {g * b}", wrong={g * a + g * b: "Wrote the total", 2 * g: "Doubled the factor", g * a: "Wrote the first number"})


# ---- Negative numbers
BELOW = [("A diver is {} feet below sea level. Sea level is 0.", 5, 300), ("The temperature is {} degrees below zero.", 2, 30), ("{} owes ${}. Having money is positive.", 5, 90), ("A parking level is {} floors below ground. Ground is 0.", 1, 6)]


def _minus(n):
    return {str(n): "Left out the negative sign", f"(0, –{n})": "Wrote a coordinate pair instead of one number"}


@template("6.NS.C.5", "8119c4", "A negative number in a story")
def below_zero(r):
    t, lo, hi = r.choice(BELOW); n = r.randint(lo, hi)
    s = t.format(r.choice(KIDS), n) if t.count("{}") == 2 else t.format(n)
    return ask(f"{s} Write this as one number.".replace("1 floors", "1 floor"), f"–{n}", "Below 0 is negative", wrong=_minus(n))


@template("6.NS.C.5", "f57f8f", "Opposite directions")
def opposite_dir(r):
    a, b = r.sample(range(2, 60), 2); p, q = r.choice([("Going up {} floors", "going down {} floors"), ("A gain of {} yards", "a loss of {} yards"), ("Putting in ${}", "taking out ${}"), ("Walking {} steps forward", "walking {} steps back"), ("Getting {} degrees warmer", "getting {} degrees colder")])
    if r.random() < .3:
        return ask(f"{q[0].upper() + q[1:]}".format(b) + f" is –{b}. What number is {p[0].lower() + p[1:]}?".format(a), str(a), "The opposite direction is positive", accept=[f"+{a}"], wrong={f"–{a}": "Used the wrong sign"})
    return ask(f"{p}".format(a) + f" is +{a}. What number is {q}?".format(b), f"–{b}", "The opposite direction is negative", wrong={str(b): "Left out the negative sign", f"–{a}": "Used the first number"})


@template("6.NS.C.6.a", "221563", "Opposites on a number line")
def opposite(r):
    n = r.randint(2, 40); s = r.choice([1, -1])
    if r.random() < .5:
        return ask(f"What is the opposite of {neg(s * n)}?", neg(-s * n), "The same distance on the other side of 0", wrong={neg(s * n): "Gave the same number", "0": "Gave zero"})
    return ask(f"P is at {neg(s * n)}. Q is the same distance from 0, on the other side. How far apart are P and Q?", 2 * n, f"{n} + {n}", wrong={0: "Added the two numbers", n: "Gave the distance to 0"})


@template("6.NS.C.6.a", "4c9753", "The opposite of zero")
def opp_zero(r):
    v = r.choice(LETTERS); a, b = r.randint(2, 30), r.randint(2, 9); e = r.choice([f"{a} – {a}", f"{a} × 0", f"{a * b} – {a} × {b}", f"0 ÷ {a}"])
    # The definition is given: without it the question read as a riddle (CI4). The
    # point that stays is seeing that the sum is 0, and that 0 is its own opposite.
    return ask(f"{nb(f'{v} = {e}')}. The opposite of a number is the same distance from 0, on the other side of the number line. What is the opposite of {v}?", 0, f"{v} is 0, and 0 is its own opposite", wrong={f"–{a}": "Used a number from the sum", a: "Used a number from the sum"})


@template("6.NS.C.6.a", "a40a92", "Opposite of an opposite")
def opp_opp(r):
    n = r.randint(2, 40)
    return ask(f"What is {nb(f'–(–{n})')}?", n, "The opposite of the opposite is the number itself", wrong={f"–{n}": "Used only one opposite"})


def _point(r):
    while True:
        x, y = r.randint(-9, 9), r.randint(-9, 9)
        if x and y and abs(x) != abs(y):
            return x, y


@template("6.NS.C.6.b", "8e0a94", "Reflect a point")
def reflect(r):
    x, y = _point(r); ax = r.choice("xy"); m = (x, -y) if ax == "x" else (-x, y); o = (-x, y) if ax == "x" else (x, -y)
    if r.random() < .7:
        return ask(f"{pt(x, y)} is reflected across the {ax}-axis. Where does it go?", pt(*m), f"The {'y' if ax == 'x' else 'x'}-coordinate changes sign", wrong={pt(*o): "Reflected across the other axis", pt(-x, -y): "Changed both signs", pt(y, x): "Swapped the coordinates"})
    t = r.choice([m, (-x, -y)])
    return choose(r, f"{pt(x, y)} is reflected to {pt(*t)}. Across what?", "both axes" if t == (-x, -y) else f"the {ax}-axis", {"both axes" if t != (-x, -y) else "the x-axis": "Counted the changed signs wrongly", f"the {'y' if ax == 'x' else 'x'}-axis" if t != (-x, -y) else "the y-axis": "Mixed up the two axes"}, "")


@template("6.NS.C.6.b", "ef1f09", "Find the quadrant")
def quadrant(r):
    x, y = _point(r); q = 1 if x > 0 and y > 0 else 2 if x < 0 < y else 3 if x < 0 else 4
    return ask(f"Which quadrant is {pt(x, y)} in? Write 1, 2, 3 or 4.", q, f"{'Right' if x > 0 else 'Left'} and {'up' if y > 0 else 'down'}; quadrants go counterclockwise", accept=["I II III IV".split()[q - 1]], wrong={k: "Swapped the two signs" if {q, k} == {2, 4} else "Wrong direction for one of the coordinates" if (q + k) % 2 else "Wrong direction for both coordinates" for k in (1, 2, 3, 4) if k != q})


@template("6.NS.C.6.c", "36d0fd", "Read a negative number line")
def neg_line(r):
    d = r.choice([1, 1, 2, 4]); low, top = (-r.randint(4, 8), r.randint(2, 4)) if d == 1 else (-r.choice([2, 3]), 1); k = r.choice([x for x in range(1, (top - low) * d) if (d == 1 or x % d) and x != -low * d]); v = low + F(k, d)
    s = lambda f: ("–" if f < 0 else "") + mixed(abs(f))
    return ask("What number is at P?", s(v), f"{'Left' if v < 0 else 'Right'} of 0", wrong={s(-v): "Wrong side of 0", **({s(F(int(v) - 1 if v < 0 else int(v) + 1) + (abs(v) - int(abs(v)))): "Counted from the wrong whole number"} if d > 1 else {s(v + 1): "One mark too far right", s(v - 1): "One mark too far left"})},
               figure={"kind": "numberline", "parts": d, "min": low, "max": top, "points": {"P": k}, "label_every": 1 if top - low <= 8 else 2})


@template("6.NS.C.7.a", "e3f239", "Order on a number line")
def left_right(r):
    a, b = r.sample(range(-15, 6), 2)
    while a >= 0 and b >= 0:
        a, b = r.sample(range(-15, 6), 2)
    hi, lo = max(a, b), min(a, b); left = r.random() < .6
    return ask(f"{nb(f'{neg(hi)} &gt; {neg(lo)}')}. Which number is further {'left' if left else 'right'} on a number line?", neg(lo if left else hi), "Smaller numbers are further left", wrong={neg(hi if left else lo): "Mixed up left and right, or the order of negative numbers"})


@template("6.NS.C.7.b", "0a31d0", "Order negative numbers in a story")
def order_neg(r):
    v = r.sample([x for x in range(-20, 8) if x], 3)
    while sum(x < 0 for x in v) < 2:
        v = r.sample([x for x in range(-20, 8) if x], 3)
    stem, f = r.choice([("Order these temperatures from coldest to warmest.", lambda x: f"{neg(x)}°"), ("Order these from lowest to highest.", lambda x: f"{neg(x)} m")])
    return ordered(r, stem, [f(x) for x in v], v, "Further left on a number line is lower", "Ordered the other way round", ([abs(x) for x in v], "Ignored the negative signs"))


@template("6.NS.C.7.c", "62c8cf", "Absolute value")
def absolute(r):
    n = r.randint(2, 40); k = r.randrange(3)
    if k == 0:
        return ask(f"What is {nb(f'|–{n}|')}?", n, f"–{n} is {n} from 0", wrong={f"–{n}": "Kept the negative sign", "0": "Gave zero"})
    if k == 1:
        m = r.randint(2, 30)
        return ask(f"Work out {nb(f'|–{n}| + |{m}|')}", n + m, f"{n} + {m}", wrong={neg(m - n): "Kept the negative sign", abs(m - n): "Subtracted"})
    return ask(f"A number is {n} units from 0 and less than 0. What is it?", f"–{n}", "Left of 0", wrong={n: "Gave the distance, not the number"})


@template("6.NS.C.7.c", "8ef052", "Absolute value in a story")
def abs_story(r):
    n = r.randint(5, 95); t = r.choice([f"A bank balance is –${n}. How many dollars are owed?", f"A fish is at –{n} feet. How many feet below the surface is it?", f"The temperature is –{n}°. How many degrees below zero is that?", f"A submarine is at –{n} meters. How many meters must it rise to reach the surface?"])
    return ask(t, n, f"|–{n}| = {n}", wrong={f"–{n}": "Kept the negative sign"})


@template("6.NS.C.7.d", "f1a27d", "Biggest debt is not the biggest number")
def biggest_debt(r):
    v = r.sample(range(5, 95), 3); who = r.sample(KIDS, 3); most = r.random() < .5
    t = r.choice([("balance", "${}", "owes", "dollars"), ("depth", "{} m", "is", "deep")])
    i = v.index(max(v) if most else min(v)); j = v.index(min(v) if most else max(v))
    s = ", ".join(f"{w} –{'$' if t[0] == 'balance' else ''}{n}{' m' if t[0] == 'depth' else ''}" for w, n in zip(who, v))
    q = ("Who owes the most?" if most else "Who has the greatest balance?") if t[0] == "balance" else ("Who is deepest?" if most else "Who is highest?")
    return ask(f"{'Bank balances' if t[0] == 'balance' else 'Positions of three divers'}: {s}. {q}", who[i], f"–{v[i]} is {'furthest from' if most else 'nearest to'} 0", wrong={who[j]: "Mixed up the size of the number and its place on the number line"})


@template("6.NS.C.8", "1ba53b", "Distance between two points")
def point_dist(r):
    x, (a, b) = r.randint(-8, 8), r.sample(range(-9, 10), 2); p, q = ((x, a), (x, b)) if r.random() < .5 else ((a, x), (b, x))
    while a * b >= 0 and r.random() < .7:
        a, b = r.sample(range(-9, 10), 2); p, q = ((x, a), (x, b)) if p[0] == q[0] else ((a, x), (b, x))
    return ask(f"How many units is it from {pt(*p)} to {pt(*q)}?", abs(a - b), f"{abs(a)} + {abs(b)}" if a * b < 0 else f"{max(abs(a), abs(b))} – {min(abs(a), abs(b))}", wrong=_gap_wrong(a, b) if a and b else {})


# ---- Ratios and rates
MIX = [("pears", "apples"), ("cats", "dogs"), ("red beads", "blue beads"), ("girls", "boys"), ("pens", "pencils")]


def ratio(a, b):
    g = gcd(a, b)
    return list(dict.fromkeys(f for x, y in ((a, b), (a // g, b // g)) for f in (f"{x}:{y}", f"{x} to {y}", f"{x}/{y}")))


@template("6.RP.A.1", "6e6acf", "Write a ratio")
def write_ratio(r):
    x, y = r.choice(MIX); a, b = r.sample(range(3, 16), 2)
    if r.random() < .35:
        return ask(f"There are {a} {x} and {b} {y}. Write the ratio of {x} to all of them.", ratio(a, a + b)[0], f"{a + b} in all", accept=ratio(a, a + b)[1:], wrong={ratio(a, b)[0]: f"Compared {x} with {y}, not with all of them", ratio(a + b, a)[0]: "Wrote the ratio the wrong way round"})
    return ask(f"There are {a} {x} and {b} {y}. Write the ratio of {y} to {x}.", ratio(b, a)[0], f"{y} first", accept=ratio(b, a)[1:], wrong={ratio(a, b)[0]: "Wrote the ratio the wrong way round", f"{b}:{a + b}": "Compared a part with all of them"})


@template("6.RP.A.1", "703931", "Say what a ratio means")
def say_ratio(r):
    x, y = r.choice(MIX); a, b = r.sample(range(2, 8), 2)
    while gcd(a, b) > 1:
        a, b = r.sample(range(2, 8), 2)
    k = r.randint(2, 6)
    return choose(r, f"There are {a * k} {x} and {b * k} {y}. Which is true?", f"{a} {x} for every {b} {y}", {f"{b} {x} for every {a} {y}": "Swapped the two numbers", f"{abs(b - a)} more {y if b > a else x} for every one": "Subtracted instead of comparing as a ratio"}, f"Divide both by {k}")


@template("6.RP.A.1", "ff2575", "Equal ratios")
def equal_ratio(r):
    a, b = r.sample(range(2, 10), 2); k = r.randint(2, 7); x, y = r.choice(MIX)
    if r.random() < .5:
        return ask(f"Write the missing number. {nb(f'{a}:{b} = {a * k}:__')}", b * k, f"Multiply both by {k}", wrong={b + a * k - a: "Added the same number to both", b: "Kept the second number the same", a * k + b: "Added"})
    return ask(f"For every {a} {x} there are {b} {y}. There are {a * k} {x}. How many {y} are there?", b * k, f"Multiply both by {k}", wrong={b + a * k - a: "Added the same number to both", b: "Kept the second number the same"})


RATE = [("{} drives {} miles in {} hours", "miles in one hour"), ("{} reads {} pages in {} days", "pages in one day"), ("{} pays ${} for {} tickets", "dollars for one ticket"), ("{} types {} words in {} minutes", "words in one minute"), ("{} picks {} apples from {} trees", "apples from one tree")]


def _rate(r):
    s, q = r.choice(RATE); n = r.randint(2, 9); u = r.choice([r.randint(3, 25), F(r.randint(3, 12)) + F(1, 2)]); u = F(u)
    if (u * n).denominator > 1:
        n += 1
    return s.format(r.choice(KIDS), u * n, n), q, int(u * n), n, u


@template("6.RP.A.2", "b9b94f", "Find a unit rate")
def unit_rate(r):
    s, q, t, n, u = _rate(r)
    return ask(f"{s}. How many {q}?", mixed(u), f"{t} ÷ {n}", accept=[dec(D(u.numerator) / u.denominator)], wrong={mixed(1 / u): "Divided the wrong way round", t - n: "Subtracted", t * n: "Multiplied"})


@template("6.RP.A.2", "523d04", "Use the word per")
def per(r):
    s, q, t, n, u = _rate(r)
    while u == n:                                                        # the choices must differ
        s, q, t, n, u = _rate(r)
    what = q.split(" ")[0]; each = q.split(" ")[-1]
    return choose(r, f"{s}. Which is the rate?", f"{mixed(u)} {what} per {each}", {f"{t} {what} per {each}": "Used the total", f"{n} {what} per {each}": "Used the number of groups"}, f"{t} ÷ {n}")


@template("6.RP.A.2", "db4c25", "A ratio as a unit rate")
def ratio_rate(r):
    a, b = r.randint(3, 40), r.randint(2, 9)
    while a % b == 0 and r.random() < .5 or a == b:
        a = r.randint(3, 40)
    return ask(f"Write the missing number. {nb(f'{a}:{b} = __:1')}", mixed(F(a, b)), f"{a} ÷ {b}", wrong={mixed(F(b, a)): "Divided the wrong way round", abs(a - b + 1): "Subtracted the same number from both", a: "Kept the first number the same"})


@template("6.RP.A.3.a", "23e852", "Fill a ratio table")
def ratio_table(r):
    a, b = r.sample(range(2, 9), 2); ks = sorted(r.sample(range(2, 9), 2)); cols = r.choice([("cups", "people"), ("hours", "miles"), ("bags", "pounds")])
    rows = [[a, b]] + [[a * k, b * k] for k in ks]; i = r.randint(1, 2); j = r.randrange(2); v = rows[i][j]; k = ks[i - 1]; rows[i][j] = "?"
    o = rows[i][1 - j]
    return ask("What number should be at the question mark?", v, f"Multiply the first row by {k}", wrong={(a, b)[j] + o - (a, b)[1 - j]: "Added the same number to both", v + (a, b)[j]: "One group too many", v - (a, b)[j]: "One group too few"}, figure={"kind": "table", "rows": [list(cols)] + rows})


@template("6.RP.A.3.a", "05492c", "Compare ratios")
def compare_ratio(r):
    while True:
        m = [(r.randint(1, 6), r.randint(2, 9)) for _ in range(3)]; v = [F(a, b) for a, b in m]
        if len(set(v)) == 3 and len({a for a, _ in m}) > 1:
            break
    i = v.index(max(v)); big_ = max(range(3), key=lambda k: m[k][0])
    return ask("Juice is mixed with water. Which mix is strongest?", "ABC"[i], ", ".join(f"{a}/{b}" for a, b in m), wrong={x: "Chose the mix with the most juice, not the most juice for its water" if k == big_ else "Compared the amounts, not the ratios" for k, x in enumerate("ABC") if k != i},
               figure={"kind": "table", "rows": [["mix", "juice", "water"]] + [[x, a, b] for x, (a, b) in zip("ABC", m)]})


@template("6.RP.A.3.b", "29e60e", "Use a unit rate")
def use_rate(r):
    k = r.randrange(3)
    if k == 0:
        n, p, m = r.randint(2, 8), r.randint(2, 15), r.randint(3, 12)
        while m == n:
            m = r.randint(3, 12)
        return ask(f"{n} notebooks cost ${n * p}. How many dollars do {m} cost?", m * p, f"${p} each", wrong={n * p + m - n: "Added the extra notebooks to the price", n * p * m: "Multiplied without finding the price of one", p: "Gave the price of one"})
    if k == 1:
        v, t, d = r.choice([30, 40, 45, 50, 60]), r.randint(2, 5), r.randint(3, 9)
        while d == t:
            d = r.randint(3, 9)
        return ask(f"A train goes {v * t} miles in {t} hours. At that speed, how many hours does it take to go {v * d} miles?", d, f"{v} miles an hour", wrong={v * d - v * t: "Subtracted the miles", v: "Gave the speed"})
    a, b, c = r.sample([4, 5, 6, 8, 10, 12], 3); cents = r.sample(range(45, 99), 3); P = [D(x * y) / 100 for x, y in zip((a, b, c), cents)]; i = cents.index(min(cents))
    return ask(f"Which pack costs least for each pen? {nb('  ').join(nb(f'{x}: {n} for ${p}') for x, n, p in zip('ABC', (a, b, c), P))}", "ABC"[i], ", ".join(f"{x} {y}¢" for x, y in zip("ABC", cents)) + " each",
               wrong={x: "Chose the lowest price, not the lowest price for each" if P[j] == min(P) else "Chose the biggest pack" if (a, b, c)[j] == max(a, b, c) else "Did not find the price of one" for j, x in enumerate("ABC") if j != i})


@template("6.RP.A.3.c", "c75962", "Find a percent of a number")
def percent_of(r):
    p = r.choice([5, 10, 15, 20, 25, 30, 35, 40, 45, 60, 65, 75, 80, 90]); n = 20 * r.randint(2, 20)
    v = F(p * n, 100); t = r.choice([f"What is {p}% of {n}?", f"{p}% of {n} children ride the bus. How many is that?"])
    return ask(t, mixed(v), f"{p}/100 × {n}", wrong={mixed(v * 10): "Divided by 10, not 100", mixed(F(n * 100, p)): "Found the whole, not the part", mixed(n - v): f"Found {100 - p}%", **({n - p: "Subtracted the percent"})})


@template("6.RP.A.3.c", "e6525d", "Find the whole from a percent")
def percent_whole(r):
    p = r.choice([5, 10, 15, 20, 25, 30, 35, 40, 60, 75, 80]); n = 20 * r.randint(2, 20); v = p * n // 100
    t = r.choice([f"{v} is {p}% of what number?", f"{p}% of a class went home. That was {v} children. How many are in the class?" if n <= 40 else f"{p}% of the seats are taken. That is {v} seats. How many seats are there?"])
    return ask(t, n, f"{v} ÷ {p} × 100", wrong={mixed(F(p * v, 100)): "Found the percent of the number given", v + p: "Added the percent", v * p: "Multiplied without dividing by 100"})


CONV = [("inches", "feet", 12), ("feet", "yards", 3), ("ounces", "pounds", 16), ("cups", "gallons", 16), ("quarts", "gallons", 4), ("minutes", "hours", 60), ("cm", "m", 100), ("g", "kg", 1000)]


@template("6.RP.A.3.d", "18baa9", "Change units")
def convert(r):
    s, b, k = r.choice(CONV); q = F(r.choice([x for x in range(5, 40) if x % 4]), 4) if k % 4 == 0 else F(r.randint(2, 12))
    q = q if (q * k).denominator == 1 else F(int(q))
    if r.random() < .5:
        return ask(f"How many {b} are in {big(int(q * k))} {s}?", mixed(q), f"{int(q * k)} ÷ {k}", accept=[dec(D(q.numerator) / q.denominator)], wrong={int(q * k) * k: "Multiplied instead of dividing", **({int(q): "Left off the part that was left over", int(q) + 1: "Rounded up"} if q.denominator > 1 else {})})
    return ask(f"How many {s} are in {mixed(q)} {b}?", int(q * k), f"{mixed(q)} × {k}", wrong={mixed(q / k): "Divided instead of multiplying", int(q) * k: "Left out the fraction part", mixed(q + k): "Added"})


@template("6.RP.A.3.d", "534e2e", "Use a conversion rate")
def convert_rate(r):
    a, b, u, w = r.choice([(8, 5, "kilometers", "miles"), (5, 2, "centimeters", "inches"), (11, 5, "pounds", "kilograms"), (19, 5, "liters", "gallons")]); k = r.randint(2, 12)
    if r.random() < .5:
        return ask(f"{a} {u} is about {b} {w}. About how many {u} is {b * k} {w}?", a * k, f"{b * k} ÷ {b} × {a}", wrong={a + b * k - b: "Added the same number to both", b * k * a: "Did not divide", mixed(F(b * k * b, a)): "Used the rate the wrong way round"})
    return ask(f"{a} {u} is about {b} {w}. About how many {w} is {a * k} {u}?", b * k, f"{a * k} ÷ {a} × {b}", wrong={b + a * k - a: "Added the same number to both", a * k * b: "Did not divide", mixed(F(a * k * a, b)): "Used the rate the wrong way round"})


# ---- Data
@template("6.SP.A.1", "3fd3c6", "Questions with answers that vary")
def statistical(r):
    who = r.choice(KIDS)
    vary = ["How old are the students in a class?", "How far do families drive to school?", "How many pets do my neighbors have?", "How long do players practice each day?"]
    one = [f"How old is {who}?", "How many days are in May?", "How many legs does a spider have?", f"How tall is {who}'s door?"]
    a, b = r.choice([(1, 2), (2, 1)]); o = [(x, 1) for x in r.sample(vary, a)] + [(x, 0) for x in r.sample(one, b)]; r.shuffle(o)
    good = pick_letters([x for x, y in zip("ABC", o) if y[1]])
    return ask(f"Which need data from many people? Write all the letters. {listed([y[0] for y in o])}", good, "The answers would vary", wrong={pick_letters([x for x in "ABC" if x not in good]): "Picked a question with one answer", "ABC": "Chose every question"})


def _dots(vals, name="", lo=None, hi=None):
    lo, hi = min(vals) if lo is None else lo, max(vals) if hi is None else hi
    return {"kind": "dotplots", "data": {name: sorted(vals)}, "min": lo, "max": hi, "step": 1}


def _sample(r, lo, hi, n):
    return sorted(r.randint(lo, hi) for _ in range(n))


@template("6.SP.A.2", "24b6a8", "Shape of the data")
def shape(r):
    s = r.randint(0, 6); k = r.choice(["right", "left", "even"])
    c = {"right": [4, 5, 3, 2, 1, 1, 0], "left": [0, 1, 1, 2, 3, 5, 4], "even": [1, 2, 4, 5, 4, 2, 1]}[k]
    if k != "even":
        c = [max(0, x + r.choice([0, 0, 1])) if x > 1 else x for x in c]
    vals = [s + i for i, n in enumerate(c) for _ in range(n)]
    right = {"right": "to the right", "left": "to the left", "even": "neither side"}[k]
    return choose(r, "Which way does the long tail go?", right, {x: "Named the side where the data bunch up" if k != "even" and x != "neither side" else "Misread the shape" for x in ("to the right", "to the left", "neither side") if x != right}, "The tail is the thin, stretched-out end", figure=_dots(vals, "", s, s + 6))


@template("6.SP.A.2", "ee7501", "Read the center and spread")
def centre_spread(r):
    s = r.randint(0, 8); v = _sample(r, s, s + 7, r.choice([7, 9, 11])); v[0], v[-1] = s, s + r.randint(5, 7); v = sorted(v)
    if r.random() < .5:
        return ask("Each dot is one value, read from the number line under it. What is the range of the values?", v[-1] - v[0], f"{v[-1]} – {v[0]}", wrong={v[-1]: "Gave the greatest value", f"{v[0]}-{v[-1]}": "Wrote the two ends instead of subtracting", len(v): "Counted the dots"}, figure=_dots(v))
    m = v[len(v) // 2]
    # How to read a dot plot is said, not assumed: a child did not know to take each
    # dot's value from the line (CI10)
    return ask("Each dot is one value, read from the number line under it. What is the median of the values?", m, f"The middle of {len(v)} dots", wrong={mixed(F(v[0] + v[-1], 2)): "Found the middle of the scale, not of the dots", max(set(v), key=v.count): "Gave the value with the most dots", mixed(F(sum(v), len(v))): "Found the mean"}, figure=_dots(v))


@template("6.SP.A.3", "26d222", "One number for the center")
def centre(r):
    n = r.choice([4, 5]); m = r.randint(6, 20)
    while True:
        v = [m + r.randint(-5, 5) for _ in range(n - 1)]; last = m * n - sum(v)
        if last > 0 and abs(last - m) < 9 and len(set(v)) > 1:
            break
    return ask(f"{n} scores have a mean of {m}. The first {n - 1} are {', '.join(map(str, v[:-1]))} and {v[-1]}. What is the other score?", last, f"{m} × {n} – {sum(v)}", wrong={m: "Gave the mean", mixed(F(sum(v), n - 1)): "Found the mean of the scores given", m * n: "Found the total and stopped"})


@template("6.SP.A.3", "d6f0d3", "One number for the spread")
def spread(r):
    lo, g = r.randint(3, 40), r.randint(6, 30); k = r.random() < .5
    if k:
        return ask(f"The range of some scores is {g}. The lowest score is {lo}. What is the highest?", lo + g, f"{lo} + {g}", wrong={abs(g - lo): "Subtracted instead of adding", g: "Gave the range"})
    v = sorted([lo + r.randint(1, g - 1) for _ in range(3)]); e = r.randint(2, 9); s = [lo, *v, lo + g]; r.shuffle(s)
    return ask(f"The scores are {', '.join(map(str, s))}. A score of {lo + g + e} is added. How much does the range go up?", e, f"{g + e} – {g}", wrong={g + e: "Gave the new range", lo + g + e: "Gave the new score", 0: "Thought the range stays the same"})


@template("6.SP.A.3", "f6b991", "What one number says about the data")
def one_number(r):
    n, m = r.randint(4, 12), r.randint(3, 15); who = r.choice(KIDS)
    if r.random() < .5:
        return ask(f"{n} friends have a mean of {m} cards each. They put all the cards together. How many is that?", n * m, f"{n} × {m}", wrong={m: "Gave the mean", n + m: "Added", mixed(F(m, n)): "Divided"})
    v = r.sample(range(3, 30), 5); s = sorted(v)
    return ask(f"{who} has scores of {', '.join(map(str, v))}. How many of the scores are greater than the median?", 2, f"The median is {s[2]}", wrong={s[2]: "Gave the median", 3: "Counted the median itself", sum(x > v[2] for x in v) if sum(x > v[2] for x in v) != 2 else 5: "Did not put the scores in order"})


@template("6.SP.B.5.a", "64c608", "Count the data")
def how_many_data(r):
    if r.random() < .5:
        s = r.randint(0, 8); v = _sample(r, s, s + 6, r.randint(8, 15)); fig = _dots(v); u = len(set(v))
        return ask("Each dot is one child. How many children are there?", len(v), "Count every dot", wrong={u: "Counted the columns", sum(v): "Added the numbers on the line", max(v): "Gave the greatest value"}, figure=fig)
    e = [10 * k for k in range(5)]; c = [r.randint(1, 8) for _ in range(4)]
    return ask("How many children are in this graph?", sum(c), " + ".join(map(str, c)), wrong={max(c): "Gave the tallest bar", 4: "Counted the bars", e[-1]: "Gave the last number along the bottom"}, figure={"kind": "histogram", "edges": e, "counts": c, "step": 2, "caption": "children by minutes read"})


@template("6.SP.B.5.b", "6c56f9", "What the data measure")
def what_measured(r):
    who = r.choice(KIDS); n = r.randint(8, 20)
    s, right, bad = r.choice([(f"{who} times {n} runs.", "seconds for each run", ["number of runs", "meters in each run"]), (f"{who} weighs {n} apples.", "grams for each apple", ["number of apples", "centimeters around each apple"]), (f"{who} measures {n} plants with a ruler.", "centimeters for each plant", ["number of plants", "grams for each plant"]),
                              (f"{who} asks {n} friends how long they slept.", "hours for each friend", ["number of friends", "bedtime of each friend"])])
    return choose(r, f"{s} What are the numbers in the list?", right, {bad[0]: "That is how many pieces of data there are", bad[1]: "That was not measured"}, "")


@template("6.SP.B.5.c", "dc8ffe", "Find the value that stands out")
def outlier(r):
    m = r.randint(10, 40); v = [m + r.randint(-3, 3) for _ in range(6)]; o = m + r.choice([25, 30, 40]) if m < 30 or r.random() < .5 else m - 25; v.insert(r.randrange(7), o)
    return ask(f"The data are {', '.join(map(str, v))}. Which value is far from the rest?", o, f"The others are from {min(x for x in v if x != o)} to {max(x for x in v if x != o)}", wrong={v[-1] if v[-1] != o else v[0]: "Chose an end of the list", sorted(v)[3]: "Gave the median", min(v) if o > m else max(v): "Chose the other end"})


@template("6.SP.B.5.c", "2ad874", "Mean and median")
def mean_median(r):
    n = r.choice([4, 5, 6])
    if r.random() < .5:
        while True:
            v = [r.randint(2, 25) for _ in range(n)]
            if sum(v) % n == 0 and len(set(v)) == n:
                break
        s = sorted(v); med = F(s[(n - 1) // 2] + s[n // 2], 2)
        return ask(f"What is the mean of {', '.join(map(str, v))}?", sum(v) // n, f"{sum(v)} ÷ {n}", wrong={mixed(med): "Found the median", sum(v): "Added but did not divide", s[-1] - s[0]: "Found the range"})
    v = r.sample(range(2, 40), n); s = sorted(v); med = F(s[(n - 1) // 2] + s[n // 2], 2)
    return ask(f"What is the median of {', '.join(map(str, v))}?", mixed(med), f"In order: {', '.join(map(str, s))}", accept=[dec(D(med.numerator) / med.denominator)], wrong={mixed(F(v[(n - 1) // 2] + v[n // 2], 2)): "Did not put the numbers in order", mixed(F(sum(v), n)): "Found the mean", **({s[n // 2]: "Took only one of the two middle numbers", s[n // 2 - 1]: "Took only one of the two middle numbers"} if n % 2 == 0 else {})})


@template("6.SP.B.5.c", "3280ab", "Interquartile range and mean absolute deviation")
def iqr_mad(r):
    if r.random() < .5:
        v = sorted(r.sample(range(2, 40), r.choice([7, 8]))); a, q1, m, q3, b = pictures.five_numbers(v); f = lambda x: mixed(F(str(x)))
        return ask(f"What is the interquartile range of {', '.join(map(str, v))}?", f(F(str(q3)) - F(str(q1))), f"{f(q3)} – {f(q1)}", accept=[dec(D(str(q3)) - D(str(q1)))], wrong={b - a: "Found the range", f(m): "Found the median", f(q3): "Gave the upper quartile", f(q1): "Gave the lower quartile"})
    m, a, b = r.randint(8, 25), r.randint(1, 3), r.randint(4, 6); v = [m - a, m + a, m - b, m + b]; r.shuffle(v); d = F(2 * a + 2 * b, 4)
    return ask(f"The mean of {', '.join(map(str, v))} is {m}. What is the mean absolute deviation?", mixed(d), f"({a} + {a} + {b} + {b}) ÷ 4", accept=[dec(D(d.numerator) / d.denominator)], wrong={2 * a + 2 * b: "Added the distances but did not divide", 0: "Let distances below the mean cancel those above", 2 * b: "Found the range", m: "Gave the mean"})


@template("6.SP.B.5.d", "8f6aea", "Which center fits the data")
def best_centre(r):
    while True:
        m = r.randint(4, 12); v = sorted(m + r.randint(-2, 2) for _ in range(4)); o = r.randint(35, 70); s = v + [o]
        if sum(s) % 5 == 0 and len(set(v)) > 2:
            break
    mean, med = sum(s) // 5, s[2]; r.shuffle(s)
    return ask(f"The data are {', '.join(map(str, s))}. The mean is {mean} and the median is {med}. Which number is closer to most of the data?", med, f"{o} pulls the mean up", wrong={mean: "Did not see that one big value pulls the mean up", o: "Gave the value that stands out"})


@template("6.SP.B.5.d", "5b18f5", "Which spread fits the data")
def best_spread(r):
    v = sorted(r.sample(range(10, 22), 7)); o = r.randint(60, 90); s = v[:-1] + [o]; _, q1, _, q3, _ = pictures.five_numbers(s); g = s[-1] - s[0]; i = F(str(q3)) - F(str(q1))
    return ask(f"The data are {', '.join(map(str, s))}. The range is {g} and the interquartile range is {mixed(i)}. Which number is hardly changed if {o} is taken out?", mixed(i), f"The range would fall to {s[-2] - s[0]}", wrong={g: f"The range uses the {o}, so it changes most", o: "Gave the value taken out"})


# ---- Kinds of question from Illustrative Mathematics and Eureka Math (written here)
@template("6.EE.B.7", "e50eda 1981017", "Solve from a tape diagram")
def tape_eq(r):
    if r.random() < .5:
        k, x = r.randint(3, 6), r.randint(3, 15); t = k * x
        return ask("The tape diagram shows equal parts. What is x?", x, f"{t} ÷ {k}", wrong={t * k: "Multiplied instead of dividing", t - k: "Took away instead of dividing"},
                   figure={"kind": "tape", "bars": [[{"label": "x", "w": 1} for _ in range(k)]], "total": str(t)})
    p, x = r.randint(4, 30), r.randint(5, 40)
    return ask("What is x?", x, f"{x + p} – {p}", wrong={x + 2 * p: "Added instead of taking away"},
               figure={"kind": "tape", "bars": [[{"label": "x", "w": max(x, p) * 1.2}, {"label": str(p), "w": max(p, x * .4)}]], "total": str(x + p)})


@template("6.RP.A.3.c", "c75962", "Percent on a double number line")
def dnl_percent(r):
    step = r.choice([20, 25]); n = 100 // step
    t = r.choice([20, 40, 60, 80, 120, 200]) if step == 25 else r.choice([10, 20, 30, 40, 50, 60])
    k = r.randint(1, n - 1); p = k * step; v = t * p // 100
    tops = ["0"] + ["" for _ in range(n - 1)] + [str(t)]; tops[k] = "?"
    bottoms = [f"{i * step}%" for i in range(n + 1)]
    return ask(f"What is {p}% of {t}?", v, f"{p}% is {k} of the {n} equal steps to {t}",
               wrong={p: "Gave the percent", v + t // n: "Counted one step too many"},
               figure={"kind": "dnl", "top": tops, "bottom": bottoms})


# ---- Properties, variables, prime factors, division and data
# Properties of multiplication, named and used (Learning Commons puts these in 3.OA.B.5)
_PROPS = {"commutative": "a28564", "associative": "3d90c5", "distributive": "270da5"}


@template("3.OA.B.5", "a28564 3d90c5 270da5", "Name the property")
def name_property(r):
    a, b, c = r.sample(range(2, 10), 3)
    stmt, right = r.choice([
        (f"{a} × {b} = {b} × {a}", "commutative"), (f"({a} × {b}) × {c} = {a} × ({b} × {c})", "associative"),
        (f"{a} × ({b} + {c}) = {a} × {b} + {a} × {c}", "distributive"),
    ])
    others = [x for x in _PROPS if x != right]
    return choose(r, f"Which property does {nb(stmt)} show?", right, {o: "Mixed up the names of the properties" for o in others}, "")


@template("3.OA.B.5", "a28564 3d90c5 270da5", "Use a property to find n")
def property_n(r):
    a, b, c = r.sample(range(2, 10), 3)
    stmt, n = r.choice([
        (f"{a} × ({b} + {c}) = ({a} × {b}) + ({a} × n)", c), (f"({a} × {b}) + (n × {c}) = {a} × ({b} + {c})", a),
        (f"({a} × {b}) × {c} = {a} × (n × {c})", b), (f"{a} × {b} = n × {a}", b),
    ])
    return ask(f"What is n? {nb(stmt)}", n, "Both sides are the same numbers, put together another way",
               wrong={a * (b + c): "Worked out the whole expression"} if a * (b + c) != n else {})


# Stories where one amount changes with another, as a table: (what changes, its unit,
# what it changes, its unit, the story, starting amounts, changes per step, +1 growing,
# -1 shrinking, 0 a price per unit)
_GROWTH = [("Time", "hours", "Height", "in.", "A candle is {s} inches tall. It burns {d} inches shorter every hour.", [9, 10, 12, 14], ["0.5", "1", "1.25", "1.5"], -1),
           ("Time", "months", "Height", "ft", "A tree is {s} feet tall when it is planted. It grows {d} feet every month.", [3, 4, 5, 6], ["0.5", "1", "1.5", "2"], 1),
           ("Time", "min", "Temperature", "°", "An oven is at {s}°. It warms up by {d}° every minute.", [70, 72, 75], ["5", "7", "8", "10"], 1),
           ("Weight", "lb", "Cost", "$", "Potatoes cost ${d} a pound.", [0], ["1.25", "1.50", "1.85", "2.20"], 0)]


def _growth(r):
    x, xu, y, yu, text, starts, steps, sign = r.choice(_GROWTH)
    s0, d = D(r.choice(starts)), D(r.choice(steps))
    f = lambda k: s0 + sign * d * k if sign else d * k
    return x, xu, y, yu, text.format(s=s0, d=d), f


@template("6.EE.C.9", "3435b2", "Which variable depends on the other")
def dependent(r):
    x, xu, y, yu, story, _ = _growth(r)
    kind = r.choice(["dependent", "independent"])
    right, other = (f"{y.lower()}", f"{x.lower()}") if kind == "dependent" else (f"{x.lower()}", f"{y.lower()}")
    return choose(r, f"{story} Which is the {kind} variable?", right, {other: "Mixed up which one depends on the other"},
                  f"The {y.lower()} depends on the {x.lower()}")


@template("6.EE.C.9", "cc56ee", "Finish a table for a story")
def growth_table(r):
    x, xu, y, yu, story, f = _growth(r)
    k = r.choice([3, 4])
    money = yu == "$"
    show = (lambda v: f"{v:.2f}") if money else dec
    rows = [[f"{x} ({xu})", "1", "2", str(k)], [f"{y} ({yu})", show(f(1)), show(f(2)), "?"]]
    return ask(f"{story} What number goes where the ? is?", show(f(k)), f"Keep the same change for each step",
               accept=[dec(f(k)), f"${f(k):.2f}"] if money else [],
               wrong={show(f(k - 1)): "Stopped one step short"} if k == 4 else {show(f(2)): "Gave the last value in the table"},
               figure={"kind": "table", "rows": rows})


def _primes(n):
    out, p = [], 2
    while n > 1:
        while n % p == 0:
            out.append(p); n //= p
        p += 1
    return out


@template("5.OA.A.2.1", "a82e53", "Prime factorization")
def prime_factors(r):
    while True:
        n = r.randint(12, 50); ps = _primes(n)
        if len(ps) >= 3 and len(set(ps)) >= 2:
            break
    right = " × ".join(map(str, ps))
    if r.random() < .5:
        return ask(f"Write the missing number. All the factors are prime. {nb(f'{n} = ' + ' × '.join(map(str, ps[:-1])) + ' × __')}", ps[-1], right,
                   wrong={n // ps[0]: "Divided by only one factor"})
    a = ps[0] * ps[1]; bad1 = " × ".join(map(str, sorted([a] + ps[2:])))
    bad2 = f"{ps[0]} × {n // ps[0]}"
    others = {b: "Stopped before every factor was prime" for b in dict.fromkeys([bad1, bad2]) if b != right}
    return choose(r, f"Which is the prime factorization of {n}?", right, others, "Break it down until every factor is prime")


def _data(r, k, lo, hi, repeat=True):
    xs = [r.randint(lo, hi) for _ in range(k)]
    if repeat:
        xs[r.randrange(k)] = xs[0] = r.randint(lo, hi)
    return xs


@template("6.SP.B.5.c", "2ad874", "The mode")
def mode(r):
    while True:
        xs = r.sample(range(10, 99), r.randint(7, 9)) if r.random() < .25 else _data(r, r.randint(7, 9), 10, 60)
        counts = {v: xs.count(v) for v in xs}; top = max(counts.values())
        modes = [v for v, c in counts.items() if c == top]
        if top == 1 or len(modes) == 1:
            break
    right = "no mode" if top == 1 else str(modes[0])
    s = sorted(xs); med = s[len(s) // 2] if len(s) % 2 else None
    return ask(f"What is the mode of {', '.join(map(str, xs))}? If there is no mode, write no mode.", right,
               "The value that comes most often" if top > 1 else "No value comes more than once", accept=["none"] if top == 1 else [],
               wrong={str(med): "Gave the median"} if med is not None and str(med) != right else {})


@template("6.SP.B.5.c", "3280ab 2ad874", "Read a box plot")
def read_boxplot(r):
    # Every value on a labelled tick, so it can be read off the plot
    lo = r.choice([30, 40, 50]); q1 = lo + 10 * r.randint(1, 2); md = q1 + 10 * r.randint(1, 2); q3 = md + 10 * r.randint(1, 2); hi = q3 + 10 * r.randint(1, 2)
    fig = {"kind": "boxplots", "data": {"": [lo, q1, md, q3, hi]}, "min": lo - 10, "max": hi + 10, "step": 10}
    k = r.randrange(3)
    if k == 0:
        return ask("The box plot shows quiz scores. Half of the scores are higher than what number?", md, "The median: the line in the box",
                   wrong={q3: "Gave the upper quartile", q1: "Gave the lower quartile"}, figure=fig)
    if k == 1:
        return ask("The box plot shows quiz scores. What is the range?", hi - lo, f"{hi} – {lo}",
                   wrong={q3 - q1: "Gave the interquartile range", hi: "Gave the greatest score"}, figure=fig)
    return ask("The box plot shows quiz scores. What is the interquartile range?", q3 - q1, f"{q3} – {q1}: the length of the box",
               wrong={hi - lo: "Gave the range", md: "Gave the median"}, figure=fig)


@template("6.SP.B.5.c", "2ad874 3280ab", "Read a stem-and-leaf plot")
def stem_leaf(r):
    first = r.randint(1, 6); stems = list(range(first, first + r.randint(3, 4)))     # every stem in between is listed
    xs = sorted(10 * s + r.randint(0, 9) for s in stems for _ in range(r.randint(1, 3)))
    if len(xs) % 2 == 0:
        xs = xs[:-1]
    rows = [["Stem", "Leaf"]] + [[str(s), " ".join(str(v % 10) for v in xs if v // 10 == s)] for s in stems]
    if r.random() < .5:
        return ask("The stem-and-leaf plot shows a set of data. A stem of 3 and a leaf of 5 is 35. What is the median?", xs[len(xs) // 2],
                   "The middle value", wrong={xs[len(xs) // 2 - 1]: "Counted to one before the middle"}, figure={"kind": "table", "rows": rows})
    return ask("The stem-and-leaf plot shows a set of data. A stem of 3 and a leaf of 5 is 35. What is the range?", xs[-1] - xs[0],
               f"{xs[-1]} – {xs[0]}", wrong={xs[-1]: "Gave the greatest value", stems[-1] - stems[0]: "Took away the stems only"}, figure={"kind": "table", "rows": rows})


@template("3.OA.B.6", "6c50e1", "Use a multiplication to divide")
def inverse_check(r):
    # Multiplying and dividing undo each other
    a, b = r.randint(12, 39), r.randint(11, 99)
    return ask(f"{a} × {b} = {big(a * b)}. So {big(a * b)} ÷ {a} = __", b, "Division undoes multiplication",
               wrong={a: "Gave the number divided by", a * b: "Gave the product"})


@template("5.NBT.B.6", "e8d8c4 05283a", "Undo a division with a remainder")
def undo_division(r):
    a, b = r.randint(12, 39), r.randint(11, 99)
    m = r.randint(1, a - 1); n = a * b + m; who = r.choice(KIDS)
    return ask(f"{who} divides a number by {a} and gets {b} R {m}. What number did {HE[who]} divide?", big(n), f"Undo it: {a} × {b} + {m}",
               accept=[str(n)], wrong={big(a * b): "Left out the remainder"})


@template("4.OA.A.3", "44a214", "Estimate by rounding first")
def estimate_story(r):
    if r.random() < .5:
        k, q = r.randint(3, 9), 10 * r.randint(2, 9)
        n = k * q + r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        while round(n, -1) != k * q:
            n = k * q + r.choice([-3, -2, -1, 1, 2, 3])
        return ask(f"There are {n} students going on a trip in {k} buses. Round {n} to the nearest ten. About how many students ride in each bus?", q,
                   f"{k * q} ÷ {k}", wrong={k * q: "Gave the rounded number, not how many in each bus", round(n / k): "Did not round first"} if round(n / k) != q else {k * q: "Gave the rounded number, not how many in each bus"})
    a, b = r.randint(21, 89), r.randint(21, 89)
    while a % 10 in (0, 5) or b % 10 in (0, 5):
        a, b = r.randint(21, 89), r.randint(21, 89)
    est = round(a, -1) * round(b, -1)
    return ask(f"A school has {a} classrooms with {b} desks in each. Round both numbers to the nearest ten. About how many desks are there?", big(est),
               f"{round(a, -1)} × {round(b, -1)}", accept=[str(est)], wrong={big(a * b): "Worked it out exactly instead of estimating", round(a, -1) + round(b, -1): "Added instead of multiplying"})


# ---- Which plot shows the data set? (6.SP.B.4, one template per kind of plot)
def _two_plots(r, right, wrong, why, kind, extra):
    """Two plots, A and B: one shows `right`, the other `wrong`. The answer is the letter."""
    if r.random() < .5:
        data, letter, other = {"A": right, "B": wrong}, "A", "B"
    else:
        data, letter, other = {"A": wrong, "B": right}, "B", "A"
    return data, letter, {other: why}


def _small_set(r, n, lo, span, repeats=True):
    while True:
        xs = sorted(r.randint(lo, lo + span) for _ in range(n))
        if (len(set(xs)) < n) == repeats and len(set(xs)) >= 3:
            return xs


def _show(xs):
    return nb(", ".join(map(str, xs)))


@template("6.SP.B.4", "b274f3", "Which dot plot shows the data set")
def which_dotplot(r):
    lo = r.randint(1, 6); xs = _small_set(r, 6, lo, 6)
    dup = next(v for v in xs if xs.count(v) > 1)
    if r.random() < .5:
        other = sorted(xs[:xs.index(dup)] + xs[xs.index(dup) + 1:] + [next(v for v in range(lo + 7, lo - 1, -1) if v not in xs)])
        why = "Did not count the dots in each stack"
    else:
        other = sorted(v + 1 if v == xs[0] else v for v in xs)
        why = "Read a dot one place off"
    data, letter, wrong = _two_plots(r, xs, other, why, "", None)
    return ask(f"Which dot plot shows the data set {_show(xs)}? Write A or B.", letter, "Count the dots above each number",
               wrong=wrong, figure={"kind": "dotplots", "data": data, "min": lo, "max": lo + 7, "step": 1})


@template("6.SP.B.4", "1525b9", "Which number line shows the data set")
def which_numberline(r):
    lo = r.randint(0, 10); xs = _small_set(r, 5, lo, 8, repeats=False)
    k = r.randrange(5)
    other = sorted(xs[:k] + xs[k + 1:] + [next(v for v in range(lo + 9, lo - 1, -1) if v not in xs)])
    data, letter, wrong = _two_plots(r, xs, other, "Misread a point", "", None)
    return ask(f"Which number line shows the data set {_show(xs)}? Write A or B.", letter, "Check every point",
               wrong=wrong, figure={"kind": "dotplots", "data": data, "min": lo, "max": lo + 9, "step": 1})


@template("6.SP.B.4", "8bf02e", "Which box plot shows the data set")
def which_boxplot(r):
    while True:
        xs = sorted(r.sample(range(1, 26), 7))
        if xs[6] - xs[0] >= 12 and xs[4] - xs[2] >= 2:
            break
    five = [xs[0], xs[1], xs[3], xs[5], xs[6]]
    if r.random() < .5:
        bad = [xs[0], xs[1], xs[2], xs[5], xs[6]]; why = "Did not check the median"
    else:
        bad = [xs[0], xs[2], xs[3], xs[4], xs[6]]; why = "Did not check the quartiles"
    data, letter, wrong = _two_plots(r, five, bad, why, "", None)
    return ask(f"Which box plot shows the data set {_show(xs)}? Write A or B.", letter, f"Least {xs[0]}, quartiles {xs[1]} and {xs[5]}, median {xs[3]}, greatest {xs[6]}",
               wrong=wrong, figure={"kind": "boxplots", "data": data, "min": 0, "max": 30, "step": 5})


@template("6.SP.B.4", "a5b32d", "Which data set is in the histogram")
def which_histogram(r):
    while True:
        counts = [r.randint(0, 3) for _ in range(3)]
        if sum(counts) in (4, 5) and max(counts) >= 2:
            break
    xs = sorted(r.randint(10 * k, 10 * k + 9) for k, n in enumerate(counts) for _ in range(n))
    k = next(k for k, n in enumerate(counts) if n)
    j = (k + 1) % 3
    first = next(v for v in xs if 10 * k <= v < 10 * k + 10)
    moved = sorted([v for v in xs if v != first] + [10 * j + r.randint(0, 9)])
    fig = {"kind": "histogram", "edges": [0, 10, 20, 30], "counts": counts, "step": 1, "caption": "values"}
    return choose(r, "Which data set is shown in the histogram?", _show(xs), {_show(moved): "Put a value in the wrong bar"}, "", figure=fig)


@template("6.RP.A.3.b", "29e60e", "Average speed over a whole trip")
def average_speed(r):
    hrs = lambda t: f"{t} hour{'s' if t > 1 else ''}"
    while True:
        t1, t2 = r.sample([1, 2, 3], 2); v1, v2 = r.sample([20, 30, 40, 45, 50, 60], 2)
        d, t = v1 * t1 + v2 * t2, t1 + t2
        if d % t == 0 and d // t not in (v1, v2):
            break
    avg, what = d // t, r.choice(["A bus", "A car", "A train", "A truck"])
    wrong = {d: "Gave the whole distance, not the speed"}
    if (v1 + v2) % 2 == 0 and (v1 + v2) // 2 != avg:
        wrong[(v1 + v2) // 2] = "Took the mean of the two speeds"
    return ask(f"{what} goes {v1 * t1} miles in {hrs(t1)}, then {v2 * t2} miles in {hrs(t2)}. What is its average speed for the whole trip, in miles an hour?",
               avg, f"{d} miles ÷ {t} hours", wrong=wrong)


# ---- Kinds of question from Math in Focus grade 5 (written here)
def r3(*xs):
    g = gcd(*xs)
    return ":".join(str(x // g) for x in xs)


def _three(r, most=9):
    while True:
        b = [r.randint(1, most) for _ in range(3)]
        if gcd(*b) == 1 and len(set(b)) == 3:
            return b


@template("6.RP.A.1", "6e6acf", "A ratio of three numbers in simplest form")
def ratio3_simplest(r):
    b = _three(r); k = r.choice([4, 6, 8, 9, 10, 12])
    p = min(x for x in range(2, k + 1) if k % x == 0); half = ":".join(str(x * k // p) for x in b)
    if r.random() < .4 and b[2] in (2, 4, 6, 8):
        b[2] *= 5                                                     # 10 to 40 hundred milliliters: 1 to 4 liters
        if gcd(*b) > 1:
            b[2] //= 5
        else:
            ml = [100 * x for x in b]
            return ask(f"Punch is made from {ml[0]} mL of apple juice, {ml[1]} mL of grape juice and {ml[2] // 1000} L of water. Write the ratio of apple juice to grape juice to water in simplest form.",
                       r3(*b), "Change liters to milliliters first", wrong={r3(ml[0], ml[1], ml[2] // 1000): "Did not change liters to milliliters", ":".join(map(str, ml)): "Did not simplify"})
    n = [k * x for x in b]
    if r.random() < .5:
        return ask(f"Write {nb(':'.join(map(str, n)))} in simplest form.", r3(*n), f"Divide each by {k}", wrong={half: "Divided by a common factor, but not the greatest"} if p < k else {})
    x, y, z = r.choice([("apple", "cherry", "peach"), ("red", "blue", "green"), ("oak", "pine", "maple")]); what = {"apple": "pies", "red": "balloons", "oak": "trees"}[x]
    return ask(f"There are {n[0]} {x} {what}, {n[1]} {y} {what} and {n[2]} {z} {what}. Write the ratio of {x} to {y} to {z} {what} in simplest form.", r3(*n), f"Divide each by {k}",
               wrong={**({half: "Divided by a common factor, but not the greatest"} if p < k else {}), r3(n[2], n[1], n[0]): "Wrote the ratio the wrong way round"})


@template("6.RP.A.1", "ff2575", "Missing numbers in a ratio of three")
def ratio3_missing(r):
    b = _three(r, 7); k = r.randint(2, 6); n = [k * x for x in b]; i = r.choice([1, 2])
    if r.random() < .5:
        shown = [n[0]] + ["__" if j == i else n[j] for j in (1, 2)]
        return ask(f"Write the missing number. {nb(':'.join(map(str, b)) + ' = ' + ':'.join(map(str, shown)))}", n[i], f"Multiply each by {k}",
                   wrong={b[i] + n[0] - b[0]: "Added the same number to each", b[i]: "Kept the number the same"})
    shown = [b[0]] + ["__" if j == i else b[j] for j in (1, 2)]
    return ask(f"Write the missing number. {nb(':'.join(map(str, n)) + ' = ' + ':'.join(map(str, shown)))}", b[i], f"Divide each by {k}",
               wrong={**({n[i] - n[0] + b[0]: "Took the same number from each"} if n[i] - n[0] + b[0] > 0 else {}), n[i]: "Kept the number the same"})


@template("6.RP.A.1", "6e6acf", "A ratio after a change")
def ratio_change(r):
    k = r.randrange(3); g = r.randint(2, 6)
    if k == 0:
        a, b = _three(r)[:2]; red, green = a * g, b * g
        return ask(f"A box holds {red + green} apples. {green} are green and the rest are red. Write the ratio of red apples to green apples in simplest form.", r3(red, green),
                   f"{red + green} – {green} = {red} red", wrong={f"{red}:{green}": "Did not simplify", r3(green, red): "Wrote the ratio the wrong way round", r3(red, red + green): "Compared with all the apples"})
    if k == 1:
        a, b = _three(r)[:2]; used, left = 25 * a, 25 * b
        return ask(f"{r.choice(KIDS)} uses {used} cm of ribbon to tie a present and has {left} cm left. Write the ratio of the ribbon used to the ribbon there was at first, in simplest form.",
                   r3(used, used + left), f"At first: {used} + {left} = {used + left} cm", wrong={r3(used, left): "Compared with the ribbon left, not the ribbon at first", f"{used}:{used + left}": "Did not simplify"})
    while True:
        j, w, e = 50 * r.randint(2, 8), 50 * r.randint(2, 6), 50 * r.randint(1, 4)
        if r3(j, w + e) != f"{j}:{w + e}" and r3(j, w) != r3(j, w + e):
            break
    return ask(f"{r.choice(KIDS)} mixes {j} mL of juice with {w} mL of water, then adds another {e} mL of water. Write the ratio of juice to water at the end, in simplest form.", r3(j, w + e),
               f"Water: {w} + {e} = {w + e} mL", wrong={r3(j, w): "Left out the water added later", r3(j, e): "Used only the water added later", r3(w + e, j): "Wrote the ratio the wrong way round"})


def _units(n):
    return [{"label": "", "w": 1} for _ in range(n)]


@template("6.RP.A.3", "5b9cd2", "Bar models with ratios")
def ratio_bars(r):
    k = r.randrange(4)
    if k < 2:
        a, b = r.sample(range(1, 8), 2)
        while gcd(a, b) > 1:
            a, b = r.sample(range(1, 8), 2)
        u = r.choice([5, 10, 12, 15, 20, 25, 40, 50]); x, y = r.sample([n for n in KIDS if len(n) <= 4], 2)
        fig = {"kind": "tape", "names": [x, y], "bars": [_units(a), _units(b)]}
        if k == 0:
            return ask(f"{x} and {y} run {(a + b) * u} m in all. The ratio of {x}'s distance to {y}'s is {a}:{b}. How far does {x} run?", a * u, f"{a + b} units = {(a + b) * u}, 1 unit = {u}",
                       wrong={u: "Found one unit and stopped", b * u: f"Found {y}'s distance", **({mixed(F((a + b) * u, a)): f"Divided by {a}, not by {a + b}"} if a > 1 else {})}, figure=fig)
        return ask(f"{x} and {y} share rice in the ratio {a}:{b}. {x} gets {a * u} g. How many grams does {y} get?", b * u, f"{a} units = {a * u}, 1 unit = {u}",
                   wrong={u: "Found one unit and stopped", **({a * u + b - a: "Added the difference of the ratio numbers"} if b > a else {a * u - (a - b): "Took away the difference of the ratio numbers"}), (a + b) * u: "Gave the total"}, figure=fig)
    a, b, c = _three(r, 9); u = r.choice([4, 5, 6, 8, 12, 15, 20])
    if k == 2:
        while b == c:
            a, b, c = _three(r, 9)
        hi, lo = (b, c) if b > c else (c, b); nh, nl = ("crew", "kids") if b > c else ("kids", "crew")
        return ask(f"Adults, crew and kids are in the ratio {a}:{b}:{c}. There are {(hi - lo) * u} more {nh} than {nl}. How many adults?", a * u,
                   f"{hi - lo} units = {(hi - lo) * u}, 1 unit = {u}", wrong={u: "Found one unit and stopped", hi * u: f"Found the {nh}", (hi - lo) * u * a: f"Multiplied the difference by {a}"},
                   figure={"kind": "tape", "names": ["adults", "crew", "kids"], "bars": [_units(a), _units(b), _units(c)]})
    return ask(f"Apples, pears and oranges are in the ratio {a}:{b}:{c}. There are {a * u} apples. How many fruits in all?", (a + b + c) * u,
               f"{a} units = {a * u}, 1 unit = {u}, {a + b + c} units in all", wrong={u: "Found one unit and stopped", (b + c) * u: "Left out the apples", a * u + b + c: "Added the ratio numbers to the apples"},
               figure={"kind": "tape", "names": ["apples", "pears", "oranges"], "bars": [_units(a), _units(b), _units(c)]})


def _usd(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{D(x.numerator) / x.denominator:.2f}"


@template("6.RP.A.3.c", "c75962", "Sales tax, discount and interest")
def money_percent(r):
    k = r.randrange(6); who = r.choice(KIDS)
    if k < 2:
        P, t = 10 * r.randint(4, 90), r.randint(3, 8); tax = F(P * t, 100); thing = r.choice(["camera", "bike", "phone", "desk"])
        if k == 0:
            return ask(f"A {thing} costs ${P} before tax. The sales tax is {t}%. How many dollars is the tax?", _usd(tax), f"{t}/100 × {P}",
                       wrong={_usd(P + tax): "Gave the price with the tax", _usd(tax * 10): "Divided by 10, not 100", P - t: "Took the percent as dollars"})
        return ask(f"A {thing} costs ${P} before tax. How many dollars does it cost with {t}% sales tax?", _usd(P + tax), f"Tax: {_usd(tax)}, then {P} + {_usd(tax)}",
                   wrong={_usd(tax): "Gave only the tax", P + t: "Added the percent as dollars", _usd(P - tax): "Took the tax off"})
    if k == 2:
        P, d = 20 * r.randint(2, 60), r.choice([10, 15, 20, 25, 30, 40]); off = F(P * d, 100)
        return ask(f"A coat usually costs ${P}. In a sale there is {d}% off. How many dollars does it cost in the sale?", _usd(P - off), f"{d}% of {P} = {_usd(off)}, then {P} – {_usd(off)}",
                   wrong={_usd(off): "Gave the discount, not the sale price", P - d: "Took the percent off as dollars", _usd(P + off): "Added the discount"})
    if k == 3:
        P, i = 1000 * r.randint(1, 20), r.randint(2, 6); it = P * i // 100
        return ask(f"{who} puts ${big(P)} in a bank that pays {i}% interest a year. How many dollars are in the account after 1 year?", big(P + it), f"Interest: {big(it)}, then {big(P)} + {big(it)}",
                   wrong={big(it): "Gave only the interest", big(P + i): "Added the percent as dollars"})
    if k == 4:
        S, p, q = 100 * r.randint(20, 60), r.choice([20, 25, 30, 35]), r.choice([10, 15, 20, 30]); left = S * (100 - p - q) // 100
        return ask(f"{who} earns ${big(S)} a month, spends {p}% of it on rent and {q}% on food. How many dollars are left?", big(left), f"{100 - p - q}% of {big(S)}",
                   wrong={big(S - left): "Gave what was spent, not what is left", big(S * (100 - p) // 100): "Took away only the rent", big(S - p - q): "Took the percents as dollars"})
    C, p = r.choice([20, 30, 40, 50, 60, 80]), r.choice([10, 20, 25, 40, 60, 75])
    return ask(f"A tank holds {C} liters. It is {p}% full. How many more liters are needed to fill it?", dec(D(C * (100 - p)) / 100), f"{100 - p}% of {C}",
               wrong={dec(D(C * p) / 100): "Gave what is in the tank", C - p: "Took the percent as liters"})
