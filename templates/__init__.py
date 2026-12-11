"""Question templates: code that writes a question, its answer and its likely mistakes.

Each template is a function taking a random.Random and returning `ask(...)` or
`choose(...)`, registered for one standard and the learning components a right answer
shows. Numbers are drawn, the answer is worked out, and so is each wrong answer that
comes from a known mistake, with the mistake named.

`make` refuses a question its own answer key would not mark right, whose text does not
fit the box, or whose picture cannot be drawn. test_templates.py tries every template
hundreds of times.
"""
import functools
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


_KEYS = set()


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
        assert key not in _KEYS, key
        _KEYS.add(key)
        TEMPLATES.append({"key": key, "standard": standard, "parts": ids, "name": name, "fn": fn})
        return fn
    return register


def nb(s):
    """Keep a sum or an option on one line."""
    return str(s).replace(" ", NBSP)


SINGULAR = {"feet": "foot", "inches": "inch", "tens": "ten", "hundreds": "hundred", "ones": "one"}


def qty(n, word):
    """"1 ten", "3 tens": a count with its noun, singular for 1."""
    return f"{n} {SINGULAR.get(word, word[:-1] if word.endswith('s') else word) if n == 1 else word}"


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


def true_false(statement, true, work, believed):
    """'Is this true or false? <statement>'. `believed` is why a child would give
    the other answer."""
    return ask(f"Is this true or false? {nb(statement)}", "true" if true else "false", work,
               accept=["T" if true else "F"], wrong={"false" if true else "true": believed})


def forms(*equations):
    """An equation and the other ways of writing it that are just as good."""
    out = []
    for e in equations:
        left, right = e.split(" = ")
        out += [f"{left} = {right}", f"{right} = {left}"]
    return list(dict.fromkeys(out))


def column(q):
    """How wide the question's text can be, beside its picture if it has one."""
    bw = (lib.W - 2 * lib.SIDE - 10) / 2
    return bw - 44 - (lib.FIG_W + 6 if q["figure"] else 0)


def text_height(q):
    return lib.Paragraph(q["text"], lib.qstyle).wrap(column(q), 999)[1]


def unmarked(text):
    """Text without its tags and entities, for measuring and comparing."""
    return html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br/>", " ", text)))


def wording(text):
    """What a question says, however its lines are broken."""
    return " ".join(text.replace("<br/>", " ").replace(NBSP, " ").split())


def printed_lines(q):
    """The lines as they will be printed."""
    p = lib.Paragraph(q["text"], lib.qstyle)
    p.wrap(column(q), 999)
    return [" ".join(l[1]) if isinstance(l, tuple) else "".join(getattr(w, "text", "") for w in l.words)
            for l in p.blPara.lines]


def chopped(q):
    """The first line that ends inside a word, a number or anything else kept together.
    ReportLab does that to whatever is wider than the column."""
    ends, n = set(), 0
    for word in unmarked(q["text"]).split(" "):
        n += len(word)
        ends.add(n)
    n = 0
    for line in printed_lines(q):
        n += len(line.replace(" ", ""))
        if n not in ends:
            return line
    return None


def stray_choice(q):
    """The line where choice A follows the question while other choices are on later lines."""
    lines = printed_lines(q)
    for k, line in enumerate(lines):
        if re.search(rf"\S[ {NBSP}]+[AP]:{NBSP}", line) and any(re.search(rf"(?:^|[ {NBSP}])[BCDQR]:{NBSP}", l) for l in lines[k + 1:]):
            return line
    return None


LABEL = r"(?:[A-D]|[P-R]):"
UNITS = "mm|cm|km|m|in|ft|mL|L|g|kg|ten"
STARTS = re.compile(r"[+×÷=<>≤≥±]|–$")                    # a word that carries a sum on
ENDS = re.compile(r"(?:[+×÷=<>≤≥±]|(?:^|[^(])–|\b(?:sin|cos|tan|log))$")     # a word that needs another after it
MATHS = re.compile(r"(?!.*(?!sin|cos|tan|log)[A-Za-z]{3}).*[^:]$")


def _fits(piece, q):
    return _one_line(piece, bool(q["figure"]))


@functools.lru_cache(maxsize=100_000)
def _one_line(piece, beside_picture):
    if len(piece) < 12 or piece.count("<") != 2 * piece.count("</"):      # short, or part of a tag
        return True
    return len(printed_lines({"text": piece, "figure": beside_picture})) == 1


