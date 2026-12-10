"""Every check in one place. Run it before committing a change to how sheets are
planned, filled, drawn, cropped or marked.

    python3 tests/check.py              # everything
    python3 tests/check.py --quick      # templates tried 30 times each instead of 200

1. The tests: test_templates.py, test_layout.py, test_planner.py, test_core.py
   (which runs every step in core.py and fails if one touches a file) and
   test_next_sheet.py (the app's next sheet, while others wait to be marked).
2. Every saved paper of every student is marked again from its saved readings, and
   every answer must get the same mark (right, wrong or held) as saved. Diagnoses
   are not compared: a person may have replaced the spec's from the working.
   Questions a parent voided are skipped.
3. Every sheet made since the QR fingerprint was introduced is drawn again from its
   questions, and must give the same fingerprint and answer box positions as its
   saved spec, because those are on paper.
4. Each student's next sheet is planned, and must fill all ten places.

Reads the students' files and writes nothing.
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent.parent))   # the library is in the repository root
import json
import runpy
import subprocess
import sys
from pathlib import Path

import core
import sheetlib
import skills
import students

HERE = Path(__file__).parent
problems = []


def say(ok, what):
    print(f"{'ok  ' if ok else 'FAIL'} {what}")
    if not ok:
        problems.append(what)


def tests(quick):
    for cmd in (["test_templates.py"] + (["--tries", "30"] if quick else []),
                ["test_layout.py"], ["test_planner.py", "--student", students.everyone()[0].name],
                ["test_core.py", "--student", students.everyone()[0].name],
                ["test_next_sheet.py", "--student", students.everyone()[0].name]):
        r = subprocess.run([sys.executable, *cmd], cwd=HERE, capture_output=True, text=True)
        last = [l for l in r.stdout.splitlines() if l.strip()][-1:] or [r.stderr.strip()[-200:]]
        say(r.returncode == 0, f"{cmd[0]}: {last[0]}")


def remark(who):
    """Every QR paper marked again must equal the saved one."""
    specs = {}
    for f in who.tests.rglob("Math_Practice_Test_*.json"):
        specs.setdefault(f.name, []).append(json.loads(f.read_text()))
    n, bad = 0, []
    for p in skills.load_papers(who):
        if p.get("route") != "qr-crops":
            continue
        # Older sheets share a file name across tests/legacy/v<N>/: use the one
        # whose questions are the paper's.
        texts = [q["text"] for q in p["questions"]]
        spec = next((s for s in specs.get(p.get("spec"), []) if [q["text"] for q in s["questions"]] == texts), None)
        if spec is None:
            say(False, f"{who.name}: no spec for paper {p.get('sha1')} ({p.get('spec')})")
            continue
        readings = {q["id"]: q["reading"] for q in p["questions"]}
        again = core.mark(spec, readings, before=p, unsure=[q["id"] for q in p["questions"] if q.get("needs_review")],
                          source=p.get("paper") if p.get("paper") != spec["title"] else None,
                          sha1=p.get("sha1"), spec_name=p["spec"], note=p.get("note"))
        n += 1
        # Compare the marks only. A diagnosis a person read off the working replaces
        # the spec's on purpose, and a question a parent voided stays voided: both are
        # decisions made after marking, which marking again would undo.
        diff = [q["id"] for q, r in zip(p["questions"], again["questions"])
                if not q.get("voided") and (q.get("right"), q.get("expected")) != (r["right"], r["expected"])]
        if diff:
            bad.append(f"{p.get('test_id')} ({p.get('sha1')}): {', '.join(diff)}")
    say(not bad, f"{who.name}: {n} papers marked again, {len(bad)} with a different mark"
        + (": " + "; ".join(bad[:5]) if bad else ""))


def redraw(who):
    """Every sheet drawn again must keep its fingerprint and box positions."""
    sheets = runpy.run_path(str(who.sheets)) if who.sheets.exists() else {"TESTS": (), "WRONG": {}}
    tests_ = list(sheets["TESTS"])
    for f in sorted(who.questions.glob("*.json")):
        tests_.append((f.stem, json.loads(f.read_text())["questions"]))
    n, bad = 0, []
    for code, qs in tests_:
        path = who.tests / f"Math_Practice_Test_{code}.json"
        if not path.exists():
            continue
        saved = json.loads(path.read_text())
        spec, _ = core.draw(code, qs, who.printed_name, saved.get("side", sheetlib.M), sheets["WRONG"].get(code))
        n += 1
        same = spec["fingerprint"] == saved["fingerprint"] and \
            [q["regions"] for q in spec["questions"]] == [q["regions"] for q in saved["questions"]]
        if not same:
            bad.append(code)
    say(not bad, f"{who.name}: {n} sheets drawn again, {len(bad)} changed" + (f": {', '.join(bad)}" if bad else ""))


def plan(who):
    papers = skills.load_papers(who)
    got = core.plan(papers, who.grade, 1, again=skills.load_again(who))
    say(len(got["picks"]) >= core.QUESTIONS_PER_SHEET,
        f"{who.name}: next sheet planned, {len(got['picks'])} of {core.QUESTIONS_PER_SHEET} places filled")


if __name__ == "__main__":
    tests("--quick" in sys.argv)
    for who in students.everyone():
        remark(who)
        redraw(who)
        plan(who)
    print(f"\n{len(problems)} problem(s)" if problems else "\nall checks passed")
    sys.exit(1 if problems else 0)
