"""Algebra I: functions, numbers and units, and statistics."""
from templates.hs import *
from templates import grade6, grade8
from templates.grade_hs_algebra1 import _roots, _retry

sub = lambda n: f"<sub>{n}</sub>"
L2 = f"log{sub(2)}"


# ---- Building functions
def _ctx(r):
    a, d = r.randint(13, 40), r.randint(2, 12); return r.choice([(f"A plant is {a} cm tall and grows {d} cm a week.", "cm", "week", a, d), (f"A jar has ${a}. ${d} goes in every week.", "dollars", "week", a, d), (f"A hall has {a} seats in row 1. Each row has {d} more than the one in front.", "seats", "row", a, d)])


def _geo(r):
    a, k = r.choice([2, 3, 4, 5, 10, 20]), r.choice([2, 3]); return r.choice([(f"There are {a} cells. The number {'doubles' if k == 2 else 'triples'} every hour.", "cells", "hour", a, k), (f"A post has {a} views. The number {'doubles' if k == 2 else 'triples'} every day.", "views", "day", a, k)])


@template("HSF-BF.A.1.a", "476f09 61040d", "From one step to the next")
def recur(r):
    if r.random() < .5:
        t, u, n, a, d = _ctx(r); return ask(f"{t} If one {n} has {a + 3 * d} {u}, how many does the next have?" if n == "row" else f"{t} One week it is {'$' if u == 'dollars' else ''}{a + 3 * d}. What is it the week after?", a + 4 * d, f"{a + 3 * d} + {d}", wrong={a + 3 * d + a: "Added the starting amount", (a + 3 * d) * d: "Multiplied instead of adding"})
    t, u, n, a, k = _geo(r); m = a * k ** 3; return pick(r, f"{t} How do you get the next {n} from this one?", f"next = {k} × now", {f"next = now + {k}": "Added instead of multiplying", f"next = now + {a * k}": "Added the same amount each time", f"next = {a} × now": "Used the starting amount"})


