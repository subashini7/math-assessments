"""Try every question template many times, and show what is covered.

    python3 tests/test_templates.py                # 200 tries each
    python3 tests/test_templates.py --show 1       # also print one example of each for a grade
    python3 tests/test_templates.py --only HSA     # try only the standards that start like this

Fails if a template ever writes a question its own key would mark wrong, or would mark
wrong when a point is written with decimals or a root with its unit. Also fails if a
question does not fit its box, prints a line ending inside a word or a choice A that is
easy to miss, or has a picture that cannot be drawn. Lists the parts no template asks.

TODO: also fail a picture that align_and_crop.py would take for an answer box: a
closed rectangle about 2.2 to 7 times as wide as it is tall, such as a strip of
blocks. Draw each figure, run the same box finding on it, and fail on any hit. The
grade 1 squares picture did this on a real sheet (student 2, sheet C) and was fixed
by hand. See "After the first version" in Plan.md.
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent.parent))   # the library is in the repository root
import argparse, json, random, re
from pathlib import Path

import mark
import prereq
import templates


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tries", type=int, default=200)
    ap.add_argument("--show", metavar="GRADE")
    ap.add_argument("--only", metavar="STANDARD", default="")
    a = ap.parse_args()
    ts = [t for t in templates.load() if t["standard"].startswith(a.only)]
    failed = []
    for t in ts:
        texts = set()
        for seed in range(a.tries):
            try:
                q = templates.make(t, random.Random(seed))
                assert not templates.stray_choice(q), f"shorten it, so that choice A can start a line: {templates.stray_choice(q)!r}"
                spec = {**q, "common_wrong_answers": q["wrong"]}
                if mark._is_pair(q["answer"]):             # (–1/2, 3) is also (–0.5, 3)
                    xy = [mark._number(mark._clean(v)) for v in q["answer"].strip("() ").split(",")]
                    if len(xy) == 2 and all(v is not None and 1000 % v.denominator == 0 for v in xy):
                        said = "({}, {})".format(*(f"{float(v):g}" for v in xy))
                        assert mark.judge(spec, said)[0], f"{said} would be marked wrong for {q['answer']}"
                if re.fullmatch(r"\d+√\d+", q["answer"]):   # 15√3 is also 15√(3) m
                    for said in (f"{q['answer']} m", re.sub(r"√(\d+)", r"√(\1)", q["answer"])):
                        assert mark.judge(spec, said)[0], f"{said} would be marked wrong for {q['answer']}"
                for w, why in q["wrong"].items():
                    ok, said = mark.judge(spec, w if not q["unit_required"] or mark.parse(w)[1] else f"{w} {q['unit']}")
                    assert not ok, f"{t['key']}: wrong answer {w!r} would be marked right in {q['text']!r}"
            except Exception as e:
                failed.append(f"{t['key']} (seed {seed}): {type(e).__name__} {e}")
                break
            texts.add(q["text"] + json.dumps(q["figure"]))
        t["variety"] = len(texts)
        if a.show and (t["standard"].startswith(a.show + ".") or a.show.startswith("HS") and t["standard"].startswith(a.show)):
            print(f"{t['key']:<34} {q['text'].replace(templates.NBSP, ' ')}  -> {q['answer']}   wrong: {list(q['wrong'])}")
    print(f"\n{len(ts)} templates, {a.tries} tries each, {len(failed)} failed")
    for f in failed:
        print("  FAILED", f)
    for t in sorted(ts, key=lambda t: t["variety"]):
        if t["variety"] < 8:
            print(f"  few variations ({t['variety']}): {t['key']}")
    syl = json.loads((Path(__file__).resolve().parent.parent / "cache" / "syllabus.json").read_text())
    have = {(t["standard"], p) for t in ts for p in t["parts"]}
    for g, roster in syl["grades"].items():
        want = [(c, p) for c in roster if c not in syl["needs_diagram"] for p in prereq.sheet_components(c)]
        got = [x for x in want if x in have]
        if got:
            print(f"grade {g}: {len(got)} of {len(want)} askable parts have a template")
            for c, p in want:
                if (c, p) not in have:
                    print(f"  none yet: {c} [{p[:6]}] {prereq.component_name(p)[:100]}")
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
