"""Algebra II."""
from templates.hs import *
from templates.grade_hs_algebra1 import _roots, _retry, non_real, with_i

PI = "π"
sub = lambda n: f"<sub>{n}</sub>"


def ang(p, q):
    """p/q of pi, written out: 3π/4."""
    f = F(p, q); n = "" if f.numerator == 1 else "–" if f.numerator == -1 else s(f.numerator); return f"{n}{PI}" + (f"/{f.denominator}" if f.denominator > 1 else "")


def cplx(a, c):
    return f"{s(a)} {'+' if c >= 0 else '–'} {'' if abs(c) == 1 else abs(c)}i" if c else s(a)


# ---- Polynomials
@template("HSA-APR.B.2", "a2137b", "Remainder theorem")
def rem_thm(r):
    c = [r.choice([1, 2]), signed(r, 1, 5), signed(r, 1, 6), signed(r, 1, 9)]; a = signed(r, 1, 3); return ask(f"What is the remainder when {nb(poly(c))} is divided by {nb(f'({poly([1, -a])})')}?", s(ev(c, a)), f"Put {s(a)} in for x", wrong={s(ev(c, -a)): f"Put in {s(-a)}, the wrong sign", s(c[-1]): "Gave the last number"})


@template("HSA-APR.B.2", "3fcc0c", "Is it a factor")
def is_factor(r):
    z = r.sample([x for x in range(-5, 6) if x], 3); c = pmul(pmul([1, -z[0]], [1, -z[1]]), [1, -z[2]]); bad = [x for x in range(-6, 7) if x and x not in z and (-x in z or x % 2)]; k = r.choice([1, 2]); f = lambda x: f"({poly([1, -x])})"; return which(r, f"Which are factors of {nb(poly(c))}?", [f(x) for x in z[:k]], [f(x) for x in r.sample(bad, 3 - k)], "Put in the x that makes the bracket 0: the result is 0", "Those leave a remainder")


def _zeros(r, n):
    z = sorted(r.sample([x for x in range(-7, 8) if x], n - 1)); k = r.randrange(2); c = [1]
    for x in z:
        c = pmul(c, [1, -x])
    g = r.random() < .5; e = poly(c + [0])
    if all(c):
        return ask(f"What is the {'greatest' if g else 'least'} zero of {nb(e)}?", s(max(z + [0]) if g else min(z + [0])), f"x{''.join('(' + poly([1, -x]) + ')' for x in z)}", wrong={s(min(z + [0]) if g else max(z + [0])): "Mixed up greatest and least", s(-(max(z) if g else min(z))): "Wrong sign", s(c[-1]): "Gave a coefficient"})
    return _zeros(r, n)


reg("HSA-APR.B.3", "10e73f", "Zeros of a cubic", "zeros3")(lambda r: _zeros(r, 3))
reg("HSA-APR.B.3", "c49490", "Zeros of a polynomial", "zeros4")(lambda r: _zeros(r, 4))


@template("HSA-APR.C.4", "b5a95f", "Use an identity with numbers")
def ident(r):
    a, c = 10 * r.randint(2, 12), r.randint(1, 4); k = r.randrange(2)
    if k:
        return ask(f"{nb(f'(a + b)(a – b) = {up(chr(97), 2)} – {up(chr(98), 2)}')}. Use it to work out {nb(f'{a + c} × {a - c}')}.", a * a - c * c, f"{a * a} – {c * c}", wrong={a * a + c * c: "Added the squares", a * a: "Left out the second square", (a - c) ** 2: "Squared the smaller number"})
    m, n = r.choice([(2, 1), (3, 2), (4, 1), (4, 3), (5, 2), (3, 1), (5, 4)]); return ask(f"Right triangles have sides {nb(up('m', 2) + ' – ' + up('n', 2))}, {nb('2mn')} and {nb(up('m', 2) + ' + ' + up('n', 2))}. How long is the longest side when m = {m} and n = {n}?", m * m + n * n, f"{m * m} + {n * n}", wrong={m * m - n * n: "Found a shorter side", 2 * m * n: "Found a shorter side", (m + n) ** 2: "Added before squaring"})


@template("HSA-APR.C.5", "ed5626", "Binomial theorem")
def binom(r):
    n = r.randint(4, 7); k = r.randint(1, n - 1); a = r.choice([1, 1, 2, 3]) if k < 3 else 1; y = "y" if a == 1 else f"{a}y"; v = math.comb(n, k) * a ** k; return ask(f"What is the number in front of {nb(up('x', n - k) + (up('y', k) if k > 1 else 'y'))} in {nb(up(f'(x + {y})', n))}?".replace(up("x", 1), "x"), v, f"{math.comb(n, k)}" + (f" × {a}^{k}" if a > 1 else ""), wrong={math.comb(n, k): f"Left out the {a}" if a > 1 else "", n: "Gave the power", math.perm(n, k): "Did not divide by the orders", n * k: "Multiplied the powers"} if a > 1 else {n: "Gave the power" if math.comb(n, k) != n else "", math.perm(n, k): "Did not divide by the orders", n * k: "Multiplied the powers"})


def _quot(r, dq, d, rem, want="q"):
    """(quotient × d + remainder) ÷ d, with one number of the quotient or the remainder missing."""
    q = [1] + [signed(r, 1, 5) for _ in range(dq)]; R = signed(r, 1, 9) if rem else 0; c = padd(pmul(q, d), [R]); D_ = poly(d); i = r.randrange(1, dq + 1); sh = nb(f"({poly(c)}) ÷ ({D_})")
    if want == "r":
        return ask(f"{sh} = {nb(poly(q))} + {nb(f'__ ÷ ({D_})')}. What goes in the blank?", s(R), "The remainder", wrong={s(-R): "Wrong sign", 0: "Thought it divides exactly", s(c[-1]): "Gave the last number"})
    return ask(f"{sh} = {nb(poly(q, blank=i))}{' + ' + nb(f'{s(R)} ÷ ({D_})') if rem else ''}. What goes in the blank?", s(q[i]), "Divide the highest powers first", wrong={s(-q[i]): "Wrong sign", s(c[i]): "Copied the number from the top", s(c[i] + d[1] if len(d) == 2 else c[i] + 1): "Added instead of subtracting"})


