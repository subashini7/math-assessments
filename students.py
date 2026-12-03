"""Who a command is for. The code and the curriculum data are shared; everything
about one child lives in their own folder:

    students/<name>/
      student.json        name and grade
      sheets.py           sheets written by hand (with sheetlib.py)
      questions/          sheets filled in from templates, one JSON file each
      ask_again.json      optional: skills to ask about again in a new way (see skills.ask_again)
      tests/              printed sheets: PDF + JSON spec each
      inbox/              photos of their finished papers
      cache/              marked papers, crops, review cards and graphs

    python3 students.py                        # list students
    python3 students.py add Maya --grade 3     # new student
    python3 students.py grade Maya 4           # move to another grade
    python3 students.py add Sam --grade "Math 1"   # high school goes by course
    python3 students.py rename Maya "Maya R"

Every other script takes `--student NAME` (or the MATH_STUDENT variable). With one
student it can be left out; with several it must be given, because a paper marked
into the wrong child's record is hard to spot later.

students/ is git-ignored: it holds children's names and their work.
"""
import json, os, re, sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE / "students"
# Where a student can be, and what comes next. High school standards have no grades,
# so from grade 9 the level is a course. Grade 8 leads into Mathematics I here; a
# student on the Algebra I route is moved on with `students.py grade`.
NEXT = {"K": "1", "1": "2", "2": "3", "3": "4", "4": "5", "5": "6", "6": "7", "7": "8",
        "8": "Mathematics I", "Mathematics I": "Mathematics II", "Mathematics II": "Mathematics III",
        "Mathematics III": None, "Algebra I": "Geometry", "Geometry": "Algebra II",
        "Algebra II": None, "Calculus": None, "AP Statistics": None,
        "HS": None}                         # every high school standard, whatever the course
GRADES = list(NEXT)


def level(text):
    """The level meant by "3", "grade 3", "k", "math 2" or "algebra i"; None if no match."""
    t = re.sub(r"\s+", " ", text.strip().lower())
    t = re.sub(r"^grade ", "", t)
    t = {"kindergarten": "k", "high school": "hs", "ap stats": "ap statistics"}.get(t, t)
    t = re.sub(r"^(math|maths|integrated math)\b", "mathematics", t)
    t = re.sub(r"^(mathematics|algebra) ([123])$", lambda m: f"{m[1]} {'i' * int(m[2])}", t)
    return next((g for g in GRADES if g.lower() == t), None)


def level_arg(text):
    got = level(text)
    if not got:
        import argparse
        raise argparse.ArgumentTypeError(f"{text!r} is not one of: {', '.join(GRADES)}")
    return got


def show_level(grade):
    """"grade 5", "kindergarten", "Mathematics I"."""
    return f"grade {grade}" if grade.isdigit() else {"K": "kindergarten", "HS": "high school"}.get(grade, grade)

NEW_SHEETS = '''"""The questions on this student's sheets. Shared helpers come from sheetlib.py;
see .claude/skills/new-assessment/by-hand.md for how to write them."""
from sheetlib import *

# Skill keys this student needs beyond the shared ones in sheetlib.SK:
# "key": ("what it checks", "3.OA.A.1", ["learning component id", ...])
SK.update({
})

# Known wrong answers: WRONG["A"] = {question number: {"wrong answer": "what went wrong"}}
WRONG = {}

# def test_a():
#     qs = []
#     v = 6 * 7
#     qs.append(Q("Work out 6 × 7", str(v), [str(v)], False, "6 × 7 = 42", "skill key"))
#     ...                                          # ten questions
#     return qs

# One entry per sheet, oldest first: ("A", test_a())
TESTS = (
)
'''


class Student:
    def __init__(self, folder):
        self.dir = folder
        info = json.loads((folder / "student.json").read_text())
        self.name, self.grade = info["name"], info["grade"]
        # What new sheets print under the title. Fixed when the student is added: it
        # is part of each sheet's fingerprint, so a rename must not touch it.
        self.printed_name = info.get("printed_name")
        self.sheets, self.tests, self.inbox = folder / "sheets.py", folder / "tests", folder / "inbox"
        self.questions, self.again = folder / "questions", folder / "ask_again.json"
        self.cache = folder / "cache"
        self.papers, self.prepared = self.cache / "papers", self.cache / "prepared"
        self.reviews, self.previews = self.cache / "reviews", self.cache / "previews"

    @property
    def flag(self):
        """What to add to a suggested command so it stays with this student."""
        return f' --student "{self.name}"' if len(everyone()) > 1 else ""


