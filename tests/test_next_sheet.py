"""The app's next sheet, when earlier sheets have not been marked yet.

    python3 tests/test_next_sheet.py --student NAME

The app makes one sheet at a time. A sheet made while another is waiting to be
marked should ask about other things, as the second sheet of a batch made with
new_sheet.py --sheets 2 would, and not the same ten standards again.
"""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parent.parent
_sys.path[:0] = [str(_ROOT), str(_ROOT / "app")]   # the library, and the app's bridge
from collections import Counter

import bridge
import core
import skills
import students

who = students.current()
papers = skills.load_papers(who)
again = skills.load_again(who)
failed = 0


def check(ok, what):
    global failed
    print(f"{'ok  ' if ok else 'FAIL'} {what}")
    failed += not ok


def sheet(picks):
    return {"letter": "W", "questions": [{"standard": p["standard"]} for p in picks]}


standards = lambda picks: [p["standard"] for p in picks]
one = core.plan(papers, who.grade, 1, again=again)
check(bridge.plan_after(papers, who.grade, 1, again, [])["picks"] == one["picks"],
      "nothing waiting: the plan is the one-sheet plan")

after = bridge.plan_after(papers, who.grade, 1, again, [sheet(one["picks"])])
check(len(after["picks"]) == 10, "one sheet waiting: still ten picks")
two = core.plan(papers, who.grade, 2, again=again)
# A batch asks a slip or units miss twice, the second time on another sheet
practised = {s for s, n in Counter(standards(two["picks"])).items() if n > 1}
check(not (set(standards(after["picks"])) & set(standards(one["picks"]))) - practised,
      "and none of them is a standard the waiting sheet asks, except one a batch practises twice")
both = Counter(standards(one["picks"]) + standards(after["picks"]))
check(both == Counter(standards(two["picks"])) or set(standards(one["picks"])) - set(standards(two["picks"])),
      "the two sheets ask what a batch of two would (when the batch holds the first sheet's ten)")

twice = bridge.plan_after(papers, who.grade, 1, again, [sheet(one["picks"]), sheet(after["picks"])])
check(len(twice["picks"]) == 10 and not set(standards(twice["picks"])) &
      (set(standards(one["picks"])) | set(standards(after["picks"]))),
      "two sheets waiting: ten more, none asked by either")

# A child near the end of what has templates: every plan is the same ten, all of
# them on the waiting sheet
real_plan = core.plan
core.plan = lambda *a, **k: one
try:
    check(bridge.plan_after(papers, who.grade, 1, again, [sheet(one["picks"])])["picks"] == one["picks"],
          "if the waiting sheets leave too little, the plan is made as if nothing were waiting")
finally:
    core.plan = real_plan

print(f"\n{failed} check(s) failed" if failed else "\nthe next sheet plans around sheets not marked yet")
if failed:
    _sys.exit(1)