lin_d = lambda r: [1, signed(r, 1, 5)]
reg("HSA-APR.D.6", "505a4a", "Divide a cubic", "div_cubic")(lambda r: _quot(r, 2, lin_d(r), False))
reg("HSA-APR.D.6", "87b3b1", "Divide by a quadratic", "div_quad")(lambda r: _quot(r, 1, [1, signed(r, 1, 3), signed(r, 1, 5)], False))
reg("HSA-APR.D.6", "b8ed0a", "Divide by a bracket", "div_bin")(lambda r: _quot(r, 1, [r.choice([1, 1, 2]), signed(r, 1, 6)], False))
reg("HSA-APR.D.6", "74de4e", "Divide with a remainder", "div_rem")(lambda r: _quot(r, r.choice([1, 2]), lin_d(r), True, "r"))
reg("HSA-APR.D.6", "2c9496", "Split off the whole part", "div_whole")(lambda r: _quot(r, 1, lin_d(r), True, r.choice("qr")))


@template("HSA-APR.D.6", "e031fd", "Divide by factors")
def div_fact(r):
    a, c, d = r.sample([x for x in range(-6, 7) if x], 3); return ask(f"{nb(f'({poly(pmul(pmul([1, a], [1, c]), [1, d]))})')} ÷ {nb(f'(({poly([1, a])})({poly([1, c])}))')} = {nb('x + __')}. What goes in the blank?", s(d), f"{s(a * c * d)} ÷ {b(a * c)}", wrong={s(-d): "Wrong sign", s(a * c * d): "Gave the last number"})


@template("HSA-APR.D.6", "f46407", "Divide by one term")
def div_mono(r):
    k = r.randint(2, 6); q = [r.randint(1, 5), signed(r, 1, 6), signed(r, 1, 6)]; i = r.choice([1, 2]); return ask(f"{nb(f'({poly([k * x for x in q] + [0])})')} ÷ {nb(f'({k}x)')} = {nb(poly(q, blank=i))}. What goes in the blank?", s(q[i]), f"{s(k * q[i])} ÷ {k}", wrong={s(k * q[i]): "Did not divide this term", s(-q[i]): "Wrong sign", s(k * q[i] - k): "Subtracted instead of dividing"})


def _rsum(r, sub_, kind):
    a, c = signed(r, 1, 9), signed(r, 1, 9); p, q = r.sample([x for x in range(-6, 7) if x], 2); k = -1 if sub_ else 1; sg = "–" if sub_ else "+"
    if kind == "same":
        d = r.randint(1, 9); return ask(f"{nb(f'({poly([a, c])}) ÷ ({poly([1, p])})')} {sg} {nb(f'{poly([d, 0])} ÷ ({poly([1, p])})')} = {nb(f'(__x {chr(43) if c > 0 else chr(8211)} {abs(c)}) ÷ ({poly([1, p])})')}. What goes in the blank?", s(a + k * d), "The bottoms are the same, so join the tops", wrong={s(a - k * d): "Used the wrong operation", s(a * d): "Multiplied", s(-(a + k * d)): "Wrong sign"})
    m, n = a + k * c, a * q + k * c * p; i = r.randrange(2)
    if not m or not n:
        return _rsum(r, sub_, kind)
    return ask(f"{nb(f'{s(a)} ÷ ({poly([1, p])})')} {sg} {nb(f'{b(c)} ÷ ({poly([1, q])})')} = {nb(f'({poly([m, n], blank=i)}) ÷ (({poly([1, p])})({poly([1, q])}))')}. What goes in the blank?", s([m, n][i]), f"{s(a)}({poly([1, q])}) {sg} {b(c)}({poly([1, p])})", wrong={s([a - k * c, a * q - k * c * p][i]): "Used the wrong operation", s([a * c, a + k * c][i]) if [a * c, a + k * c][i] != [m, n][i] else s(p + q): "Did not multiply by the other bottom", s(-[m, n][i]): "Wrong sign"})


for p, sb, kd, nm, key in [("723966", 0, "same", "Add over the same bottom", "radd_same"), ("757201", 0, "lin", "Add over different bottoms", "radd"), ("7e7f4e", 1, "same", "Subtract over the same bottom", "rsub_same"), ("452d13", 1, "lin", "Subtract over different bottoms", "rsub")]:
    reg("HSA-APR.D.7", p, nm, key)(lambda r, sb=sb, kd=kd: _rsum(r, sb, kd))


def _rone(r, sub_):
    a, c, m = r.randint(2, 9), r.randint(1, 9), r.randint(2, 6); v = a * m - c if sub_ else a * m + c; x = r.choice("xny"); return ask(f"{nb(f'{a} ÷ {x} {chr(8211) if sub_ else chr(43)} {c} ÷ ({m}{x}) = __ ÷ ({m}{x})')}. What goes in the blank?", s(v), f"{a} ÷ {x} is {a * m} ÷ ({m}{x})", wrong={s(a - c if sub_ else a + c): "Did not make the bottoms the same", s(a * m + c if sub_ else a * m - c): "Used the wrong operation", a * m: "Left out the second part"})


reg("HSA-APR.D.7", "6b7a6d", "Add and make the bottoms the same", "radd_x")(lambda r: _rone(r, 0))
reg("HSA-APR.D.7", "d3f473", "Subtract and make the bottoms the same", "rsub_x")(lambda r: _rone(r, 1))


