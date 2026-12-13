"""The app's steps as functions: data in, data out.

    plan    what the next sheets should ask, from a student's marked papers
    fill    the questions for those sheets, from the templates
    draw    one sheet: its spec and its PDF
    read_qr the payload and position of a photo's QR
    crop    the answer and working crops of a photo of a sheet
    mark    a marked paper, from what was read off the crops (attach adds diagnoses)
    record  the per-skill record, from every marked paper

None of these reads or writes a student's files: the caller passes the papers,
questions and photos in, and keeps what comes back. The only files read are the
shared curriculum data in cache/ (standards, prerequisites, components) and the
question templates, which are part of the code. The commands (new_sheet.py,
make_tests.py, align_and_crop.py, record_paper.py, skills.py) are wrappers that
do the reading and writing.

A student is described by plain values: their grade, their marked papers (each
the dict mark() returns), the questions of every sheet made so far, and
optionally their ask_again list (see skills.ask_again).
"""
import itertools
import json
import random
import re
import string

import crop as _crop
import mark as _mark
import qr_read
import sheetlib
import skills
import templates

QUESTIONS_PER_SHEET = 10


def record(papers, again=None):
    """{"standards": per-standard record, "parts": per-component record}."""
    return {"standards": skills.record(papers, again), "parts": skills.component_record(papers)}


def plan(papers, grade, sheets=1, only_grade=None, again=None, today=None, covered=None):
    """What the next `sheets` sheets should ask, planned together.

    Returns skills.plan_tests' result: "picks" in priority order, each with its
    standard, reason and why, plus "blocked", "off_sheet", "no_question" and
    "mix". Only standards with a question template are picked. Fewer picks than
    10 per sheet means the templates ran short; the caller decides what to do.
    """
    templates.load()
    parts_map = skills.load_syllabus()["parts"]
    rec = skills.record(papers, again)
    comp = skills.component_record(papers)
    quota = {b: q * sheets for b, q in skills.QUOTA.items()}
    return skills.plan_tests(rec, comp, base_grade=grade, n=QUESTIONS_PER_SHEET * sheets, quota=quota,
                             only_grade=only_grade, today=today, covered=covered,
                             can_ask=lambda c: bool(templates.for_standard(c, parts_map)))


def letters():
    """A, B ... Z, AA, AB ..."""
    for n in itertools.count(1):
        for t in itertools.product(string.ascii_uppercase, repeat=n):
            yield "".join(t)


def wants_unit(t):
    """Whether a template ever asks for an answer with its unit."""
    r = random.Random(0)
    return any(templates.make(t, r)["unit_required"] for _ in range(20))


def pick_template(pick, parts_map, count, rng):
    """Failing parts first, then what is to be asked again in a new way, then parts
    never asked, then whatever was used least. Where the misses were units, only
    templates that ask for one, if there are any."""
    focus, unasked, again = set(pick["focus_ids"]), set(pick["unasked_ids"]), {e["template"] for e in pick["again"]}
    ts = templates.for_standard(pick["standard"], parts_map)
    if pick.get("cause") == "units":
        ts = [t for t in ts if wants_unit(t)] or ts
    rng.shuffle(ts)
    return max(ts, key=lambda t: (len(focus & set(t["parts"])), t["key"] in again, len(unasked & set(t["parts"])), -count.get(t["key"], 0)))


def fill_one(pick, parts_map, texts, count, rng):
    """One question for one pick. `texts` and `count` (what each template has
    asked before) are updated, so the next question avoids this one."""
    t = pick_template(pick, parts_map, count, rng)
    like = next((e.get("like") for e in pick["again"] if e["template"] == t["key"]), None) or ""
    unit = pick.get("cause") == "units" and wants_unit(t)
    for _ in range(200):
        q = templates.make(t, rng)
        if unit and not q["unit_required"]:
            continue
        key = (templates.wording(q["text"]), json.dumps(q["figure"]))
        if key not in texts and re.search(like, q["text"].replace("<br/>", " ").replace(templates.NBSP, " ")):
            break                       # after 200 tries a repeat is better than no question
    texts.add(key)
    count[t["key"]] = count.get(t["key"], 0) + 1
    return {**q, "reason": pick["reason"], "why": pick["why"]}


def fill(planned, sheets, made=(), used=(), seed=None):
    """The questions for `sheets` sheets, from `planned` (what plan() returns).

    `made` is the questions of every sheet made from templates so far, as lists
    of question dicts, so a question already asked is not asked again in the same
    words. `used` is every letter already taken. The same seed, record, templates
    and sheets made give the same questions.

    Returns [(letter, [ten questions]), ...].
    """
    templates.load()
    parts_map = skills.load_syllabus()["parts"]
    texts, count = set(), {}
    for qs in made:
        for q in qs:
            texts.add((templates.wording(q["text"]), json.dumps(q["figure"])))
            count[q["template"]] = count.get(q["template"], 0) + 1
    rng = random.Random(seed)
    free = (x for x in letters() if x not in set(used))
    out = []
    for picks in skills.deal(planned["picks"], sheets):
        rng.shuffle(picks)              # otherwise every sheet opens with what went wrong
        out.append((next(free), [fill_one(p, parts_map, texts, count, rng) for p in picks]))
    return out


def draw(code, questions, student=None, side=sheetlib.SIDE, wrong=None):
    """One sheet: (spec, PDF bytes). See sheetlib.draw."""
    return sheetlib.draw(code, questions, student, side, wrong)


def read_qr(image, name=None):
    """(payload, corner points) of the sheet's QR in a BGR image, or (None, None).
    `name` is the photo's file name, which the camera page writes the payload into."""
    return qr_read.decode(image, verbose=False, name=name)


CannotCrop = _crop.CannotCrop


def crop(image, spec, qr_centre, decoded=True):
    """The crops of a photo (BGR) of the sheet `spec`. See crop.crop."""
    return _crop.crop(image, spec, qr_centre, decoded)


def mark(spec, readings, **kw):
    """A marked paper. See mark.mark_paper."""
    return _mark.mark_paper(spec, readings, **kw)


def attach(paper, diagnoses=None, causes=None):
    """A marked paper with diagnoses and causes added. See mark.attach."""
    return _mark.attach(paper, diagnoses, causes)
