import json, re, sys
from decimal import Decimal
from fractions import Fraction
# Units the child might write. Longest patterns first, so "cm3" is not read as
# "cm": a volume answer given in cm is a real mistake, not a missing unit, and
# the two have to be told apart. Matched against the answer with spaces removed.
UNITS = [
    (r"(cm3|cm\^?3|cm³|cubiccm|cubiccentimet(er|re)s?)", "cm³"),
    (r"(m3|m\^?3|m³|cubicm|cubicmet(er|re)s?)", "m³"),
    (r"(cm2|cm\^?2|cm²|sqcm|squarecm|squarecentimet(er|re)s?)", "cm²"),
    (r"(m2|m\^?2|m²|sqm|squarem|squaremet(er|re)s?)", "m²"),
    (r"(in3|in\^?3|in³|cubicin(ch(es)?)?)", "in³"),
    (r"(in2|in\^?2|in²|sqin(ch(es)?)?|squarein(ch(es)?)?)", "in²"),
    (r"(ft2|ft\^?2|ft²|sqft|square(ft|feet|foot))", "ft²"),
    (r"(feet|foot|ft)", "ft"),
    (r"(inch(es)?|in|[\"”″])", "in"),
    (r"(pages?)", "pages"),
    (r"(centimet(er|re)s?|cm)", "cm"),
    (r"(kilomet(er|re)s?|km)", "km"),
    (r"(millilit(er|re)s?|ml)", "ml"),
    (r"(kilograms?|kg)", "kg"),
    (r"(grams?|g)\b", "g"),
    (r"(miles?|mi)", "miles"),
    (r"(met(er|re)s?|m)\b", "m"),
    (r"(minutes?|mins?)", "min"),
    (r"(hours?|hrs?)", "hr"),
    (r"(cups?)", "cups"),
    (r"(lit(er|re)s?|l)\b", "liters"),
    (r"(quarts?|qt)", "quarts"),
    (r"(lit(er|re)s?)\b", "liters"),
    (r"y(ea)?rs?", "years"),
]
# Spelling variants a spec may use for the same unit.
UNIT_ALIASES = {"mile": "miles", "cup": "cups", "cm3": "cm³", "m2": "m²", "cm2": "cm²", "in3": "in³", "in2": "in²", "ft2": "ft²", "page": "pages",
                # A spec may name a unit in the singular or abbreviated; parse()
                # always reports the plural form, and without these the question
                # fails its own answer key.
                "liter": "liters", "litre": "liters", "l": "liters", "quart": "quarts"}

_NUM = r"\d+(?:[.,]\d+)?|[.,]\d+"


def _clean(s):
    s = str(s).strip().lower()
    s = s.replace("–", "-").replace("−", "-").replace("—", "-")
    return re.sub(r"\s+", " ", s)


def _strip_unit(s):
    """(rest, unit). Money symbols anywhere; other units only at the end."""
    if "$" in s:
        return s.replace("$", "").strip(), "$"
    if "¢" in s:
        return s.replace("¢", "").strip(), "¢"
    if re.search(r"\dc$", s):
        return s[:-1].strip(), "¢"
    if re.search(r"\d\s*cents?$", s):                  # "45 cents", written out
        return re.sub(r"\s*cents?$", "", s), "¢"
    if re.search(r"\d\s*dollars?$", s):                # "22 dollars", written out
        return re.sub(r"\s*dollars?$", "", s), "$"
    flat = s.replace(" ", "")
    for pat, name in UNITS:
        m = re.search(pat + r"$", flat)
        if m and m.start() > 0 and re.search(r"[\d)]$", flat[:m.start()]):
            # Remove the same number of non-space characters from the spaced
            # string, so "4 1/12 m" keeps its space and stays a mixed number.
            n = len(flat) - m.start(); i = len(s)
            while n:
                i -= 1
                if s[i] != " ": n -= 1
            return s[:i].strip(), name
    return s, None