def _rmul(r, div, deg2):
    a, c, d = r.sample([x for x in range(-7, 8) if x], 3); f = lambda n: f"({poly([1, n])})"
    if deg2:
        top, bot = poly(pmul([1, a], [1, c])), poly(pmul([1, a], [1, d])); return ask(f"{nb(f'({top}) ÷ ({bot})')} = {nb(f'{f(c)} ÷ (x + __)')}. What goes in the blank?", s(d), f"{f(a)} cancels", wrong={s(a): "Kept the bracket that cancels", s(-d): "Wrong sign"}) if not div else ask(f"{nb(f'({poly(pmul([1, a], [1, c]))})')} ÷ {nb(f(d))} ÷ {nb(f(a))} = {nb(f'(x + __) ÷ {f(d)}')}. What goes in the blank?", s(c), f"{f(a)} cancels", wrong={s(a): "Kept the bracket that cancels", s(-c): "Wrong sign"})
    k, m = r.randint(2, 6), r.randint(2, 6); L = f"{nb(f'({k}{f(a)}) ÷ {f(c)}')}"; return ask(f"{L} {'÷' if div else '×'} {nb(f'({f(a)} ÷ ({m}{f(c)}))' if div else f'({m}{f(c)} ÷ {f(a)})')} simplifies to one number. What is it?", k * m, "The brackets cancel", wrong={k + m: "Added the numbers", s(F(k, m)): "Multiplied instead of turning the second one over" if div else "Divided instead of multiplying"})


for p, dv, d2, nm, key in [("60d4c0", 0, 0, "Multiply and cancel", "rmul"), ("7ea361", 0, 1, "Cancel a bracket", "rmul2"), ("f545b2", 1, 0, "Divide and cancel", "rdiv"), ("1c5b02", 1, 1, "Divide twice", "rdiv2")]:
    reg("HSA-APR.D.7", p, nm, key)(lambda r, dv=dv, d2=d2: _rmul(r, dv, d2))


@template("HSA-APR.D.7", "c3f93a", "What stays a rational expression")
def rclosed(r):
    a = r.randint(2, 9); good = [f"1 ÷ x + 1 ÷ (x + {a})", f"(x + {a}) ÷ x × {a}", f"1 ÷ x ÷ (x + {a})", f"x – {a} ÷ x"]; bad = [f"√x + 1 ÷ x", f"{up(a, 'x')} ÷ x", f"|x| × 1 ÷ √x"]; k = r.choice([1, 2]); return which(r, "Which are one polynomial over another?", r.sample(good, k), r.sample(bad, 3 - k), "Adding, subtracting, multiplying and dividing keeps that form", "Those have a root or a power of x")


# ---- Rational and radical equations
def _rad(r, n):
    t = r.randint(2, 9) if n == 2 else signed(r, 1, 5); a, c = r.choice([1, 1, 2, 3]), signed(r, 1, 9); x = F(t ** n - c, a)
    if x.denominator > 1:
        return _rad(r, n)
    R = f"√({poly([a, c])})" if n == 2 else up(f"({poly([a, c])})", "1/3"); k = r.choice([0, r.randint(1, 6)]); return ask(f"Solve {nb(f'{R}' + (f' + {k}' if k else '') + f' = {s(t + k)}')}", s(x), f"{poly([a, c])} = {s(t ** n)}", accept=[f"x = {s(x)}"], wrong={s(F(t - c, a)): "Did not undo the root", s(F(t ** n + c, a)): "Wrong sign", s(F((t + k) ** n - c, a)): f"Did not take off the {k} first" if k else "Wrong power"})


reg("HSA-REI.A.2", "c5bb6f", "Solve with a square root", "rad2")(lambda r: _rad(r, 2))
reg("HSA-REI.A.2", "702b51", "Solve with a power of 1/3", "rad3")(lambda r: _rad(r, 3))


@template("HSA-REI.A.2", "4f1cf3", "Solve with a root on one side")
def rad_both(r):
    x = r.randint(2, 9); t = r.randint(1, 6); X = x; y = X - t if X > t else X + t; q = y * y - X; e = f"√(x {'+' if q > 0 else '–'} {abs(q)})" if q else "√x"; return ask(f"Solve {nb(f'{e} = {y}')}", X, f"x {'+' if q > 0 else '–'} {abs(q)} = {y * y}", accept=[f"x = {X}"], wrong={s(y - q): "Did not square", s(y * y + q): "Wrong sign"})


@template("HSA-REI.A.2", "50e80b", "Answers that do not work")
def extra(r):
    a = r.randint(2, 7); k = r.randint(1, 6); x1 = k + a; c = a * a - x1
    x2 = 2 * k + 1 - x1; return ask(f"Squaring {nb(f'√(x {chr(43) if c >= 0 else chr(8211)} {abs(c)}) = x – {k}')} gives x = {s(x1)} or x = {s(x2)}. Which one works?", s(x1), f"√{a * a} = {a}", wrong={s(x2): "The right side is negative there, and a root is not"}) if x2 < k and x1 != x2 else extra(r)


@template("HSA-REI.A.2", "ddd122", "Solve with x below")
def rat_eq(r):
    x = signed(r, 1, 9); k = r.randint(2, 9); c = signed(r, 1, 9)
    if x + c == 0:
        return rat_eq(r)
    n = k * (x + c); return ask(f"Solve {nb(f'{s(n)} ÷ ({poly([1, c])}) = {k}')}", s(x), f"{poly([1, c])} = {s(n)} ÷ {k}", accept=[f"x = {s(x)}"], wrong={s(x + c): "Stopped too soon", s(n * k - c): "Multiplied instead of dividing", s(x + 2 * c): "Wrong sign"})


