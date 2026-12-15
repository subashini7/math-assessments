"""When a mistake sends the planner back to easier skills, and when it does not.

    python3 tests/test_planner.py --student NAME     # any student; their record is not read
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent.parent))   # the library is in the repository root
import skills


def paper(day, *qs):
    return {"date": f"2026-01-{day:02}", "paper": str(day), "questions": [
        {"standard": "5.NBT.B.5", "right": ok, "confirmed": True, "diagnosis": d,
         "diagnosis_source": "spec" if d else None, **({"cause": c} if c else {})} for ok, d, c in qs]}


RIGHT, WRONG, SLIP = (True, None, None), (False, None, None), (False, None, "slip")
UNITS = (False, "Correct number but no units written", None)


def rec(*qs):
    return skills.record([paper(i, q) for i, q in enumerate(qs, 1)])["5.NBT.B.5"]


def test_two_wrong_methods_walk_back():
    assert skills.method_failing(rec(WRONG, WRONG))
    assert not skills.method_failing(rec(WRONG))


def test_slips_and_units_do_not():
    assert not skills.method_failing(rec(SLIP, SLIP, SLIP, UNITS, UNITS))
    assert not skills.method_failing(rec(WRONG, SLIP, UNITS))


def test_they_still_count_as_wrong():
    r = rec(SLIP, SLIP, UNITS)
    assert r["wrong"] == 3 and skills.status(r) == "weak" and skills.main_cause(r) == "slip"


def test_a_method_right_three_days_running_is_settled():
    assert skills.method_failing(rec(WRONG, WRONG, RIGHT, UNITS))
    assert not skills.method_failing(rec(WRONG, WRONG, RIGHT, UNITS, RIGHT))
    assert skills.method_failing(rec(WRONG, WRONG, RIGHT, SLIP, SLIP))      # a slip settles nothing


def test_one_grade_at_a_time():
    assert skills.one_step_back("5.NF.B.6", "4.NF.B.4") and skills.one_step_back("7.NS.A.1.d", "7.NS.A.1.b")
    assert not skills.one_step_back("5.NF.B.6", "3.OA.A.1")
    assert skills.one_step_back("1.OA.A.1", "K.OA.A.2") and not skills.one_step_back("2.OA.A.1", "K.OA.A.2")


def plan(*qs, n=30):
    r = skills.record([paper(i, q) for i, q in enumerate(qs, 1)])
    return skills.plan_tests(r, {}, base_grade="5", n=n, quota={k: 3 * v for k, v in skills.QUOTA.items()})["picks"]


def test_practice_instead_of_easier_skills():
    reasons = [(p["standard"], p["reason"]) for p in plan(SLIP, SLIP) if p["reason"].startswith("failure")]
    assert reasons == [("5.NBT.B.5", "failure"), ("5.NBT.B.5", "failure-practice")], reasons
    assert any(p["reason"] == "failure-prereq" for p in plan(WRONG, WRONG))
    assert not any(p["reason"] == "failure-practice" for p in plan(SLIP, SLIP, n=10))


def test_practice_goes_on_another_sheet():
    sheets = skills.deal(plan(SLIP, SLIP), 3)
    assert [len(s) for s in sheets] == [10, 10, 10]
    assert all(len({p["standard"] for p in s}) == 10 for s in sheets)


def vol(day, code, ok, expected, d=None):
    return {"date": f"2026-01-{day:02}", "paper": str(day), "questions": [
        {"standard": code, "right": ok, "confirmed": True, "expected": expected, "diagnosis": d,
         "diagnosis_source": "spec" if d else None, "learning_component_ids": [PARENT_PART if code == "5.MD.C.5" else "x"]}]}


PARENT_PART = "96b4f4dc-dcd9-5aba-9cb0-97c1d5b77cab"
OLD = [vol(d, "5.MD.C.5", False, "60 cm³", UNITS[1]) for d in (1, 2)]


def after(*answers):
    papers = OLD + list(answers)
    r = skills.record(papers)["5.MD.C.5"]
    return r, skills.status(r), skills.component_record(papers)[PARENT_PART]["streak_days"]


def test_parts_settle_their_parent():
    r, st, days = after(*(vol(d, "5.MD.C.5.b", True, "90 cm³") for d in (3, 4, 5)))
    assert st != "weak" and not r["parts_failing"] and days == 3
    assert (r["right"], r["wrong"]) == (0, 2) and r["last_asked"] == "2026-01-05"
    assert after(*(vol(d, "5.MD.C.5.b", True, "90 cm³") for d in (3, 4)))[1] == "weak"


def test_a_length_does_not_settle_cubic_units():
    assert after(*(vol(d, "5.MD.C.5.b", True, "7 cm") for d in (3, 4, 5)))[1] == "weak"


def test_a_wrong_part_stays_with_the_part():
    r, _, days = after(vol(3, "5.MD.C.5.b", False, "90 cm³"))
    assert r["wrong"] == 2 and days == 0 and r["last_asked"] == "2026-01-03"


def asked(day, reason, ok=True, code="3.OA.B.5"):
    return {"date": f"2026-01-{day:02}", "paper": str(day), "questions": [
        {"standard": code, "right": ok, "confirmed": True, "reason": reason}]}


def reviewed(*papers):
    r = skills.record(list(papers))
    picks = skills.plan_tests(r, {}, base_grade="5", n=30, quota={k: 3 * v for k, v in skills.QUOTA.items()},
                              today=__import__("datetime").date(2026, 3, 1))
    return [p["standard"] for p in picks["picks"] if p["reason"] == "review"]


def test_a_foundation_check_answered_right_is_not_reviewed():
    assert "3.OA.B.5" not in reviewed(asked(1, "failure-prereq"))
    assert "3.OA.B.5" not in reviewed(asked(1, "failure-prereq"), asked(5, "review"))
    # Asked for its own sake, too: reviewed like any other skill
    assert "3.OA.B.5" in reviewed(asked(1, "failure-prereq"), asked(5, "coverage"))
    assert "3.OA.B.5" in reviewed(asked(1, "coverage"))
    assert "3.OA.B.5" in reviewed(asked(1, None))               # papers from before reasons were kept


def test_another_parent_gets_nothing():
    assert skills.credit_from_parts([vol(1, "5.MD.C.5.b", True, "9 cm³")]) == ({}, {})



def test_new_questions_only_from_sections_covered():
    import core
    # Nothing marked yet: every pick is new material, so all come from the ticked sections
    for covered in (["5.NBT.A", "5.NBT.B"], ["5.NF.A", "5.NF.B", "5.OA.A"]):
        picks = core.plan([], "5", 1, covered=covered)["picks"]
        assert len(picks) == 10 and all(skills.section_of(p["standard"]) in covered for p in picks), picks
    # One small section still fills a sheet, with more practice on it
    picks = core.plan([], "5", 1, covered=["5.G.A"])["picks"]
    assert len(picks) == 10 and {skills.section_of(p["standard"]) for p in picks} == {"5.G.A"}
    # All sections, or none chosen, plan as before
    assert core.plan([], "5", 1, covered=None)["picks"] == core.plan([], "5", 1)["picks"]
    # Other grades ignore it
    assert core.plan([], "4", 1, covered=["5.G.A"])["picks"] == core.plan([], "4", 1)["picks"]


def test_two_foundation_checks_chosen_by_the_mistakes():
    def miss(day, working, name, diagnosis=None):
        return {"date": f"2026-01-{day:02}", "paper": str(day), "questions": [
            {"standard": "4.NBT.B.5", "right": False, "confirmed": True, "working": working, "name": name,
             "diagnosis": diagnosis, "diagnosis_source": "spec" if diagnosis else None}]}
    r = skills.record([miss(1, "299 is 300 – 1, and 7 × 1 = 7", "Multiply a number near a hundred",
                            "Changed it by the small part only once"),
                       miss(2, "3 × 60", "Multiply by breaking up the places"),
                       miss(3, "6 × 20", "Multiply by breaking up the places")])
    picks = skills.plan_tests(r, {}, base_grade="5", n=10)["picks"]
    checks = [p["standard"] for p in picks if p["reason"] == "failure-prereq"]
    # Five foundations are not mastered; the two the working points at are asked
    assert checks == ["3.NBT.A.3", "3.OA.B.5"], checks
    # With nothing to go on, still only two
    r = skills.record([miss(1, "", ""), miss(2, "", "")])
    picks = skills.plan_tests(r, {}, base_grade="5", n=10)["picks"]
    assert len([p for p in picks if p["reason"] == "failure-prereq"]) == 2


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok ", name)
