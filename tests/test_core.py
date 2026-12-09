"""The functions in core.py touch no files: each step runs on data passed in.

    python3 tests/test_core.py --student NAME

Loads a student's papers, questions and one photo the way the commands do, then
runs every step in core.py while watching every file Python opens. Fails if a step
opens any of the student's files, or opens any file for writing. Reading the
shared curriculum data in cache/ and the templates is allowed: they are part of
the program.
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent.parent))   # the library is in the repository root
import json
import os
import sys

sys.dont_write_bytecode = True          # importing must not write .pyc files either

import cv2

import core
import qr_read
import skills
import students

who = students.current()
STUDENTS = str(students.ROOT.resolve())

# Everything a step needs, loaded before watching starts
papers = skills.load_papers(who)
again = skills.load_again(who)
made = [json.loads(f.read_text())["questions"] for f in who.questions.glob("*.json")]
used = {f.stem.rsplit("_", 1)[1] for f in who.tests.rglob("Math_Practice_Test_*.json")} | \
       {f.stem for f in who.questions.glob("*.json")}
paper = next(p for p in reversed(papers) if p.get("route") == "qr-crops" and p.get("sha1")
             and (who.prepared / p["sha1"] / "upright.jpg").exists()
             and (who.tests / p["spec"]).exists())
spec = json.loads((who.tests / paper["spec"]).read_text())
photo = cv2.imread(str(who.prepared / paper["sha1"] / "upright.jpg"))
source = json.loads((who.prepared / paper["sha1"] / "meta.json").read_text()).get("source")
readings = {q["id"]: q["reading"] for q in paper["questions"]}

opened = []
watching = False


def watch(event, args):
    if watching and event == "open":
        path, mode, flags = (list(args) + [None, None])[:3]
        if isinstance(path, (str, bytes, os.PathLike)):
            opened.append((os.path.realpath(os.fsdecode(path)), mode, flags))


sys.addaudithook(watch)


def writes(mode, flags):
    if isinstance(mode, str):
        return any(c in mode for c in "wax+")
    return bool((flags or 0) & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND))


def step(name, fn):
    global watching
    opened.clear()
    watching = True
    try:
        out = fn()
    finally:
        watching = False
    bad = [p for p, m, f in opened if p.startswith(STUDENTS) or writes(m, f)]
    assert not bad, f"{name} touched files: {bad[:5]}"
    print(f"ok  {name}")
    return out


rec = step("record", lambda: core.record(papers, again))
assert rec["standards"] and rec["parts"]
planned = step("plan", lambda: core.plan(papers, who.grade, 2, again=again))
assert len(planned["picks"]) >= 20, len(planned["picks"])
sheets = step("fill", lambda: core.fill(planned, 2, made, used, seed=1))
assert len(sheets) == 2 and all(len(qs) == 10 for _, qs in sheets)
assert not {letter for letter, _ in sheets} & used
new_spec, pdf = step("draw", lambda: core.draw(sheets[0][0], sheets[0][1], who.printed_name))
assert pdf.startswith(b"%PDF") and new_spec["fingerprint"] in new_spec["qr_payload"]
payload, corners = step("read_qr", lambda: core.read_qr(photo, source))
assert payload == spec["qr_payload"], (payload, spec["qr_payload"])
crops = step("crop", lambda: core.crop(photo, spec, corners.mean(0)))
assert set(crops["answers"]) == {q["id"] for q in spec["questions"]}
marked = step("mark", lambda: core.mark(spec, readings, before=paper, sha1=paper["sha1"], spec_name=paper["spec"]))
assert [q["right"] for q in marked["questions"]] == [q["right"] for q in paper["questions"]] or \
    any(q.get("voided") for q in paper["questions"])
wrong = [q["id"] for q in marked["questions"] if q["right"] is False]
if wrong:
    noted = step("attach", lambda: core.attach(marked, {wrong[0]: "test"}, {wrong[0]: "slip"}))
    assert noted["questions"][[q["id"] for q in noted["questions"]].index(wrong[0])]["cause"] == "slip"
print("every step ran on data alone")