@template("HSA-SSE.B.4", "d65da6", "Sum of a geometric series")
def geo_sum(r):
    a, k, n = r.randint(1, 9), r.choice([2, 3]), r.randint(4, 7); n = min(n, 6) if k == 3 else n; v = a * (k ** n - 1) // (k - 1); t = r.choice([f"You save ${a} in week 1 and {'twice' if k == 2 else 'three times'} as much each week as the week before. How many dollars in all after {n} weeks?", f"In hour 1, {a} people get a message. Each hour {'twice' if k == 2 else 'three times'} as many new people get it as the hour before. How many in all after {n} hours?"]); return ask(t, big(v), f"{a} × ({k}^{n} – 1)" + (" ÷ 2" if k == 3 else ""), wrong={big(a * k ** (n - 1)): "Gave only the last one", big(a * k ** n): "Raised to the power but did not add", big(a * n * k): "Multiplied everything"})


# ---- Functions of functions, and inverses
@template("HSF-BF.A.1.c", "ed2a3c", "A function inside a function")
def compose(r):
    a, c, e = r.randint(2, 6), signed(r, 1, 9), signed(r, 1, 6); x = signed(r, 1, 4); f = lambda t: a * t + c; g = lambda t: t * t + e; o = r.random() < .5; v = f(g(x)) if o else g(f(x)); return ask(f"{nb(f'f(x) = {lin(a, chr(120), c)}')} and {nb(f'g(x) = {poly([1, 0, e])}')}. What is {nb(f'f(g({s(x)}))' if o else f'g(f({s(x)}))')}?", s(v), f"{'g' if o else 'f'} first: {s(g(x) if o else f(x))}", wrong={s(g(f(x)) if o else f(g(x))): "Did them in the other order", s(f(x) * g(x)): "Multiplied them", s(g(x) if o else f(x)): "Stopped after the inside one"})


@template("HSF-BF.B.4.b", "ae63a8", "A function and its inverse")
def inv_comp(r):
    a, c, x = r.randint(2, 9), r.randint(1, 9), r.randint(2, 40); k = r.randrange(2); return ask(f"f and g undo each other. {nb(f'f(x) = {a}x + {c}')}. What is {nb(f'g(f({x}))' if k else f'f(g({x}))')}?", x, "One undoes the other", wrong={a * x + c: "Gave only f", a * (a * x + c) + c: "Used f twice", s(F(x - c, a)): "Gave only g"})


@template("HSF-BF.B.4.b", "603a80", "Which pair undo each other")
def inv_pair(r):
    a, c = r.randint(2, 9), r.randint(1, 9); return pick(r, f"{nb(f'f(x) = {a}x – {c}')}. For which g is f(g(x)) = x?", f"(x + {c}) ÷ {a}", {f"x ÷ {a} + {c}": "Undid the steps in the wrong order", f"(x – {c}) ÷ {a}": "Wrong sign", f"{a}x + {c}": "Changed only the sign"})


@template("HSF-BF.B.4.c", "82e678", "The inverse from a table")
def inv_table(r):
    xs = sorted(r.sample(range(0, 12), 4)); ys = r.sample(range(0, 20), 4)
    while not any(y in xs and y != x and ys[xs.index(y)] != x for x, y in zip(xs, ys)):
        ys = r.sample(range(0, 20), 4)
    i = r.choice([k for k in range(4) if ys[k] in xs and ys[k] != xs[k] and ys[xs.index(ys[k])] != xs[k]]); return ask(f"g is the inverse of f. What is g({ys[i]})?", xs[i], f"f({xs[i]}) = {ys[i]}", wrong={ys[xs.index(ys[i])]: "Read f, not its inverse", ys[i]: "Gave the input"}, figure=table(("x", "f(x)"), *zip(xs, ys)))


@template("HSF-BF.B.4.d", "e46c60", "Cut a function down so it can be undone")
def inv_dom(r):
    h, k = r.randint(1, 8), r.randint(1, 9); e = nb(up(f"(x – {h})", 2) + f" + {k}")
    if r.random() < .5:
        return ask(f"{nb('f(x) =')} {e} has an inverse if you use only {nb(f'x {GE} __')}. What is the least number that works?", h, "It turns round there", wrong={k: "Gave the least value of f", 0: "Forgot that it is moved", -h: "Wrong sign"})
    x = h + r.randint(2, 9); return ask(f"{nb('f(x) =')} {e}, only for {nb(f'x {GE} {h}')}. For what x is f(x) equal to {(x - h) ** 2 + k}?", x, f"√{(x - h) ** 2} = {x - h}", wrong={2 * h - x: "That x is not allowed", x - h: f"Did not add the {h}", (x - h) ** 2 + h: "Did not take the square root"})


# ---- Graphs of polynomials and fractions
@template("HSF-IF.C.7.c", "144e67", "Where a polynomial crosses the x-axis")
def poly_zero(r):
    z = r.sample([x for x in range(-6, 7) if x], 3); e = "".join(f"({poly([1, -x])})" for x in z); k = r.random()
    if k < .6:
        g = r.random() < .5; return ask(f"What is the {'greatest' if g else 'least'} x where {nb('y = ' + e)} crosses the x-axis?", s(max(z) if g else min(z)), "Make each bracket 0", wrong={s(-min(z) if g else -max(z)): "Wrong sign", s(min(z) if g else max(z)): "Mixed up greatest and least"})
    return ask(f"Where does {nb('y = ' + e)} cross the y-axis? Write y = __", s(-z[0] * z[1] * z[2]), "Put 0 in for x", accept=[f"y = {s(-z[0] * z[1] * z[2])}"], wrong={s(z[0] * z[1] * z[2]): "Wrong sign", s(sum(z)): "Added instead of multiplying"})


def _asym(r, kind):
    h, k, a = signed(r, 1, 9), signed(r, 1, 9), r.randint(2, 9); up_ = r.random() < .5; H = f"(x {'–' if h > 0 else '+'} {abs(h)})"; K = f"{'+' if k > 0 else '–'} {abs(k)}"
    if kind == "exp":
        return ask(f"The graph of {nb(f'y = {a} × {up(2, chr(120))} {K}')} gets closer and closer to the line y = __. What goes in the blank?", s(k), f"{a} × 2^x gets close to 0", wrong={0: "Left out the number added", s(-k): "Wrong sign", a: "Gave the number in front"})
    e = f"y = {1 if kind == 'recip' else a} ÷ {H} {K}"; return ask(f"The graph of {nb(e)} never touches the line {'y' if up_ else 'x'} = __. What goes in the blank?", s(k if up_ else h), "The fraction is never 0" if up_ else "You cannot divide by 0", wrong={s(h if up_ else k): "Mixed up the two lines", s(-k if up_ else -h): "Wrong sign", 0: "Forgot that the graph is moved"})


