---
name: new-assessment
description: Make the next printable math practice sheet (or a batch of up to three) for a student in math-assessments, planned from their record and filled from question templates. Use when asked to create, generate or make a new test, assessment, assignment, practice sheet or paper.
---

# Make the next sheets

Work in `math-assessments/`, with the project venv `.venv/bin/python` as `$V`
(create it with `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`).

`new_sheet.py` plans the sheet, fills it from the templates in `templates/` and writes
the PDF. Every level from kindergarten to high school has templates except Calculus and
AP Statistics. For those two, follow [by-hand.md](by-hand.md) instead of step 1.

## 0. Whose sheet is it?

```
$V students.py                        # who there is, and each one's level
$V students.py add Maya --grade 3     # a new student
```

Every command takes `--student NAME`. It can be left out only when there is one
student. If there are several and the request does not say which, ask; never guess
from the topic. A name that is not listed is a new student: ask for the grade if it
was not given, then add them. High school goes by course ("Math 1", "Algebra 1",
"Geometry"), not by grade.

Check for finished work first. If photos in their `inbox/` have not been recorded,
offer to mark those before planning, because the plan depends on them.

`students/` is git-ignored: never commit it, and never put a child's name in a
tracked file or commit message.

## 1. Make the sheets

```
$V scripts/new_sheet.py --student NAME --dry --seed 7          # show the questions, write nothing
$V scripts/new_sheet.py --student NAME --seed 7                # the same sheet, written
$V scripts/new_sheet.py --student NAME --sheets 3 --seed 7     # a batch, planned together
$V scripts/new_sheet.py --student NAME --grade 3 --seed 7      # a one-off kept inside one grade
```

Do a `--dry` run with a seed, read every question as the child would, then run it again
with the same seed. The same seed gives the same sheet as long as the record, the
templates and the sheets made so far have not changed.

- **Several sheets go in one batch** (`--sheets`), not separate runs. A separate run
  sees the same record and asks about the same things.
- **`--grade` is for a one-off.** Run `students.py grade` only if they have moved up.
- **A bad question is a bad template.** Fix it in `templates/grade*.py`, run
  `$V tests/test_templates.py`, and do the dry run again. Do not edit the saved question.
- **"Only N standards to ask about have question templates"** means the plan ran short.
  Make fewer sheets. If it names standards without a template, write one. If it names
  none, the student has nearly run out at this level: suggest moving them up, and do
  not change their level without being asked.
- **"Test X not marked yet"** means an earlier sheet has not come back, so this plan
  may ask some of the same things again. Say so in the report.

The plan weighs what went wrong before, what has never been asked (or not in this way),
what they are newly ready for, and review. The README explains how. Do not override it
silently: if you depart from it, say so and why.

## 2. Look at the pages

```
$V scripts/make_tests.py --student NAME       # should say "nothing new to write"
mkdir -p students/NAME/cache/previews
pdftoppm -png -r 110 students/NAME/tests/Math_Practice_Test_X.pdf students/NAME/cache/previews/Test_X
```

`students/NAME` is the folder `students.py` lists. If `pdftoppm` will not run, this does
page 1 on a Mac: `sips -s format png -Z 1700 <pdf> --out <png>`.

Look at page 1 of every sheet for pictures that clash, equations split across lines and
choices that run together. The tests check that text fits, not that it reads well.

To redo a sheet **that has not been printed**, fix the template, delete that sheet's
`questions/X.json` and its PDF and JSON in `tests/`, and make it again. Redo a whole
batch together, so that no standard repeats. Once a sheet may have been printed, never
delete or change it: its QR code has to keep matching the paper. Make a new one instead.

## 3. Report

Give a link to each PDF, and say that page 1 is for the child and page 2 is the answer
key. Say briefly why the questions were chosen: how many went wrong before, are new, or
are review. Name anything the plan wanted that could not be asked, and why. For
kindergarten and grade 1, say that an adult may need to read the questions aloud.
