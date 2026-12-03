"""What the high school templates share. Not loaded as templates itself."""
import math
from decimal import Decimal as D
from fractions import Fraction as F

import pictures
from templates import *
from templates import nb
from templates.grade4 import an, which
from templates.grade6 import big, equations, listed, ordered, pick_letters, pt, up
from templates.grade7 import b, cash, d_, lin, s, signed

dec, frac, mixed = lib.dec, lib.frac, lib.mixed
LE, GE, LT, GT = "&le;", "&ge;", "&lt;", "&gt;"
OPP = {LE: GE, GE: LE, LT: GT, GT: LT}


def reg(standard, parts, name, key):
    """Register a function under its own key, so that one function can serve several parts."""
    def wrap(fn):
        def run(r):
            return fn(r)
        run.__name__ = key
        template(standard, parts, name)(run)
        return fn
    return wrap


def term(a, v, k):
    """a times v to the power k, without its sign."""
    a = abs(F(a)); p = "" if k == 0 else v if k == 1 else up(v, k)
    return (mixed(a) if a != 1 or k == 0 else "") + p


def poly(c, v="x", blank=None):
    """A polynomial from its coefficients, highest power first. `blank` hides one of them."""
    n, out = len(c) - 1, ""
    for i, a in enumerate(c):
        if i == blank:
            out += (" + " if out else "") + "__" + ("" if n == i else v if n - i == 1 else up(v, n - i))
        elif a:
            out += (f" {'+' if a > 0 else '–'} " if out else "–" if a < 0 else "") + term(a, v, n - i)
    return out or "0"


def pmul(p, q):
    out = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, c in enumerate(q):
            out[i + j] += a * c
    return out


def padd(p, q, k=1):
    n = max(len(p), len(q)); p, q = [0] * (n - len(p)) + list(p), [0] * (n - len(q)) + list(q); return [a + k * c for a, c in zip(p, q)]


def ev(c, x):
    v = 0
    for a in c:
        v = v * x + a
    return v


def pick(r, stem, right, others, work="", figure=None):
    """`choose`, without any wrong option that happens to be the same as the right one."""
    o = {}
    for k, why in others.items():
        if str(k) != str(right) and str(k) not in map(str, o):
            o[k] = why
    assert len(o) > 1, (stem, right, others)
    return choose(r, stem, right, dict(list(o.items())[:3]), work, figure)


def graph(curves, x=(-5, 5), y=(-5, 5), **kw):
    return {"kind": "graph", "x": list(x), "y": list(y), "curves": curves, **kw}


def table(*rows):
    return {"kind": "table", "rows": [list(x) for x in rows]}


def fill(text, v, work="", wrong=None, accept=(), figure=None):
    """Write the missing number."""
    return ask(f"Write the missing number. {nb(text) if len(text) < 60 else text}", v, work, accept=accept, wrong=wrong, figure=figure)
