"""Write one student's practice sheets: a PDF and a matching JSON spec each.

    python3 scripts/make_tests.py --student Maya             # only sheets not written yet
    python3 scripts/make_tests.py --student Maya --refresh   # also update existing specs

The questions come from students/<name>/sheets.py (written by hand) and
students/<name>/questions/ (filled in by new_sheet.py), everything else from sheetlib.py.
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent.parent))   # the library is in the repository root
import runpy

import students
from sheetlib import *

WHO = students.current()
# Every sheet lives once, flat in the student's tests/, and is never overwritten with different
# printed content. Its QR payload is `mpt:test=<letter>&h=<fingerprint>`, where
# the fingerprint covers exactly what is printed on page 1 - title, question text
# and the box layout the crops rely on. Re-running the generator therefore writes
# only letters it has not written yet, and refuses to change a sheet that may
# already be in a child's hands. `--refresh` also rewrites the existing sheets, to
# carry new answers and known mistakes into their specs (page 1 comes out identical).
OUT = WHO.tests
LEGACY = OUT / "legacy"
OUT.mkdir(parents=True, exist_ok=True)


def legacy_letters():
    return {m.group(1) for f in LEGACY.rglob("Math_Practice_Test_*.json")
            if (m := re.fullmatch(r"Math_Practice_Test_(\w+)\.json", f.name))}


_sheets = runpy.run_path(str(WHO.sheets))
TESTS = tuple(_sheets["TESTS"])
for f in sorted(WHO.questions.glob("*.json"), key=lambda f: (len(f.stem), f.stem)):
    qs = json.loads(f.read_text())["questions"]
    for q in qs:
        q["skill"] = q["template"]
        SK[q["skill"]] = (q["name"], q["standard"], q["parts"])
    TESTS += ((f.stem, qs),)
finish(TESTS, _sheets["WRONG"])
assert len({code for code, _ in TESTS}) == len(TESTS), "two sheets share a letter"

# Decide everything before writing anything, so one refused letter leaves
# the student's tests/ exactly as it was.
REFRESH = "--refresh" in sys.argv[1:]
legacy = legacy_letters()
plan, refused, stale = [], [], []
for code, qs in TESTS:
    if code in legacy:
        continue                                   # printed under the old &v= scheme
    path = OUT / f"Math_Practice_Test_{code}.json"
    saved = json.loads(path.read_text()) if path.exists() else {}
    # An existing sheet keeps the layout it was printed with.
    spec = build_spec(code, qs, WHO.printed_name, saved.get("side", M) if saved else SIDE)
    old = saved.get("fingerprint")
    if old and old != spec["fingerprint"]:
        refused.append(f"  Test {code}: page 1 would change ({old} -> {spec['fingerprint']}). "
                       "It may already be printed - put the new questions under a new letter.")
        continue
    if old and not REFRESH and path.with_suffix(".pdf").exists():
        if saved != json.loads(json.dumps(spec)):   # as it reads back from disk
            stale.append(code)
        continue
    plan.append((code, qs, spec, "refreshed" if old else "new"))
if refused:
    sys.exit("Refusing to overwrite a sheet whose printed content changed:\n" + "\n".join(refused))

for code, qs, spec, what in plan:
    pdf = OUT / f"Math_Practice_Test_{code}.pdf"
    pdf.write_bytes(render_pdf(code, qs, spec))
    (OUT / f"Math_Practice_Test_{code}.json").write_text(
        json.dumps(spec, indent=2, ensure_ascii=False))
    print(f"{what:<9} {pdf}  ({spec['qr_payload']})")
if not plan:
    print("nothing new to write")
if stale:
    print(f"specs behind make_tests.py (run with --refresh to update): {', '.join(stale)}")
skipped = sorted(code for code, _ in TESTS if code in legacy)
if skipped:
    print(f"untouched (printed under the old scheme, specs in {LEGACY}): {', '.join(skipped)}")
