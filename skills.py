"""Accumulate a per-skill record across papers, and pick what to test next.

Reads every paper the student has had marked, aggregates by CCSS standard, and
plans the next sheet from four shares: retest what went wrong (walking back to
prerequisites on repeated failure), cover standards never asked (the student's
grade, then the next), offer next-grade standards whose foundations are mastered,
and bring back skills already answered right on a spaced schedule.

    python3 skills.py --student Maya                   # the record, and the graphs redrawn
    python3 skills.py --student Maya --plan            # what the next sheet should ask
    python3 skills.py --student Maya --plan --grade 3  # a sheet from one grade only
"""
import argparse, json, re, sys
from collections import defaultdict
from pathlib import Path

import graph as kgraph
import prereq
import students

HERE = Path(__file__).parent


def done_order(paper):
    """When a paper was done, for putting papers in order: the date, then the time
    the camera page wrote into the photo's file name (Test_X_h..._20261030-144923),
    or the time the app recorded, then the sheet's letter. Papers done on the same
    day used to be taken in the order of their file names, which are hashes: two
    sheets photographed eleven seconds apart (AR right, AT wrong, the same skill)
    came out the wrong way round, and a weak skill was counted as mastered. Noon
    when no time is known, so the computer and the app agree."""
    import re
    m = re.search(r"_\d{8}-(\d{2})(\d{2})(\d{2})", str(paper.get("paper") or ""))
    taken = paper.get("taken") or (f"{m[1]}:{m[2]}:{m[3]}" if m else "12:00:00")
    letter = str(paper.get("test_id") or "")
    return (paper.get("date") or "", taken, len(letter), letter)


def load_papers(who=None):
    """Every marked paper of a student (the one this run is for by default)."""
    folder = (who or students.current()).papers
    if not folder.exists():
        return []
    out, specs = [], {}
    for f in sorted(folder.glob("*.json")):
        try:
            p = json.loads(f.read_text())
        except json.JSONDecodeError:
            print(f"  skipping unreadable {f.name}")
            continue
        # The working and kind of each question, from its sheet, where the sheet has them
        tests = folder.parent.parent / "tests"
        if p.get("spec") and p["spec"] not in specs:
            try:
                specs[p["spec"]] = {q["id"]: q for q in json.loads((tests / p["spec"]).read_text())["questions"]}
            except (OSError, json.JSONDecodeError, KeyError):
                specs[p["spec"]] = {}
        for q in p.get("questions", []):
            sq = specs.get(p.get("spec"), {}).get(q.get("id"), {})
            for k in ("working", "name"):
                if sq.get(k) and not q.get(k):
                    q[k] = sq[k]
        out.append(p)
    return out


def component_record(papers):
    """Per-component tally. A standard like 6.NS.B.3 bundles four operations, so
    its headline score hides which one is actually failing."""
    by = defaultdict(lambda: {"right": 0, "wrong": 0, "standard": None,
                              "name": None, "diagnoses": [], "history": []})
    # Oldest first, so each part gets the same streak rule as its standard: a part
    # with two old misses that is now right three days running is no longer red.
    for p in sorted(papers, key=done_order):
        for q in p.get("questions", []):
            if q.get("needs_review") and not q.get("confirmed"):
                continue
            if q.get("right") is None:
                continue
            for cid in q.get("learning_component_ids") or []:
                r = by[cid]
                r["standard"] = q.get("standard")
                r["name"] = prereq.component_name(cid) or q.get("skill")
                r["right" if q["right"] else "wrong"] += 1
                r["history"].append((p.get("date") or "", q["right"]))
                if not q["right"] and q.get("diagnosis"):
                    r["diagnoses"].append(q["diagnosis"])
    credit, _ = credit_from_parts(papers)
    for r in by.values():
        r["streak"], r["streak_days"] = _streak(_with(r["history"], credit.get(r["standard"])))
    return dict(by)


def _with(history, days):
    """A history with right answers on `days` added, in date order."""
    return sorted(history + [(d, True) for d in days or []], key=lambda h: h[0])


def _power(expected):
    """The kind of unit an answer has: cubic, square, or neither."""
    return next((p for p in "³²" if p in (expected or "")), "")