@template("HSF-BF.A.1.a", "219b40", "Steps that grow")
def recur_quad(r):
    k = r.randint(3, 7); n = k + 1
    if r.random() < .5:
        return ask(f"Dots make triangles of 1, 3, 6, ... dots. Triangle {k} has {k * (k + 1) // 2}. How many dots does triangle {n} have?", n * (n + 1) // 2, f"{k * (k + 1) // 2} + {n}", wrong={k * (k + 1) // 2 + k: f"Added {k}, not {n}", k * (k + 1) // 2 + 1: "Added 1", k * (k + 1): "Doubled it"})
    return ask(f"Square {k} is made of {k * k} tiles. How many tiles are added to make square {n}?", 2 * k + 1, f"{n * n} – {k * k}", wrong={2 * k: "Left out the corner", n: "Added only one side", n * n: "Gave all the tiles"})


@template("HSF-BF.A.1.a", "34eff5 78de41", "Write a rule for any step")
def explicit(r):
    if r.random() < .5:
        a, d = r.randint(5, 40), r.randint(2, 12); e = f"{a} + {d}t"; return ask(f"A plant is {a} cm tall and grows {d} cm a week. Write an expression for its height after t weeks.", e, "Start, then change", accept=[f"{d}t + {a}"], wrong={f"{d} + {a}t": "Swapped the two numbers", f"{a + d}t": "Joined the two numbers", f"{a}({d}t)": "Multiplied instead of adding"})
    t, u, n, a, k = _geo(r); m = r.randint(3, 6); return ask(f"{t} How many {u} are there after {m} {n}s?", big(a * k ** m), f"{a} × {k}^{m}", wrong={big(a * k * m): "Multiplied instead of using a power", big(a * k ** (m - 1)): "One step too few", big(a * k ** (m + 1)): "One step too many"})


@template("HSF-BF.A.1.a", "13ba4c", "Write a quadratic rule")
def explicit_quad(r):
    a, P = r.randint(2, 9), 2 * r.randint(15, 60); X = up("x", 2); t = r.choice([(f"A rectangle is x cm wide and {a} cm longer. y is its area.", f"y = {X} + {a}x", [f"y = {X} + {a}", f"y = 4x + {2 * a}"]), (f"{P} m of fence goes round a rectangle x m wide. y is its area.", f"y = x({P // 2} – x)", [f"y = x({P} – x)", f"y = {P // 2} – {X}"]), (f"A stone is dropped from {10 * P} feet. It falls 16{up('t', 2)} feet in t seconds. y is its height.", f"y = {10 * P} – 16{up('t', 2)}", [f"y = {10 * P} + 16{up('t', 2)}", f"y = {10 * P}t – 16"])]); return pick(r, f"{t[0]} Which fits?", t[1], {x: "Put the numbers together wrongly" for x in t[2]})


def _comb(r, op):
    a, c = r.sample(range(2, 9), 2); d, e = r.randint(1, 9), r.randint(1, 9); x = r.randint(2, 5); f, g = (lin(a, "x", d), lambda x: a * x + d), r.choice([(poly([1, 0, e]), lambda x: x * x + e), (f"{e} × {up(2, 'x')}", lambda x: e * 2 ** x), (lin(c, "x", e), lambda x: c * x + e)]); p, q = f[1](x), g[1](x)
    v = {"+": p + q, "–": q - p}[op]; h = "f(x) + g(x)" if op == "+" else "g(x) – f(x)"
    return ask(f"{nb(f'f(x) = {f[0]}')} and {nb(f'g(x) = {g[0]}')}. What is {h} when x is {x}?", s(v), f"f is {p} and g is {q}", wrong={s(p - q if op == "–" else p * q): "Subtracted the wrong way round" if op == "–" else "Multiplied instead of adding", p: "Gave only f", q: "Gave only g", s(p + q if op == "–" else abs(p - q)): "Used the wrong operation"})


reg("HSF-BF.A.1.b", "f25f2a", "Add two functions", "comb_add")(lambda r: _comb(r, "+"))
reg("HSF-BF.A.1.b", "da61c3", "Subtract two functions", "comb_sub")(lambda r: _comb(r, "–"))


@template("HSF-BF.A.1.b", "30e994", "Multiply two linear functions")
def comb_mul(r):
    n, c, p, k = 10 * r.randint(4, 20), r.randint(2, 9), r.randint(5, 20), r.randint(2, 4); x = r.randint(1, 5)
    return ask(f"A shop sells {n} – {c}x mugs at {p} + {k}x dollars each. How many dollars does it take in when x is {x}?", big((n - c * x) * (p + k * x)), f"{n - c * x} × {p + k * x}", wrong={big(n - c * x + p + k * x): "Added instead of multiplying", big(n * p): "Left out x", big(n * p - c * x * k * x): "Multiplied only first by first and last by last"})


@template("HSF-BF.A.1.b", "4efbf1", "Profit from two functions")
def comb_any(r):
    p, c, F0 = r.randint(8, 25), r.randint(2, 7), 10 * r.randint(3, 20); return pick(r, f"x shirts sell for {p}x dollars and cost {c}x + {F0} to make. What is the profit?", f"{p - c}x – {F0}", {f"{p - c}x + {F0}": f"Did not take away the {F0}", f"{p + c}x + {F0}": "Added the cost", f"{p}x – {c}": "Took away only part of the cost"})


# ---- Sequences
@template("HSF-BF.A.2", "ce1985", "Step rule for adding")
def seq_add_rule(r):
    t, u, n, a, d = _ctx(r); return pick(r, f"{t} Which gives the next {n} from this one?", f"next = now + {d}", {f"next = {d} × now": "Multiplied instead of adding", f"next = now + {a}": "Added the starting amount"})


@template("HSF-BF.A.2", "7c6ce2 610110", "Step rule for multiplying")
def seq_mul_rule(r):
    a, k, n = r.choice([400, 800, 1600, 240, 320]), r.choice(["1/2", "1/4", "2", "3", "5"]), r.randint(2, 3); f = F(k); L = [a * f ** i for i in range(4)]
    if any(x.denominator > 1 for x in L):
        return seq_mul_rule(r)
    return fill(f"{', '.join(big(int(x)) for x in L)}, ... Each number = __ × the one before.", k, f"{L[1]} ÷ {L[0]}", {s(1 / f): "Divided the wrong way round", s(L[1] - L[0]): "Found the difference", L[0]: "Gave the first number"})


@template("HSF-BF.A.2", "ac2e1b", "Any term when you add")
def seq_add_term(r):
    t, u, n, a, d = _ctx(r); k = r.randint(8, 30)
    if n == "row":
        return ask(f"{t} How many are in row {k}?", a + d * (k - 1), f"{a} + {k - 1} × {d}", wrong={a + d * k: "Added once too often", d * k: "Left out the first row", (a + d) * k: "Multiplied everything"})
    return ask(f"{t} What is it after {k} weeks?", a + d * k, f"{a} + {k} × {d}", wrong={a + d * (k - 1): "Added once too few", d * k: "Left out the start", (a + d) * k: "Multiplied everything"})


@template("HSF-BF.A.2", "d43a5c", "Any term when you multiply")
def seq_mul_term(r):
    a, k, n = r.randint(1, 9), r.choice([2, 3, 4]), r.randint(4, 7); n = min(n, 5) if k == 4 else n; return ask(f"{a} person tells {k} people on day 1." if False else f"Day 1 has {a * 10} visitors. Each day has {k} times as many as the day before. How many visit on day {n}?", big(a * 10 * k ** (n - 1)), f"{a * 10} × {k}^{n - 1}", wrong={big(a * 10 * k ** n): "Multiplied once too often", big(a * 10 * k * n): "Multiplied instead of using a power", big(a * 10 + k * (n - 1)): "Added instead of multiplying"})


@template("HSF-BF.A.2", "647a60", "From a step rule to a rule for any term")
def seq_translate(r):
    if r.random() < .5:
        a, d = r.randint(3, 30), r.randint(2, 9); return fill(f"The first number is {a}. Each next one is {d} more. Number n is {d}n + __", s(a - d), f"{a} – {d}", {a: "Gave the first number", a + d: "Added instead of subtracting"})
    d, c = r.randint(2, 9), r.randint(1, 9); return ask(f"Number n in a list is {nb(f'{d}n + {c}')}. How much more is each number than the one before?", d, f"{d + c}, {2 * d + c}, ...", wrong={c: "Gave the number added at the end", d + c: "Gave the first number"})


# ---- Moving graphs: the point (x, y) of the old graph goes to one point of the new one.
FAM = {"cubic": (lambda u: f"{up(u if len(u) == 1 else f'({u})', 3)}", [(2, 8), (-2, -8), (1, 1), (-1, -1), (3, 27)], "9fa666", "0bf33e", "6660d7", "64bf1c", "cubic"),
       "fn": (None, None, "a1b380", "5be0a8", "25892b", "26c930", "function"),
       "lin": (lambda u: f"2{u if len(u) == 1 else f'({u})'} + 1", [(2, 5), (4, 9), (-2, -3), (6, 13), (-4, -7), (8, 17)], "a7ee6a", "fc4331", "ae08ce", "607b6e", "linear"),
       "log": (lambda u: f"{L2} {u if len(u) == 1 else f'({u})'}", [(8, 3), (4, 2), (16, 4), (2, 1), (32, 5)], "5aa108", "d29d9f", "f0077d", "d4f1af", "logarithmic"),
       "quad": (lambda u: f"{up(u if len(u) == 1 else f'({u})', 2)}", [(4, 16), (2, 4), (-2, 4), (6, 36), (-4, 16), (-6, 36), (8, 64)], "4ac231", "3ab01f", "f0bb59", "55ffe9", "quadratic"),
       "rat": (lambda u: f"1 ÷ {up(u if len(u) == 1 else f'({u})', 2)}", [(2, F(1, 4)), (1, 1), (-2, F(1, 4)), (-1, 1), (4, F(1, 16)), (-4, F(1, 16))], "fc73da", "b20514", "439bf4", "84b277", "rational"),
       "sqrt": (lambda u: f"√{u if len(u) == 1 else f'({u})'}", [(4, 2), (16, 4), (36, 6), (1, 1), (64, 8), (100, 10)], "ce52f3", "7a1dd4", "2c84b9", "68724e", "square root"),
       "abs": (lambda u: f"|{u}|", [(4, 4), (-4, 4), (6, 6), (-2, 2), (-6, 6), (8, 8), (10, 10)], "7cdf9e", "85ee01", "046773", "8e759d", "absolute value"),
       "expo": (lambda u: up(2, u), [(3, 8), (2, 4), (1, 2), (0, 1)], None, None, "9a37c8", "0a0fde", "exponential"),
       "inv": (lambda u: f"12 ÷ {u if len(u) == 1 else f'({u})'}", [(4, 3), (2, 6), (6, 2), (-4, -3), (12, 1)], "a77f04", "ce76f2", "9649a0", "3b5141", "inverse variation")}


def _move(r, fam, how):
    f, P, *_ = FAM[fam]
    if f is None:
        f, P = (lambda u: f"f({u})"), [(2 * signed(r, 1, 4), signed(r, 1, 9))]
    x, y = map(F, r.choice(P)); q = lambda a, c: f"({s(a)}, {s(c)})"; k = r.choice([2, 3]) if how in ("kf", "kx") else signed(r, 1, 6)
    if how == "kx":
        k = r.choice([2, F(1, 2)]); e, v, w = f(f"{'2' if k == 2 else '0.5'}x"), (x / k, y), {q(x * k, y): "Multiplied x instead of dividing", q(x, y * k): "Changed y, not x"}
    elif how == "x+k":
        e, v, w = f(lin(1, "x", k)), (x - k, y), {q(x + k, y): "Moved it the wrong way", q(x, y + k): "Moved it up or down"}
    elif how == "+k":
        e, v, w = f("x") + (f" + {k}" if k > 0 else f" – {-k}"), (x, y + k), {q(x, y - k): "Moved it the wrong way", q(x - k, y): "Moved it left or right", q(x + k, y): "Moved it left or right"}
    else:
        k = r.choice([2, 3, -1, -2]); g = f("x"); e, v, w = (f"{k if k > 0 else '–' if k == -1 else s(k)}" + (f"({g})" if any(c in g for c in "+÷") or g[0].isdigit() else g)), (x, y * k), {q(x * k, y): "Changed x, not y", q(x, y + k): "Added instead of multiplying"}
        if fam == "expo":
            k = r.choice([3, 5, 10]); e, v, w = f"{k} × {g}", (x, k * y), {q(k * x, y): "Changed x, not y", q(x, y + k): "Added instead of multiplying"}
    # Say how it moves where the same new graph could be made in another way: a line moved up is also that line moved sideways.
    line = fam == "lin"; how_ = {"kx": "stretched or squeezed sideways", "x+k": "moved left or right" if line else "moved", "+k": "moved up or down" if line else "moved", "kf": "flipped upside down" if k == -1 else "flipped and stretched up and down" if k < 0 else "stretched up and down"}[how]
    return ask(f"The graph of {nb('y = ' + f('x'))} is {how_} to make the graph of {nb('y = ' + e)}. Where does the point {q(x, y)} move to?", q(*v), {"kx": "x changes, the opposite way", "x+k": "x changes, the opposite way", "+k": "y changes", "kf": "y is multiplied"}[how], wrong={q(x, y): "Did not move it", **w})


for fam, (_, _, a, c, d, e, nm) in FAM.items():
    for p, how, say, key in ((a, "kx", "stretch sideways", "kx"), (c, "x+k", "move sideways", "shift"), (d, "+k", "move up or down", "raise"), (e, "kf", "stretch up", "kf")):
        if p:
            reg("HSF-BF.B.3", p, f"{nm.capitalize()}: {say}", f"{fam}_{key}")(lambda r, fam=fam, how=how: _move(r, fam, how))


@template("HSF-BF.B.3", "440049", "Two changes at once")
def move_two(r):
    x, y = 2 * signed(r, 1, 4), signed(r, 1, 6); h, k, m = signed(r, 1, 5), signed(r, 1, 6), r.choice([1, 2, 3]); e = f"{'' if m == 1 else m}f({lin(1, 'x', h)}) {'+' if k > 0 else '–'} {abs(k)}"
    return ask(f"The graph of {nb('y = f(x)')} is {'moved' if m == 1 else 'stretched up and down, then moved,'} to make the graph of {nb('y = ' + e)}. Where does the point {pt(x, y)} move to?", pt(x - h, m * y + k), "x changes inside the bracket, y outside it", wrong={pt(x + h, m * y + k): "Moved x the wrong way", pt(x - h, m * (y + k)): "Added before multiplying", pt(x + k, y + h): "Mixed up the two changes"})


def _find_k(r, f, lo=-5):
    up_ = r.random() < .5; k = signed(r, 2, 4); g = (f("x") + f" + {k}") if up_ else f(f"(x + {k})"); return ask(f"The dashed graph is f. The solid one is {nb('y = f(x) + k' if up_ else 'y = f(x + k)')}. What is k?", s(k), "How far it moves up" if up_ else "It moves the opposite way", wrong={s(-k): "Wrong direction", s(2 * k): "Counted twice as far"}, figure=graph([{"y": f("x"), "dash": True}, g], (-6, 6), (-6, 6)))


@template("HSF-BF.B.3", "3b2046", "Find k from two graphs")
def find_k(r):
    return _find_k(r, r.choice([lambda u: f"{u}*{u}", lambda u: f"abs({u})", lambda u: f"-{u}*{u}", lambda u: f"-abs({u})"]))


@template("HSF-BF.B.3", "51518a", "Find k from two lines")
def find_k_line(r):
    m, k = r.choice([1, -1, 2, -2]), signed(r, 1, 4); return ask(f"The dashed line is f. The solid one is {nb('y = f(x) + k')}. What is k?", s(k), "How far it moves up", wrong={s(-k): "Wrong direction", s(F(k, m)): "Measured across, not up"}, figure=graph([{"y": f"{m}*x", "dash": True}, f"{m}*x + {k}"]))


@template("HSF-BF.B.3", "ad6f83", "Even and odd functions")
def even_odd(r):
    a, c = r.randint(2, 9), r.randint(1, 9); X = lambda k: up("x", k); ev_, od, ne = [f"y = {X(2)} + {c}", f"y = |x| – {c}", f"y = {X(4)}", f"y = {a}{X(2)}", f"y = {c}"], [f"y = {a}x", f"y = {X(3)}", f"y = {X(3)} – {a}x", f"y = {a} ÷ x"], [f"y = x + {c}", f"y = {X(2)} + x", f"y = {up(2, 'x')}", f"y = {up(f'(x – {a})', 2)}"]
    if r.random() < .3:
        x, y = signed(r, 1, 9), signed(r, 1, 9); e = r.random() < .5; return ask(f"f is an {'even' if e else 'odd'} function and {nb(f'f({s(x)}) = {s(y)}')}. What is {nb(f'f({s(-x)})')}?", s(y if e else -y), "Same on both sides" if e else "Opposite on the other side", wrong={s(-y if e else y): "Mixed up even and odd", s(-x): "Gave x"})
    e = r.random() < .5; g = r.sample(ev_ if e else od, r.choice([1, 2])); o = (od if e else ev_) + ne; return which(r, f"Which are {'even' if e else 'odd'} functions?", g, [r.choice(od if e else ev_), r.choice(ne)][:4 - len(g)], "Replace x by –x and see what changes", "Mixed up even, odd and neither")


@template("HSF-BF.B.4.a", "10ae9c", "A value of the inverse")
def inv_val(r):
    k = r.randrange(3); x = signed(r, 1, 9); a, c = r.randint(2, 9), signed(r, 1, 9)
    if k == 0:
        f, y, w = lin(a, "x", c), a * x + c, {s(a * (a * x + c) + c): "Put the number into f instead of undoing it", s(a * x): "Stopped before dividing"}
    elif k == 1:
        x = r.randint(1, 5) * r.choice([1, -1]); f, y, w = poly([1, 0, 0, c]), x ** 3 + c, {s(x ** 3): "Did not take the cube root", s(-x): "Wrong sign"}
    else:
        x = a * x; f, y, w = f"x ÷ {a} + {abs(c)}", x // a + abs(c), {s(x // a): "Stopped before multiplying", s(a * (x // a + abs(c))): f"Multiplied before taking off {abs(c)}"}
    return ask(f"{nb(f'f(x) = {f}')}. For what x is {nb(f'f(x) = {s(y)}')}?", s(x), "Undo f, last step first", wrong=w)


@template("HSF-BF.B.4.a", "0c84e9", "Write the inverse")
def inv_write(r):
    a, c = r.randint(2, 9), r.randint(1, 9); X = up("x", 3); t = r.choice([(f"{a}x + {c}", f"(x – {c}) ÷ {a}", [f"x ÷ {a} – {c}", f"{a}x – {c}"]), (f"x ÷ {a} – {c}", f"{a}(x + {c})", [f"{a}x + {c}", f"{a}(x – {c})"]), (f"{X} + {c}", up(f"(x – {c})", "1/3"), [f"{up('x', '1/3')} – {c}", up(f"(x – {c})", 3)]), (f"{a}(x – {c})", f"x ÷ {a} + {c}", [f"(x + {c}) ÷ {a}", f"x ÷ {a} – {c}"])]); return pick(r, f"What undoes {nb(f'f(x) = {t[0]}')}?", t[1], {x: "Undid the steps in the wrong order or the wrong way" for x in t[2]})


# ---- Function notation
KINDS = {"exp": lambda r: (lambda a, k: (f"{a} × {up(k, 'x')}", lambda x: a * k ** x, [0, 1, 2, 3, 4], lambda x: {a * k * x: "Multiplied by x instead of using a power", (a * k) ** x: "Multiplied before using the power"}))(r.randint(2, 9), r.choice([2, 3])),
         "lin": lambda r: (lambda a, c: (lin(a, "x", c), lambda x: a * x + c, range(-6, 7), lambda x: {a * x - c: "Wrong sign on the last number", a * (x + c): "Added before multiplying", a + x + c: "Added instead of multiplying"}))(signed(r, 2, 9), signed(r, 1, 9)),
         "quad": lambda r: (lambda a, b_, c: (poly([a, b_, c]), lambda x: a * x * x + b_ * x + c, range(-5, 6), lambda x: {(a * x) ** 2 + b_ * x + c: "Multiplied before squaring", -a * x * x + b_ * x + c: "Squared to a negative", 2 * a * x + b_ * x + c: "Doubled instead of squaring"}))(r.choice([1, 1, 2, 3, -1]), signed(r, 1, 5), signed(r, 1, 9))}


def _eval(r, kind):
    e, f, xs, w = KINDS[kind](r); x = r.choice([t for t in xs if t or kind == "exp"]); return ask(f"{nb(f'f(x) = {e}')}. What is {nb(f'f({s(x)})')}?", s(f(x)), f"Put {s(x)} in for x", wrong={s(k): v for k, v in w(x).items()})


reg("HSF-IF.A.2", "2c63d6", "Evaluate an exponential function", "eval_exp")(lambda r: _eval(r, "exp"))
reg("HSF-IF.A.2", "014f73", "Evaluate a linear function", "eval_lin")(lambda r: _eval(r, "lin"))
reg("HSF-IF.A.2", "21d29a", "Evaluate a quadratic function", "eval_quad")(lambda r: _eval(r, "quad"))


@template("HSF-IF.A.2", "802e25", "Evaluate two functions")
def eval_any(r):
    e, f, xs, _ = KINDS["lin"](r); g, h, ys, _ = KINDS["quad"](r); x = r.choice([1, 2, 3, -1, -2]); return ask(f"{nb(f'f(x) = {e}')} and {nb(f'g(x) = {g}')}. What is {nb(f'f({s(x)}) + g({s(x)})')}?", s(f(x) + h(x)), f"{s(f(x))} + {b(h(x))}", wrong={s(f(x)): "Gave only f", s(h(x)): "Gave only g", s(f(x) * h(x)): "Multiplied instead of adding", s(f(x) - h(x)): "Subtracted"})


@template("HSF-IF.A.2", "5e8521", "Evaluate a function in pieces")
def eval_piece(r):
    c = r.randint(1, 5); a, d, e, g = r.randint(2, 6), signed(r, 1, 9), r.choice([-1, 1, 2]), signed(r, 1, 9); x = r.choice([c - 3, c - 1, c, c + 2]); f1, f2 = (lambda t: a * t + d), (lambda t: e * t * t + g); v = f1(x) if x < c else f2(x)
    return ask(f"f(x) is {nb(lin(a, 'x', d))} when {nb(f'x {LT} {c}')} and {nb(poly([e, 0, g]))} when {nb(f'x {GE} {c}')}. What is {nb(f'f({s(x)})')}?", s(v), f"{s(x)} is {'less than' if x < c else 'not less than'} {c}", wrong={s(f2(x) if x < c else f1(x)): "Used the wrong piece", s(f1(x) + f2(x)): "Added the two pieces"})


def _say(r, kind):
    x = r.randint(2, 9); T = {"exp": [("the number of cells after x hours", "hours", "cells", 2 ** x * 10)], "lin": [("the cost in dollars of x miles in a taxi", "miles", "dollars", 3 * x + 5), ("the liters in a tub after x minutes", "minutes", "liters", 12 * x)], "piece": [("the pay in dollars for x hours, more after 8 hours", "hours", "dollars", 15 * x), ("the dollars for x shirts, cheaper from 5 on", "shirts", "dollars", 9 * x)], "quad": [("the feet a stone falls in x seconds", "seconds", "feet", 16 * x * x), ("the area in square feet of a square x feet wide", "feet", "square feet", x * x)]}
    t, u, w, y = r.choice(sum(T.values(), []) if kind == "any" else T[kind]); return pick(r, f"f(x) is {t}. What does {nb(f'f({x}) = {big(y)}')} mean?", f"{x} {u} go with {big(y)} {w}", {f"{big(y)} {u} go with {x} {w}": "Swapped the input and the output", f"f times {x} is {big(y)}": "Read f(x) as multiplying"})


for k, p, nm in [("exp", "4208bd", "exponential"), ("any", "8ade22", "any"), ("lin", "ca5b88", "linear"), ("piece", "d99a92", "in pieces"), ("quad", "36058a", "quadratic")]:
    reg("HSF-IF.A.2", p, f"What f(x) says: {nm}", f"say_{k}")(lambda r, k=k: _say(r, k))


def _note(r, kind):
    (a, c), x = r.sample(range(2, 10), 2), r.randint(2, 5); E = {"exp": (f"{c} × {up(a, 'x')}", c * a ** x if a < 5 else None), "lin": (f"{a}x + {c}", a * x + c), "quad": (f"{up('x', 2)} + {c}", x * x + c), "piece": (f"|x – {a}|", abs(x - a))}; k = r.choice(list(E)) if kind == "any" else kind; e, v = E[k]
    if v is None:
        return _note(r, kind)
    T = {"exp": f"f starts at {c} when x is 0 and is multiplied by {a} each time x goes up by 1.", "lin": f"f multiplies x by {a} and adds {c}.", "quad": f"f squares x and adds {c}.", "piece": f"f gives how far x is from {a}."}[k]
    if r.random() < .5 and k != "piece":
        w = {"exp": [f"f(x) = {a} × {up(c, 'x')}", f"f(x) = {c} + {a}x"], "lin": [f"f(x) = {c}x + {a}", f"f(x) = {a}(x + {c})"], "quad": [f"f(x) = {up(f'(x + {c})', 2)}", f"f(x) = 2x + {c}"]}[k]; return pick(r, f"{T} Which is f?", f"f(x) = {e}", {q: "Put the steps together wrongly" for q in w})
    return ask(f"{T} What is f({x})?", s(v), e.replace("<super>", "^").replace("</super>", ""), wrong={x + a + c: "Added all the numbers", x: "Gave x", s(v + 1): "One out"})


for k, p, nm in [("exp", "965694", "exponential"), ("any", "734ca2", "any"), ("lin", "ca4c6e", "linear"), ("piece", "4922b1", "in pieces"), ("quad", "9a819f", "quadratic")]:
    reg("HSF-IF.A.2", p, f"Write f(x): {nm}", f"note_{k}")(lambda r, k=k: _note(r, k))


@template("HSF-IF.A.1", "699682", "Inputs and outputs")
def in_out(r):
    x, y = r.sample(range(-9, 20), 2)
    if r.random() < .5:
        return ask(f"{nb(f'f({s(x)}) = {s(y)}')}. Which point is on the graph of y = f(x)?", f"({s(x)}, {s(y)})", "Input first, then output", wrong={f"({s(y)}, {s(x)})": "Wrote the output first"})
    c = r.randint(2, 15); e, v = r.choice([(f"√(x – {c})", "least"), (f"{r.randint(2, 9)} ÷ (x – {c})", "not")]); return ask(f"What is the least x you can put into {nb(f'f(x) = {e}')}?" if v == "least" else f"What number can you not put into {nb(f'f(x) = {e}')}?", c, "The part under the root cannot be negative" if v == "least" else "You cannot divide by 0", wrong={-c: "Wrong sign", 0: "Looked only at x, not the whole part"})


@template("HSF-IF.A.3", "4136d8", "Sequences as functions")
def seq_fn(r):
    k = r.randrange(3)
    if k == 0:
        a, c = r.sample(range(1, 6), 2); L = [a, c]
        for _ in range(5):
            L.append(L[-1] + L[-2])
        return ask(f"{nb(f'f(1) = {a}, f(2) = {c}')}. After that each number is the sum of the two before it. What is f(6)?", L[5], ", ".join(map(str, L[:6])), wrong={L[4]: "Stopped one early", L[6]: "Went one too far", a + 5 * c: "Added the same amount each time"})
    a, d, n = r.randint(1, 20), r.randint(2, 9), r.randint(4, 7)
    if k == 1:
        return ask(f"{nb(f'f(1) = {a}')} and {nb(f'f(n) = f(n – 1) + {d}')}. What is f({n})?", a + d * (n - 1), f"{a} + {n - 1} × {d}", wrong={a + d * n: "Added once too often", a + d: "Took only one step", a * n + d: "Multiplied the first number"})
    k = r.choice([2, 3]); a = r.randint(1, 6); n = r.randint(4, 5); return ask(f"{nb(f'f(1) = {a}')} and {nb(f'f(n) = {k} × f(n – 1)')}. What is f({n})?", a * k ** (n - 1), f"{a} × {k}^{n - 1}", wrong={a * k ** n: "Multiplied once too often", a * k * n: "Multiplied instead of using a power", a + k * (n - 1): "Added instead of multiplying"})


# ---- Reading graphs and domains
def _ball(r):
    """A path that starts at 0 and comes down at T, with its top at whole numbers."""
    T, H = r.choice([(4, 8), (6, 9), (8, 8), (8, 16), (4, 4), (6, 18), (2, 4), (2, 8), (4, 16), (6, 6), (8, 4), (10, 10)]); a = F(4 * H, T * T); return T, H, graph([f"{float(a)}*x*({T} - x) if x <= {T} else 1/0"], (0, 10), (0, 20 if H > 10 else 10), ystep=2 if H > 10 else 1, names=["t", "h"])


@template("HSF-IF.B.4", "4a3655", "Key points of a graph")
def features(r):
    T, H, fig = _ball(r); k = r.randrange(3); q, v, w, o = [("How many feet high does it get?", H, "The top of the graph", {T // 2: "Gave when, not how high", T: "Gave when it lands"}), ("When is it highest?", T // 2, "Below the top of the graph", {H: "Gave how high, not when", T: "Gave when it lands"}), ("When does it start to come down?", T // 2, "The graph goes down after the top", {T: "Gave when it lands", H: "Gave how high it is"})][k]; return ask(f"h is a ball's height after t seconds. {q}", v, w, wrong=o, figure=fig)


def _dom(r, kind):
    if kind == "lin":
        c, n = r.randint(4, 15), r.randint(6, 25); t = r.choice([(f"A tank holds {c * n} liters and loses {c} liters a minute. f(t) is what is left after t minutes. What is the greatest t that makes sense?", n, {c * n: "Gave the liters", c: "Gave the rate"}), (f"You have ${c * n + r.randint(1, c - 1)} and tickets cost ${c}. f(n) is the cost of n tickets. What is the greatest n that makes sense?", n, {n + 1: "Rounded up, which costs too much", c: "Gave the price"})]); return ask(t[0], t[1], "It stops when there is nothing left", wrong=t[2])
    if kind == "quad":
        t = r.randint(2, 7); P = r.randint(6, 30)
        if r.random() < .5:
            return ask(f"A stone's height is {nb(f'{16 * t * t} – 16{up(chr(120), 2)}')} feet after x seconds. What is the greatest x that makes sense?", t, "It lands then", wrong={16 * t * t: "Gave the height at the start", t * t: "Did not take the square root"})
        return ask(f"{2 * P} m of fence goes round a rectangle x m wide, so its area is {nb(f'x({P} – x)')}. x must be less than what number?", P, f"The other side is {P} – x", wrong={2 * P: "Used all the fence for one side", s(F(P, 2)): "Gave the width with the greatest area"})
    a, k = 10 * r.randint(2, 20), r.choice([2, 3]); h = r.randint(2, 6); return pick(r, f"A dish has {a} cells at noon. f(t) = {a} × {up(k, 't')} is how many there are t hours after noon, until {h} p.m. Which t make sense?", f"0 to {h}", {f"{a} to {big(a * k ** h)}": "Gave the numbers of cells", "all numbers": "Went outside the story", f"0 to {a}": "Mixed up hours and cells"})


reg("HSF-IF.B.5", "36efbf", "Inputs that make sense: linear", "dom_lin")(lambda r: _dom(r, "lin"))
reg("HSF-IF.B.5", "008abc", "Inputs that make sense: quadratic", "dom_quad")(lambda r: _dom(r, "quad"))
reg("HSF-IF.B.5", "857ce2", "Inputs that make sense: exponential", "dom_exp")(lambda r: _dom(r, "exp"))


@template("HSF-IF.B.5", "41d5da", "What kind of input makes sense")
def dom_kind(r):
    t = r.choice([("f(n) is the cost of n tickets", "0, 1, 2, 3, ...", ["all positive numbers", "all numbers"]), ("f(t) is a room's temperature t hours after noon today", "all positive numbers", ["0, 1, 2, 3, ...", "all numbers"]), ("f(x) is the area of a square x cm wide", "all positive numbers", ["0, 1, 2, 3, ...", "all numbers"]), ("f(n) is the number of wheels on n cars", "0, 1, 2, 3, ...", ["all positive numbers", "all numbers"]), ("f(n) is the pay for n finished toys", "0, 1, 2, 3, ...", ["all positive numbers", "all numbers"]), ("f(d) is the weight of a rope d meters long", "all positive numbers", ["0, 1, 2, 3, ...", "all numbers"])]); return pick(r, f"{t[0]}. Which inputs make sense?", t[1], {t[2][0]: "Did not ask whether parts of one make sense", t[2][1]: "Let the input be negative"})


def _dom_graph(r, kind):
    if kind == "quad":
        T, H, fig = _ball(r); return ask("h is a ball's height after t seconds. What is the greatest t that makes sense?", T, "It lands then", wrong={H: "Gave the greatest height", T // 2: "Gave when it is highest"}, figure=fig)
    if kind == "lin":
        T, m = r.choice([(4, 2), (5, 2), (8, 1), (6, 1), (3, 3), (2, 4), (2, 5), (9, 1), (7, 1), (2, 3), (3, 2)]); return ask("g is the gallons left after h hours. What is the greatest h that makes sense?", T, "Nothing is left then", wrong={m * T: "Gave the gallons at the start", m: "Gave the rate"}, figure=graph([f"{m * T} - {m}*x if x <= {T} else 1/0"], (0, 10), (0, 10), names=["h", "g"]))
    T = r.choice([2, 3, 4]); k = r.choice([1, 2, 3]) if T < 4 else 1; return ask("The graph shows cells, c, after h hours. How long was the count kept, in hours?", T, "Where the graph ends", wrong={k * 2 ** T: "Gave the number of cells", k: "Gave the cells at the start"}, figure=graph([f"{k}*2**x if x <= {T} else 1/0"], (0, 6), (0, 24), ystep=4, names=["h", "c"]))


for k, p, nm in [("lin", "e9fa68", "linear"), ("quad", "7ca825", "quadratic"), ("exp", "a23810", "exponential")]:
    reg("HSF-IF.B.5", p, f"Inputs from a graph: {nm}", f"domg_{k}")(lambda r, k=k: _dom_graph(r, k))
reg("HSF-IF.B.5", "015ee8", "Inputs from any graph", "domg_any")(lambda r: _dom_graph(r, r.choice(["lin", "quad", "exp"])))


@template("HSF-IF.B.6", "da9534", "Average rate of change")
def avg_rate(r):
    a, c = r.choice([(1, 0), (1, r.randint(1, 5)), (2, 0), (1, -r.randint(1, 5))]); x, d = r.randint(0, 4), r.randint(2, 4); f = lambda t: a * t * t + c * t
    if r.random() < .4:
        xs = [x, x + 1, x + d + 1]; v = F(f(xs[2]) - f(x), xs[2] - x); return ask(f"What is the average rate of change from x = {x} to x = {xs[2]}?", s(v), f"{f(xs[2]) - f(x)} ÷ {xs[2] - x}", wrong={f(xs[2]) - f(x): "Did not divide by the change in x", s(f(xs[1]) - f(x)): "Used the wrong rows"}, figure=table(("x", "f(x)"), *[(t, s(f(t))) for t in xs]))
    v = F(f(x + d) - f(x), d); return ask(f"{nb(f'f(x) = {poly([a, c, 0])}')}. What is the average rate of change from x = {x} to x = {x + d}?", s(v), f"({s(f(x + d))} – {b(f(x))}) ÷ {d}", wrong={s(f(x + d) - f(x)): "Did not divide by the change in x", s(F(f(x + d) + f(x), 2)): "Found the average of the two values", s(f(x + d)): "Gave the last value"})


@template("HSF-IF.B.6", "ec373d", "Average rate of change from a graph")
def avg_graph(r):
    p, q = r.choice([(0, 2), (1, 3), (0, 3), (-1, 2), (-2, 1), (1, 2), (-3, -1)]); c = r.choice([-4, -2, -1, 0]); f = lambda x: x * x + c
    if f(q) > 6 or f(p) > 6:
        return avg_graph(r)
    return ask(f"What is the average rate of change from x = {s(p)} to x = {s(q)}?", s(p + q), f"({s(f(q))} – {b(f(p))}) ÷ {q - p}", wrong={s(f(q) - f(p)): "Did not divide by the change in x", s(-p - q): "Subtracted the wrong way round"}, figure=graph([f"x*x + {c}"], (-4, 4), (-5, 6)))


@template("HSF-IF.B.6", "540955", "What an average rate means")
def avg_mean(r):
    m, d, x, c = r.randint(2, 15), r.randint(2, 6), r.randint(1, 5), r.randint(5, 50); m = 5 * r.randint(6, 14) if (car := r.random() < .5) else m; t = [("A plant is {} cm tall after {} weeks and {} cm after {}. On average, how many cm a week did it grow between those times?",), ("A car has gone {} miles after {} hours and {} after {}. What was its average speed between those times, in miles an hour?",)][car][0]; x += 1; return ask(t.format(m * x + c, x, m * (x + d) + c, x + d), m, f"({m * (x + d) + c} – {m * x + c}) ÷ {d}", wrong={m * d: "Did not divide by the time", s(F(m * (x + d) + c, x + d)): "Divided the last amount by all the time"})


# ---- Quadratics in a story
def _qs(r, lead1, what):
    """A quadratic with whole-number zeros p < q, as a story, and one fact about it."""
    p = r.randint(1, 6); q = p + 2 * r.randint(1, 4); h = (p + q) // 2; a = 1 if lead1 else r.choice([-1, -2, 2]); c = [a, -a * (p + q), a * p * q]; lo = ev(c, h); X = "x"
    st = r.choice(["profit", "depth"]) if a < 0 else "temp"; say = {"profit": f"A shop's profit at a price of x dollars is {nb(poly(c))} dollars.", "depth": f"A bird's height after x seconds is {nb(poly(c))} meters above a wall.", "temp": f"The temperature x hours after noon is {nb(poly(c))} degrees."}[st]; u = {"profit": "price", "depth": "number of seconds", "temp": "number of hours"}[st]
    if what == "ext":
        return ask(f"{say} What is the {'least' if a > 0 else 'greatest'} {'temperature' if st == 'temp' else 'profit' if st == 'profit' else 'height'}?", s(lo), f"It is at x = {h}", wrong={h: "Gave x, not the value", s(c[2]): "Gave the last number", s(-lo): "Wrong sign"})
    if what == "sym":
        d = r.randint(1, 3); d = d if 2 * d != q - p else d + 1; y = ev(c, h - d); return ask(f"{say} It is the same at x = {s(h - d)} as at one other x. What is that x?", s(h + d), f"Both are {d} from {h}", wrong={h: "Gave the middle", s(-h + d): "Wrong sign", s(h + 2 * d): "Went too far"})
    g = r.random() < .5; return ask(f"{say} What is the {'greatest' if g else 'smallest'} x where it is 0?", q if g else p, f"{'' if a == 1 else s(a) if a != -1 else '–'}(x – {p})(x – {q})", wrong={p if g else q: "Gave the other one", h: "Gave the middle", s(c[2]): "Gave the last number"})


for p, l1, w, nm, key in [("84f218", 1, "ext", "Least value: complete the square", "q1_ext"), ("e7c581", 1, "sym", "Same value twice: complete the square", "q1_sym"), ("1791eb", 1, "zero", "Where it is 0: complete the square", "q1_zero"), ("4ecf69", 0, "ext", "Least or greatest value", "q_ext"), ("cf4e6b", 0, "sym", "Same value twice", "q_sym"), ("0c800d", 0, "zero", "Where it is 0", "q_zero")]:
    reg("HSF-IF.C.8.a", p, nm, key)(lambda r, l1=l1, w=w: _qs(r, l1, w))


@template("HSF-IF.C.8.a", "09c0a4", "What a point of a quadratic means")
def q_mean(r):
    h = r.choice([2, 3, 4, 6]); k = 5 * h * h + 5 * r.randint(0, 6); e = nb(f"{k} – 5{up(f'(t – {h})', 2)}"); return pick(r, f"A ball's height after t seconds is {e} meters. What is the {h}?", f"when it is highest", {f"when it lands": "Mixed up the top and the landing", f"how high it gets": "Mixed up when and how high"})


def _pure(r, how):
    h, t, a = signed(r, 1, 6), r.randint(1, 6), 1 if how != "a" else r.choice([2, -1, -2]); c = [a, -2 * a * h, a * (h * h - t * t)]
    if not c[2]:
        return _pure(r, how)
    k = r.randrange(3); P = nb(f"y = {poly(c)}")
    if k == 0:
        return ask(f"What is the line of symmetry of {P}? Write x = __", s(h), f"Halfway between {s(h - t)} and {s(h + t)}", accept=[f"x = {s(h)}"], wrong={s(-h): "Wrong sign", s(2 * h): "Did not halve"})
    if k == 1:
        return ask(f"What is the {'least' if a > 0 else 'greatest'} value of {P}?", s(-a * t * t), f"At x = {s(h)}", wrong={s(h): "Gave x, not the value", s(c[2]): "Gave the last number", s(a * t * t): "Wrong sign"})
    return ask(f"What is the greater zero of {P}?", s(h + t), f"{s(h)} + {t}", wrong={s(h - t): "Gave the smaller zero", s(-h + t): "Wrong sign", s(h + t * t): "Did not take the square root"})


reg("HSF-IF.C.8.a", "5021db", "Complete the square to read a graph", "sq_read")(lambda r: _pure(r, "a"))
reg("HSF-IF.C.8.a", "e3a368", "Complete the square when it starts with x²", "sq_read1")(lambda r: _pure(r, "1"))


@template("HSF-IF.C.8.a", "68e341", "Factor to read a graph")
def fac_read(r):
    p = signed(r, 1, 6); q = p + 2 * r.randint(1, 4)
    if q == 0 or p + q == 0:
        return fac_read(r)
    c = [1, -p - q, p * q]; h = (p + q) // 2; k = r.random() < .5; return ask(f"{nb(f'y = (x {chr(8211) if p > 0 else chr(43)} {abs(p)})(x {chr(8211) if q > 0 else chr(43)} {abs(q)})')}. {'For what x is y the least' if k else 'What is the least value of y'}?", s(h if k else ev(c, h)), f"Halfway between {s(p)} and {s(q)}", wrong={s(ev(c, h) if k else h): "Mixed up x and y", s(-h): "Wrong sign", s(p * q): "Gave y when x is 0"})


@template("HSF-IF.C.8.b", "ac75ed", "Growing or shrinking")
def grow_decay(r):
    g = [f"y = {r.randint(2, 9)} × {up(x, 'x')}" for x in r.sample(["1.04", "3", "1.5", "1.2", "2"], 2)]; d = [f"y = {r.randint(2, 900)} × {up(x, 'x')}" for x in r.sample(["0.9", "(1/2)", "0.75", "0.04", "(3/4)"], 2)]; w = r.random() < .5; k = r.choice([1, 2]); A, B = (g, d) if w else (d, g); return which(r, f"Which {'grow' if w else 'shrink'} as x goes up?", A[:k], B[:3 - k], "It grows when the base is more than 1", "Looked at the first number, not the base")


@template("HSF-IF.C.8.b", "253db6", "Percent change from the base")
def base_pct(r):
    p = r.choice([2, 3, 4, 5, 8, 10, 12, 15, 20, 25, 30, 40]); up_ = r.random() < .5; g = dec(D(100 + p if up_ else 100 - p) / 100); P = 100 * r.randint(2, 90)
    return ask(f"{nb(f'{big(P)} × {up(g, chr(116))}')} is an amount after t years. By what percent does it go {'up' if up_ else 'down'} each year?", p, f"{g} is {'1 + ' if up_ else '1 – '}{dec(D(p) / 100)}", accept=[f"{p}%"], wrong={100 + p if up_ else 100 - p: "Gave what it is multiplied by, as a percent", dec(D(p) / 100): "Gave a decimal, not a percent", dec(D(p) / 10): "Moved the point one place"})


# ---- Comparing functions
def _cmp(r, A, B):
    """A is a table and B is an equation; how far apart they are at one x."""
    def mk(k):
        a, c = r.randint(2, 6), r.randint(2, 9); return {"lin": (f"{a}x + {c}", lambda x: a * x + c), "quad": (f"{up('x', 2)} + {c}", lambda x: x * x + c), "exp": (f"{c} × {up(2, 'x')}", lambda x: c * 2 ** x)}[k]
    f, g = mk(A)[1], mk(B); x = r.choice([2, 3, 4])
    if f(x) == g[1](x):
        return _cmp(r, A, B)
    if r.random() < .3 and f(0) != g[1](0):
        x = 0
    return ask(f"f is in the table. {nb(f'g(x) = {g[0]}')}. How far apart are they when x is {x}?", abs(f(x) - g[1](x)), f"{f(x)} and {g[1](x)}", wrong={f(x): "Gave only f", g[1](x): "Gave only g", f(x) + g[1](x): "Added them"}, figure=table(("x", "f(x)"), *[(t, f(t)) for t in range(5)]))


for p, A, B, nm in [("d6336f", "lin", "quad", "A line and a curve"), ("d05807", "lin", "lin", "Two linear functions"), ("947dbf", "quad", "lin", "Quadratic and linear"), ("2367b3", "exp", "lin", "Exponential and linear"), ("b91b15", "exp", "quad", "Exponential and quadratic"), ("5baa2c", "exp", "exp", "Two exponential functions"), ("170ad5", "quad", "quad", "Two quadratic functions")]:
    reg("HSF-IF.C.9", p, f"Compare: {nm[0].lower() + nm[1:]}", f"cmp_{A}_{B}_{p[:2]}")(lambda r, A=A, B=B: _cmp(r, A, B))


@template("HSF-IF.C.9", "94c596", "Compare the greatest values")
def cmp_max(r):
    h, k, H = r.randint(-2, 2), r.randint(1, 5), r.randint(1, 9); K = r.choice([x for x in range(1, 10) if x != k]); e = up(f"({poly([1, -H])})", 2); return ask(f"f is graphed. {nb(f'g(x) = {K} – {e}')}. How far apart are their greatest values?", abs(k - K), f"{k} and {K}", wrong={abs(h - H): "Compared where they are, not how high", k + K: "Added them", K: "Gave only g"}, figure=graph([f"{k} - (x - {h})**2"], (-5, 5), (-4, 6)))


# ---- Linear and exponential
@template("HSF-LE.A.1.a", "520993", "Equal steps, equal factors")
def eq_factor(r):
    a, k = r.randint(1, 5), r.choice([2, 3]); d = r.choice([2, 3]); return ask(f"{nb(f'y = {a} × {up(k, chr(120))}')}. Each time x goes up by {d}, what is y multiplied by?", k ** d, f"{k}^{d}", wrong={k * d: "Multiplied instead of using a power", k: "Gave the factor for one step", a * k ** d: "Used the starting amount too"})


@template("HSF-LE.A.1.a", "7f73d6", "Equal steps, equal differences")
def eq_diff(r):
    m, c, d = signed(r, 2, 9), signed(r, 1, 9), r.randint(2, 6); return ask(f"{nb(f'y = {lin(m, chr(120), c)}')}. How much does y change each time x goes up by {d}?", s(m * d), f"{d} × {b(m)}", accept=[f"+{m * d}"] if m > 0 else [], wrong={s(m): "Gave the change for one step", s(m * d + c): "Added the starting amount too"})


def _tables(r, want):
    """Three tables in words: which changes by equal amounts, or by equal factors?"""
    a, d, k, c = r.randint(2, 9), r.randint(3, 9), r.choice([2, 3]), r.randint(1, 5); L = [a + d * i for i in range(4)]; G = [a * k ** i for i in range(4)]; Q = [c + i * i for i in range(1, 5)]; f = lambda x: ", ".join(map(str, x)); return f(L), f(G), f(Q)


@template("HSF-LE.A.1.b", "646e93", "Which changes by the same amount")
def same_amount(r):
    if r.random() < .5:
        L, G, Q = _tables(r, 0); return pick(r, "Which list changes by the same amount each time?", L, {G: "That one is multiplied each time", Q: "Its steps get bigger"})
    a, p = r.randint(2, 9), r.choice([5, 10]); t = r.choice([(f"A tub fills {a} liters a minute", f"A town grows {p}% a year", "A stone falls faster every second"), (f"Pay of ${a + 8} an hour", f"A debt that grows {p}% a month", "The area of a square as its side grows"), (f"A candle burns {a} mm an hour", f"A car loses {p}% of its value a year", "Cells that double every hour")]); return pick(r, "Which changes by the same amount each time?", t[0], {t[1]: "That changes by a percent, so the amounts differ", t[2]: "Its steps are not equal"})


@template("HSF-LE.A.1.c", "a766ca", "Which changes by the same percent")
def same_pct(r):
    if r.random() < .5:
        L, G, Q = _tables(r, 0); return pick(r, "Which list changes by the same percent each time?", G, {L: "That one adds the same amount each time", Q: "Its steps get bigger, but not by the same factor"})
    p = r.choice([10, 20, 50]); P = 100 * r.randint(2, 9); n = r.choice([2, 2, 3]); g = D(100 + p) / 100; return ask(f"A {big(P)}-person town grows {p}% every year. How many people are there after {n} years?", big(int(P * g ** n)) if P * g ** n == int(P * g ** n) else dec(P * g ** n), f"{P} × {dec(g)}^{n}", wrong={big(int(P + P * p * n // 100)): "Added the same amount each year", big(int(P * g)): "Counted only one year"})


def _lf(r, v, text, m, c, w=None, fig=None):
    """Ask for the slope or the starting value of a line y = mx + c."""
    k = r.random() < .5; return ask(f"{text} {nb('y = __x' + (f' + {s(c)}' if c > 0 else f' – {s(-c)}' if c else '') if k else f'y = {lin(m, chr(120), 0)} + __')}", s(m if k else c), f"Slope {s(m)}, start {s(c)}", wrong={s(c if k else m): "Mixed up the slope and the start", s(-m if k else -c): "Wrong sign", **(w or {})}, figure=fig)


@template("HSF-LE.A.2", "35102d", "Linear rule from numbers")
def build_lin(r):
    m, c = signed(r, 2, 9), signed(r, 1, 12); k = r.randrange(2)
    if k:
        x, d = r.randint(1, 4), r.randint(1, 4); return _lf(r, "x", f"A line goes through {pt(x, m * x + c)} and {pt(x + d, m * (x + d) + c)}. Write the missing number.", m, c)
    L = [m * i + c for i in (1, 2, 3, 4)]; return _lf(r, "x", f"Numbers 1, 2, 3 and 4 of a list are {', '.join(map(s, L))}. Number x is y. Write the missing number.", m, c, {s(L[0]): "Gave the first number"})


@template("HSF-LE.A.2", "048124", "Linear rule from a graph in a story")
def build_lin_graph(r):
    m, c = r.choice([1, 2, 3]), r.choice([2, 4, 6]); return _lf(r, "x", "y is the cost of x hours. Write the missing number.", m, c, None, graph([f"{m}*x + {c}"], (0, 6), (0, 24), ystep=2))


@template("HSF-LE.A.2", "f20688", "Linear rule from a story")
def build_lin_story(r):
    m, c = r.randint(2, 15), r.randint(5, 50); t = r.choice([f"A club costs ${c} to join and ${m} a month. y is the cost of x months.", f"A plant is {c} cm tall and grows {m} cm a week. y is its height after x weeks.", f"A tank has {c} liters and fills at {m} liters a minute. y is the liters after x minutes."]); return _lf(r, "x", f"{t} Write the missing number.", m, c, {m + c: "Joined the two numbers"})


@template("HSF-LE.A.2", "314414", "Linear rule from a rate and a point")
def build_lin_rate(r):
    m, c, x = r.randint(2, 15), r.randint(5, 50), r.randint(2, 9); t = r.choice([f"A plant grows {m} cm a week. After {x} weeks it is {m * x + c} cm.", f"A taxi charges ${m} a mile plus a fee. {x} miles cost ${m * x + c}."]); return ask(f"{t} Write the missing number. {nb(f'y = {m}x + __')}", c, f"{m * x + c} – {m * x}", wrong={m * x + c: "Gave the amount in the story", m * x + c - m: "Took away only one", 2 * m * x + c: "Added instead of subtracting"})


@template("HSF-LE.A.2", "b1c764", "Linear rule from two facts")
def build_lin_two(r):
    m, c, x, d = r.randint(2, 12), r.randint(5, 40), r.randint(1, 5), r.randint(2, 5); return _lf(r, "x", f"{x + 1} miles in a taxi cost ${m * (x + 1) + c}. {x + 1 + d} miles cost ${m * (x + 1 + d) + c}. y is the cost of x miles. Write the missing number.", m, c, {m * d: "Did not divide by the change in miles"})


@template("HSF-LE.A.2", "292473", "A rule that does not change")
def build_flat(r):
    c = r.randint(5, 60); t = r.choice([f"A pass costs ${c} however many rides you take. y is the cost of x rides.", f"A parked car is {c} miles from home. y is how far it is after x hours.", f"A room stays at {c}°. y is the temperature after x hours."]); return pick(r, f"{t} Which fits?", f"y = {c}", {f"y = {c}x": "Let it change with x", f"x = {c}": "Held x still, not y", f"y = x + {c}": "Let it change with x"})


@template("HSF-LE.A.2", "b175a4", "A line where x does not change")
def build_vert(r):
    c, a = r.randint(2, 30), r.randint(2, 9); t = r.choice([f"On a map a road runs straight up and down through ({c}, {a}).", f"A wall on a floor plan goes through ({c}, {a}) and ({c}, {a + 5}).", f"All the points of a fence are {c} units right of the y-axis."]); return pick(r, f"{t} Which is its equation?", f"x = {c}", {f"y = {c}": "Held y still, not x", f"y = {c}x": "Wrote a slanted line", f"x + y = {c}": "Wrote a slanted line"})


def _ef(r, story):
    a, k = r.randint(2, 9), r.choice([2, 3, 4, 5]); n = r.randrange(2)
    if story:
        a *= 10; u = r.choice([("cells", "hour"), ("views", "day")]); t = f"There are {a} {u[0]} at the start and {big(a * k)} after 1 {u[1]}. Each {u[1]} multiplies them by the same number."
    else:
        t = r.choice([f"The graph of y goes through (0, {a}) and (1, {a * k}).", f"y is {a}, {a * k}, {a * k * k}, ... when x is 0, 1, 2, ..."])
    return ask(f"{t} Write the missing number. {nb('y = __ × ' + up(k, 'x') if n else f'y = {a} × ' + up('__', 'x'))}", a if n else k, f"Start {a}, then × {k}", wrong={k if n else a: "Mixed up the start and the factor", a * k: "Gave y when x is 1", a * k - a: "Found the difference"})


reg("HSF-LE.A.2", "4405fc", "Exponential rule from numbers", "build_exp")(lambda r: _ef(r, False))
reg("HSF-LE.A.2", "9955dd", "Exponential rule from a story", "build_exp_story")(lambda r: _ef(r, True))


@template("HSF-LE.A.3", "30ebf3", "Exponential growth wins in the end")
def overtakes(r):
    m = r.choice([10, 20, 30, 50, 100]); n = next(x for x in range(1, 20) if 2 ** x > m * x)
    if r.random() < .6:
        return ask(f"{nb(f'f(x) = {m}x')} and {nb(f'g(x) = {up(2, chr(120))}')}. What is the first whole number x, after 1, where g is greater?", n, f"{big(m * n)} and {big(2 ** n)}", wrong={n - 1: "One too early", n + 1: "One too late", m: "Gave the number multiplying x"})
    a, c = r.sample(range(2, 99), 2); return pick(r, "Which is greatest when x is very large?", f"y = {up('1.1', 'x')}", {f"y = {a * 100}x": "Looked at the size of the number in front", f"y = {c}{up('x', 2)}": "Thought squares grow fastest"})


@template("HSF-LE.B.5", "34fbe0", "Numbers in an exponential rule")
def exp_par(r):
    P, p = 100 * r.randint(2, 90), r.choice([3, 5, 8, 10, 20]); up_ = r.random() < .5; g = dec(D(100 + p if up_ else 100 - p) / 100); e = nb(f"{big(P)} × {up(g, 't')}"); t = r.choice(["The people in a town after t years are", "The fish in a lake after t years are"]); k = r.random() < .5; return pick(r, f"{t} {e}. What does {big(P) if k else g} tell you?", f"there are {big(P)} at the start" if k else f"it {'grows' if up_ else 'falls'} {p}% a year", {f"it {'grows' if up_ else 'falls'} {big(P)} a year" if k else f"it {'grows' if up_ else 'falls'} {100 + p if up_ else 100 - p}% a year": "Read it as the change" if k else "Read the whole number as the change", f"there are {big(P)} after t years" if k else f"{g} are added each year": "Read it as the total" if k else "Read it as adding"})


@template("HSF-LE.B.5", "78be59", "Numbers in a linear rule")
def lin_par(r):
    return (grade8.mean_rate if r.random() < .5 else grade8.mean_start)(r)


@template("HSF-LE.B.6", "eb0d93", "Quadratics in the real world")
def phys(r):
    if r.random() < .5:
        v = 10 * r.randint(2, 7); return ask(f"A car going v miles an hour needs about {nb(f'{up(chr(118), 2)} ÷ 20')} feet to stop. How many feet is that at {v} miles an hour?", v * v // 20, f"{v * v} ÷ 20", wrong={s(F(v, 20)): "Did not square", 2 * v // 20 if 2 * v % 20 == 0 else v: "Doubled instead of squaring", v * v: "Did not divide"})
    P = 4 * r.randint(5, 25); return ask(f"{P} m of fence goes round a rectangle. What is the greatest area it can have, in square meters?", (P // 4) ** 2, f"A square with sides of {P // 4}", wrong={P // 4: "Gave the side", (P // 2) ** 2: "Used half the fence for each side", P * P: "Squared the fence"})


@template("HSF-LE.B.6", "250eba", "Things that fall")
def gravity(r):
    T = r.randint(2, 6); v = 16 * T; k = r.randrange(3); e = nb(f"{v}t – 16{up('t', 2)}")
    if k == 0:
        return ask(f"A ball's height after t seconds is {e} feet. After how many seconds does it land?", T, f"16t({T} – t) = 0", wrong={s(F(T, 2)): "Gave when it is highest", v: "Gave the starting speed", 2 * T: "Doubled the time"})
    if k == 1:
        return ask(f"A ball's height after t seconds is {e} feet. How many feet high does it get?", 4 * T * T, f"It is highest at {s(F(T, 2))} seconds", wrong={v: "Gave the starting speed", s(F(T, 2)): "Gave when, not how high", 16 * T * T: "Did not halve the time"})
    t = r.randint(1, 5); h = 16 * t * t + 16 * r.randint(1, 20); return ask(f"A stone is dropped from {h} feet. Its height after t seconds is {nb(f'{h} – 16{up(chr(116), 2)}')}. How high is it after {t} {'second' if t == 1 else 'seconds'}?", h - 16 * t * t, f"{h} – {16 * t * t}", wrong={16 * t * t: "Gave how far it fell", h - 16 * t: "Did not square the time"})


# ---- Units and accuracy
@template("HSN-Q.A.1", "31632a", "Scale of a graph")
def scale(r):
    st = r.choice([5, 10, 20, 25, 50]); k, n = r.randint(3, 9), r.randint(1, 3); z = st * r.choice([0, 0, 4, 10]); return ask(f"The y-axis of a graph starts at {z} and each square is {st}. A point is {k} squares up. What is its y?", z + k * st, f"{z} + {k} × {st}", wrong={k: "Counted squares", k * st: "Started from 0"} if z else {k: "Counted squares", st: "Gave one square", (k + 1) * st: "Counted one too many"})


@template("HSN-Q.A.1", "a0e1fb", "Units a formula needs")
def unit_formula(r):
    t = r.choice([("distance = speed × time. The speed is in miles per hour and the distance in miles. What unit must the time be in?", "hours", ["minutes", "miles"]), ("density = mass ÷ volume. The mass is in grams and the volume in cm³. What unit is the density in?", "grams per cm³", ["cm³ per gram", "grams"]), ("pay = rate × time. The rate is in dollars per week. What unit must the time be in?", "weeks", ["hours", "dollars"]), ("area = length × width. One is in feet and one in inches. What should you do first?", "use one unit for both", ["multiply them", "add them"]), ("time = distance ÷ speed. The distance is in meters and the speed in meters per second. What unit is the time in?", "seconds", ["meters", "hours"])]); return pick(r, t[0], t[1], {x: "The units do not match" for x in t[2]})


@template("HSN-Q.A.1", "c2c683", "What a unit tells you")
def unit_mean(r):
    a, c = r.choice([(60, 2), (90, 3), (120, 4), (150, 5), (84, 7), (96, 8)]); t = r.choice([("miles", "hours", "miles per hour"), ("dollars", "pounds", "dollars per pound"), ("liters", "minutes", "liters per minute"), ("pages", "days", "pages per day")]); return pick(r, f"{a} {t[0]} ÷ {c} {t[1]} = {a // c} what?", t[2], {f"{t[1]} per {t[0][:-1]}": "Turned the units round", t[0]: "Left out the second unit", f"{t[0]} × {t[1]}": "Multiplied the units"})


@template("HSN-Q.A.1", "7cc465", "Change the units of a rate")
def unit_rate(r):
    k = r.randrange(3)
    if k == 0:
        v = 15 * r.randint(1, 6); return ask(f"A car goes {v} miles an hour. How many feet is that in one second? There are 5,280 feet in a mile.", 22 * v // 15, f"{v} × 5,280 ÷ 3,600", wrong={88 * v: "Changed hours to minutes only", 5280 * v: "Did not change the hours", s(F(v, 3600)): "Did not change the miles"})
    if k == 1:
        g = r.randint(2, 15); return ask(f"A tap drips {g} mL a minute. How many liters is that in {10} hours?", d_(F(g * 600, 1000)), f"{g} × 600 ÷ 1,000", wrong={d_(F(g * 10, 1000)): "Did not change hours to minutes", g * 600: "Gave mL, not liters"})
    p, n = r.choice([2, 4, 5, 8]), r.randint(2, 9); return ask(f"Paint covers {50 * p} square feet a gallon. A gallon costs ${n * p}. How many cents is one square foot?", 2 * n, f"{100 * n * p} ÷ {50 * p}", wrong={dec(D(2 * n) / 100): "Gave dollars, not cents", s(F(50, n)): "Divided the wrong way round"})


@template("HSN-Q.A.2", "cbbd5e", "Choose what to measure")
def choose_q(r):
    t = r.choice([("which of two cities is more crowded", "people per square mile", ["people", "square miles"]), ("which of two cars uses less gas", "miles per gallon", ["gallons in the tank", "miles driven"]), ("which of two stores is cheaper for rice", "dollars per pound", ["dollars per bag", "pounds per bag"]), ("which of two players shoots better", "goals per shot", ["goals", "shots"]), ("which road is more dangerous", "accidents per 1,000 cars", ["accidents", "cars"]), ("which of two runners is faster", "meters per second", ["meters", "seconds"])]); return pick(r, f"You want to know {t[0]}. What should you compare?", t[1], {x: "That leaves out how big each one is" for x in t[2]})


@template("HSN-Q.A.3", "429285", "How exact an answer can be")
def accuracy(r):
    if r.random() < .5:
        a = r.randint(6, 60); lo = r.random() < .5; h = D("0.5"); return ask(f"A {r.choice(['rope', 'room', 'wall'])} is {a} m long, to the nearest meter. What is the {'least' if lo else 'greatest'} it could really be, in meters?", dec(a - h if lo else a + h), "Half a meter either way", wrong={a - 1 if lo else a + 1: "Used a whole meter", a: "Thought it is exact", dec(a + h if lo else a - h): "Went the wrong way"})
    t = r.choice([("A ruler marked in mm measures a pencil.", "17.3 cm", ["17.3284 cm", "20 cm"]), ("A bathroom scale marked in kg weighs a person.", "63 kg", ["63.2718 kg", "100 kg"]), ("A map gives distances to the nearest 10 miles. It is used to measure a road.", "210 miles", ["210.4637 miles", "1,000 miles"]), ("A kitchen timer shows only whole minutes. It times an egg.", "7 minutes", ["7.0138 minutes", "1 hour"])]); return pick(r, f"{t[0]} Which answer is as exact as it should be?", t[1], {t[2][0]: "More exact than the tool can measure", t[2][1]: "Not exact enough to be useful"})


# ---- Roots and fraction powers
RT = [(b_, n) for n in (2, 3, 4) for b_ in range(2, 8) if b_ ** n <= 700]


def _cube(x):
    return f"cube root of {x}"


def _root(x, n):
    return f"√{x}" if n == 2 else f"the {'cube' if n == 3 else 'fourth'} root of {x}"


@template("HSN-RN.A.1", "e3333e", "What a fraction power means")
def frac_pow(r):
    b_, n = r.choice(RT); m = r.choice([1, 2, 3]); m = m if math.gcd(m, n) == 1 else 1; return ask(f"What is {nb(up(b_ ** n, f'{m}/{n}'))}?", b_ ** m, f"{_root(b_ ** n, n)} is {b_}" + (f", then to the power {m}" if m > 1 else ""), wrong={s(F(b_ ** n * m, n)): "Multiplied by the fraction", b_ ** n: "Left out the root", **({b_: f"Left out the power {m}"} if m > 1 else {})})


def _conv(r, to_root, var, small=False):
    x = r.choice("xny") if var else r.choice([2, 3, 5, 6, 7, 10, 11]); n = r.choice([2, 3]) if small else r.choice([2, 3, 4, 5]); m = 1 if small else r.choice([k for k in (1, 2, 3, 4, 5) if math.gcd(k, n) == 1 and k != n]); P = x if m == 1 else up(x, m); nm = {2: "square", 3: "cube", 4: "fourth", 5: "fifth"}
    if to_root:
        return ask(f"{nb(up(x, f'{m}/{n}'))} is the {'n-th' if False else '__'} root of {nb(P)}. Write 2 for square root, 3 for cube root and so on.", n, "The bottom number is the root", wrong={m: "Used the top number", n + m: "Added the two numbers"} if m > 1 else {1: "Used the top number", n + 1: "Added the two numbers"})
    v = f"{m}/{n}"; return ask(f"Write the {nm[n]} root of {nb(P)} as a power of {x}. What is the exponent?", v, "Power over root", wrong={mixed(F(n, m)): "Turned the fraction over", n: "Gave only the root", m * n: "Multiplied"})


for p, a, nm, key in [("7d97e5", (0, 1), "Root to power, with letters", "to_pow_var"), ("88c045", (0, 0), "Root to power", "to_pow"), ("bc7eac", (0, 0, 1), "Square and cube roots as powers", "to_pow_small"), ("8bdb56", (1, 1), "Power to root, with letters", "to_root_var"), ("f7a50d", (1, 0), "Power to root", "to_root"), ("3b685d", (1, 0, 1), "Powers of 1/2 and 1/3 as roots", "to_root_small")]:
    reg("HSN-RN.A.2", p, nm, key)(lambda r, a=a: _conv(r, *a))


def _surd(r, n):
    k, m = r.randint(2, 7) if n == 2 else r.randint(2, 4), r.choice([2, 3, 5, 6, 7, 10] if n == 2 else [2, 3, 5, 6, 7]); return k, m, k ** n * m


@template("HSN-RN.A.2", "1d1956", "Simplify a square root")
def surd2(r):
    k, m, N = _surd(r, 2); return fill(f"√{N} = __√{m}", k, f"{N} = {k * k} × {m}", {k * k: "Did not take the square root", s(F(N, m)) if F(N, m) != k else N: "Divided but did not take the root", N // 2 if N % 2 == 0 else N: "Halved the number"})


@template("HSN-RN.A.2", "81d560", "Simplify a cube root")
def surd3(r):
    k, m, N = _surd(r, 3); return fill(f"The cube root of {N} is __ × the cube root of {m}.", k, f"{N} = {k ** 3} × {m}", {k ** 3: "Did not take the cube root", k * k: "Took the wrong root"})


@template("HSN-RN.A.2", "81ef83", "Add and multiply roots")
def surd_ops(r):
    m = r.choice([2, 3, 5, 6, 7]); a, c = r.sample(range(2, 7), 2)
    if r.random() < .5:
        return fill(f"√{a * a * m} + √{c * c * m} = __√{m}", a + c, f"{a}√{m} + {c}√{m}", {a * c: "Multiplied instead of adding", a * a + c * c: "Did not take the roots"})
    return ask(f"Work out {nb(f'{a}√{m} × {c}√{m}')}", a * c * m, f"{a * c} × {m}", wrong={a * c: f"Left out the {m}", a * c * m * m: "Did not take the root", (a + c) * m: "Added the numbers in front"})


@template("HSN-RN.A.2", "c0e49a", "Simplify a root with letters")
def surd_var(r):
    k, m = r.randint(2, 7), r.choice([2, 3, 5, 6, 7]); n = r.choice([2, 4, 6]); x = r.choice("xy")
    if r.random() < .5:
        return ask(f"{x} is positive. Write the missing exponent. {nb(f'√({k * k}{up(x, n)}) = {k}{up(x, chr(63))}')}", n // 2, f"Half of {n}", wrong={n: "Did not take the root of the letter", s(F(n ** .5)) if int(n ** .5) ** 2 == n else n * 2: "Took the root of the exponent" if int(n ** .5) ** 2 == n else "Doubled"})
    return ask(f"{x} is positive. Write the missing number. {nb(f'√({k * k * m}{up(x, n)}) = __{up(x, n // 2) if n > 2 else x}√{m}')}", k, f"{k * k * m} = {k * k} × {m}", wrong={k * k: "Did not take the square root", k * k * m: "Did not simplify"})


@template("HSN-RN.A.2", "e44166", "Multiply fraction powers")
def pow_num(r):
    a, n = r.choice([(2, 2), (3, 2), (5, 2), (2, 3), (3, 3), (2, 4), (7, 2)]); k = r.randint(1, 2 * n - 1); t = r.choice([2 * n - k, n - k if k < n else 3 * n - k]); t = t or n; return ask(f"Work out {nb(f'{up(a, frac(F(k, n)))} × {up(a, frac(F(t, n)))}')}", a ** ((k + t) // n), f"The exponents add to {(k + t) // n}", wrong={a ** 2 if (k + t) // n != 2 else a: "Added the exponents wrongly", s(F(a * a * k * t, n * n)): "Multiplied by the exponents"}) if F(k, n) != F(t, n) or True else None


@template("HSN-RN.A.2", "56132d 6da65e", "Fraction powers with letters")
def pow_var(r):
    x = r.choice("xny"); n = r.choice([2, 3, 4]); a, c = F(r.choice([1, 5, 7]), n), F(r.choice([1, 5]), r.choice([2, 3, 4])); k = r.randrange(3); E = up(x, "?")
    if k == 0:
        v, t, w = a + c, f"{up(x, frac(a))} × {up(x, frac(c))}", {frac(a * c): "Multiplied the exponents", frac(F(a.numerator + c.numerator, a.denominator + c.denominator)): "Added the tops and the bottoms"}
    elif k == 1:
        a, c = max(a, c) + 1, min(a, c); v, t, w = a - c, f"{up(x, frac(a))} ÷ {up(x, frac(c))}", {frac(a + c): "Added the exponents", frac(a / c): "Divided the exponents"}
    else:
        m = r.randint(2, 6); v, t, w = a * m, f"({up(x, frac(a))}{up(')', m)}", {frac(a + m): "Added the exponents", frac(a): "Left out the outside exponent"}
    return ask(f"Write the missing exponent. {nb(f'{t} = {E}')}", mixed(v), {0: "Add the exponents", 1: "Subtract the exponents", 2: "Multiply the exponents"}[k], wrong=w)


@template("HSN-RN.A.2", "40bbbc", "Roots and powers together")
def mix_num(r):
    a, n, m = r.randint(2, 9), r.choice([2, 3]), r.choice([2, 3]); n = 2 if a > 6 else n; k = r.randint(2, 9); return ask(f"Work out {nb(f'{up(a ** n, f(1, n))} + √{k * k}')}", a + k, f"{a} + {k}", wrong={a ** n + k: "Left out the fraction power", s(F(a ** n, n) + k): "Multiplied by the fraction", a * k: "Multiplied instead of adding"})


def f(a, c):
    return f"{a}/{c}"


@template("HSN-RN.A.2", "5dbf51", "Roots and powers with letters")
def mix_var(r):
    x = r.choice("xny"); p = r.randint(1, 4); q = r.choice([F(1, 3), F(2, 3), F(1, 4), F(3, 2), F(1, 2)]); return ask(f"{x} is positive. Write the missing exponent. {nb(f'√{x} × {up(x, frac(q))} = {up(x, chr(63))}')}", mixed(F(1, 2) + q), f"√{x} is {x}^1/2", wrong={frac(q): "Left out the root", frac(q / 2): "Multiplied the exponents", mixed(q + 2): "Took √ as the power 2"})


# Which sums and products are rational.
def _rat(r, kind):
    q = r.sample(["1/2", "3", "–4", "0.75", "2/3", "7", "0.333..."], 3); i = r.sample(["√2", "√3", "√5", "√7", "π", "√10"], 3); k = r.choice([1, 2]); X = {"rr": ([f"{q[0]} + {q[1]}", f"{q[1]} × {q[2]}", "√4 + √9", f"√16 × {q[0]}"], [f"{q[0]} + {i[0]}", f"{q[1]} × {i[1]}"]), "ri": ([f"{q[0]} + {i[0]}", f"{i[1]} + {q[1]}", f"{q[2]} – {i[2]}"], [f"{q[0]} + √9", f"√25 + {q[1]}", f"{i[0]} – {i[0]}"]), "xi": ([f"{q[0]} × {i[0]}", f"{i[1]} × {q[1]}", f"{i[2]} ÷ 2"], [f"0 × {i[0]}", "√2 × √8", "√3 × √3", f"√49 × {q[2]}"])}[kind]
    want = "rational" if kind == "rr" else "irrational"; return which(r, f"Which are {want}?", r.sample(X[0], k), r.sample(X[1], 3 - k if len(X[1]) >= 3 - k else len(X[1])), {"rr": "Adding or multiplying fractions always gives a fraction", "ri": "Rational plus irrational is irrational", "xi": "A nonzero rational times an irrational is irrational"}[kind], "Mixed up rational and irrational")


reg("HSN-RN.B.3", "abd58d", "Two rational numbers", "rat_rat")(lambda r: _rat(r, "rr"))
reg("HSN-RN.B.3", "5d51d7", "Rational plus irrational", "rat_plus")(lambda r: _rat(r, "ri"))
reg("HSN-RN.B.3", "c9f818", "Rational times irrational", "rat_times")(lambda r: _rat(r, "xi"))


# ---- Statistics
def _vals(r, n=5, lo=3, hi=20):
    """n different values whose mean is a whole number."""
    while True:
        v = sorted(r.sample(range(lo, hi), n))
        if sum(v) % n == 0:
            return v


@template("HSS-ID.A.2", "7e3f7a", "Compare two sets of data")
def cmp_data(r):
    if r.random() < .5:
        lo = r.sample([5, 10, 15], 2); w = r.sample([5, 10, 15], 2); m = [a + r.randint(2, 3) + (d - 5) // 2 for a, d in zip(lo, w)]; p, q = [[a - 3, a, c, a + d, a + d + 2] for a, c, d in zip(lo, m, w)]; return ask("How much greater is the greater interquartile range?", abs(w[0] - w[1]), f"The boxes are {w[0]} and {w[1]} wide", wrong={abs(m[0] - m[1]): "Compared the medians", max(w): "Gave the greater one", abs(p[4] - p[0] - q[4] + q[0]): "Compared the ranges"}, figure={"kind": "boxplots", "data": {"A": p, "B": q}, "min": 0, "max": 35, "step": 5, "median": True})
    a, c = _vals(r), _vals(r); x, y = sum(a) // 5, sum(c) // 5
    if x == y:
        return cmp_data(r)
    f = lambda L: ", ".join(map(str, r.sample(L, 5))); return ask(f"A: {f(a)}. B: {f(c)}. How much greater is the greater mean?", abs(x - y), f"{x} and {y}", wrong={abs(sum(a) - sum(c)): "Compared the totals", abs(a[2] - c[2]): "Compared the medians", max(x, y): "Gave the greater mean"})


@template("HSS-ID.A.2", "1d605f", "Center and spread")
def center_spread(r):
    v = _vals(r); f = ", ".join(map(str, r.sample(v, 5))); m = sum(v) // 5; k = r.randrange(3); mad = F(sum(abs(x - m) for x in v), 5)
    q, a, w = [("mean", m, {v[2]: "Gave the median", sum(v): "Did not divide", v[4] - v[0]: "Gave the range"}), ("median", v[2], {m: "Gave the mean", v[4] - v[0]: "Gave the range"}), ("mean absolute deviation", d_(mad), {d_(mad * 5): "Did not divide", m: "Gave the mean", v[4] - v[0]: "Gave the range"})][k]; return ask(f"What is the {q} of {f}?", a, {0: f"{sum(v)} ÷ 5", 1: "The middle when in order", 2: f"Distances from {m}, then their mean"}[k], wrong=w)


@template("HSS-ID.A.2", "1782cf", "What an outlier does")
def outlier_eff(r):
    v = _vals(r, 5, 5, 20); o = sum(v) // 5 + 6 * r.randint(6, 12); f = ", ".join(map(str, v)); n = F(sum(v) + o, 6); k = r.randrange(2)
    if k:
        return ask(f"The mean of {f} is {sum(v) // 5}. The number {o} is added. How much does the mean go up?", s(n - sum(v) // 5), f"{sum(v) + o} ÷ 6 = {s(n)}", wrong={s(n): "Gave the new mean", o - sum(v) // 5: "Did not share it out", s(F(o, 6)): "Divided only the new number"})
    L = v + [o]; r.shuffle(L); return ask(f"Which number is an outlier: {', '.join(map(str, L))}?", o, "It is far from the others", wrong={v[0]: "Chose the least", v[4]: "Chose the second greatest"})


@template("HSS-ID.A.2", "db0cac", "Choose the right measure")
def right_measure(r):
    v = _vals(r, 4, 20, 40) if False else sorted(r.sample(range(20, 40), 4)); o = r.randint(200, 900); sk = r.random() < .6; L = v + [o if sk else v[3] + r.randint(1, 4)]; m = sorted(L)[2]
    if sk:
        return ask(f"Pay in thousands of dollars: {', '.join(map(str, r.sample(L, 5)))}. Work out the mean or the median, whichever fits most people better.", m, "The median, because one is far from the rest", wrong={s(F(sum(L), 5)): "Used the mean, which the outlier pulls up", o: "Gave the outlier"})
    t = r.choice([("One house on a street costs ten times the rest.", "median", "interquartile range"), ("Test scores are spread evenly on both sides of the middle.", "mean", "standard deviation")]); w = r.random() < .5; v, o = (t[1], "mean" if t[1] == "median" else "median") if w else (t[2], "standard deviation" if t[1] == "median" else "interquartile range"); return pick(r, f"{t[0]} Which is the best measure of {'center' if w else 'spread'}?", v, {o: "That one fits the other shape of data", "greatest value": "That is only one value"})


@template("HSS-ID.A.3", "7d2e93", "Compare data in a story")
def interpret(r):
    a = r.randint(60, 80); d1, d2 = r.sample([2, 3, 4, 8, 9, 10], 2); t = r.choice([("Two classes", "scores", "Whose scores are closer together"), ("Two bus lines", "minutes late", "Which is easier to predict"), ("Two machines", "bolt lengths", "Which makes bolts more alike")]); return pick(r, f"{t[0]}, P and Q, have the same mean. The standard deviation is {d1} for P and {d2} for Q ({t[1]}). {t[2]}?", "P" if d1 < d2 else "Q", {"Q" if d1 < d2 else "P": "Took a greater deviation as better", "they are the same": "Looked only at the mean"}, "A smaller deviation means less spread")


def _tw(r):
    R, C = r.choice([(("boys", "girls"), ("soccer", "tennis")), (("adults", "children"), ("tea", "juice")), (("9th", "10th"), ("bus", "walk"))]); n = [[2 * r.randint(2, 15) for _ in C] for _ in R]
    while sum(map(sum, n)) not in (40, 50, 80, 100):
        n = [[2 * r.randint(2, 15) for _ in C] for _ in R]
    return R, C, n


def _freq(r, kind):
    R, C, n = _tw(r); i, j = r.randrange(2), r.randrange(2); T = sum(map(sum, n)); row, col = sum(n[i]), n[0][j] + n[1][j]; fig = table(("", *C), (R[0], *n[0]), (R[1], *n[1]))
    if kind == "cond":
        return ask(f"What fraction of the “{R[i]}” row is {C[j]}?", frac(F(n[i][j], row)), f"{n[i][j]} of {row}", accept=[f"{n[i][j]}/{row}"], wrong={frac(F(n[i][j], T)): "Divided by everyone", frac(F(n[i][j], col)): "Divided by the column, not the row"}, figure=fig)
    if kind == "joint":
        return ask(f"What percent of everyone is in both “{R[i]}” and “{C[j]}”?", f"{d_(F(100 * n[i][j], T))}%", f"{n[i][j]} of {T}", accept=[d_(F(100 * n[i][j], T)), d_(F(n[i][j], T))], wrong={f"{d_(F(100 * row, T))}%": "Used the whole row", f"{d_(F(100 * col, T))}%": "Used the whole column", f"{n[i][j]}%": "Gave the count"}, figure=fig)
    return ask(f"What percent of everyone is in the “{C[j]}” column?", f"{d_(F(100 * col, T))}%", f"{col} of {T}", accept=[d_(F(100 * col, T)), d_(F(col, T))], wrong={f"{d_(F(100 * n[i][j], T))}%": "Used only one box", f"{col}%": "Gave the count"}, figure=fig)


reg("HSS-ID.B.5", "7819f3", "Share of a row", "freq_cond")(lambda r: _freq(r, "cond"))
reg("HSS-ID.B.5", "2a0825", "Share of everyone in one box", "freq_joint")(lambda r: _freq(r, "joint"))
reg("HSS-ID.B.5", "f480b0", "Share of everyone in a column", "freq_marg")(lambda r: _freq(r, "marg"))
template("HSS-ID.B.5", "da7cba", "No link in a two-way table")(grade8.no_link)


def _dots(r, kind):
    if kind == "lin":
        m, c = r.choice([(1, 0), (-1, 10), (1, 1), (-1, 11)]); f_ = lambda x: m * x + c
    elif kind == "quad":
        h = r.choice([4, 5, 6]); sg = r.choice([1, -1]); f_ = lambda x: (x - h) ** 2 * .5 if sg > 0 else 10 - (x - h) ** 2 * .5
    else:
        f_ = (lambda x: .1 * 1.6 ** x) if r.random() < .5 else (lambda x: 11 * .6 ** x)         # too sharp a bend for a parabola
    n = .1 if kind == "exp" else .3
    return [[x, round(max(0, min(11, f_(x) + r.choice([-n, 0, n]))), 1)] for x in range(0, 11)]


def _shape(r, kind):
    say = {"lin": "a line", "quad": "a parabola", "exp": "growth or decay by a percent"}; return pick(r, "What fits best?", {"lin": "line", "quad": "parabola", "exp": "exponential"}[kind], {x: "That has a different shape" for k, x in {"lin": "line", "quad": "parabola", "exp": "exponential"}.items() if k != kind}, f"The points follow {say[kind]}", figure={"kind": "graph", "x": [0, 11], "y": [0, 12], "dots": _dots(r, kind)})


for k, p, nm in [("exp", "c8f066", "exponential"), ("lin", "b0c74b", "linear"), ("quad", "c1f8fc", "quadratic")]:
    reg("HSS-ID.B.6.a", p, f"Shape of a scatter plot: {nm}", f"shape_{k}")(lambda r, k=k: _shape(r, k))


def _fitp(r, kind):
    x = r.randint(2, 8); a, c = r.randint(2, 9), r.randint(5, 40)
    if kind == "lin":
        return ask(f"The line {nb(f'y = {a}x + {c}')} fits some data on sales y after x weeks. What sales does it predict for week {x + 5}?", a * (x + 5) + c, f"{a} × {x + 5} + {c}", wrong={a * (x + 5): f"Left out the {c}", (a + c) * (x + 5): "Added before multiplying"})
    if kind == "quad":
        a = min(a, 6); k = 100 + 10 * r.randint(0, 20); return ask(f"{nb(f'y = {k} – {a}{up(chr(120), 2)}')} fits some data on a ball's height y after x seconds. What height does it predict at {min(x, 4)} seconds?", s(k - a * min(x, 4) ** 2), f"{k} – {a} × {min(x, 4) ** 2}", wrong={s(k - a * min(x, 4)): "Did not square", s(k - (a * min(x, 4)) ** 2): "Multiplied before squaring"})
    n = r.randint(3, 6); c = 10 * r.randint(1, 9); return ask(f"{nb(f'y = {c} × {up(2, chr(120))}')} fits some data on cells y after x hours. How many does it predict after {n} hours?", big(c * 2 ** n), f"{c} × {2 ** n}", wrong={big(c * 2 * n): "Multiplied instead of using a power", big((2 * c) ** 2): "Multiplied before using the power"})


for k, p, nm in [("lin", "63426e", "line"), ("quad", "0e19bb", "parabola"), ("exp", "6a7b60", "exponential curve")]:
    reg("HSS-ID.B.6.a", p, f"Predict with a {nm}" if k != "exp" else f"Predict with an {nm}", f"fit_{k}")(lambda r, k=k: _fitp(r, k))


@template("HSS-ID.B.6.b", "024f4f", "Residuals")
def resid(r):
    m, c, x = r.randint(2, 6), r.randint(1, 20), r.randint(2, 9); e = signed(r, 1, 6); y = m * x + c + e
    if r.random() < .6:
        return ask(f"The line is {nb(f'y = {m}x + {c}')} and one real point is ({x}, {y}). What is its residual (real – predicted)?", s(e), f"{y} – {m * x + c}", wrong={s(-e): "Subtracted the wrong way round", m * x + c: "Gave the prediction"})
    good = r.random() < .5; d = [[k, r.choice([-2, -1, 1, 2])] for k in range(1, 10)] if good else [[k, round((k - 5) ** 2 * .25 - 2, 1)] for k in range(1, 10)]; return pick(r, "Residuals of a line. Good fit?", "yes" if good else "no, a curve", {"no, a curve" if good else "yes": "Looked for a pattern the wrong way", "no, a slope" : "Misread the plot"}, "", figure={"kind": "graph", "x": [0, 10], "y": [-4, 5], "dots": d})


@template("HSS-ID.B.6.c", "cc9277", "Find the line through a scatter plot")
def fit_line(r):
    m, c = r.choice([(1, 0), (1, 1), (1, 2), (-1, 10), (-1, 11), (-1, 9)]); d = [[x, m * x + c + (0 if x in (2, 8) else r.choice([-1, 0, 1]))] for x in range(1, 10)]; d = [p for p in d if 0 <= p[1] <= 12]; k = r.random() < .6; return ask("The line goes through the points at x = 2 and x = 8. " + ("What is its slope?" if k else "What is y when x is 0?"), s(m if k else c), f"({2}, {2 * m + c}) and ({8}, {8 * m + c})", wrong={s(-m if k else 2 * m + c): "Wrong sign" if k else "Read the point at x = 2", s(6 * m if k else m): "Did not divide by the change in x" if k else "Gave the slope"}, figure={"kind": "graph", "x": [0, 11], "y": [0, 12], "dots": d})


template("HSS-ID.C.7", "bd5c0e", "What the slope of a fitted line tells")(grade8.fit_slope)
template("HSS-ID.C.7", "c38142", "What a fitted line says at 0")(grade8.fit_start)


@template("HSS-ID.C.8", "b40a23", "Find the correlation in a read-out")
def readout(r):
    a, c, R_ = r.randint(2, 9), r.randint(1, 40), D(r.randint(61, 99)) / 100 * r.choice([1, -1]); a = a if R_ > 0 else -a; return ask("A calculator fits a line. What is the correlation coefficient?", f"–{dec(-R_)}" if R_ < 0 else dec(R_), "It is called r", wrong={s(a): "Gave the slope", dec((R_ * R_).quantize(D("0.0001"))): "Gave r squared", c: "Gave the starting value"}, figure=table(("y = ax + b", ""), ("a", s(a)), ("b", c), ("r²", dec((R_ * R_).quantize(D("0.0001")))), ("r", f"–{dec(-R_)}" if R_ < 0 else dec(R_))))


@template("HSS-ID.C.8", "2a9833", "How strong a link is")
def corr(r):
    v = r.sample(["0.95", "–0.2", "0.4", "–0.98", "0.1", "0.7", "–0.6", "–0.85", "0.3"], 3)
    while len({abs(D(x.replace("–", "-"))) for x in v}) < 3:
        v = r.sample(["0.95", "–0.2", "0.4", "–0.98", "0.1", "0.7", "–0.6", "–0.85", "0.3"], 3)
    n = [abs(D(x.replace("–", "-"))) for x in v]; st = r.random() < .6; i = n.index(max(n) if st else min(n)); j = [D(x.replace("–", "-")) for x in v]; k = j.index(max(j) if st else min(j)); return ask(f"Which r shows the {'strongest' if st else 'weakest'} link? {listed(v)}", "ABC"[i], f"The one {'furthest from' if st else 'nearest to'} 0", wrong={"ABC"[t]: "Looked at the sign" if t == k else "Did not compare how far each is from 0" for t in range(3) if t != i})


@template("HSS-ID.C.9", "d4d1b7", "A link is not a cause")
def cause(r):
    t = r.choice([("Ice cream sales and drownings rise together.", "hot weather raises both", ["ice cream causes drowning", "drowning sells ice cream"]), ("Towns with more fire trucks have more fires.", "big towns have more of both", ["fire trucks cause fires", "fires build fire trucks"]), ("Children with bigger feet read better.", "older children have both", ["big feet help reading", "reading makes feet grow"]), ("People who carry lighters get more lung disease.", "smokers do both", ["lighters harm lungs", "disease makes people buy lighters"]), ("Houses with more books have richer owners.", "schooling leads to both", ["buying books makes you rich", "books cost nothing"])]); return pick(r, f"{t[0]} What is the most likely reason?", t[1], {t[2][0]: "Took a link as a cause", t[2][1]: "Took a link as a cause, the other way round"})


# ---- Is it a function, and which kind?
@template("HSF-IF.A.1", "f60f86", "The graph of f")
def graph_f(r):
    a, c, x = signed(r, 2, 6), signed(r, 1, 9), signed(r, 1, 5); y = a * x + c; return ask(f"({s(x)}, __) is on the graph of y = f(x), and {nb(f'f(x) = {lin(a, chr(120), c)}')}. What goes in the blank?", s(y), f"f({s(x)})", wrong={s(x): "Gave x", s(a * x - c): "Wrong sign on the last number", s(a * (x + c)): "Added before multiplying"})


def _fn_eq(r, kind):
    a, c = r.randint(2, 9), r.randint(1, 9); X, Y, E = up("x", 2), up("y", 2), up(a, "x")
    P = {"fn": ([f"y = {X} + {c}", f"y = |x|", f"y = {a}x – {c}", f"y = {E}"], [f"x = {Y}", f"{X} + {Y} = {a * a}", "x = |y|", f"{Y} = x + {c}"], "each x gives one y", "Those give two y values for some x"),
         "lin": ([f"y = {a}x + {c}", f"y = {c} – x", f"x + y = {a}", f"y = x ÷ {a}"], [f"y = {X}", f"y = {a} ÷ x", f"y = {E}", "y = √x"], "y changes by the same amount each time", "Those curve"),
         "exp": ([f"y = {E}", f"y = {c + 1} × {up(a, 'x')}", f"y = {up('0.5', 'x')}", f"y = {a * 10} × {up('1.1', 'x')}"], [f"y = {up('x', a)}", f"y = {a}x", f"y = {c}{X}", f"y = {a} ÷ x"], "x is in the exponent", "x is not in the exponent in those")}[kind]
    k = r.choice([1, 2]); q = {"fn": "Which make y a function of x?", "lin": "Which are linear functions?", "exp": "Which are exponential functions?"}[kind]; return which(r, q, r.sample(P[0], k), r.sample(P[1], 4 - k), P[2][0].upper() + P[2][1:], P[3])


reg("HSF-IF.A.1", "0b4a3a", "Functions from equations", "is_fn_eq")(lambda r: _fn_eq(r, "fn"))
reg("HSF-IF.A.1", "bed249", "Linear functions from equations", "is_lin_eq")(lambda r: _fn_eq(r, "lin"))
reg("HSF-IF.A.1", "0cfe98", "Exponential functions from equations", "is_exp_eq")(lambda r: _fn_eq(r, "exp"))


@template("HSF-IF.A.1", "5f59e0", "A function from its graph")
def is_fn_graph(r):
    xs = r.sample(range(1, 10), 7); d = [[x, r.randint(1, 8)] for x in xs]; x = xs[0]; y = (d[0][1] + r.randint(2, 6) - 1) % 8 + 1; return ask("This is not a function. Which x has two y values?", x, "Two dots, one above the other", wrong={d[0][1]: "Gave a y", y: "Gave a y", **{t: "That x has one dot" for t in xs[1:]}}, figure={"kind": "graph", "x": [0, 10], "y": [0, 9], "dots": d + [[x, y]]})


def _three(r, want):
    L = r.sample("ABC", 3); c = [f"{r.choice([.5, 1])}*x + {r.choice([4, 5])}", f"{r.choice([1, .5])}*2**x", f"9 - {r.choice([.3, .4, .5])}*x*x"]; i = {"lin": 0, "exp": 1}[want]; say = ["That is a straight line", "That one is multiplied each time", "That one is a parabola"]
    return ask(f"Which graph is {'linear' if want == 'lin' else 'exponential'}?", L[i], "A straight line" if i == 0 else "It is multiplied by the same number each time", wrong={L[k]: say[k] for k in range(3) if k != i}, figure=graph([{"y": e, "label": l} for e, l in zip(c, L)], (0, 5), (0, 10), on_line=True))


reg("HSF-IF.A.1", "77bfc2", "Find the linear graph", "is_lin_graph")(lambda r: _three(r, "lin"))
reg("HSF-IF.A.1", "91bf6d", "Find the exponential graph", "is_exp_graph")(lambda r: _three(r, "exp"))
template("HSF-IF.A.1", "504985", "A function from a table")(grade8.is_function)


def _tab(r, want):
    x0 = r.randint(0, 3); a, d, k = r.randint(2, 9), signed(r, 2, 9), r.choice([2, 3]); f = (lambda i: a + d * i) if want == "lin" else (lambda i: a * k ** i); i = r.choice([2, 3]); o = (lambda i: a * 2 ** i) if want == "lin" else (lambda i: a + (a * k - a) * i)
    return ask(f"The table is {'linear' if want == 'lin' else 'exponential'}. What number is missing?", s(f(i)), f"{'Add ' + s(d) if want == 'lin' else 'Multiply by ' + str(k)} each time", wrong={s(o(i)): "Used the other kind of function", s(f(i) + 1): "One out", s(f(i - 1)): "Copied the row above"}, figure=table(("x", "y"), *[(x0 + t, "?" if t == i else s(f(t))) for t in range(4)]))


reg("HSF-IF.A.1", "f04414", "Finish a linear table", "is_lin_tab")(lambda r: _tab(r, "lin"))
reg("HSF-IF.A.1", "1cf364", "Finish an exponential table", "is_exp_tab")(lambda r: _tab(r, "exp"))


@template("HSF-IF.A.1", "227505", "A function from words")
def is_fn_words(r):
    good = r.sample(["a person → their age", "a car → its number of wheels", "a country → its capital", "a number → its square", "a book → its number of pages"], 1)[0]; bad = r.sample(["an age → a person that old", "a number of wheels → a car", "a positive number → its square roots", "a first name → a person", "a number of pages → a book"], 2); return pick(r, "Which is a function (one output for each input)?", good, {x: "One input can have many outputs there" for x in bad})


def _words_kind(r, want):
    a, p = r.randint(2, 12), r.choice([2, 5, 10, 20]); L = r.choice([f"A candle burns {a} mm an hour", f"A worker earns ${a + 10} an hour", f"A tub fills {a} liters a minute"]); E = r.choice([f"A debt grows {p}% a month", "Cells double every hour", f"A car loses {p}% of its value a year"]); O = r.choice(["The area of a square as its side grows", "How far a stone falls as time passes", "The volume of a cube as its edge grows"]); v, w = (L, E) if want == "lin" else (E, L)
    return pick(r, f"Which is {'a linear' if want == 'lin' else 'an exponential'} function?", v, {w: "That one changes by a percent" if want == "lin" else "That one changes by the same amount", O: "That one is a power of the input"})


reg("HSF-IF.A.1", "bd8d2a", "A linear function from words", "is_lin_words")(lambda r: _words_kind(r, "lin"))
reg("HSF-IF.A.1", "348a16", "An exponential function from words", "is_exp_words")(lambda r: _words_kind(r, "exp"))