def _number(s):
    """Exact value of an integer, decimal (point or comma), fraction or mixed number."""
    s = s.strip()
    if m := re.fullmatch(r"(\d+)\.(\d*)(\d)\u0305", s):
        # 4.66̅ : the bar sits over the last digit, which repeats forever.
        k = len(m[2])
        return Fraction(int(m[1])) + (Fraction(int(m[2]), 10 ** k) if k else 0) + Fraction(int(m[3]), 9 * 10 ** k)
    neg = s.startswith("-")
    if neg or s.startswith("+"): s = s[1:].strip()   # "+9" is 9
    f = lambda t: Fraction(Decimal(t.replace(",", ".")))
    m = re.fullmatch(rf"({_NUM})", s)
    if m: v = f(m[1])
    elif (m := re.fullmatch(r"(\d+)\s*/\s*(\d+)", s)) and int(m[2]):
        v = Fraction(int(m[1]), int(m[2]))
    elif (m := re.fullmatch(r"(\d+)\s+(\d+)\s*/\s*(\d+)", s)) and int(m[3]):
        v = int(m[1]) + Fraction(int(m[2]), int(m[3]))
    else:
        return None
    return -v if neg else v


def _pair(s):
    """(x, y), each a whole number, decimal, fraction or mixed number."""
    m = re.fullmatch(r"\(?\s*(-?[\d./ ]+?)\s*,\s*(-?[\d./ ]+?)\s*\)?", s)
    if not m: return None
    a, b = _number(m[1]), _number(m[2])
    return None if a is None or b is None else (a, b)


def parse(s, pair=False):
    """(key, unit). The key is ("num", Fraction), ("pair", (x, y)) or ("text", str).

    `pair` says the expected answer is a coordinate pair; only then is "5,3"
    two numbers. Otherwise a comma between digits is a decimal point - this
    child writes 3,75 for 3.75.
    """
    s = _clean(s)
    rest, unit = _strip_unit(s)
    if pair and (v := _pair(rest)) is not None:
        return ("pair", v), unit
    if (v := _number(rest)) is not None:
        return ("num", v), unit
    if re.fullmatch(r"[\d\s√×*·/().-]*√[\d\s√×*·/().-]*", rest):
        # A number with a root, such as 15√3 or 15√(3) m: the unit comes off, as for any number.
        return ("text", re.sub(r"√\((\d+)\)", r"√\1", re.sub(r"\s+", "", rest)).replace("×", "*").replace("·", "*")), unit
    # Words and expressions: compare the writing, ignoring spaces and the
    # different ways of writing a times sign. The unit stays in the text.
    return ("text", re.sub(r"\s+", "", s).replace("×", "*").replace("·", "*")), None


def _is_pair(a):
    return bool(re.fullmatch(r"\s*\(.*,.*\)\s*", str(a)))


_LETTER_LIST = re.compile(r"\s*[A-H](\s*(,|and|&)?\s*[A-H])*\s*")


def _letters(s):
    """The set of shape labels in "A, C", "C and A" or "AC"; None if not letters."""
    t = re.sub(r"\bAND\b|&|,|\s", "", str(s).upper())
    return frozenset(t) if t and re.fullmatch(r"[A-H]+", t) else None


def _expr_values(s):
    """(variable, values at a few points) for an expression in one letter such as
    "2m – 4", "L = (2m) - 4" or "7p+45"; None for anything else."""
    t = _clean(s).replace("×", "*").replace("·", "*")
    t = t.replace("$", "")                               # "5t + $3": money sign on a term
    t = re.sub(r"^[a-z]\s*=\s*", "", t)                 # "L = ..." names the answer
    t = re.sub(r"\s*=\s*[a-z]$", "", t)                 # "... = a", the name on the right
    if not re.fullmatch(r"[0-9a-z+\-*/(). ]+", t) or re.search(r"[a-z]{2,}", t):
        return None
    names = set(re.findall(r"[a-z]", t))
    if len(names) != 1:
        return None
    t = re.sub(r"(\d|\))\s*(?=[a-z(])", r"\1*", t)      # 2m -> 2*m, 2(m) -> 2*(m)
    t = re.sub(r"([a-z])\s*(?=[\d(])", r"\1*", t)       # m2 -> m*2
    try:
        code = compile(t, "<answer>", "eval")
        var = names.pop()
        return var, tuple(eval(code, {"__builtins__": {}}, {var: Fraction(v)}) for v in (2, 3, 7))
    except Exception:
        return None