for k, p, nm in [("exp", "753a49", "an exponential graph"), ("recip", "c0acac", "a reciprocal graph")]:
    reg("HSF-IF.C.7.d", p, f"Lines that {nm} gets close to", f"asym_{k}")(lambda r, k=k: _asym(r, k))


def _ratg(r, inv):
    z, v = r.sample([x for x in range(-8, 9) if x], 2); a = r.randint(2, 6); q = r.randrange(3)
    if inv:
        k = r.randint(2, 6); h = v; A = k * r.choice([1, 2, 3]); x0 = F(A, k) + h; return ask(f"Where does {nb(f'y = {A} ÷ ({poly([1, -h])}) – {k}')} cross the x-axis? Write x = __", s(x0), f"{A} ÷ ({poly([1, -h])}) = {k}", accept=[f"x = {s(x0)}"], wrong={s(h): "Gave the x where it is not defined", s(F(A, k) - h): "Wrong sign", s(F(A, k)): f"Left out the {abs(h)}"}) if q else _asym(r, "inv")
    e = nb(f"y = {a}({poly([1, -z])}) ÷ ({poly([1, -v])})"); Q = [("Where does it cross the x-axis? Write x = __", z, "The top is 0"), ("For what x is there no point?", v, "The bottom is 0"), ("What number does y get close to when x is very large?", a, "The brackets are nearly the same")][q]; return ask(f"{e}. {Q[0]}", s(Q[1]), Q[2], accept=[f"x = {s(Q[1])}"] if q == 0 else [], wrong={s([v, z, 0][q]): "Mixed up the top and the bottom" if q < 2 else "Thought it goes to 0", s(-Q[1]): "Wrong sign"})


reg("HSF-IF.C.7.d", "4b68b7", "Zeros and gaps of an inverse graph", "asym_inv")(lambda r: _ratg(r, True))
reg("HSF-IF.C.7.d", "77594c", "Zeros and gaps of a fraction", "asym_rat")(lambda r: _ratg(r, False))


# ---- Logarithms
def log(base, x):
    return f"log{sub(base)} {x}" if base != 10 else f"log {x}"


@template("HSF-LE.A.4", "f7d07f", "Solve for an exponent")
def exp_solve(r):
    k = r.randrange(3); a = r.randint(2, 9); n = r.randint(2, 6)
    if k == 0:
        return ask(f"Solve {nb(f'{a} × {up(2, chr(120))} = {a * 2 ** n}')}", n, f"2^x = {2 ** n}", accept=[f"x = {n}"], wrong={s(F(a * 2 ** n, 2 * a)): "Divided by 2 instead of finding the power", 2 ** n: "Stopped too soon"})
    if k == 1:
        m = r.choice([2, 3, 4]); return ask(f"Solve {nb(f'{a} × {up(10, str(m) + chr(120))} = {big(a * 10 ** (m * (n - 1)))}')}", n - 1, f"{m}x = {m * (n - 1)}", accept=[f"x = {n - 1}"], wrong={m * (n - 1): f"Did not divide by {m}", a: "Gave the number in front"})
    c = r.choice([2, 3, 4, 5]); return pick(r, f"Solve {nb(f'{up(chr(101), str(c) + chr(120))} = {a}')}", f"x = (ln {a}) ÷ {c}", {f"x = ln({a} ÷ {c})": "Divided before taking the log", f"x = {c} × ln {a}": "Multiplied instead of dividing", f"x = {a} ÷ {c}": "Left out the log"})


@template("HSF-LE.A.4", "f7d2c4", "Use a logarithm you are given")
def log_tech(r):
    b_, v = r.choice([(2, "0.301"), (3, "0.477"), (5, "0.699"), (7, "0.845")]); n = r.randint(1, 4); k = r.randrange(2); return ask(f"A calculator gives {nb(f'log {b_} = {v}')}. What is {nb(f'log {big(b_ * 10 ** n)}')}?", dec(D(v) + n), f"{v} + {n}", wrong={dec(D(v) * n): "Multiplied instead of adding", dec(D(v) * 10 ** n): "Multiplied the log", n: "Left out the first part"}) if k else ask(f"log 50 is between which whole number and the next? Write the smaller one." if n == 1 else f"{nb(f'log {big(b_ * 10 ** n)}')} is between two whole numbers next to each other. Write the smaller one.", 1 if n == 1 else n, "Count the powers of 10", wrong={(1 if n == 1 else n) + 1: "Gave the larger one", 5: "Counted the digits another way"})


@template("HSF-LE.A.4.2", "9bd1d0", "Between logs and powers")
def log_def(r):
    b_, n = r.choice([(2, 3), (2, 4), (2, 5), (2, 6), (3, 2), (3, 3), (3, 4), (5, 2), (5, 3), (10, 2), (10, 3), (4, 2), (4, 3), (6, 2), (7, 2)]); k = r.randrange(3); q, v, w = [(f"What is {nb(log(b_, b_ ** n))}?", n, {s(F(b_ ** n, b_)): "Divided instead of finding the power", b_ ** n: "Gave the number"}), (f"{nb(f'{log(b_, chr(120))} = {n}')}. What is x?", b_ ** n, {b_ * n: "Multiplied instead of using a power", n ** b_: "Swapped the base and the power"}), (f"{nb(f'log{sub(chr(120))} {b_ ** n} = {n}')}. What is x?", b_, {s(F(b_ ** n, n)): "Divided instead of taking a root", n: "Gave the power"})][k]; return ask(q, v, f"{b_}^{n} = {b_ ** n}", wrong=w)


