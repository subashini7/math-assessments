"""Make a student's next sheet: plan it, fill it from templates, and write the PDF.

    python3 scripts/new_sheet.py --student Maya              # one sheet
    python3 scripts/new_sheet.py --student Maya --sheets 3   # a batch, planned together
    python3 scripts/new_sheet.py --student Maya --dry        # show the questions, write nothing

The planner (skills.py) picks the standards and says why. For each, the template that
covers most of what is failing, or else most of what has never been asked, writes the
question. The questions are saved as data, so a sheet never changes once made.
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent.parent))   # the library is in the repository root
import argparse, datetime, json, random, subprocess, sys
from pathlib import Path

import core
import skills
import students
import templates


def used_letters(who):
    return {f.stem.rsplit("_", 1)[1] for f in who.tests.rglob("Math_Practice_Test_*.json")} \
        | {f.stem for f in who.questions.glob("*.json")}


def made(who):
    """The questions of every sheet made from templates so far."""
    return [json.loads(f.read_text())["questions"] for f in who.questions.glob("*.json")]


def unmarked(who, papers):
    """Sheets made from templates that no marked paper belongs to."""
    done = {p.get("test_id") for p in papers}
    return sorted(f.stem for f in who.questions.glob("*.json") if f.stem not in done)


def main():
    who = students.current()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sheets", type=int, default=1, choices=(1, 2, 3))
    ap.add_argument("--grade", type=students.level_arg, help="a one-off sheet that stays inside this grade")
    ap.add_argument("--dry", action="store_true", help="show the questions, write nothing")
    ap.add_argument("--seed", type=int, help="make the same sheet again (for testing)")
    a = ap.parse_args()

    papers = skills.load_papers(who)
    plan = core.plan(papers, who.grade, a.sheets, only_grade=a.grade, again=skills.load_again(who))
    if len(plan["picks"]) < 10 * a.sheets:
        sys.exit(f"Only {len(plan['picks'])} standards to ask about have question templates; "
                 f"{10 * a.sheets} are needed. Without one: {', '.join(plan['no_question'][:12]) or 'none'}")
    waiting = unmarked(who, papers)
    if waiting:
        print(f"Note: Test {', '.join(waiting)} not marked yet, so this plan does not know how it went.\n")

    seed = a.seed if a.seed is not None else random.SystemRandom().randrange(10 ** 9)
    for letter, qs in core.fill(plan, a.sheets, made(who), used_letters(who), seed):
        print(f"Test {letter} for {who.name}")
        for i, q in enumerate(qs, 1):
            print(f"{i:>3}. {q['standard']:<11} [{q['reason']}] {templates.wording(q['text'])}"
                  f"{'  (picture)' if q['figure'] else ''}  = {q['answer']}")
        print()
        if not a.dry:
            who.questions.mkdir(exist_ok=True)
            (who.questions / f"{letter}.json").write_text(json.dumps(
                {"made": datetime.date.today().isoformat(), "seed": seed, "questions": qs}, indent=1, ensure_ascii=False))
    if not a.dry:
        sys.exit(subprocess.run([sys.executable, str(Path(__file__).parent / "make_tests.py"), "--student", who.name]).returncode)


if __name__ == "__main__":
    main()