def _named(s):
    """The letter an equation names: 'a' in "a = 6b" and in "b × 6 = a"; else None."""
    t = _clean(s)
    m = re.match(r"^([a-z])\s*=", t) or re.search(r"=\s*([a-z])$", t)
    return m.group(1) if m else None


_CLOCK = re.compile(r"\s*(\d{1,2})\s*:\s*(\d\d)\s*(?:([aApP])\.?\s*[mM]\.?)?\s*")


def same(a, b, units=True):
    """Is reading `a` the same answer as `b` (an accepted or known-wrong form)?

    With units=False only the quantity is compared, so the unit check in judge()
    can say exactly what was wrong with the unit.
    """
    if re.search(r"[a-z]", str(b)) and re.search(r"[+\-−–×*(=]", str(b)):
        # An expression with a variable: equivalent if it gives the same value
        # for several values of the variable, however it is written. Only when
        # the expected answer has a variable - "4 × (9 + 6), do not work it out"
        # must stay a comparison of the writing, or 60 would count as right.
        ea, eb = _expr_values(a), _expr_values(b)
        if eb and eb[0] != "x" and re.search(r"\dx|x\s*\(|\)\s*x|\dx\d|\s[x]\s", _clean(a)):
            # This child writes x for times: "4x(15-p)" is 4 × (15 - p) when the
            # variable in the expected answer is not x.
            ea = _expr_values(re.sub(r"(?<![a-z])x(?![a-z])", "×", _clean(a))) or ea
        if ea and eb:
            # "b = 6a" for "a = 6b" swaps the letters (seen on AU7, AV7): when both
            # name the answer, the names must agree as well as the values.
            na, nb = _named(a), _named(b)
            return ea == eb and (na is None or nb is None or na == nb)
    if _LETTER_LIST.fullmatch(str(b)):
        # "Which shapes ...? Write the letters": order and separators do not matter.
        return _letters(a) is not None and _letters(a) == _letters(b)
    if m := _CLOCK.fullmatch(str(b)):
        # "3:47 pm" and "03:47" are 3:47; am/pm only counts if the answer has it.
        n = _CLOCK.fullmatch(str(a))
        return bool(n) and (int(n[1]), n[2]) == (int(m[1]), m[2]) and (
            not m[3] or (n[3] or "").lower() == m[3].lower())
    if "×" in str(b) and "x" not in str(b).lower():
        a = re.sub(r"[xX]", "×", str(a))                # a times sign written as a letter x
    pair = _is_pair(b)
    if re.fullmatch(r"\s*[-−–]?\$?[1-9]\d{0,2}(,\d{3})+(\.\d+)?(\s*[A-Za-z°¢][^,]*)?\s*", str(b)):
        # The spec writes 755030 as "755,030". Its commas are always thousands; only
        # the child's can be decimal points (see parse).
        b = str(b).replace(",", "")
    (ka, ua), (kb, ub) = parse(a, pair), parse(b, pair)
    if kb[0] == "num" and abs(kb[1]) >= 1000 and re.fullmatch(r"\D*\d{1,3}(,\d{3})+(\.\d+)?(\D.*)?", str(a)):
        # "25,145" for 25145. Only where the expected answer is that big: elsewhere a
        # comma between digits is a decimal point (see parse).
        ka, ua = parse(re.sub(r"(?<=\d),(?=\d{3})", "", str(a)))
    if ka[0] != kb[0]: return False
    va, vb = ka[1], kb[1]
    if ka[0] == "num" and ua in ("$", "¢") and ub in ("$", "¢"):
        # Convert cents only when both sides are money: "20c" for 20 scoops is
        # a stray letter, not 20 cents.
        if ua == "¢": va, ua = va / 100, "$"
        if ub == "¢": vb, ub = vb / 100, "$"
    return va == vb and (not units or ua == ub or ua is None or ub is None)