def credit_from_parts(papers):
    """What answers on lettered parts say about a parent that was asked directly.

    Older sheets asked 5.MD.C.5; the templates ask 5.MD.C.5.a, .b and .c. Nothing is
    filed under the parent any more, so without this it would stay weak, or due for
    review, for good. Returns ({parent: [day of each right answer]}, {parent: day a part
    was last asked}). A wrong answer is not passed up: the part is retested itself.

    Where the parent's misses were mostly units, only an answer with the same kind of
    unit counts. A height in cm does not show that volume needs cm³.
    """
    parent = parent_of(load_syllabus())
    answered = [(p.get("date") or "", q) for p in sorted(papers, key=done_order)
                for q in p.get("questions", []) if q.get("standard") and counts(q)]
    misses = {}
    for _, q in answered:
        m = misses.setdefault(q["standard"], [])
        if not q["right"]:
            m.append(q)
    right, last = {}, {}
    for day, q in answered:
        up = parent.get(q["standard"])
        if up not in misses:
            continue
        last[up] = day
        units = [m for m in misses[up] if cause_of(m) == "units"]
        if q["right"] and (not units or 2 * len(units) < len(misses[up])
                           or _power(q.get("expected")) in {_power(m.get("expected")) for m in units}):
            right.setdefault(up, []).append(day)
    return right, last


def _streak(history):
    """Right answers in a row since the last mistake, and on how many different days."""
    n = next((i for i, (_, ok) in enumerate(reversed(history)) if not ok), len(history))
    return n, len({day for day, _ in history[len(history) - n:]})


# How mark.py and the templates word a right number with a wrong or missing unit.
UNITS_ONLY = ("Correct number", "Right number", "Gave the answer in ")


def cause_of(q):
    """Why a wrong answer was wrong, when it was not the skill itself: "units" (the
    number was right) or "slip" (right method, but a copying, carrying or arithmetic
    slip). None for everything else, including when nobody can tell.

    Whoever reads the working says so with scripts/record_paper.py --cause. A units miss the
    code explained is recognised by its wording."""
    if q.get("cause"):
        return q["cause"]
    if q.get("diagnosis_source") == "spec" and (q.get("diagnosis") or "").startswith(UNITS_ONLY):
        return "units"
    return None


def counts(q):
    """A marked answer that is evidence: read without conflict, or confirmed."""
    return q.get("right") is not None and not (q.get("needs_review") and not q.get("confirmed"))


def load_again(who=None):
    """The student's ask_again.json, or [] (see ask_again)."""
    f = (who or students.current()).again
    return json.loads(f.read_text()) if f.exists() else []


def ask_again(papers, again):
    """Skills answered before, but never in the way a newer question template asks.

    The student's ask_again.json lists them: {"standard", "parts", "template", "why"},
    and "like", a pattern the question must match, when only some of the template's
    questions are new. The old answers stay as they are. A listed part counts as not
    yet asked, so its standard is not mastered until a question from that template
    has been marked. Then the entry has no effect any more.
    """
    if not again:
        return []
    done = {q.get("template") for p in papers for q in p.get("questions", []) if counts(q)}
    return [{**e, "order": i} for i, e in enumerate(again) if e["template"] not in done]


def record(papers, again=None):
    """Per-standard tally, with `again` the student's ask_again list (load_again). Only questions a parent confirmed, or that were read
    without conflict, count - a disputed reading is not evidence about a skill."""
    by = defaultdict(lambda: {"right": 0, "wrong": 0, "unsure": 0,
                              "diagnoses": [], "papers": [], "description": None,
                              "history": [], "asked": set(),
                              "causes": {"units": 0, "slip": 0}, "method": []})
    # Oldest paper first, so `history` reads in the order the child did them.
    for p in sorted(papers, key=done_order):
        for q in p.get("questions", []):
            code = q.get("standard")
            if not code:
                continue
            r = by[code]
            r["description"] = r["description"] or q.get("skill")
            if p.get("paper") not in r["papers"]:
                r["papers"].append(p.get("paper"))
            if q.get("needs_review") and not q.get("confirmed"):
                r["unsure"] += 1
                continue
            if q.get("right") is True:
                r["right"] += 1
            elif q.get("right") is False:
                r["wrong"] += 1
                if q.get("diagnosis"):
                    r["diagnoses"].append(q["diagnosis"])
                if cause_of(q):
                    r["causes"][cause_of(q)] += 1
                else:
                    # What a wrong method showed, to choose which foundations to check
                    r.setdefault("misses", []).append({k: q.get(k) or "" for k in ("diagnosis", "working", "name", "text")})
            # Whether the method was right. With only the unit wrong it was. A slip
            # says nothing either way.
            if q.get("right") is not None and cause_of(q) != "slip":
                r["method"].append((p.get("date") or "", q["right"] or cause_of(q) == "units"))
            if q.get("right") is not None:
                r.setdefault("reasons", []).append(q.get("reason"))
                r["history"].append((p.get("date") or "", q["right"]))
                r["asked"].update(q.get("learning_component_ids") or [])
                for cid in q.get("learning_component_ids") or []:
                    r.setdefault("part_history", {}).setdefault(cid, []).append(
                        (p.get("date") or "", q["right"]))
    credit, part_asked = credit_from_parts(papers)
    for code, r in by.items():
        days = credit.get(code)
        h = r["history"]
        r["streak"], r["streak_days"] = _streak(_with(h, days))
        r["method"] = _with(r["method"], days)
        # The standard's streak can come entirely from its easy parts: 5.NBT.B.5 was
        # "mastered" on four right answers while 3-digit x 3-digit, the size she keeps
        # getting wrong, had one right since its last miss. A part still failing by
        # the same rule holds the standard back.
        r["parts_failing"] = sorted(
            cid for cid, ph in r.pop("part_history", {}).items()
            if status({"right": sum(ok for _, ok in ph), "wrong": sum(not ok for _, ok in ph),
                       "streak_days": _streak(_with(ph, days))[1]}) in ("weak", "shaky"))
        r["unasked"] = {c: d for c, d in prereq.sheet_components(code).items()
                        if c not in r["asked"]}
        r["asked"] = sorted(r["asked"])
        r["last_asked"] = max(h[-1][0], part_asked.get(code, "")) if h else None
        # Asked only to check what a failing skill rests on (and since, for review): an
        # easier skill that comes back only if a skill resting on it fails again
        reasons = set(r.pop("reasons", []))
        r["check_only"] = "failure-prereq" in reasons and reasons <= {"failure-prereq", "review"}
    for e in ask_again(papers, again):
        if e["standard"] in by:
            r = by[e["standard"]]
            r.setdefault("again", []).append(e)
            for c in e["parts"]:
                r["unasked"].setdefault(c, f"{prereq.component_name(c)} (asked before, but not in this way)")
    return dict(by)