def _logp(r):
    b_ = r.choice([2, 3, 5, 6, 10]); k = r.randrange(3); n = r.randint(2, 3)
    if k == 0:
        N = b_ ** n; c = r.choice([d for d in range(2, N) if N % d == 0] or [1]); return f"{log(b_, c)} + {log(b_, N // c)}", n, {"Added the numbers": s(c + N // c), "Gave the number, not the log": N}, f"log of {N}"
    if k == 1:
        c = r.randint(2, 9); return f"{log(b_, c * b_ ** n)} – {log(b_, c)}", n, {"Subtracted the numbers": c * b_ ** n - c, "Gave the number, not the log": b_ ** n}, f"log of {b_ ** n}"
    m = r.randint(2, 6); return f"{m} {log(b_, b_ ** n)}", m * n, {"Raised instead of multiplying": n ** m, "Added": m + n}, f"{m} × {n}"


@template("HSF-LE.A.4.3", "5365c0", "Rules for logs")
def log_rules(r):
    e, v, w, work = _logp(r); return ask(f"Work out {nb(e)}", v, work, wrong={x: k for k, x in w.items()})


@template("HSF-LE.A.4.3", "1dd0f2", "Estimate with rules for logs")
def log_est(r):
    A, B_ = r.sample([(2, D("0.3")), (3, D("0.48")), (5, D("0.7")), (7, D("0.85"))], 2); k = r.randrange(3); p, q = A[0], B_[0]; e, v, w = [(p * q, A[1] + B_[1], A[1] * B_[1]), (p * p, 2 * A[1], A[1] ** 2), (p ** 3, 3 * A[1], A[1] + 3)][k]; return ask(f"{nb(f'log {p} is about {dec(A[1])}')}" + (f" and {nb(f'log {q} is about {dec(B_[1])}')}" if k == 0 else "") + f". About what is {nb(f'log {e}')}?", dec(v), f"{p} × {q}" if k == 0 else f"{p}^{2 if k == 1 else 3}", wrong={dec(w): "Multiplied the logs" if k == 0 else "Used the power on the log", dec(A[1]): "Gave a log you were told"})


# ---- Radians and the unit circle
@template("HSF-TF.A.1", "88d0db", "Radians")
def radian(r):
    k = r.randrange(3)
    if k == 0:
        R, a = r.randint(2, 12), r.choice([F(1, 2), 1, F(3, 2), 2, F(5, 2), 3]); return ask(f"An angle at the center of a circle cuts an arc of {mixed(R * a)} cm. The radius is {R} cm. What is the angle in radians?", mixed(F(a)), f"{mixed(R * a)} ÷ {R}", wrong={mixed(R * R * a): "Multiplied instead of dividing", mixed(1 / F(a)): "Divided the wrong way round"})
    d = r.choice([30, 45, 60, 90, 120, 135, 150, 210, 225, 240, 270, 300, 315, 330]); f = F(d, 180)
    if k == 1:
        return ask(f"{nb(ang(f.numerator, f.denominator))} radians is how many degrees?", d, f"{frac(f)} of 180", accept=[f"{d}°"], wrong={2 * d: "Used 360 for π", 180 - d if d < 180 else d - 180: "Took it from 180"})
    return ask(f"{d}° is what fraction of π radians?", frac(f), f"{d}/180", accept=[mixed(f)], wrong={frac(f / 2): "Divided by 360", frac(1 / f): "Turned it over"})


XY = {0: ("1", "0"), 30: ("√3/2", "1/2"), 45: ("√2/2", "√2/2"), 60: ("1/2", "√3/2"), 90: ("0", "1")}


def _uc(d):
    """(cos, sin) of d degrees as text."""
    d %= 360; q = d // 90; a = d % 180; a = a if a <= 90 else 180 - a; c, sn = XY[a]; return (c if c == "0" or d < 90 or d > 270 else "–" + c), (sn if sn == "0" or d < 180 else "–" + sn)


NUM = {"0": F(0), "1": F(1), "1/2": F(1, 2)}


def _val(t):
    n = t.startswith("–"); v = NUM.get(t.lstrip("–")); return None if v is None else -v if n else v


def _trigv(r, fn):
    D_ = [x for x in range(0, 360, 15) if x % 30 == 0 or x % 45 == 0]
    while True:
        d = r.choice(D_); c, sn = _uc(d); C, S_ = _val(c), _val(sn); v = {"sin": S_, "cos": C, "sec": 1 / C if C else None, "csc": 1 / S_ if S_ else None}.get(fn)
        if fn in ("tan", "cot"):
            v = F(0) if (S_ if fn == "tan" else C) == 0 else (F(1) if (d // 90) % 2 == 0 else F(-1)) if d % 90 == 45 else None
        if v is not None:
            break
    f = F(d, 180) + r.choice([0, 0, 2, -2]); e = ang(f.numerator, f.denominator) if f else "0"; w = {s(-v): "Wrong sign"} | ({s(1 / v): "Turned it over"} if v and abs(v) != 1 else {}) | ({s(C if fn in ("sin", "csc") else S_): "Used the other coordinate"} if (C if fn in ("sin", "csc") else S_) is not None and fn in ("sin", "cos") else {1: "Took it as 1"})
    return ask(f"What is {nb(f'{fn}({e})')}?", s(v), {"sin": "The y of the point", "cos": "The x of the point", "tan": "y ÷ x", "cot": "x ÷ y", "sec": "1 ÷ x", "csc": "1 ÷ y"}[fn] + f" at {d}°", accept=[d_(v)], wrong=w)


for fn, p, nm in [("csc", "113e92", "cosecant"), ("cos", "d93073", "cosine"), ("cot", "0e5b87", "cotangent"), ("sec", "ef5397", "secant"), ("sin", "f9e00c", "sine"), ("tan", "303a8e", "tangent")]:
    reg("HSF-TF.A.2", p, f"Unit circle: {nm}", f"uc_{fn}")(lambda r, fn=fn: _trigv(r, fn))


@template("HSF-TF.A.2", "a9f25c", "Use a smaller angle")
def ref_angle(r):
    a = r.randint(10, 80); q = r.choice([1, 2, 3]); d = [0, 180 - a, 180 + a, 360 - a][q]; fn = r.choice(["sin", "cos", "tan"]); sg = {"sin": [0, 1, -1, -1], "cos": [0, -1, -1, 1], "tan": [0, -1, 1, -1]}[fn][q]; v = D(str(round({"sin": math.sin, "cos": math.cos, "tan": math.tan}[fn](math.radians(a)), 2))); x = lambda n: ("–" if n < 0 else "") + dec(abs(n))
    if r.random() < .4:
        return ask(f"{nb(f'{fn} {d}°')} is the same size as {nb(f'{fn} __°')}, with an angle less than 90°. What goes in the blank?", a, "How far it is from 180° or 360°", wrong={abs(d - 90): "Measured from 90°", d: "Copied the angle"})
    return ask(f"{nb(f'{fn} {a}° = {dec(v)}')}. What is {nb(f'{fn} {d}°')}?", x(sg * v), f"{d}° is in quadrant {q + 1}", wrong={x(-sg * v): "Wrong sign", dec(1 - v) if v < 1 else dec(v + 1): "Took it from 1"})


@template("HSF-TF.A.2", "e748e3", "Points on the unit circle")
def uc_point(r):
    a, c, e = r.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17)]); x, y = r.choice([1, -1]) * F(a, e), r.choice([1, -1]) * F(c, e); k = r.random() < .5; deg = math.degrees(math.atan2(float(y), float(x))) % 360; deg = max(20, min(340, round(deg))); return ask(f"What is {'sin' if k else 'cos'} x?", s(y if k else x), "The y of the point" if k else "The x of the point", wrong={s(x if k else y): "Mixed up x and y", s(-(y if k else x)): "Wrong sign"}, figure=pictures.unit_circle(deg, "x", "P") | {"note": f"P is ({s(x)}, {s(y)})"})


@template("HSF-TF.B.5", "85483a", "Numbers of a wave")
def wave(r):
    A, M = r.randint(2, 9), r.randint(3, 20); M = max(M, A + 1); k = r.randrange(3); q, v, w = [(f"A tide goes between {M - A} and {M + A} feet. Its height is {nb(f'__ × cos(t) + {M}')}. What goes in the blank?", A, {2 * A: "Used the whole distance from low to high", M: "Gave the middle"}), (f"A wheel goes between {M - A} and {M + A} m. Its height is {nb(f'{A} × sin(t) + __')}. What goes in the blank?", M, {M + A: "Gave the highest point", A: "Gave the distance from the middle"}), (f"What is the greatest value of {nb(f'{A} × sin(x) + {M}')}?", M + A, {A: "Left out the number added", M: "Left out the wave", A * M: "Multiplied"})][k]; return ask(q, v, f"Middle {M}, {A} either way", wrong=w)


@template("HSF-TF.B.5", "0cb332", "How long a wave takes")
def period(r):
    A, M, P = r.randint(2, 9), r.randint(12, 30), r.choice([4, 6, 8, 12, 20, 24]); h = r.choice([1, 2]); k = r.randrange(2)
    if k:
        return ask(f"The water at a dock is {nb(f'{A} × cos(2πt ÷ {P}) + {M}')} feet deep t hours after high tide. How many hours is it from one high tide to the next?", P, "One full turn", wrong={s(F(P, 2)): "Gave the time from high to low", 2 * P: "Doubled it", A: "Gave the height of the wave"})
    return ask(f"The water at a dock is {nb(f'{A} × cos(2πt ÷ {P}) + {M}')} feet deep t hours after high tide. How deep is it after {P // 2} hours?", M - A, "Half a turn: cos is –1", wrong={M + A: "Took cos as 1", M: "Took cos as 0"})


@template("HSF-TF.C.8", "b8b452", "From sine to cosine")
def pyth_id(r):
    a, c, e = r.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (7, 24, 25), (15, 8, 17)]); q = r.choice([1, 2]); fn = r.choice(["sin", "cos", "tan"]); sx = 1 if q == 1 else -1; S_, C = F(a, e), sx * F(c, e); gv, wt = ("sin", "cos") if fn == "sin" else ("cos", "sin") if fn == "cos" else ("sin", "tan"); V = {"sin": S_, "cos": C, "tan": S_ / C}; return ask(f"{nb(f'{gv} A = {s(V[gv])}')}, and A is between {'0° and 90°' if q == 1 else '90° and 180°'}. What is {wt} A?", s(V[wt]), "sin² + cos² = 1", wrong={s(-V[wt]): "Wrong sign", s(1 - abs(V[gv])): "Took it from 1 without squaring", s(1 / V[wt]): "Turned it over"})


