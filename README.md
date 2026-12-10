# Math assessments

Printable 10-question math tests for a child, marked from a phone photo, feeding
a skill record that decides what the next test should cover.

For a parent, not the child: the child works on paper and never interacts with
any of this.

## The loop at a glance

```mermaid
flowchart LR
    A["1. Plan<br/>what to test next"] --> B["2. Print<br/>the sheet"]
    B --> C["3. Photograph<br/>the finished paper"]
    C --> D["4. Mark & record<br/>update the skill record"]
    D --> A
```

| Step | Who does it | In Claude Code, say… | Or run by hand |
|---|---|---|---|
| **1. Plan** the next sheet | `new_sheet.py` picks the standards and fills in the questions from templates | "make the next test" | `python3 scripts/new_sheet.py` |
| **2. Print** it | You print the PDF; the child works on page 1 | — | — |
| **3. Photograph** the finished paper | You, then drop the photo in the student's `inbox/` | — | — |
| **4. Mark & record** | OpenCV crops the answers, Claude reads them, `record_paper.py` marks against the spec | "mark the paper in the inbox" | see [step 4](#4-mark-and-record) |

The scripts call no model and need no API key. Alignment and cropping are
OpenCV, marking is arithmetic against the spec, and the reading is done by
Claude in chat. The two chat phrases trigger the skills in `.claude/skills/`:
`new-assessment` for steps 1–2 and `mark-paper` for step 4.

**Jump to:** [Getting started](#getting-started) · [Students](#students) ·
[How the next test is chosen](#choosing-the-next-test) ·
[How sure the record is](#how-sure-the-record-is) ·
[The skill graph](#seeing-the-graph) ·
[Photo tips](#dropping-in-a-photo) ·
[Files](#files)

## The loop, step by step

The images are from real papers, mostly Test K.

### 1. Plan

```
python3 scripts/new_sheet.py                  # plan the next sheet, fill it in and write the PDF
python3 scripts/new_sheet.py --sheets 3       # a batch of up to 3 sheets, no standard repeated
python3 scripts/new_sheet.py --dry            # show the questions, write nothing
python3 skills.py --plan              # only the plan: what to ask, and why
```

The plan mixes four kinds of question: skills answered **wrong** before, roster
standards **never asked**, harder standards whose foundations are now
**mastered**, and spaced **review** of skills answered right. It also lists what
it is holding back and why. Each question then comes from a template for that
standard, with new numbers, its answer and its likely mistakes worked out in code.
Every level has templates except Calculus and AP Statistics, which have no learning
components. For those two, Claude writes the questions into the student's `sheets.py`. → [How the next test is chosen](#choosing-the-next-test)

### 2. Print

```
python3 scripts/make_tests.py                 # write any sheet that has no PDF yet (new_sheet.py does this for you)
python3 scripts/make_tests.py --refresh       # also update existing specs (printed page unchanged)
```

Page 1 is for the child; page 2 is the answer key. The QR code identifies the
sheet and the exact layout of its answer boxes. Every answer is computed in
code, and a sheet that may already be printed is never changed.

<img src="docs/test_K_page1.png" alt="Page 1 of Math Practice Test K: ten questions, each with a working area and an answer box, and a QR code top right" width="480">

### 3. Photograph

Take a phone photo of the finished paper, with all four corners in frame, and
drop it in the student's `inbox/`. → [Photo tips](#dropping-in-a-photo)

### 4. Mark and record

```
python3 scripts/prepare_inbox.py                                      # straighten, read the QR, crop every box
# Claude reads the crops in chat
python3 scripts/record_paper.py <sha1> --readings '{"K1": "49.5", ...}'
python3 scripts/record_paper.py <sha1> --diagnose '{"K7": "..."}'      # if a wrong answer is unexplained
python3 scripts/review.py                                             # confirm readings flagged as unsure
python3 skills.py                                             # updated record and graphs
```

**The answer boxes.** The page is straightened on the ten printed answer boxes
and each box is cropped. These crops are what Claude reads, so a stray mark
elsewhere on the page cannot be mistaken for an answer.

<img src="docs/test_K_answer_boxes.png" alt="The ten cropped answer boxes K1 to K10" width="480">

**The working, for wrong answers.** A working region is cropped alongside each
box, because the answer alone often points at the wrong skill. Claude compares
the working with the question text from the spec. In this example from Test C
(the whole question cell), the question asks for 3.4 + 2.85 and the answer is
6.24 against 6.25. The answer alone suggests an addition error. The working
shows 2.85 copied as 2.84 and then added correctly, so the diagnosis is a
transcription slip, not a carrying or place-value gap.

<img src="docs/test_C_working_q5.png" alt="Question 5 of Test C, 'Work out 3.4 + 2.85', with the working written as 3.40 + 2.84 = 6.24 and 6.24 in the answer box" width="480">

**The review card.** One row per question: the answer box, what was read
against what was expected, how the standard and each component moved, and the
diagnosis with where it came from. A reading that is wrong in either direction
is worse than none, since a corrupted correct answer makes the next test chase
a weakness the child does not have. Readings marked unsure are held out of the
record until `review.py` confirms them.

<img src="docs/test_K_review.png" alt="Review card for Test K, 8 out of 10: per-question result, skill-record change and diagnosis">

The record then feeds the next plan, and the loop starts again.
→ [The skill graph](#seeing-the-graph) · [How sure the record is](#how-sure-the-record-is)

## Getting started

### Scope

Common Core (California) standards. The curriculum data shipped in `cache/`
covers K–12, all from the Learning Commons knowledge graph:

- **Rosters** — every grade K–8 complete, plus high school (`HS`, 192
  standards; `hs_courses` maps Algebra I, Geometry, Algebra II and Mathematics
  I–III to theirs). Every grade lists the same level of detail: the leaf
  standard. A standard with lettered parts is listed as its parts
  (`5.NF.B.5.a`, `5.NF.B.5.b`), since that is where the Coherence Map attaches
  prerequisites; a parent tested under its own code on an older sheet still
  counts for its parts. Calculus (34) and AP Statistics
  (19) are rosters of their own, coded `CALC-1.0` and `APSTAT-1.0`; the prefixes
  are ours, because California numbers both 1.0, 2.0 and so on. The Mathematical
  Practices are not included.
- **Components** — every roster standard except Calculus and AP Statistics,
  which have none in the export.
- **Prerequisites** — every roster standard, from the Coherence Map, which does
  not cover Calculus or AP Statistics.

`python3 scripts/sync_learning_commons.py --download DIR` rebuilds all three from the
public bulk export, which needs no API key. For a newer export add its number,
such as `--version v1.18.0`. Changed prerequisites are updated and printed;
components already in use are kept, because marked papers refer to them.

A sheet can be planned for any level: K–8, Mathematics I–III, Algebra I, Geometry,
Algebra II, Calculus or AP Statistics. Every level has been checked for what a
written answer cannot show: drawing, proofs and explanations, speaking or handling
objects, and software. Whole standards are in `needs_diagram`, single parts in
`not_on_sheet`, and the planner leaves both out.

`sheetlib.py` and `pictures.py` draw the pictures each level needs, from groups of
objects to count up to graphs of functions, scatter plots and circle diagrams.

### Requirements

- **Claude Code.** Claude reads the answers off the photos, and the two skills
  in `.claude/skills/` run the loop from chat.
- Nothing from Learning Commons: the curriculum data is in `cache/`, and no API key
  is used.

### Setup

Python 3, in a virtualenv inside this folder:

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt

The commands in this README write `python3` for short; use `.venv/bin/python`, or
activate the venv first.

### Students

The code and the curriculum data are shared. Each student has a folder of their
own with their sheets, photos, marked papers and graphs:

    python3 students.py add Maya --grade 3      # new student
    python3 students.py                         # list them
    python3 students.py grade Maya 4            # move up a grade
    python3 students.py rename Maya "Maya R"
    python3 students.py add Sam --grade "Math 1"   # high school goes by course

Then add `--student Maya` to any command in this README, or say "make the next
test for Maya". With one student it can be left out. With several it must be
given: nothing guesses whose record a paper belongs to.

The student's grade sets the plan: that grade first, then the next one as its
foundations are mastered. High school standards have no grades, so a high school
student is on a course: Mathematics I → II → III, or Algebra I → Geometry →
Algebra II. Grade 8 leads into Mathematics I. `--plan --grade 3` makes a one-off sheet kept inside
another grade, without changing the student's own.

Sheets for students added this way print the name under the title, and the name
is part of the QR fingerprint. Every student's letters start at A, and a photo
dropped in the wrong inbox is refused with the name of the student it belongs to.

`students/` is git-ignored, because it holds names and children's work. Back it
up some other way.

## How it decides

### Choosing the next test

    python3 skills.py --plan              # what the next sheet should ask, and why
    python3 skills.py --plan --sheets 3   # a batch of up to 3 sheets, no standard repeated
    python3 skills.py --coverage 5        # how much of a grade has been touched

Four reasons are weighed on every sheet, with a quota so none crowds the others
out (4 / 3 / 1 / 2 of ten questions; unused slots go to the others):

- **Failure** — something is known to be wrong. Retest it. If the *method* has
  failed twice, test what it rests on too. A missing unit, or a copying, carrying
  or arithmetic slip in a right method, does not count towards that, and neither
  do old mistakes once the method has been right on three different days. It goes
  back one grade at a time: grade 3 is reached only if the grade 4 skill fails too. When at
  least half the misses are units or slips, a batch asks the skill again on a
  second sheet instead, and for units it picks questions that need one.
- **Coverage** — a standard in the grade roster nobody has been asked about.
  The student's own grade first, so gaps are found before they are inherited. Then standards
  already asked with components never asked, which the plan names.
- **Readiness** — a standard from the next grade whose foundations are
  mastered. One whose foundations are still shaky is held back, and the plan
  prints what it is waiting on, because "why is this *not* on the test" is as
  useful as what is.
- **Review** — spaced repetition. A skill whose last answer was right comes
  back 2 days after one right answer in a row, then 7, 21 and 60 days. Most
  overdue first, asked with new numbers rather than as a copy. An easier skill
  asked only to check what a failing one rests on is not reviewed: answered
  right, it has done its job, and comes back only if a skill resting on it
  fails again.

Without the quota the sheet fills entirely with failures: known gaps get
re-tested and nothing new is ever discovered.

For each standard in the plan, `new_sheet.py` uses the template that covers the most
failing parts, then the most parts never asked, then the one used least. The reason
each question was chosen is saved with it and with its marked answer.

When a new template asks about a skill in a way the student has never met, the skill
can be listed in their `ask_again.json`. It then counts as not finished until a question
of that kind is marked. The earlier answers are kept.

`cache/syllabus.json` holds the rosters (see [Scope](#scope)). It also marks the
standards that **cannot** be asked on a ten-box sheet — line plots,
classifying figures, graphing on a grid — so coverage stops offering them. They
still need teaching; they need a different sheet.
### How sure the record is

A mastery figure from a handful of questions would lie — 1 out of 1 is not
"100% mastered". A standard is **mastered** only when both of these hold:

- Every component a written answer can show has been asked. 6.NS.B.4 is GCF, LCM
  and the distributive property, so nine GCF answers cannot master it. Components
  needing a drawing or a free explanation are listed in `not_on_sheet` in
  `cache/components.json` and do not count.
- It has been right twice with no mistakes, or three times in a row on different
  days since the last mistake. Answers from one sitting are one piece of evidence.

Older sheets asked some standards whole (5.MD.C.5) that are now asked by their lettered
parts (5.MD.C.5.b). A right answer on a part counts towards the parent's run and its
review date. If the parent's misses were mostly units, it counts only with the same kind
of unit: a height in cm does not settle leaving out cm³. A wrong answer stays with the
part, which is retested itself.

Otherwise it is **ok** (right so far, or recovered with parts never asked),
**shaky** (one mistake) or **weak** (two or more). Every skill also carries a
Wilson 90% interval as context, and the graph prints what each skill still needs.

Thresholds are set for how much evidence actually accumulates here: a skill gets
one or two questions per 10-question test. The cut is 58% rather than 60%
because 4/4 puts the low end at 59.65%, and missing "strong" by 0.0004 is an
artifact of where the bar sits. "Weak" lands at two wrong with nothing right,
and `skills.py` walks back to prerequisites only if the method is what failed.

### Two levels: standards and components

A standard bundles several skills. `6.NS.B.3` covers adding, subtracting,
multiplying and dividing decimals, so "4/5 on 6.NS.B.3" can mean subtraction is
broken and the other three are fine. The graph prints an "inside this standard"
block naming the weak part, and `skills.py` attaches it to the next test as a
focus.

The two levels answer different questions, and Learning Commons supplies them
from different datasets:

- **Components** (ANet, `cache/components.json`) — *which part* of a standard is
  weak. Stable UUIDs, so the same id means the same skill across tests.
- **Standards + Coherence Map** (`cache/prereqs.json`) — *what to fall back to*
  when a skill stays weak. Prerequisites exist only between standards, never
  between components.

### Standards and prerequisites

Questions carry a CCSS code and Learning Commons learning-component IDs. When a
skill fails repeatedly, `skills.py` walks back through the SAP Coherence Map to
the standards it depends on and puts the ones not yet mastered on the next test.

`prereq.py` reads them from `cache/prereqs.json`. A standard that is not there
raises rather than guessing: a wrong progression sends the next test after the
wrong skill. Learning Commons data is CC BY 4.0 — show the attribution wherever it
is displayed.

### Seeing the graph

`python3 skills.py` prints it and saves three forms in the student's `cache/`:

| | |
|---|---|
| `graph.svg` | The dependency view: arrows from each prerequisite up to what it supports. Wide, because a row holds every standard at the same depth. |
| `graph_by_grade.svg` | The same record laid out by grade and domain, **no edges**. Fits a screen, and shows coverage — every roster standard appears, dashed if never asked. |
| `graph.txt` | The text version, same as printed. |

In the SVG every arrow runs from a prerequisite **up** to what it supports. Rows
are dependency depth, not grade: a standard sits one row above the deepest
prerequisite drawn beneath it, and its grade is the small `G6` label in the
corner. Rows were originally grade-based, which looked natural but laid half the
edges flat along a row where they overlapped each other and hid their arrowheads
behind the boxes — `7.NS.A.3` alone has three grade-7 prerequisites.

A solid border means the skill has been tested; dashed means it is only in view
as a prerequisite. Colour is the status.

Part of the dependency view. Each card lists the components inside the
standard, so 6.NS.B.3 reads as mastered overall while subtracting decimals is
still 2/4. The bottom row is where the cached prerequisites run out:

<img src="docs/graph_dependency.png" alt="Dependency view: grade 5 measurement standards at the bottom, grade 6 decimals and ratios in the middle, grade 7 expressions at the top, with arrows from prerequisites up to what they support">

The by-grade view, grade 6 only. Seven of the 40 standards have been asked;
the dashed cards are the coverage gaps the planner works through, and
"no sheet format" marks the ones a ten-box sheet cannot ask:

<img src="docs/graph_grade6.svg" alt="Grade 6 standards grouped by domain, coloured by status: mastered in green, shaky in amber, never asked dashed">

In VS Code, an SVG opens in the editor directly; `.dot` needs an extension such
as *Graphviz Interactive Preview*.

## Photos

### Dropping in a photo

A photo of a finished paper: .jpg, .jpeg, .png or .webp, in `students/<name>/inbox/`. Each image
is keyed by its SHA-1, so a photo that has already been recorded is skipped;
`prepare_inbox.py --force` redoes one.

EXIF covers the orientation of most phone photos. Webcam shots are mirrored and
have to be told so, for the whole batch with `--transform mirror,ccw`, or per
file in that inbox's `orientation.json`, matched against any part of the filename:

    {"3.51": "mirror,ccw", "12.36": "mirror,cw"}

Steps are comma-separated, from `mirror`, `cw`, `ccw`, `180`.

Get all four corners of the sheet in the photo, lay the page flat and keep
fingers off the corners. If fewer than six answer boxes are found it stops and
asks for a retake rather than guessing.

School worksheets have no QR or boxes to register on, so the page is written
out as two large overlapping halves for Claude to read directly. That works,
but it is slower, so prefer generated papers. Files prefixed `corrected_` are
treated as a second pass over a paper already recorded and are skipped unless
`--include-corrected` is given.

### Alignment

The page is registered on the ten printed answer boxes, not the corner markers.
Parents do not frame photos carefully, and on the first real photo two of the
four corner markers were outside the frame — the boxes are large, spread across
the page and survive a cut-off edge. Row positions are anchored on the QR code
rather than on the topmost box found, so a missed box does not shift every
answer in that column onto the wrong question.

## Files

| | |
|---|---|
| `scripts/` | The commands: `new_sheet.py`, `make_tests.py`, `prepare_inbox.py`, `align_and_crop.py`, `record_paper.py`, `review.py`, `review_card.py`, `reading_test.py`, `sync_learning_commons.py`. Run them from the repository root, e.g. `python3 scripts/new_sheet.py --student Maya`; each adds the root to Python's path itself. `students.py` and `skills.py` stay at the root: they are commands and also the library. |
| `tests/` | `check.py` runs every check; `test_templates.py`, `test_layout.py`, `test_planner.py` and `test_core.py` are the tests it runs. |
| `index.html` | The published site's front page: links to the app and the camera page. |
| `app/` | The web app: sign in, children, and each child's next sheet, made in the browser with Python (Pyodide, in a worker) from this same repository and saved to Supabase. `bridge.py` turns the database's rows into what `core.py` expects. `make_config.py` writes `config.js` from `.env`. |
| `camera/` | The camera page that photographs a finished sheet, only once its QR has been read; `camera/step4/` is the page that measured Python on phones. |
| `.github/workflows/static.yml`, `.nojekyll` | Publish the whole repository to GitHub Pages as it is, files starting with `_` included. |
| `core.py` | The app's steps as functions that take data and return data, touching no student's files: plan, fill, draw, read the QR, crop, mark and record. The commands below are wrappers around them that read and write the files. |
| `students.py` | Adds, lists and renames students, and tells every other script whose files to use. |
| `sheetlib.py` | Shared by all sheets: skill keys, question helpers, page layout and the first pictures. |
| `pictures.py` | The other pictures, K to high school, each with a helper that works out its answer. |
| `new_sheet.py` | Makes the next sheet or batch: plans it, fills it in from templates and writes the PDF. |
| `templates/` | The question templates, one function per kind of question, kindergarten to high school. `hs.py` holds what the high school files share. |
| `test_templates.py` | Tries every template hundreds of times and lists parts that have none. |
| `test_layout.py` | Checks how the lines of a question break: no chopped words, split mixed numbers or stray choices. |
| `test_core.py` | Runs every step in `core.py` on a student's data and fails if one opens a student's file or writes any file. |
| `check.py` | Every check in one place: the tests, every saved paper marked again, every sheet drawn again against its saved fingerprint, and each student's next plan. Run it before committing. |
| `make_tests.py` | Writes each of a student's new sheets once into their `tests/`, with a QR payload fingerprinted on what page 1 prints; refuses to change a sheet that may be printed. Every answer and predictable wrong answer is computed in code, so a question the code cannot verify is rejected. Writes the PDF and the JSON spec. |
| `prepare_inbox.py` | Photo → upright page → QR → cropped answer and working regions. Pure OpenCV. |
| `align_and_crop.py` | Reads a photo and its spec, crops it with `crop.py` and writes the crops. Used by `prepare_inbox.py`. |
| `crop.py` | Registers the page on the ten printed answer boxes and cuts out every answer and working region, from an image to images. |
| `qr_read.py` | Decodes the sheet's QR, upscaling when the code is too small in the photo. Shared by the two scripts above so they agree on whether a sheet has a readable code. |
| `record_paper.py` | Takes what Claude read, marks it against the spec, writes one record per paper and renders its review card. |
| `mark.py` | The comparison rules: numeric, ¢ ↔ $, units when the question demands them. Also marks a whole paper (`mark_paper`) and adds diagnoses and causes (`attach`). |
| `review.py` | Confirms readings flagged as unsure before they count. |
| `review_card.py` | Renders a marked paper as one image: each question, what was read against what was expected, the skill, and the diagnosis. |
| `skills.py` | Aggregates every paper into a per-skill record and plans what the next test should cover. |
| `prereq.py` | Looks up standards, their prerequisites and their components in `cache/`. |
| `sync_learning_commons.py` | Rebuilds the K–12 rosters, components and prerequisites in `cache/` from the Learning Commons bulk export (no key needed). |
| `graph.py` | The knowledge graph printed after every analysis: which pathways are tested, strong, weak or never reached. `--dot` emits Graphviz, `--svg` an SVG. |

| | |
|---|---|
| `cache/syllabus.json` | The grade rosters, and which standards cannot be asked on a ten-box sheet. |
| `cache/components.json` | Learning Commons components for each standard. |
| `cache/prereqs.json` | Learning Commons prerequisites for each standard. |
| `docs/` | The example images in this README. |

Per student, in `students/<name>/`, and kept out of git because they hold the
child's name and work:

| | |
|---|---|
| `student.json` | Name and grade. |
| `questions/` | The questions on each sheet made from templates, one JSON file each. |
| `sheets.py` | The questions on sheets written by hand. |
| `ask_again.json` | Optional: skills to ask about again in a new way. |
| `tests/` | One PDF and JSON spec per sheet (`tests/legacy/v<N>/` holds the first student's earlier per-run folders, still matched by their QR codes). The spec is what marking reads, so it has to outlive the printout. |
| `inbox/` | Drop photos here (see [Photos](#photos)). |
| `cache/papers/` | One record per paper, keyed by image SHA-1. |
| `cache/prepared/` | The upright page and crops for each paper. |
| `cache/reviews/` | The review card for each paper. |
| `cache/graph.txt`, `graph.svg`, `graph_by_grade.svg` | The latest knowledge graph, rewritten by every `skills.py` run. |