MASTERED_STREAK = 3


def status(r):
    if r["right"] + r["wrong"] == 0:
        return "untested"
    # Three right in a row since the last mistake, on three different days, counts
    # too, so one old slip does not hold a skill - and everything gated on it - back
    # forever. Answers from one sitting are one piece of evidence, not three.
    if ((r["wrong"] == 0 and r["right"] >= 2) or r.get("streak_days", 0) >= MASTERED_STREAK) \
            and not r.get("parts_failing"):
        # A standard bundles components: 6.NS.B.4 is GCF, LCM and the distributive
        # property, and nine GCF answers say nothing about the other two.
        return "ok" if r.get("unasked") else "mastered"
    if r["wrong"] >= 2:
        return "weak"
    if r["wrong"] >= 1:
        return "shaky"
    return "ok"


def method_failing(r):
    """Whether the mistakes point at what a skill rests on: the method itself wrong
    twice, and not right since on three different days. Leaving out cm³, or dropping a
    carry in a long multiplication, is no reason to ask about 6 × 4 = 4 × __."""
    m = r.get("method", [])
    return sum(not ok for _, ok in m) >= 2 and _streak(m)[1] < MASTERED_STREAK


def one_step_back(code, before):
    """Whether `before` is at most one grade below `code`. A grade 5 skill goes back to
    grade 4; only if that fails too does its own walk reach grade 3."""
    g, b = prereq.grade_of(code), prereq.grade_of(before)
    return g is None or g - (b or 0) <= 1


def main_cause(r):
    """"units" or "slip" if at least half of the misses were that, otherwise None."""
    cause, n = max(r.get("causes", {"": 0}).items(), key=lambda kv: kv[1])
    return cause if n and 2 * n >= r["wrong"] else None


# At most this many foundation checks for one failing skill. All of them (five for
# 4.NBT.B.5) once filled half a grade 5 sheet with grade 3 questions.
FOUNDATION_CHECKS = 2

# What a miss shows, and which foundations that points at. The first pattern is
# looked for in the miss: its diagnosis, its working and the kind of question. The
# second in the start of a foundation's description, before its examples and
# "using ..." strategies, which mention properties of operations for nearly all.
FOUNDATION_SIGNS = {
    "splitting a number into parts": (
        r"\bparts?\b|split|break|distribut|bracket|parenthes|\bnear\b|\d is \d+ [+–-] \d", r"properties of operations|distributive"),
    "multiplying by a multiple of ten": (
        r"\b[1-9] × [1-9]0+\b|\b[1-9]0+ × [1-9]\b|multiples? of (ten|10)\b", r"multiples of 10|powers of 10"),
    "place value": (r"\bplaces?\b|digit|zeros?\b|decimal point|ten times|column|lined? up", r"\bplace\b|ten times|a digit in"),
    "times facts": (r"\bfacts?\b|times table|\b[2-9] × [2-9]\b", r"from memory|within 100\b"),
    "carrying and borrowing": (r"carr(y|ied)|borrow|regroup|across the zero", r"add and subtract"),
}


def _head(description):
    return re.split(r"\s+using\s|\s\(|\*|\.\s|\.$", description or "")[0].lower()