NEEDS_MODEL = "-> send working to model"


def _gap_filled(q, r):
    """What a child wrote in the gap, when they copied the whole statement out:
    "327 > 305" for "Write >, < or = in the gap. 327 __ 305", or "62 more than 25"
    for "62 is __ than 25". The words and numbers of the statement are taken out
    and what is left is the answer. Only when the reading has one of the
    statement's numbers in it, so an answer that only looks like it is untouched.
    None when it does not apply."""
    import html
    # Tags out before entities in, so a "<" in the question is not taken for a tag
    text = html.unescape(re.sub(r"<[^>]+>", " ", str(q.get("text") or ""))).replace("\u00a0", " ")
    statement = next((part for part in re.split(r"(?<=[.?!])\s+", text) if "__" in part), None)
    if not statement:
        return None
    left, _, right = statement.partition("__")
    words = re.findall(r"[\w.,/]+|[^\w\s]", left + " " + right)
    numbers = {w for w in words if re.fullmatch(r"\d[\d,./]*", w.rstrip(".,"))}
    tokens = re.findall(r"[\w.,/]+|[^\w\s]", str(r))
    if not any(t.rstrip(".,") in {n.rstrip(".,") for n in numbers} for t in tokens):
        return None
    drop = {w.rstrip(".,").lower() for w in words if w.strip(".,")}
    kept = [i for i, t in enumerate(tokens) if t.rstrip(".,").lower() not in drop]
    # A copied statement keeps at least two of its pieces around one gap. One number
    # alone is not a copy: "1 4/5" for "1 1/5 : 1 1/2 = __ : 1" is a mixed number,
    # not 4/5 written after a copied 1.
    if not kept or len(tokens) - len(kept) < 2 or kept != list(range(kept[0], kept[-1] + 1)):
        return None
    return " ".join(tokens[i] for i in kept)


def judge(q, r):
    """Whether a reading is right, and if not, the known reason. A child who wrote
    the whole statement out, with the answer in the gap, is marked on the gap."""
    ok, diag = _judge(q, r)
    if not ok:
        # A dot after the answer, like a full stop ("M-3=4." on CI5), changes
        # nothing: not a sentence's end, and not a decimal point after a whole number
        bare = re.sub(r"(?<=[^.\s])\s*\.\s*$", "", str(r))
        if bare != str(r):
            ok2, diag2 = _judge(q, bare)
            if ok2 or diag2 != NEEDS_MODEL:
                return ok2, diag2
            r = bare
        gap = _gap_filled(q, r)
        if gap is not None:
            ok2, diag2 = _judge(q, gap)
            if ok2 or diag2 != NEEDS_MODEL:      # right, or a known mistake
                return ok2, diag2
    return ok, diag