def _break_sum(words, q):
    """A sum on one line if it fits. If not, broken at the equals sign, or else before the
    last plus, minus, times or divide that is not inside brackets."""
    whole = NBSP.join(words)
    if len(words) == 1 or _fits(whole, q):
        return whole
    depth, at = 0, []
    for i, w in enumerate(words):
        w = unmarked(w)
        if i and depth == 0 and STARTS.match(w):
            at.append((w[0] in "=<>≤≥", i))
        depth += w.count("(") - w.count(")")
    if not at:
        return " ".join(words)
    i = max(at)[1]
    return _break_sum(words[:i], q) + " " + _break_sum([NBSP.join(words[i:i + 2]), *words[i + 2:]], q)


def _keep_sums_whole(q):
    """Keep each point together, and each sum as far as it fits on a line."""
    text = re.sub(r"\((–?[\w./]+), (–?[\w./]+)\)", rf"(\1,{NBSP}\2)", q["text"])
    words, out, i = text.split(" "), [], 0
    plain = [unmarked(w).replace(NBSP, "") for w in words]
    while i < len(words):
        j = i
        while (j + 1 < len(words) and MATHS.match(plain[j]) and MATHS.match(plain[j + 1])
               and (ENDS.search(plain[j]) or STARTS.match(plain[j + 1]))):
            j += 1
        out.append(_break_sum(words[i:j + 1], q))
        i = j + 1
    return " ".join(out)


def _loosen(word, q):
    """Without the gap after it, if that is all that does not fit, or else with ordinary spaces."""
    for w in (word, word.rstrip(NBSP)):
        if _fits(w, q):
            return w
    return re.sub(rf"(?<!\b[A-DP-R]:){NBSP}", " ", w)


def lay_out(q):
    """Choose where the lines of a question break. Every template's text comes through here."""
    # A list of choices may break between them.
    text = re.sub(rf"{NBSP}({NBSP}*)(?={LABEL})", r"\1 ", q["text"])
    # A choice's letter, a mixed number and a number with its unit are never parted.
    text = re.sub(rf"(?<!\S)({LABEL}) ", rf"\1{NBSP}", text)
    text = re.sub(r"(\d) (?=\d+/\d)", rf"\1{NBSP}", text)
    text = re.sub(rf"(\d|\b[a-z]) (?=(?:{UNITS})(?![A-Za-z]))", rf"\1{NBSP}", text)
    # Anything kept together that is wider than the column has to break at its spaces,
    # or it is chopped in the middle of a word. A choice's letter stays with it.
    text = " ".join(_loosen(w, q) for w in text.split(" "))
    q = {**q, "text": text}
    tries = [_keep_sums_whole(q), text]
    # A wide gap between choices, where there is room.
    tries = [re.sub(rf"[ {NBSP}]+(?=[B-DQR]:{NBSP})", NBSP * 3 + " ", t) for t in tries] + tries
    # Unless it all fits on one line, the choices start on a line of their own.
    first = re.compile(rf"[ {NBSP}]+(?=[AP]:)")
    for t in list(tries):
        lines = printed_lines({**q, "text": t})
        at = next((k for k, l in enumerate(lines) if re.search(r"(?:^|\s)[AP]:", l)), None)
        if at is not None and len(lines) > 1 and not re.match(r"\s*[AP]:", lines[at]) \
                and re.search(r"(?:^|\s)[BQ]:", " ".join(lines)):
            tries.insert(tries.index(t), first.sub("<br/>", t, count=1))
    return next((t for t in tries if text_height({**q, "text": t}) <= MAX_HEIGHT and not chopped({**q, "text": t})), text)


def make(t, rng):
    """One checked question from template t."""
    q = t["fn"](rng)
    q["text"] = lay_out(q)
    q["plain"] = html.unescape(re.sub(r"<sub>(.*?)</sub>", r"_\1", re.sub(r"<super>(.*?)</super>", r"^\1", q["text"].replace("<br/>", " "))))
    q.update(template=t["key"], standard=t["standard"], parts=t["parts"], name=t["name"])
    spec = {**q, "common_wrong_answers": {}}
    for a in q["accept"]:
        with_unit = a if not q["unit_required"] or mark.parse(a)[1] else f"{a} {q['unit']}"
        assert mark.judge(spec, with_unit)[0], f"{t['key']}: {a!r} would be marked wrong in {q['text']!r}"
    q["wrong"] = {w: why for w, why in q["wrong"].items()
                  if not any(mark.same(w, a, units=False) for a in q["accept"])}
    assert text_height(q) <= MAX_HEIGHT, f"{t['key']}: too long for the box: {q['text']!r}"
    assert not chopped(q), f"{t['key']}: a line ends inside a word: {chopped(q)!r}"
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
# The pronoun each story name takes, for a second sentence about the same child
HE = {k: "he" for k in ("Ben", "Dev", "Finn", "Hugo", "Jack", "Leo", "Noah", "Omar", "Sam")}
HE.update({k: "she" for k in KIDS if k not in HE})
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
