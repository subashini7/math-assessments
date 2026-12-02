---
name: new-assessment
description: Generate the next printable math practice test for math-assessments, mixing untested foundations, skills the child has got wrong, and a few harder ones whose prerequisites are now mastered. Use when asked to create, generate or make a new test, assessment, practice sheet or paper.
---

# Generate the next assessment

Work in `math-assessments/`, with the project venv `.venv/bin/python` as `$V`
(create it with `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`).

## 0. Whose sheet is it?

```
$V students.py                        # who there is, and each one's grade
$V students.py add Maya --grade 3     # a new student
```

Every command below takes `--student NAME`. It can be left out only when there is
one student. If there are several and the request does not say which, ask; never
guess from the topic. A name that is not listed is a new student: ask for the
grade if it was not given, then add them. If the request gives a grade different
from the student's own, use `--plan --grade G` for a one-off sheet, and only run
`students.py grade` if they have moved grade.

Everything of theirs is in `students/<name>/`. The folder is git-ignored: never
commit it, and never put a child's name in a tracked file or commit message.

## 1. Ask the record what to cover

```
$V skills.py --student NAME --plan                # one sheet at the student's grade
$V skills.py --student NAME --plan --sheets 3     # a batch of 2 or 3 sheets
$V skills.py --student NAME --plan --grade 3      # a one-off sheet kept inside one grade
```

A level is K, 1–8, or a high school course: "Math 1" to "Math 3", "Algebra 1",
"Geometry", "Algebra 2", "Calculus", "AP Statistics". There is no grade 9–12: ask
which course they are taking. `HS` plans across all 192 high school standards and
is only for a student who is not on a course.

The plan already leaves out what a written answer cannot show. If a pick needs a
picture, use one from the tables in step 2. If none fits, add one to `pictures.py`
rather than describing it so fully in words that they give the answer away.

- **Interpreting and "explain what it means" parts**: offer lettered choices.
- **Kindergarten and grade 1**: one short instruction per question; an adult may
  read it aloud, so say so in your report. Plan one sheet at a time, because a
  batch runs out of kindergarten standards and spills into grade 1.
- **Matrices and long expressions**: ask for one entry, one coefficient or a value.
- **Calculus and AP Statistics** have no learning components: use an empty list in
  the skill key. Their `CALC-` and `APSTAT-` codes are ours, not official.

When asked for more than one sheet, plan them as **one batch** with
`--sheets N`, not as separate runs: a separate run sees the same marked record
and returns the same plan. The batch is planned as N × 10 picks with the quota
scaled, so no standard appears twice in it, then dealt across the sheets so each
gets its share of failures, coverage and readiness. Write each sheet's questions
from its own section of the output, one new letter per sheet.

This weighs four things, with a quota so none crowds the others out:

- **failure** (4 of 10) — wrong before. A standard wrong twice also pulls in what it rests on.
- **coverage** (3 of 10) — in the grade roster, never asked. The student's grade first, so gaps are found before they are inherited; the next grade once that runs short, rotating through the domains. A next-grade standard whose known foundations are not mastered is held back here too. Once those run out, standards already asked but with components never asked.
- **readiness** (1 of 10) — a never-asked standard from the next grade whose foundations are mastered.
- **review** (2 of 10) — spaced repetition. A skill whose last answer was right comes back once its gap is up: 2 days after one right answer in a row, then 7, 21 and 60 days. Most overdue first. Ask it fresh (new numbers, same skill), not as a copy of the last question.

Unused slots in one bucket go to the others. Mastered means **every component a
written answer can show has been asked**, and the standard is right at least twice
with no mistakes, or **three right in a row on different days since the last
mistake** - so one old slip no longer holds a skill, and everything gated on it,
back for good, but one sitting cannot clear it either. Components needing a drawing
or a free explanation are listed in `not_on_sheet` in `cache/components.json` and
do not count. `--coverage` lists what has never been asked.

**Each pick gets one question, so choose its target from the plan:** `aim at` (the
part that is failing) first, otherwise a `never asked` component. Tag the question
with that component, in a new skill key if needed - 6.NS.B.4 stayed green on nine
GCF answers because `g6gcf` was its only key.
Planning uses each paper's `date` (set by `record_paper.py` from the camera
app's file name, or the marking day).

It also prints what is **held back** and why. Honour that: a standard whose
foundations are still shaky measures the foundation, not the new skill.