def _judge(q, r):
    """Mark one answer. `diag` is NEEDS_MODEL when the code cannot explain it."""
    # "A = 60 students" or "7/4 m = 1 3/4 m": the final answer is after the last "=".
    # Not when the answer IS an equation: "B×6=A" would be cut down to "A".
    if "=" in str(r) and not any("=" in str(a) for a in q["accept"]):
        r = str(r).rsplit("=", 1)[1].strip() or r
    ok = any(same(r, a, units=False) for a in q["accept"])
    if (not ok and not q["unit_required"] and not (q.get("unit") or "").strip()
            and parse(q["answer"])[0][0] == "num" and parse(q["answer"])[1] is None):
        # A label the question never asked for ("9 blocks", "13°") does not change
        # a plain-number answer.
        m = re.fullmatch(r"\s*([-+–−]?\s*[\d.,/ ]*\d)\s*(?:°|[A-Za-z]+[\d²³]?\.?)\s*", str(r))
        if not m and "volume" not in q.get("text", "").lower():
            # "12 square units" for an area. A real unit ("6 sq ft" for a volume) is
            # not a label: it can be the mistake itself.
            m = re.fullmatch(r"\s*(\d+)\s*(?:sq|square)\.?\s*units?\.?\s*", str(r), re.I)
        if m:
            ok = any(same(m[1], a, units=False) for a in q["accept"])
    if not ok and "°" in str(r):
        # Temperature labels ("-8°C, -3C°") do not change a list or number.
        r2 = re.sub(r"°\s*[CcFf]?|[CcFf]\s*°", "", str(r))
        ok = any(same(r2, a, units=False) for a in q["accept"])
    if not ok and all(re.fullmatch(r"[A-H]", str(a)) for a in q["accept"]):
        # "C range": the letter is the answer, the word after it is a label.
        m = re.fullmatch(r"\s*([A-Ha-h])\b[\s.:)\-,]*[A-Za-z ]*", str(r))
        # Not "A, C": a second letter is a second answer.
        if m and not re.fullmatch(r"\s*[A-Ha-h](?:\s*(?:,|&|\band\b|\s)\s*[A-Ha-h])+\s*", str(r)):
            ok = any(m[1].upper() == a for a in q["accept"])
    if not ok and re.search(r"[<>]", str(r)):
        # "h>120 cm": a unit written after an inequality is a label, not part of it.
        r2 = re.sub(r"(\d)\s*[A-Za-z]+\.?\s*$", r"\1", str(r))
        if r2 != str(r):
            ok = any(same(r2, a, units=False) for a in q["accept"])
    got_unit = parse(r)[1]
    want_unit = (q.get("unit") or "").strip() or None
    # Specs write "L"; the alias table is lower-case.
    want_unit = UNIT_ALIASES.get(want_unit, UNIT_ALIASES.get((want_unit or "").lower(), want_unit))
    if want_unit is None:
        # Older specs leave `unit` empty; the expected answer itself says it.
        want_unit = parse(q["answer"], _is_pair(q["answer"]))[1]
    unit_ok = True
    unit_note = None
    if q["unit_required"]:
        if got_unit is None:
            unit_ok, unit_note = False, "Correct number but no units written"
        elif want_unit and got_unit != want_unit and not (want_unit, got_unit) in (("$", "¢"), ("¢", "$")):
            # Writing cm where cm³ is wanted is a different mistake from writing
            # nothing: the child measured the wrong kind of quantity.
            unit_ok = False
            unit_note = f"Gave the answer in {got_unit} where it should be {want_unit}"
    diag = None
    if not ok:
        diag = next((d for w, d in q["common_wrong_answers"].items() if same(r, w)), None) or NEEDS_MODEL
    elif not unit_ok:
        diag = unit_note
    return bool(ok and unit_ok), diag


def mark(spec, readings):
    out = []
    for q in spec["questions"]:
        r = readings[q["id"]]
        right, diag = judge(q, r)
        out.append({"id": q["id"], "reading": r, "expected": q["answer"],
                    "right": right, "diagnosis": diag})
    return out


CAUSES = ("units", "slip")