def rank_foundations(misses, candidates):
    """`candidates` (foundation standards) most relevant first, each with the signs that
    point at it. The diagnosis and the working (the step the question turns on) count
    twice what the question's kind and text do. Ties keep the given order."""
    scored = []
    for i, code in enumerate(candidates):
        head, score, signs = _head(prereq.describe(code)), 0, []
        for sign, (in_miss, in_foundation) in FOUNDATION_SIGNS.items():
            if not re.search(in_foundation, head):
                continue
            hit = sum(max([2 * bool(re.search(in_miss, m.get(k) or "", re.I)) for k in ("diagnosis", "working")]
                          + [bool(re.search(in_miss, m.get(k) or "", re.I)) for k in ("name", "text")]) for m in misses)
            if hit:
                score += hit; signs.append(sign)
        scored.append((-score, i, code, signs))
    return [(code, signs) for _, _, code, signs in sorted(scored)]


SYLLABUS = HERE / "cache" / "syllabus.json"


def coverage(rec, grade="5"):
    """What fraction of a whole grade has been tested at all.

    The graph is built from evidence, so a standard nobody has been asked about
    is simply absent from it - indistinguishable from one that does not exist.
    This reads the roster instead, so the gaps are visible.
    """
    import json as _json
    if not SYLLABUS.exists():
        return None
    syl = _json.loads(SYLLABUS.read_text())
    roster = rosters(syl).get(grade, {})
    parent = parent_of(syl)
    rows = []
    for code, desc in sorted(roster.items()):
        r = rec.get(code) or rec.get(parent.get(code))
        n = (r["right"] + r["wrong"]) if r else 0
        rows.append({"standard": code, "domain": domain_of(code),
                     "description": desc, "n": n,
                     "status": status(r) if r else "never asked",
                     "unasked": list((r or {}).get("unasked", {}).values())})
    return rows


def load_syllabus():
    import json as _json
    return _json.loads(SYLLABUS.read_text()) if SYLLABUS.exists() else None


def section_of(code):
    """The section (cluster) a standard is in: 5.NF.B.4.a -> 5.NF.B."""
    return ".".join(code.split(".")[:3])


def domain_of(code):
    """NF in 5.NF.B.5.a; HSA-SSE in HSA-SSE.A.1 (high school codes lead with it);
    CALC in CALC-1.0 (Calculus and AP Statistics have no domains)."""
    if code.startswith(("CALC-", "APSTAT-")):
        return code.split("-")[0]
    parts = code.split(".")
    return parts[0] if code.startswith("HS") else (parts[1] if len(parts) > 1 else "")


def parent_of(syl):
    """{part: parent} from the syllabus, so a parent tested under its own code on an
    older sheet (5.NF.B.5) still counts as asked for its parts (5.NF.B.5.a, .b)."""
    return {p: parent for parent, ps in (syl or {}).get("parts", {}).items() for p in ps}


# A sheet entirely of failures re-tests known gaps and discovers nothing; one
# entirely of new material never closes a gap. Quotas keep all three reasons on
# every sheet, with the balance tilted toward what is already known to be wrong.
QUOTA = {"failure": 4, "coverage": 3, "readiness": 1, "review": 2}

# Spaced review: after 1, 2, 3, 4+ right answers in a row, a skill comes back
# this many days after it was last asked. Children forget without repetition;
# the gap widens as the run of right answers grows.
REVIEW_AFTER_DAYS = (2, 7, 21, 60)


def grade_key(code):
    """The roster a code belongs to: "K", "5", "HS", "Calculus"."""
    if code.startswith(("CALC-", "APSTAT-")):
        return "Calculus" if code.startswith("CALC-") else "AP Statistics"
    g = prereq.grade_of(code)
    return str(g) if g is not None else "HS" if code.startswith("HS") else code.split(".")[0]


def rosters(syl):
    """{level: {code: description}}: the grades, and each high school course."""
    hs = syl["grades"]["HS"]
    return {**syl["grades"], **{c: {k: hs[k] for k in codes} for c, codes in syl["hs_courses"].items()}}


def unlocks_for(syl, grade):
    """{standard in `grade`: [next-grade standards that rest on it]}.

    Grade 5 has a hand-checked map in the syllabus. The others come straight from
    the Coherence Map, with a standard that has lettered parts counted as its parts,
    because the parts are what gets asked.
    """
    if grade == "5":
        return syl.get("unlocks", {})
    after, parts, out = students.NEXT[grade], syl.get("parts", {}), {}
    if not after:
        return out
    roster = rosters(syl)
    cache = prereq.load_cache()["standards"]
    for code in roster[after]:
        if code in roster[grade]:
            continue                        # courses overlap; it is already being covered
        for p in cache.get(code, {}).get("prereqs", []):
            for leaf in parts.get(p, [p]):
                # One that no sheet can ask can never be mastered, so it must not block.
                if leaf in roster[grade] and leaf not in syl.get("needs_diagram", {}):
                    out.setdefault(leaf, []).append(code)
    return out


