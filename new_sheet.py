"""Make a student's next sheet: plan it, fill it from templates, and write the PDF.

    python3 new_sheet.py --student Maya              # one sheet
    python3 new_sheet.py --student Maya --sheets 3   # a batch, planned together
    python3 new_sheet.py --student Maya --dry        # show the questions, write nothing

The planner (skills.py) picks the standards and says why. For each, the template that
covers most of what is failing, or else most of what has never been asked, writes the
question. The questions are saved as data, so a sheet never changes once made.
"""
import argparse, datetime, json, random, re, subprocess, sys
from pathlib import Path

import skills
import students
import templates

WHO = skills.WHO


def letters():
    """A, B ... Z, AA, AB ..."""
    import itertools, string
    for n in itertools.count(1):
        for t in itertools.product(string.ascii_uppercase, repeat=n):
            yield "".join(t)


def used_letters():
    return {f.stem.rsplit("_", 1)[1] for f in WHO.tests.rglob("Math_Practice_Test_*.json")} \
        | {f.stem for f in WHO.questions.glob("*.json")}


def asked_before():
    """What each template has asked this student, as (text, figure), and how often."""
    texts, count = set(), {}
    for f in WHO.questions.glob("*.json"):
        for q in json.loads(f.read_text())["questions"]:
            texts.add((templates.wording(q["text"]), json.dumps(q["figure"])))
            count[q["template"]] = count.get(q["template"], 0) + 1
    return texts, count


def unmarked():
    """Sheets made from templates that no marked paper belongs to."""
    done = {p.get("test_id") for p in skills.load_papers()}
    return sorted(f.stem for f in WHO.questions.glob("*.json") if f.stem not in done)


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


def fill(pick, parts_map, texts, count, rng):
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


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sheets", type=int, default=1, choices=(1, 2, 3))
    ap.add_argument("--grade", type=students.level_arg, help="a one-off sheet that stays inside this grade")
    ap.add_argument("--dry", action="store_true", help="show the questions, write nothing")
    ap.add_argument("--seed", type=int, help="make the same sheet again (for testing)")
    a = ap.parse_args()

    templates.load()
    parts_map = skills.load_syllabus()["parts"]
    papers = skills.load_papers()
    rec, comp = skills.record(papers), skills.component_record(papers)
    quota = {b: q * a.sheets for b, q in skills.QUOTA.items()}
    plan = skills.plan_tests(rec, comp, n=10 * a.sheets, quota=quota, only_grade=a.grade,
                             can_ask=lambda c: bool(templates.for_standard(c, parts_map)))
    if len(plan["picks"]) < 10 * a.sheets:
        sys.exit(f"Only {len(plan['picks'])} standards to ask about have question templates; "
                 f"{10 * a.sheets} are needed. Without one: {', '.join(plan['no_question'][:12]) or 'none'}")
    waiting = unmarked()
    if waiting:
        print(f"Note: Test {', '.join(waiting)} not marked yet, so this plan does not know how it went.\n")

    seed = a.seed if a.seed is not None else random.SystemRandom().randrange(10 ** 9)
    rng = random.Random(seed)
    texts, count = asked_before()
    used = used_letters()
    free = (x for x in letters() if x not in used)
    for picks in skills.deal(plan["picks"], a.sheets):
        rng.shuffle(picks)              # otherwise every sheet opens with what went wrong
        letter = next(free)
        qs = [fill(p, parts_map, texts, count, rng) for p in picks]
        print(f"Test {letter} for {WHO.name}")
        for i, q in enumerate(qs, 1):
            print(f"{i:>3}. {q['standard']:<11} [{q['reason']}] {templates.wording(q['text'])}"
                  f"{'  (picture)' if q['figure'] else ''}  = {q['answer']}")
        print()
        if not a.dry:
            WHO.questions.mkdir(exist_ok=True)
            (WHO.questions / f"{letter}.json").write_text(json.dumps(
                {"made": datetime.date.today().isoformat(), "seed": seed, "questions": qs}, indent=1, ensure_ascii=False))
    if not a.dry:
        sys.exit(subprocess.run([sys.executable, str(Path(__file__).parent / "make_tests.py"), "--student", WHO.name]).returncode)


if __name__ == "__main__":
    main()