def mark_paper(spec, readings, before=None, unsure=(), diagnoses=None, causes=None,
               source=None, sha1=None, spec_name=None, note=None, today=None):
    """The marked paper: one entry per question of `spec`, from what was read.

    `readings` is {question id: what was written}; a missing one counts as blank.
    `before` is this paper's earlier record, if it was marked already: diagnoses
    read off the working, and causes, are kept where the reading is unchanged,
    because they cost a person's attention and a new reading may mean a
    different mistake. `unsure` lists answers whose handwriting is ambiguous;
    they are held out of the skill record until confirmed. `diagnoses` and
    `causes` ({id: "units" or "slip"}) are what a person read off the working.
    `source` is the photo's file name, `today` an ISO date for a paper whose
    file name carries none. Returns a new dict; nothing passed in is changed.
    """
    import datetime
    paper = json.loads(json.dumps(before or {}))
    causes = causes or {}
    if bad := {i: c for i, c in causes.items() if c not in CAUSES + ("",)}:
        raise ValueError(f'a cause is "units", "slip" or "", not {bad}')
    ids = [q["id"] for q in spec["questions"]]
    readings = {i: (readings.get(i) or "") for i in ids}
    rows = {r["id"]: r for r in mark(spec, readings)}
    given_diag = diagnoses or {}
    kept = {q["id"]: q.get("diagnosis") for q in paper.get("questions", [])
            if q.get("diagnosis") and q.get("diagnosis_source") != "spec"
            and str(q.get("reading")) == str(readings.get(q["id"]))}
    kept_cause = {q["id"]: q["cause"] for q in paper.get("questions", [])
                  if q.get("cause") and str(q.get("reading")) == str(readings.get(q["id"]))}
    questions = []
    for q in spec["questions"]:
        r = rows[q["id"]]
        held = q["id"] in unsure
        diag = None
        if not r["right"]:
            if r["diagnosis"] and r["diagnosis"] != NEEDS_MODEL:
                diag = r["diagnosis"]            # the spec already knew this mistake
            else:
                diag = given_diag.get(q["id"]) or kept.get(q["id"])
        cause = None if r["right"] else causes.get(q["id"], kept_cause.get(q["id"]))
        questions.append({
            "id": q["id"], "number": q["number"], "text": q["text"],
            "standard": q["standard"], "skill": q["skill"],
            "learning_component_ids": q["learning_component_ids"],
            **{k: q[k] for k in ("template", "reason", "why") if q.get(k)},
            "reading": r["reading"], "expected": q["answer"],
            "right": None if held else r["right"],
            "diagnosis": diag,
            "diagnosis_source": ("spec" if diag and diag == r["diagnosis"]
                                 else ("read from the working crop" if diag else None)),
            **({"cause": cause} if cause else {}),
            # A reader transcribed this from a crop, so it is confirmed unless
            # the handwriting was called out as ambiguous.
            "needs_review": held,
            "confirmed": not held,
        })
    # When the paper was done, so the planner can space out review. The camera
    # app stamps it into the file name (Test_K_h…_20261012-183000.jpg);
    # otherwise the day it is marked. Kept if already set (re-recording).
    if not paper.get("date"):
        m = re.search(r"_(\d{4})(\d{2})(\d{2})-\d{6}", source or "")
        paper["date"] = f"{m[1]}-{m[2]}-{m[3]}" if m else (today or datetime.date.today().isoformat())
        paper["date_source"] = "photo filename" if m else "day it was marked"
    paper.update({
        "paper": source or spec["title"], "sha1": sha1,
        "spec": spec_name, "test_id": spec["test_id"], "route": "qr-crops",
        "read_by": "claude (crops from align_and_crop.py)", "questions": questions,
    })
    if note:
        paper["note"] = note
    return paper


def attach(paper, diagnoses=None, causes=None):
    """`paper` with diagnoses ({id: why it went wrong}, read off the working) and
    causes ({id: "units", "slip", or "" to take one back}) added to its wrong
    answers. Returns a new dict; raises ValueError for a cause on an answer that
    is not wrong."""
    paper = json.loads(json.dumps(paper))
    given, causes = diagnoses or {}, causes or {}
    if bad := {i: c for i, c in causes.items() if c not in CAUSES + ("",)}:
        raise ValueError(f'a cause is "units", "slip" or "", not {bad}')
    wrong = {q["id"] for q in paper["questions"] if q["right"] is False}
    if not set(causes) <= wrong:
        raise ValueError(f"a cause is for wrong answers; not {', '.join(sorted(set(causes) - wrong))}")
    for q in paper["questions"]:
        if causes.get(q["id"]):
            q["cause"] = causes[q["id"]]
        elif q["id"] in causes:
            q.pop("cause", None)
        if q["id"] in given:
            q["diagnosis"] = given[q["id"]]
            q["diagnosis_source"] = "read from the working crop"
    return paper


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); readings = json.loads(sys.argv[2])
    rows = mark(spec, readings)
    for row in rows:
        print(f"{row['id']:>3}  read {row['reading']:>8}  expected {row['expected']:>8}  "
              f"{'✓' if row['right'] else '✗'}  {row['diagnosis'] or ''}")
    print("score", sum(r["right"] for r in rows), "/", len(rows))