# ---- Conics
def _con(r, kind):
    a, c = r.randint(2, 6), r.randint(2, 6); c = c + 1 if c == a else c; X, Y = up("x", 2), up("y", 2); return {"circle": r.choice([f"{X} + {Y} = {a * a}", f"{a}{X} + {a}{Y} = {a * c * c}"]), "ellipse": r.choice([f"{a}{X} + {c}{Y} = {a * c}", f"{X} ÷ {a * a} + {Y} ÷ {c * c} = 1"]), "parabola": r.choice([f"y = {a}{X} + {c}", f"x = {Y} – {c}"]), "hyperbola": r.choice([f"{a}{X} – {c}{Y} = {a * c}", f"{X} ÷ {a * a} – {Y} ÷ {c * c} = 1"])}[kind]


@template("HSG-GPE.A.3.1", "1e4929", "Which curve")
def conic(r):
    k = r.sample(["circle", "ellipse", "parabola", "hyperbola"], 3); k = ["ellipse", "parabola", "hyperbola"] if k[0] == "ellipse" else k; return pick(r, f"Which is {'an' if k[0] == 'ellipse' else 'a'} {k[0]}?", _con(r, k[0]), {_con(r, x): f"That is {'an' if x == 'ellipse' else 'a'} {x}" for x in k[1:]})