def plan_tests(rec, comp=None, base_grade=None, n=10, quota=None, coverage_grades=None,
               today=None, only_grade=None, can_ask=None, covered=None):
    """What the next sheet should ask, weighing all three reasons at once.

    FAILURE   something is known to be wrong - retest it. If the method has failed
              twice, test what it rests on too. If the misses are mostly units or
              slips, a batch asks it on a second sheet instead.
    COVERAGE  a standard in the grade roster that has never been asked about.
              Work bottom-up: the student's grade first, then the next, so gaps
              are found before they are inherited.
    READINESS a higher-grade standard whose foundations are mastered.
              Testing one whose foundations are still shaky measures the
              foundation, not the new skill, so it is held back and the reason
              recorded.

    With `only_grade` the sheet stays inside that grade: its own failures, gaps and
    reviews, and nothing from the grades above or below.

    `can_ask(code)`, if given, says whether a question exists for a standard; one
    without is passed over, and listed in `no_question`.

    `covered`, for a grade-5 student, is the sections (clusters such as "5.NF.A")
    their class has covered; None is all of them. New material - coverage, gaps and
    readiness - then comes only from covered sections: a grade-5 standard in one,
    or a grade-6 standard all of whose grade-5 foundations are in one. Failures and
    review are kept: those standards were asked, so they have been met.

    Returns the picks in priority order plus the blocked list, because "why is
    this NOT on the test" is as useful to a parent as what is.
    """
    syl = load_syllabus()
    if not syl:
        return None
    quota = dict(quota or QUOTA)
    used = {k: 0 for k in quota}
    roster = rosters(syl)
    parent = parent_of(syl)
    if not base_grade:
        raise ValueError("plan_tests needs the student's grade as base_grade")
    coverage_grades = coverage_grades or tuple(g for g in (base_grade, students.NEXT[base_grade]) if g)
    unlocks = unlocks_for(syl, base_grade)
    no_sheet = syl.get("needs_diagram", {})
    picks, seen, blocked, no_question = [], set(), [], []

    def members(g):
        """A level's standards, and the parents older sheets may have asked them under."""
        return set(roster[g]) | {parent[c] for c in roster[g] if c in parent}

    def level_of(code):
        """The level being planned that has this code; otherwise the one it belongs to."""
        return next((g for g in coverage_grades if code in members(g)), None) or grade_key(code)

    # Which part of a never-asked standard to aim at. Left off for the grades the
    # shared skill keys in sheetlib.py already cover.
    show_parts = {g for g in students.GRADES if g not in ("5", "6", "7")}
    inside = None
    if only_grade:
        base_grade, coverage_grades, unlocks = only_grade, (only_grade,), {}
        inside = members(only_grade)
        rec = {c: r for c, r in rec.items() if c in inside}
        show_parts.add(only_grade)

    def mastered(code):
        r = rec.get(code)
        if r:
            return status(r) == "mastered"
        # A parent nobody is asked directly any more (5.NF.B.4) goes by its parts.
        ps = [p for p in syl.get("parts", {}).get(code, []) if p not in no_sheet]
        return bool(ps) and all(p in rec and status(rec[p]) == "mastered" for p in ps)

    def add(code, why, source, grade):
        bucket = "failure" if source.startswith("failure") else source
        if (code in seen and source not in ("failure-practice", "covered-practice")) or len(picks) >= n or used.get(bucket, 0) >= quota.get(bucket, n):
            return
        if inside is not None and code not in inside:
            return
        if can_ask and not can_ask(code):
            seen.add(code)
            no_question.append(code)
            return
        seen.add(code)
        used[bucket] = used.get(bucket, 0) + 1
        # Aim at the parts still failing by the streak rule - the ones holding the
        # standard back - not only the parts never once answered right.
        failing = set((rec.get(code) or {}).get("parts_failing") or [])
        parts = sorted((cid, r["name"]) for cid, r in (comp or {}).items()
                       if r["standard"] == code
                       and (cid in failing or (r["wrong"] and not r["right"])))
        picks.append({"standard": code, "grade": grade, "reason": source, "why": why,
                      "description": (roster.get(grade) or {}).get(code)
                                     or prereq.describe(code),
                      "focus": [name for _, name in parts] or None,
                      "focus_ids": [cid for cid, _ in parts],
                      "cause": main_cause(rec[code]) if code in rec else None,
                      "again": (rec.get(code) or {}).get("again", []),
                      "unasked_ids": sorted(rec[code].get("unasked", {}) if code in rec
                                            else prereq.sheet_components(code)),
                      "unasked": sorted((rec[code].get("unasked", {}) if code in rec else
                                         prereq.sheet_components(code) if (grade_key(code) in show_parts) else {}).values())})

    def taught(code):
        """Whether `code` may be asked as new material, given the covered sections."""
        if covered is None or base_grade != "5":
            return True
        g = grade_key(code)
        if g == "5":
            return section_of(code) in covered
        if g == "6":
            foundations = [l for l, hs in unlocks.items() if code in hs]
            return bool(foundations) and all(section_of(f) in covered for f in foundations)
        return True

    def coverage_candidates():
        """(code, grade) never asked and askable on a sheet, lowest grade first.
        Above the base grade a standard whose known grade-5 foundations are not
        mastered is skipped: coverage must not bypass the readiness gate."""
        for g in coverage_grades:
            # Rotate through the domains (EE, G, NS, RP, SP, ...) instead of
            # taking codes alphabetically, so one sheet does not ask three
            # expressions questions in a row while the other domains wait.
            by_domain = {}
            for code in sorted(roster.get(g) or {}):
                by_domain.setdefault(domain_of(code), []).append(code)
            order = [c for tier in __import__("itertools").zip_longest(*by_domain.values())
                     for c in tier if c]
            for code in order:
                if code in rec or parent.get(code) in rec or code in no_sheet or not taught(code):
                    continue
                if g != base_grade:
                    foundations = [l for l, hs in unlocks.items() if code in hs]
                    if any(not mastered(f) for f in foundations):
                        continue
                yield code, g

    def gap_candidates():
        """(code, grade) asked before, but with components never asked. Nothing else
        would reach these, and until they are asked the standard cannot be mastered.
        Same readiness gate as coverage_candidates."""
        for g in coverage_grades:
            for code in sorted(c for c in rec if rec[c].get("unasked")
                               and c in members(g) and c not in no_sheet and taught(c)):
                foundations = [l for l, hs in unlocks.items() if code in hs]
                if g == base_grade or all(mastered(f) for f in foundations):
                    yield code, g

    def due_for_review():
        import datetime
        day = today or datetime.date.today()
        due = []
        for code, r in rec.items():
            streak, last = r.get("streak", 0), r.get("last_asked")
            if not streak or not last or code in no_sheet:
                continue
            # A foundation check answered right has done its job: an easier skill is
            # not reviewed for its own sake. It is asked again only if a skill resting
            # on it fails again (the walk in FAILURE below).
            if r.get("check_only"):
                continue
            gap = REVIEW_AFTER_DAYS[min(streak, len(REVIEW_AFTER_DAYS)) - 1]
            days = (day - datetime.date.fromisoformat(last)).days
            if days >= gap:
                due.append((days / gap, code,
                            f"right {streak} in a row, last asked {days} days ago (due after {gap})"))
        return [(code, why) for _, code, why in sorted(due, reverse=True)]

    # 1. FAILURE, worst first.
    for code, r in sorted(rec.items(), key=lambda kv: -kv[1]["wrong"]):
        st = status(r)
        if st not in ("weak", "shaky"):
            continue
        g = level_of(code)
        add(code, f"wrong {r['wrong']} of {r['right'] + r['wrong']}", "failure", g)
        if st == "weak" and not method_failing(r):
            if n > 10 and main_cause(r) and any(p["standard"] == code for p in picks):
                add(code, {"units": "mostly units mistakes", "slip": "mostly slips in a right method"}[main_cause(r)]
                    + ": more practice", "failure-practice", g)
        elif st == "weak":
            try:
                cands = [p for p in prereq.prerequisites(code)[0] if not mastered(p) and one_step_back(code, p)]
            except RuntimeError:
                cands = []
            # The foundations the misses point at, at most FOUNDATION_CHECKS of them
            got = 0
            for p, signs in rank_foundations(rec[code].get("misses", []), cands):
                if got >= FOUNDATION_CHECKS:
                    break
                before = len(picks)
                add(p, f"the method for {code} has failed twice and rests on this"
                    + (f"; the mistakes point at {' and '.join(signs)}" if signs else ""), "failure-prereq", level_of(p))
                got += len(picks) > before

    # 2. COVERAGE. First what is marked to be asked again in a new way, in the order
    # it is listed. Then the base grade, before anything above it.
    again = sorted((e for r in rec.values() for e in r.get("again", [])), key=lambda e: e["order"])
    for e in again:
        add(e["standard"], "asked before, but not in this way", "coverage", level_of(e["standard"]))
    # Grade by grade: a grade-6 gap is only reached once grade 5 runs short of
    # untested standards, so gaps are still found before they are inherited.
    for code, g in coverage_candidates():
        add(code, f"in the grade {g} roster, never asked", "coverage", g)
    for code, g in gap_candidates():
        add(code, "asked, but parts of it never have been", "coverage", g)

    # 3. READINESS: higher grades, gated on their grade-5 foundations.
    for lower, higher in sorted(unlocks.items()):
        for code in higher:
            g = level_of(code)
            # Readiness is for first asks. Anything already answered comes back
            # through failure (if last wrong) or review (on its schedule).
            if g == base_grade or code in seen or code in no_sheet or code in rec or not taught(code):
                continue
            foundations = sorted(l for l, hs in unlocks.items() if code in hs)
            unmet = [f for f in foundations if not mastered(f)]
            if unmet:
                blocked.append({"standard": code, "grade": g,
                                "waiting_on": unmet,
                                "description": (roster.get(g) or {}).get(code)})
            else:
                add(code, "foundations mastered: " + ", ".join(foundations), "readiness", g)
    # 4. REVIEW: skills last answered right, brought back once their gap is up,
    #    most overdue first. Failures above already cover anything last wrong.
    for code, why in due_for_review():
        add(code, why, "review", level_of(code))
    # one entry per blocked standard, listing everything it waits on
    # If a bucket could not fill its share (say nothing is ready yet), let the
    # others use the remainder instead of printing a short sheet.
    if len(picks) < n:
        for k in quota:
            quota[k] = n
        for code, r in sorted(rec.items(), key=lambda kv: -kv[1]["wrong"]):
            if status(r) in ("weak", "shaky"):
                add(code, f"wrong {r['wrong']} of {r['right'] + r['wrong']}", "failure",
                    level_of(code))
        for code, g in coverage_candidates():
            add(code, f"in the grade {g} roster, never asked", "coverage", g)
        for code, g in gap_candidates():
            add(code, "asked, but parts of it never have been", "coverage", g)
        for code, why in due_for_review():
            add(code, why, "review", level_of(code))

    # Few sections covered so far: rather than no sheet, more practice on the
    # standards of the covered sections, those not yet mastered first.
    if covered is not None and base_grade == "5" and len(picks) < n:
        pool = [c for c in sorted(roster.get("5") or {}, key=lambda c: (c in rec and status(rec[c]) == "mastered", c))
                if taught(c) and c not in no_sheet and (not can_ask or can_ask(c))]
        for k in range(3 * n):
            if len(picks) >= n or not pool:
                break
            add(pool[k % len(pool)], "more practice on a section covered in class", "covered-practice", "5")

    seen_b = {}
    for b in blocked:
        seen_b.setdefault(b["standard"], b)
    off_sheet = [{"standard": c, "why": w} for c, w in sorted(no_sheet.items())
                 if c not in rec and any(c in roster[g] for g in coverage_grades)]
    return {"picks": picks, "blocked": sorted(seen_b.values(), key=lambda b: b["standard"]),
            "mix": used, "off_sheet": off_sheet, "no_question": no_question}


