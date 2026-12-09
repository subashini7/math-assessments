# Writing a sheet by hand

Only for Calculus and AP Statistics, which have no question templates, or when someone
asks for a question no template asks. Read step 0 of `SKILL.md` first;
`$V` is the project venv's Python.

## 1. Plan

```
$V skills.py --student NAME --plan                # one sheet at the student's level
$V skills.py --student NAME --plan --sheets 3     # a batch of 2 or 3 sheets
$V skills.py --student NAME --plan --grade 8      # a one-off sheet kept inside one level
```

Plan several sheets as one batch, not as separate runs: a separate run sees the same
record and returns the same plan. Write each sheet from its own section of the output.

The plan already leaves out what a written answer cannot show. If a pick needs a
picture, use one from the tables below. If none fits, add one to `pictures.py`
rather than describing it so fully in words that they give the answer away.

- **Interpreting and "explain what it means" parts**: offer lettered choices.
- **Kindergarten and grade 1**: one short instruction per question; an adult may
  read it aloud, so say so in your report. Plan one sheet at a time, because a
  batch runs out of kindergarten standards and spills into grade 1.
- **Matrices and long expressions**: ask for one entry, one coefficient or a value.
- **Calculus and AP Statistics** have no learning components: use an empty list in
  the skill key. Their `CALC-` and `APSTAT-` codes are ours, not official.

**Each pick gets one question, so choose its target from the plan:** `aim at` (the
part that is failing) first, otherwise a `never asked` component. Tag the question
with that component, in a new skill key if needed - 6.NS.B.4 stayed green on nine
GCF answers because `g6gcf` was its only key.

**Check why a standard is weak before aiming at it.** Some failures are not about the
mathematics: a missing unit, a copying slip, a blank. The diagnoses are in the student's
`cache/papers/*.json`. Aim at the real gap, and say so.

Follow the plan, including what it holds back. If you depart from it, say so and why.

## 2. Write the questions

For each pick add a `Q(...)` to a new `test_x()` function in
`students/<name>/sheets.py`, and the sheet to its `TESTS`. That file starts with
`from sheetlib import *`. `sheetlib.py` and `pictures.py` hold the shared helpers,
so a change there affects every student.

If the same kind of question will be wanted again, write a template instead
(`templates/grade*.py`, one function each, checked by `test_templates.py`).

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
$V scripts/make_tests.py --student NAME     # writes only new letters into students/<name>/tests/
```

Give each new sheet that student's **next unused letter** (a new student starts at
A). Each sheet is written once, flat in their `tests/`, with the QR payload `mpt:test=<X>&h=<fingerprint>`. The
fingerprint covers what page 1 prints (title, student's name, question text, box layout), so:

- Re-running is safe. Existing sheets are left untouched, so only the new
  letters appear. The build names any whose spec is behind `sheets.py`
  (new component ids, newly observed wrong answers). `$V scripts/make_tests.py --refresh`
  rewrites those in place without invalidating the printed copy; use it only
  when that is what you want. Nothing to delete by hand.
- If a question's wording or the layout would change, the build refuses and
  writes nothing. The sheet may already be printed: put the new questions
  under a new letter instead of editing the old one.
- Letters in the first student's `tests/legacy/` (A–J, from the earlier per-run folders with
  `&v=<N>` payloads) are never regenerated. Their specs stay there so those
  QR codes still resolve, with the box layout they were printed with.

Then look at the pages and report, as in steps 2 and 3 of `SKILL.md`.