`$V skills.py --student NAME --coverage` shows how much of their grade has been touched at all.

Do not override the plan silently. If you depart from it, say so and why.

**Check *why* a standard is weak before aiming questions at it.** A standard can
be weak on failures that are not about the mathematics. `5.MD.C.5` reached 0/3
with the volume arithmetic correct every time and only the units missing — a
test of volume computation would measure something already demonstrated three
times. Read the diagnoses in the student's `cache/papers/*.json`, and if the failures are
units-only, a copying slip or a blank, target the actual gap instead and say so.

## 2. Write the questions

The generator is **not** automatic — it has no templates, only hand-written
question instances. You write them. For each pick from the plan, add a `Q(...)`
to a new `test_x()` function in `students/<name>/sheets.py`, and the sheet to its
`TESTS`. That file starts with `from sheetlib import *`; `sheetlib.py` holds the
shared helpers, pictures and layout, so a change there (or in `pictures.py`) affects every student.

Rules that the build enforces or that experience has imposed:

- **Compute every answer in code**, never type it: `v = 46 * 27` then `str(v)`.
  The build asserts the answers, so a hand-arithmetic slip cannot ship.
- **Give each question a skill key** in `SK` (shared ones in `sheetlib.py`, this
  student's additions in the `SK.update` of their `sheets.py`) carrying the CCSS code and the
  Learning Commons component UUIDs. Aim at the *component* the plan names, not
  just the standard — `6.NS.B.3` bundles four operations, and testing division
  when subtraction is the weak one wastes the question.
  `cache/components.json` holds the components for every K–12 roster
  standard (Calculus and AP Statistics have none).
- **Credit both versions of a near-duplicate component.** Learning Commons often
  lists a skill twice, such as "multiply" and "multiply up to and including
  10x10". A question inside the narrower limit shows both, so list both ids; with
  only one, the other stays "never asked" and the standard is never mastered.
- **Only list wrong answers you can derive.** A guessed one attaches a confident
  explanation to something the child never did. Leaving the slot empty is fine —
  the question then asks for a reading of the working, which is more reliable.
  Prefer this child's *observed* mistakes, which are in their `cache/papers/*.json`.
- The build refuses if a "wrong" answer collides with an accepted one. It has
  already caught a real error this way.

**Picture questions.** `Q(..., figure={...})` draws a small figure at the top
right of the question box: `cubes` (a stack of unit cubes, l × w × h), `shapes`
(up to four labelled polygons), `lineplot` (x marks over a fraction number line),
`grid` (a first-quadrant grid with labelled points) or `net` (a labelled net of a
`box`, a right-triangular `wedge` or a square `pyramid`; see `net_layout`). The answer box stays
where it always is, so the photo pipeline is unchanged. Compute the answer from
the figure's own data (`is_parallelogram`, `cubes_visible`, `net_surface_area`), never from looking
at the drawing. "Write the letters" answers are marked as a set, so "C, A" and
"A and C" both match "A, C". Keep picture-question text short: the text column
is narrow and long wording runs into the Answer label. Check the preview.

Picture questions take a **written** answer: they test reading a line plot or a
grid, not making one. Give such a question only the components a written answer
can show, so the record does not claim the drawing skill was tested.

Standards whose only meaningful question needs a drawn answer (displaying data
in plots) are flagged `needs_diagram` in `cache/syllabus.json` and excluded from
coverage. Do not word around them.

`6.G.A.3` and `6.G.A.4` are askable with a written answer: a side length or a
missing vertex from given coordinates, or the surface area of a **printed** net.
Never ask the child to draw the polygon or the net; those components are in
`not_on_sheet`. For a net:
`figure={"kind": "net", "solid": "box", "l": 5, "w": 3, "h": 2, "unit": "cm"}`.

Pictures for the lower grades (the answer helper is in brackets):

| `kind` | Data | Shows |
|---|---|---|
| `clock` | `hour`, `minute` | a clock face [`clock_time`] |
| `fractions` | `shape` "bar" or "circle", `models` [{`parts`, `shaded`, `label`}] | one or two shaded wholes of the same size |
| `numberline` | `parts` per whole, `max`, `points` {"P": parts from 0} | lettered points between whole numbers |
| `bars` | `data`, `step`, `max`, `caption` | a scaled bar graph; values on or halfway between lines |
| `ruler` | `length` "9/4", `max` | an object on an inch ruler in quarters, not actual size |
| `jug` | `level`, `max`, `step`, `label_every`, `unit` | a measuring jug |
| `scale` | `value`, `max`, `step`, `label_every`, `unit` | a dial scale |
| `tiles` | `rects` [[x, y, w, h]], `grid`, `hide`, `split`, `unit` | a shape of unit squares, to count (`grid`) or with side lengths [`tile_area`, `tile_perimeter`] |

The rest are in `pictures.py`; each function's docstring lists its data. Kinds are
written as `figure={"kind": ..., ...}`. Builders (with brackets) return the whole
figure: `figure=angles([0, 35, 90], ["35°", "x"])`.

| Level | Pictures | Answer helper |
|---|---|---|
| K | `objects` (to count, in a line, array, circle or scattered), `flat` and `solids` (shapes to name), `tenframe`, `lengths`, `balance` | `object_count`, `corners` |
| 1–2 | `digital` clock, `blocks` (base ten), `coins`, `table` (also tally marks), `ruler` with `unit="cm"`, `numberline` with `label_every` | `coins_total`, `blocks_value` |
| 4 | `angles()` (also with a protractor), `lines_figure()`, `symmetry_figure()`, `hundredths` | `angle_size`, `angle_kind`, `is_symmetry_line` |
| 5–6 | `polygon()` with `triangle()`, `solids` with `dims`, `graph` (four quadrants), `numberline` with `min`, `boxplots`, `histogram`, `dotplots` | `polygon_area`, `five_numbers` |
| 7 | `crossing()`, `circle()`, `solids` with `slice`, `spinner` | `crossing_angle`, `slice_shape`, `spinner_chance` |
| 8 | `graph` with `curves`, `dots`, `polys`; `parallels()`, `right_triangle()`, `similar_pair()`, two-way `table` | `curve`, `parallels_angle`, `move` |
| High school | `graph` with `shade`, `circles`, `vectors`, `uprights`; `circle()` with `chords`; `unit_circle()`, `normal_curve()`, `venn()` | `inscribed_angle`, `curve` |

- **Diagrams are to scale.** If a child could measure the answer, say "not drawn to
  scale" and draw it with different numbers; otherwise leave it true.
- **`graph` is stretched to fill the box.** For circles, rotations, reflections or
  anything about angles, set `square=True`.
- **Axis and place labels are placed automatically,** but a crowded picture can still
  clash. Look at the preview of every picture question before handing the sheet over.

On a `tiles` shape, hide the sides the child has to work out: `hide` takes
positions in `tile_sides(fig)`. Never ask a child to measure the paper itself;
printers rescale it.

Match the reading level to the grade: for grade 3, one or two short sentences and
everyday words.

## 3. Generate

```
$V make_tests.py --student NAME     # writes only new letters into students/<name>/tests/
```

Give each new sheet that student's **next unused letter** (a new student starts at
A). Each sheet is written once, flat in their `tests/`, with the QR payload `mpt:test=<X>&h=<fingerprint>`. The
fingerprint covers what page 1 prints (title, student's name, question text, box layout), so:

- Re-running is safe. Existing sheets are left untouched, so only the new
  letters appear. The build names any whose spec is behind `sheets.py`
  (new component ids, newly observed wrong answers). `$V make_tests.py --refresh`
  rewrites those in place without invalidating the printed copy; use it only
  when that is what you want. Nothing to delete by hand.
- If a question's wording or the layout would change, the build refuses and
  writes nothing. The sheet may already be printed: put the new questions
  under a new letter instead of editing the old one.
- Letters in the first student's `tests/legacy/` (A–J, from the earlier per-run folders with
  `&v=<N>` payloads) are never regenerated. Their specs stay there so those
  QR codes still resolve, with the box layout they were printed with.

Render a preview and look at it:
`pdftoppm -png -r 110 students/<name>/tests/Math_Practice_Test_<X>.pdf students/<name>/cache/previews/Test_<X>`
(create `previews/` first). If `pdftoppm` will not run, this does page 1 on a Mac:
`sips -s format png -Z 1700 <pdf> --out <png>`

Check page 1 (the questions) and page 2 (the answer key, which also names the
skill and CCSS code per question).

## 4. Report

Say which standard and component each question targets and why it is there —
failure, coverage or readiness. Name anything from the plan you could **not**
cover and the reason. Give the paths to the PDF and the preview.