def tag(grade):
    return f"G{grade}" if grade in ("K",) or grade.isdigit() else grade


def deal(picks, sheets):
    """Spread one batch's picks across `sheets` sheets of 10.

    The batch is planned as a whole, then dealt bucket by bucket - failures, then
    coverage, then readiness - each pick to the sheet with the fewest so far. Every
    sheet gets its share of each reason, instead of sheet 1 taking all the failures.
    A standard asked twice for practice goes on two different sheets.
    """
    out = [[] for _ in range(sheets)]
    order = {"failure": 0, "coverage": 1, "readiness": 2, "review": 3}
    groups = {}
    for pk in picks:
        bucket = "failure" if pk["reason"].startswith("failure") else pk["reason"]
        groups.setdefault(bucket, []).append(pk)
    for bucket in sorted(groups, key=lambda b: order.get(b, 9)):
        for pk in groups[bucket]:
            min(out, key=lambda s: (len(s) >= 10, any(p["standard"] == pk["standard"] for p in s), len(s))).append(pk)
    return out


def main():
    WHO = students.current()
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-graph", action="store_true", help="skip the knowledge graph")
    ap.add_argument("--dot", action="store_true", help="emit the graph as Graphviz and exit")
    ap.add_argument("--sheets", type=int, default=1, choices=(1, 2, 3),
                    help="with --plan: plan a batch of this many sheets and deal it across them")
    ap.add_argument("--plan", action="store_true",
                    help="what the next sheet should ask, weighing failure, coverage and readiness")
    ap.add_argument("--grade", metavar="GRADE", type=students.level_arg,
                    help="with --plan: a one-off sheet that stays inside this grade. Without it "
                         "the plan works from the student's own grade")
    ap.add_argument("--coverage", metavar="GRADE", nargs="?", const=WHO.grade, type=students.level_arg,
                    help="show how much of a whole grade has been tested (default: the student's grade)")
    args = ap.parse_args()

    papers = load_papers(WHO)
    rec = record(papers, load_again(WHO))
    comp = component_record(papers)
    if args.dot:
        print(kgraph.to_dot(rec))
        return
    if args.plan:
        comp = component_record(papers)
        k = args.sheets
        quota = {b: q * k for b, q in QUOTA.items()}
        out = plan_tests(rec, comp, base_grade=WHO.grade, n=10 * k, quota=quota, only_grade=args.grade)
        if out is None:
            sys.exit("No cache/syllabus.json.")
        head = "NEXT SHEET — 10 questions" if k == 1 else f"NEXT {k} SHEETS — {10 * k} questions, a standard repeated only for practice"
        print(f"{WHO.name}, {students.show_level(WHO.grade)}"
              + (f" (sheet kept to {students.show_level(args.grade)})" if args.grade else ""))
        print(head + "\n")
        print(f"mix: {out['mix']}  (quota {quota})\n")
        for si, sheet in enumerate(deal(out["picks"], k), 1):
            if k > 1:
                print(f"--- sheet {si} ---")
            for i, p in enumerate(sheet, 1):
                print(f"{i:>2}. {p['standard']:<12} {tag(p['grade'])}  [{p['reason']}]  {p['why']}")
                if p.get("description"):
                    print(f"    {p['description'][:92]}")
                if p.get("focus"):
                    print(f"    aim at: {', '.join(p['focus'])}")
                if p.get("unasked"):
                    print(f"    never asked: {'; '.join(p['unasked'])}")
            if k > 1:
                print()
        if out.get("off_sheet"):
            print(f"\nIn the roster but not testable on a ten-box sheet ({len(out['off_sheet'])}):")
            for o in out["off_sheet"]:
                print(f"  {o['standard']:<12} {o['why']}")
        if out["blocked"]:
            print(f"\nHeld back until their foundations are mastered ({len(out['blocked'])}):")
            for b in out["blocked"]:
                print(f"  {b['standard']:<12} {tag(b['grade'])}  waiting on {', '.join(b['waiting_on'])}")
        return
    if args.coverage:
        rows = coverage(rec, args.coverage)
        if rows is None:
            sys.exit("No cache/syllabus.json; nothing to compare against.")
        done = [r for r in rows if r["n"]]
        print(f"{students.show_level(args.coverage).upper()} COVERAGE: {len(done)} of {len(rows)} standards tested\n")
        last = None
        for r in rows:
            if r["domain"] != last:
                last = r["domain"]
                print(f"  {last}")
            mark = f"{r['status']:<11} n={r['n']}" if r["n"] else "never asked"
            print(f"    {r['standard']:<11} {mark:<22} {r['description'][:62]}")
        miss = [r["standard"] for r in rows if not r["n"]]
        print(f"\n{len(miss)} never asked: {', '.join(miss)}")
        gaps = [r for r in rows if r["n"] and r["unasked"]]
        print(f"\n{len(gaps)} asked, but with parts never asked:")
        for r in gaps:
            print(f"  {r['standard']:<11} {r['status']}")
            for name in sorted(r["unasked"]):
                print(f"    - {name[:88]}")
        return
    print(f"{WHO.name}, {students.show_level(WHO.grade)}: {len(papers)} paper(s) marked\n")
    out = WHO.cache
    out.mkdir(parents=True, exist_ok=True)
    if not rec:
        # Nothing to rank yet, but the grade ahead can already be seen.
        (out / "graph_by_grade.svg").write_text(kgraph.to_svg_by_grade(rec, comp, grades=(WHO.grade,)))
        print(f"Nothing marked yet. The grade's standards: {out / 'graph_by_grade.svg'}"
              f"\nDrop photos of finished sheets in {WHO.inbox} and run scripts/prepare_inbox.py{WHO.flag}.")
        return
    print(f"{'standard':<14} {'status':<9} {'right':>5} {'wrong':>5} {'unsure':>6}  skill")
    for code in sorted(rec, key=lambda c: (status(rec[c]) != "weak", c)):
        r = rec[code]
        print(f"{code:<14} {status(r):<9} {r['right']:>5} {r['wrong']:>5} {r['unsure']:>6}  "
              f"{(r['description'] or '')[:42]}")
        for d in dict.fromkeys(r["diagnoses"]):
            print(f"{'':<14}   - {d[:90]}")

    print(f"\nFor the next sheet: python3 skills.py{WHO.flag} --plan")

    if not args.no_graph:
        text = kgraph.render(rec, comp)
        print(text)
        # Keep the latest graph on disk, so it can be looked at without re-running
        # and so two runs can be compared as the record grows.
        (out / "graph.txt").write_text(text)
        (out / "graph.svg").write_text(kgraph.to_svg(rec, comp))
        (out / "graph_by_grade.svg").write_text(kgraph.to_svg_by_grade(rec, comp, grades=(WHO.grade,)))
        print(f"\nSaved: {out/'graph.txt'}   the text above"
              f"\n       {out/'graph.svg'}   dependency view, wide"
              f"\n       {out/'graph_by_grade.svg'}   by grade, no edges - fits a screen")


if __name__ == "__main__":
    main()
