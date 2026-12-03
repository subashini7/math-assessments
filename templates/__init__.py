"""Question templates: code that writes a question, its answer and its likely mistakes.

Each template is a function taking a random.Random and returning `ask(...)` or
`choose(...)`, registered for one standard and the learning components a right answer
shows. Numbers are drawn, the answer is worked out, and so is each wrong answer that
comes from a known mistake, with the mistake named.

`make` refuses a question its own answer key would not mark right, whose text does not
fit the box, or whose picture cannot be drawn. test_templates.py tries every template
hundreds of times.
"""
import html
import importlib
import io
import random
import re
from pathlib import Path

import mark
import prereq
import sheetlib as lib

TEMPLATES = []
NBSP = "\xa0"
MAX_HEIGHT = 73                     # of a question's text, in points


def template(standard, parts, name):
    """Register a template. `parts` are the first six characters of component ids."""
    def register(fn):
        have = prereq.sheet_components(standard)
        ids = []
        for p in parts.split():
            hit = [c for c in have if c.startswith(p)]
            assert len(hit) == 1, f"{standard} has no askable component {p}"
            ids += hit
        key = f"{standard}:{fn.__name__}"
        assert key not in {t["key"] for t in TEMPLATES}, key
        TEMPLATES.append({"key": key, "standard": standard, "parts": ids, "name": name, "fn": fn})
        return fn
    return register


def nb(s):
    """Keep a sum or an option on one line."""
    return str(s).replace(" ", NBSP)


def ask(text, answer, work, accept=(), wrong=None, figure=None, unit=None, need_unit=False):
    """A question. `wrong` is {wrong answer: what went wrong}; one equal to the answer is
    dropped, since some numbers hide a mistake."""
    return {"text": text, "answer": str(answer), "accept": [str(answer)] + [str(a) for a in accept],
            "working": work, "wrong": {str(k): v for k, v in (wrong or {}).items()},
            "figure": figure, "unit": unit, "unit_required": need_unit}


def choose(r, stem, right, others, work, figure=None):
    """A lettered choice. `others` is {option: what choosing it suggests}, or a list."""
    others = others if isinstance(others, dict) else {o: "" for o in others}
    options = [right, *others]
    assert len(set(map(str, options))) == len(options), options
    r.shuffle(options)
    letters = "ABCD"[:len(options)]
    for gap in (NBSP * 3 + " ", " "):               # a wide gap between choices, where there is room
        text = f"{stem} " + gap.join(nb(f"{a}: {o}") for a, o in zip(letters, options))
        if text_height({"text": text, "figure": figure}) <= MAX_HEIGHT:
            break
    letter = letters[options.index(right)]
    return ask(text, letter, f"{letter}: {right}. {work}".strip(),
               wrong={a: others[o] for a, o in zip(letters, options) if o != right and others[o]}, figure=figure)


def forms(*equations):
    """An equation and the other ways of writing it that are just as good."""
    out = []
    for e in equations:
        left, right = e.split(" = ")
        out += [f"{left} = {right}", f"{right} = {left}"]
    return list(dict.fromkeys(out))


def text_height(q):
    bw = (lib.W - 2 * lib.M - 10) / 2
    return lib.Paragraph(q["text"], lib.qstyle).wrap(bw - 44 - (lib.FIG_W + 6 if q["figure"] else 0), 999)[1]


def make(t, rng):
    """One checked question from template t."""
    q = t["fn"](rng)
    q["plain"] = html.unescape(re.sub(r"<sub>(.*?)</sub>", r"_\1", re.sub(r"<super>(.*?)</super>", r"^\1", q["text"])))
    q.update(template=t["key"], standard=t["standard"], parts=t["parts"], name=t["name"])
    spec = {**q, "common_wrong_answers": {}}
    for a in q["accept"]:
        with_unit = a if not q["unit_required"] or mark.parse(a)[1] else f"{a} {q['unit']}"
        assert mark.judge(spec, with_unit)[0], f"{t['key']}: {a!r} would be marked wrong in {q['text']!r}"
    q["wrong"] = {w: why for w, why in q["wrong"].items()
                  if not any(mark.same(w, a, units=False) for a in q["accept"])}
    assert text_height(q) <= MAX_HEIGHT, f"{t['key']}: too long for the box: {q['text']!r}"
    assert not re.search(r"\d\.\d{13}|\bNone\b|\bnan\b", q["text"] + q["answer"]), (t["key"], q["text"], q["answer"])
    if q["figure"]:
        lib.draw_figure(lib.canvas.Canvas(io.BytesIO()), q["figure"], 0, 0, lib.FIG_W, lib.FIG_H)
    return q


def for_standard(code, parts_map):
    """Templates for a standard, or for its lettered parts when it is a parent."""
    codes = {code, *parts_map.get(code, [])}
    return [t for t in TEMPLATES if t["standard"] in codes]


def load():
    for f in sorted(Path(__file__).parent.glob("grade*.py")):
        importlib.import_module(f"templates.{f.stem}")
    return TEMPLATES


# ---- Small things the grades share
KIDS = ["Ana", "Ben", "Cara", "Dev", "Ella", "Finn", "Gia", "Hugo", "Iris", "Jack", "Kim", "Leo",
        "Maya", "Noah", "Omar", "Priya", "Rosa", "Sam", "Tara", "Zoe"]
THINGS = ["apples", "books", "shells", "stickers", "marbles", "crayons", "cards", "beads", "stamps", "buttons"]
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen " \
       "sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def words(n):
    """A whole number up to 999,999 in words."""
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + (f"-{ONES[n % 10]}" if n % 10 else "")
    if n < 1000:
        return f"{ONES[n // 100]} hundred" + (f" {words(n % 100)}" if n % 100 else "")
    return f"{words(n // 1000)} thousand" + (f" {words(n % 1000)}" if n % 1000 else "")


def no_carry(a, b):
    """Adding each column and forgetting to carry."""
    out, place = 0, 1
    while a or b:
        out += (a % 10 + b % 10) % 10 * place
        a, b, place = a // 10, b // 10, place * 10
    return out


def small_from_large(a, b):
    """Taking the smaller digit from the larger in every column instead of regrouping."""
    out, place = 0, 1
    while a or b:
        out += abs(a % 10 - b % 10) * place
        a, b, place = a // 10, b // 10, place * 10
    return out


def add_wrong(a, b):
    return {no_carry(a, b): "Added each column but did not carry", abs(a - b): "Subtracted instead of adding"}


def sub_wrong(a, b):
    return {small_from_large(a, b): "Took the smaller digit from the larger in each column instead of regrouping",
            a + b: "Added instead of subtracting"}