@template("HSG-GPE.A.3.1", "967536", "Find the center of a curve")
def conic_center(r):
    h, k, a, c = signed(r, 1, 5), signed(r, 1, 5), r.choice([1, 1, 2, 4]), r.choice([1, 2, 3, 9]); t = lambda q, v, m: f"{'' if m == 1 else m}{up(v, 2)}", lambda q, v, m: f" {'–' if q > 0 else '+'} {2 * m * abs(q)}{v}"; e = f"{t[0](h, 'x', a)} + {t[0](k, 'y', c)}{t[1](h, 'x', a)}{t[1](k, 'y', c)} = {s(36 - a * h * h - c * k * k)}"; return ask(f"What is the center of {nb(e) if len(e) < 60 else e}?", pt(h, k), "Complete the square for x and for y", wrong={pt(-h, -k): "Wrong signs", pt(k, h): "Swapped x and y", pt(2 * h, 2 * k): "Did not halve"})


# ---- Complex numbers
@template("HSN-CN.A.1", "19b14d", "Parts of a complex number")
def cn_parts(r):
    n, a = r.randint(2, 12), signed(r, 1, 9); k = r.randrange(3)
    if k == 0:
        return ask(f"{nb(f'√–{n * n} = __i')}. What goes in the blank?", n, f"√{n * n} × √–1", wrong={n * n: "Did not take the square root", -n: "Put the minus sign in front"})
    if k == 1:
        return ask(f"Write {nb(f'{s(a)} + √–{n * n}')} as a + bi. What is b?", n, f"√–{n * n} = {n}i", wrong={s(a): "Gave a", n * n: "Did not take the square root"})
    return ask(f"{s(a)} is the complex number {nb(f'{s(a)} + __i')}. What goes in the blank?", 0, "It has no i", wrong={1: "Put one i", s(a): "Copied the number"})


@template("HSN-CN.A.1", "1bbdaf", "Powers of i")
def cn_pow(r):
    n = r.randint(2, 40); n = n if n % 2 == 0 else n + 1; v = 1 if n % 4 == 0 else -1; a = r.choice([1, 1, 2, 3, 5]); return ask(f"What is {nb(('' if a == 1 else str(a)) + up('i', n))}?", s(a * v), f"i² = –1, and {n} ÷ 2 = {n // 2}", wrong={s(-a * v): "Wrong sign", s(a * n): "Multiplied by the power"})


def _cn(r, op):
    a, c, d, e = [signed(r, 1, 8) for _ in range(4)]; x, y = {"+": (a + d, c + e), "–": (a - d, c - e), "×": (a * d - c * e, a * e + c * d)}[op]; i = r.randrange(2); blank = nb(f"__ {'+' if y >= 0 else '–'} {abs(y)}i") if i == 0 else nb(f"{s(x)} + __i"); v = [x, y][i]
    w = {"+": [a - d, c - e], "–": [a + d, c + e], "×": [a * d + c * e, a * e - c * d]}[op][i]; return ask(f"{nb(f'({cplx(a, c)}) {op} ({cplx(d, e)})')} = {blank}. What goes in the blank?", s(v), {"+": "Join the numbers, and join the i terms", "–": "Take away both parts", "×": "Multiply every part, with i² = –1"}[op], wrong={s(w): {"+": "Subtracted", "–": "Added", "×": "Took i² as 1" if i == 0 else "Wrong sign"}[op], s(-v): "Wrong sign", **({s([a * d, c * e][i]): "Multiplied only the matching parts"} if op == "×" else {})})


for op, p, nm, key in [("+", "208415", "Add complex numbers", "cn_add"), ("×", "3e099c", "Multiply complex numbers", "cn_mul"), ("–", "9bb30e", "Subtract complex numbers", "cn_sub")]:
    reg("HSN-CN.A.2", p, nm, key)(lambda r, op=op: _cn(r, op))
template("HSN-CN.C.7", "d822a3", "Quadratics with complex solutions")(with_i)


@template("HSN-CN.C.8", "53b506", "Factor with i")
def cn_fac(r):
    n, k = r.randint(2, 12), r.choice([1, 1, 2, 3]); return ask(f"{nb(f'{term(k * k, chr(120), 2)} + {n * n} = ({poly([k, 0])} + __i)({poly([k, 0])} – {n}i)')}. What goes in the blank?", n, f"–({n}i)² = {n * n}", wrong={n * n: "Did not take the square root", -n: "Used the same sign twice"}) if r.random() < .6 else ask(f"Work out {nb(f'({n} + {k}i)({n} – {k}i)')}", n * n + k * k, f"{n * n} + {k * k}", wrong={n * n - k * k: "Took i² as 1", n * n: "Left out the i terms"})


@template("HSN-CN.C.9", "b4c010", "How many zeros")
def fta(r):
    n = r.randint(3, 8); a = signed(r, 2, 9); e = poly([r.randint(1, 5)] + [0] * (n - 2) + [a, signed(r, 1, 9)]); k = r.randrange(2)
    if k:
        re_ = r.choice([x for x in range(n % 2, n + 1, 2)]); return ask(f"A polynomial of degree {n} with real coefficients has {re_} real zeros, counting repeats. How many of its zeros are not real?", n - re_, f"{n} zeros in all", wrong={n: "Gave all the zeros", re_: "Gave the real ones"} if n - re_ != re_ else {n: "Gave all the zeros"})
    return ask(f"How many complex zeros does {nb(e)} have, counting repeats?", n, "As many as its highest power", wrong={n - 1: "One too few", 3: "Counted the terms", 2: "Took it as a quadratic"})
