"""Confirm the readings the pipeline is not sure about.

Whole-page reading gets roughly 1 in 5 answers wrong, in both directions, at
high stated confidence. Disputed readings are therefore held out
of the skill record until a person says what the page actually says. This is
that step, in the terminal until there is a web page.

    python3 scripts/review.py            # walk the disputed questions
    python3 scripts/review.py --all      # walk every question, not just disputed ones
    python3 scripts/review.py --list     # just show what is pending

Enter = accept the shown reading, or type the correct one. `s` skips, `q` quits.

A confirmed answer is marked straight away against the sheet's spec, so it counts in
the skill record. Answers voided by a parent are left alone.
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent.parent))   # the library is in the repository root
import argparse, json

import mark
import record_paper
import students

WHO = students.current()
PAPERS = WHO.papers


def unmarked(paper):
    """Confirmed answers with no mark: nothing is in doubt, but they do not count yet."""
    return [q for q in paper.get("questions", [])
            if q.get("confirmed") and q.get("right") is None and not q.get("voided")]


def mark_confirmed(paper):
    """Mark them against the sheet's spec. Returns the ones marked."""
    todo = unmarked(paper)
    if not todo:
        return []
    meta = WHO.prepared / str(paper.get("sha1")) / "meta.json"
    path = record_paper.find_spec(json.loads(meta.read_text())) if meta.exists() else None
    spec = {q["id"]: q for q in json.loads(path.read_text())["questions"]} if path else {}
    done = []
    for q in todo:
        sq = spec.get(q["id"])
        if not sq or sq["text"] != q["text"]:
            print(f"  {q['id']}: no spec for this sheet, so it is still unmarked")
            continue
        q["right"], why = mark.judge(sq, q["reading"])
        q["expected"] = sq["answer"]
        known = why if why and why != mark.NEEDS_MODEL else None
        q["diagnosis"], q["diagnosis_source"] = known, "spec" if known else None
        q.pop("expected_stale", None)
        done.append(q)
        print(f"  {q['id']}: {q['reading']!r}, correct answer {q['expected']!r}: "
              + ("right" if q["right"] else "wrong") + (f" ({known})" if known else ""))
    need = [q["id"] for q in done if not q["right"] and not q["diagnosis"]]
    if need:
        print(f"  Needs a diagnosis: {', '.join(need)}. Read the working in {meta.parent}, then:\n"
              f"  python3 scripts/record_paper.py {paper['sha1']}{WHO.flag} --diagnose '{{\"{need[0]}\": \"...\"}}'")
    return done


def pending(paper, every=False):
    return [q for q in paper.get("questions", [])
            if (every or q.get("needs_review")) and not q.get("confirmed")]


def save(f, paper):
    f.write_text(json.dumps(paper, indent=2, ensure_ascii=False))
    print(f"  saved {f.name}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    files = sorted(PAPERS.glob("*.json"))
    if not files:
        print(f"Nothing in {PAPERS}. Run scripts/prepare_inbox.py first.")
        return

    total, last = 0, None
    for f in files:
        paper = json.loads(f.read_text())
        todo = pending(paper, args.all)
        total += len(todo)
        if args.list:
            if todo:
                print(f"{paper.get('paper')}: {len(todo)} to confirm")
            continue
        if not todo:
            if unmarked(paper):
                print(f"\n=== {paper.get('paper')}: marking answers already confirmed")
                if mark_confirmed(paper):
                    save(f, paper)
                    last = f
            continue
        print(f"\n=== {paper.get('paper')} ({paper.get('route')}) ===")
        changed = False
        for q in todo:
            print(f"\nQ{q['number']}: {q.get('text')}")
            print(f"  first pass : {q.get('reading')!r}")
            if q.get("reading_second_pass") is not None:
                print(f"  second pass: {q.get('reading_second_pass')!r}")
            if q.get("review_reason"):
                print(f"  flagged because {q['review_reason']}")
            if q.get("expected") is not None:
                print(f"  correct answer: {q.get('expected')!r}")
            try:
                got = input("  what does the page actually say? [Enter=first pass] ").strip()
            except EOFError:
                print("\n(not a terminal; use --list)")
                return
            if got.lower() == "q":
                break
            if got.lower() == "s":
                continue
            if got:
                q["reading"] = got
                q["right"] = None               # marked again below, from the new reading
            q["confirmed"] = True
            q["needs_review"] = False
            changed = True
        if changed:
            mark_confirmed(paper)
            save(f, paper)
            last = f

    if args.list:
        print(f"\n{total} question(s) awaiting confirmation.")
    elif total == 0 and not last:
        print("Nothing to confirm.")
    if last:
        # Every card shows running totals, so all are redrawn, once.
        print("\nRedrawing the review images (about a minute) ...", flush=True)
        record_paper.write_card(last)


if __name__ == "__main__":
    main()