def slug(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not s:
        sys.exit(f"{name!r} cannot be used as a name: it needs a letter A-Z or a digit.")
    return s


def everyone():
    return [Student(p.parent) for p in sorted(ROOT.glob("*/student.json"))]


def find(name):
    hits = [s for s in everyone() if slug(s.name) == slug(name)]
    if not hits:
        sys.exit(f"No student called {name!r}. Students: "
                 + (", ".join(s.name for s in everyone()) or "none yet")
                 + f'\nTo add one: python3 students.py add "{name}" --grade 3')
    return hits[0]


_current = None


def current():
    """The student this run is for. Takes `--student NAME` out of sys.argv, so each
    script's own options are parsed as if it were not there."""
    global _current
    if _current:
        return _current
    name = os.environ.get("MATH_STUDENT")
    for i, a in enumerate(sys.argv[1:], 1):
        if a == "--student":
            if i + 1 >= len(sys.argv):
                sys.exit("--student needs a name")
            name = sys.argv[i + 1]
            del sys.argv[i:i + 2]
            break
        if a.startswith("--student="):
            name = a.split("=", 1)[1]
            del sys.argv[i]
            break
    if name:
        _current = find(name)
        return _current
    all_ = everyone()
    if not all_:
        sys.exit("No students yet. Add one: python3 students.py add NAME --grade 3")
    if len(all_) > 1:
        sys.exit("Which student? Add --student NAME. Students: "
                 + ", ".join(f"{s.name} ({show_level(s.grade)})" for s in all_))
    _current = all_[0]
    return _current


def _save(folder, **info):
    (folder / "student.json").write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n")


def add(name, grade):
    folder = ROOT / slug(name)
    if folder.exists():
        sys.exit(f"{folder} already exists.")
    for d in ("tests", "inbox", "cache/papers"):
        (folder / d).mkdir(parents=True)
    (folder / "sheets.py").write_text(NEW_SHEETS)
    _save(folder, name=name, grade=grade, printed_name=name)
    return Student(folder)


def main():
    import argparse
    ap = argparse.ArgumentParser(description="List, add and change students.")
    sub = ap.add_subparsers(dest="do")
    p = sub.add_parser("add"); p.add_argument("name"); p.add_argument("--grade", required=True, type=level_arg, help="K, 1-8, or a course such as 'Math 1'")
    p = sub.add_parser("grade"); p.add_argument("name"); p.add_argument("grade", type=level_arg)
    p = sub.add_parser("rename"); p.add_argument("name"); p.add_argument("new_name")
    a = ap.parse_args()
    if a.do == "add":
        s = add(a.name, a.grade)
        print(f"added {s.name}, {show_level(s.grade)} -> {s.dir}")
    elif a.do == "grade":
        s = find(a.name)
        _save(s.dir, name=s.name, grade=a.grade, printed_name=s.printed_name)
        print(f"{s.name}: {show_level(s.grade)} -> {show_level(a.grade)}")
    elif a.do == "rename":
        s = find(a.name)
        dest = ROOT / slug(a.new_name)
        if dest != s.dir and dest.exists():
            sys.exit(f"{dest} already exists.")
        _save(s.dir, name=a.new_name, grade=s.grade, printed_name=s.printed_name)
        s.dir.rename(dest)
        print(f"{s.name} -> {a.new_name}  ({dest})")
    else:
        for s in everyone():
            n = len(list(s.papers.glob("*.json")))
            t = len(list(s.tests.rglob("Math_Practice_Test_*.json")))
            print(f"{s.name:<16} {show_level(s.grade):<16} {t:>3} sheets  {n:>3} papers marked   {s.dir.relative_to(HERE)}/")
        if not everyone():
            print("No students yet. Add one: python3 students.py add NAME --grade 3")


if __name__ == "__main__":
    main()
