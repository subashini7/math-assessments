"""Between the app's database rows and core.py, in the browser.

The app reads a child's sheets, papers and answers from Supabase and passes them
here as plain lists of dicts; this turns them into what core.py expects and makes
the next sheets. Nothing here touches the network or a file.
"""
import base64
import html
import random

import core
import graph
import mark
import sheetlib
import skills
import templates


def papers_from_db(sheets, papers, answers):
    """The child's marked papers, in the form skills.record reads (as record_paper.py
    writes them): one dict per paper that has been read, its questions taken from
    the sheet's spec and its marks from the answers.

    An answer held for a person and not yet confirmed is kept out of the record, as
    on the computer; a question a parent marked confusing counts for nothing."""
    by_sheet = {s["id"]: s for s in sheets}
    by_paper = {}
    for a in answers:
        by_paper.setdefault(a["paper_id"], {})[a["number"]] = a
    out = []
    for p in papers:
        sheet = by_sheet.get(p["sheet_id"])
        if not sheet or p.get("status") not in ("to_confirm", "marked"):
            continue
        marks = by_paper.get(p["id"], {})
        qs = []
        # The saved question bodies carry the working and the kind of question, which
        # the spec leaves out; the planner reads a miss's working to choose checks
        bodies = {b.get("number"): b.get("body") or {} for b in sheet.get("questions") or []}
        for q in sheet["spec"].get("questions", []):
            a = marks.get(q["number"])
            if a is None:
                continue
            q = {**{k: v for k, v in bodies.get(q["number"], {}).items() if k in ("working", "name")}, **q}
            held = not a.get("sure", True) and a.get("confirmed_reading") is None
            voided = bool(a.get("voided"))
            qs.append({
                "id": q["id"], "number": q["number"], "text": q.get("text"),
                "standard": q["standard"], "skill": q.get("skill"),
                "learning_component_ids": q.get("learning_component_ids") or [],
                **{k: q[k] for k in ("template", "reason", "why", "working", "name") if q.get(k)},
                "reading": a.get("confirmed_reading") or a.get("reading"),
                "expected": q.get("answer"),
                "right": None if (held or voided) else a.get("right"),
                "diagnosis": a.get("diagnosis"), "diagnosis_source": a.get("diagnosis_source"),
                **({"cause": a["cause"]} if a.get("cause") else {}),
                "needs_review": held, "confirmed": not held,
                **({"voided": True} if voided else {}),
            })
        # The time it was photographed, for ordering papers done on the same day (the
        # import keeps the camera's time; the app records the upload's)
        out.append({"paper": sheet["letter"], "test_id": sheet["letter"], "route": "qr-crops",
                    "date": p.get("done_on") or (p.get("created_at") or "")[:10],
                    "taken": (p.get("created_at") or "")[11:19] or None, "questions": qs})
    return out


def next_sheets(level, nickname, sheets, papers, answers, how_many=1, seed=None, again=None, covered=None):
    """The next `how_many` sheets for a child: plan, fill and draw, as new_sheet.py
    and make_tests.py do on the computer.

    `sheets` are the child's saved sheets, each with "letter", "spec" and
    "questions" (the question bodies). Returns {"sheets": [...], "unmarked": [...],
    "short": None or why the plan ran short}, each sheet with its letter, seed,
    qr_payload, spec, questions (to save), a plain list for the preview, and the
    PDF as base64. `again` is the child's ask-again list (see skills.ask_again).
    `covered` is the grade-5 sections the child's class has covered (None: all).

    Sheets not marked yet count as earlier sheets of the same batch (see
    plan_after), so the new sheet asks about other things, as new_sheet.py
    --sheets does."""
    seed = seed if seed is not None else random.SystemRandom().randrange(10 ** 9)
    marked = papers_from_db(sheets, papers, answers)
    done = {p["test_id"] for p in marked}
    waiting = [s for s in sheets if s["letter"] not in done]
    covered = list(covered) if covered else None
    planned = plan_after(marked, level, how_many, again, waiting, covered)
    if len(planned["picks"]) < core.QUESTIONS_PER_SHEET * how_many:
        more = " Tick more of the sections covered in class, under Edit." if covered else ""
        return {"sheets": [], "unmarked": [], "short": (
            f"Only {len(planned['picks'])} things to ask about have questions written for them; "
            f"{core.QUESTIONS_PER_SHEET * how_many} are needed.{more}")}
    # Only sheets made from templates: a sheet written by hand has no template to
    # count, and new_sheet.py on the computer looks only at those too
    made = [s["questions"] for s in sheets if s.get("questions") and all(q.get("template") for q in s["questions"])]
    used = {s["letter"] for s in sheets}
    out = []
    for letter, qs in core.fill(planned, how_many, made, used, seed):
        spec, pdf = core.draw(letter, qs, nickname)
        out.append({
            "letter": letter, "seed": seed, "qr_payload": spec["qr_payload"], "spec": spec,
            "questions": qs,
            "preview": [{"number": i + 1, "standard": q["standard"], "reason": q["reason"], "why": q["why"],
                         "text": html.unescape(templates.wording(q["text"])), "answer": html.unescape(str(q["answer"])),
                         "picture": bool(q.get("figure"))} for i, q in enumerate(qs)],
            "pdf": base64.b64encode(pdf).decode(),
        })
    return {"sheets": out, "unmarked": sorted(s["letter"] for s in waiting), "short": None}


def plan_after(marked, level, how_many, again, waiting, covered=None):
    """The plan for `how_many` new sheets, when the sheets `waiting` have been made
    but not marked: a batch of all of them, planned together, less what the waiting
    sheets already ask. Each standard is taken off once for each time a waiting
    sheet asks it, so one a batch asks twice (a slip, practised on a second sheet)
    can still come back once. The best-placed picks are kept.

    If too few are left (the child is near the end of what has templates), the
    plan is made as if nothing were waiting: a repeat is better than no sheet."""
    need = core.QUESTIONS_PER_SHEET * how_many
    plain = core.plan(marked, level, how_many, again=again, covered=covered)
    asked = {}
    for s in waiting:
        for q in s.get("questions") or []:
            if q.get("standard"):
                asked[q["standard"]] = asked.get(q["standard"], 0) + 1
    if not asked:
        return plain
    extra = -(-sum(asked.values()) // core.QUESTIONS_PER_SHEET)       # the waiting sheets, as whole sheets
    for total in range(how_many + extra, how_many + extra + 3):        # a little wider if the plan runs short
        planned = core.plan(marked, level, total, again=again, covered=covered)
        left, keep = dict(asked), []
        for pk in planned["picks"]:
            if left.get(pk["standard"]):
                left[pk["standard"]] -= 1
            else:
                keep.append(pk)
        if len(keep) >= need:
            return {**planned, "picks": keep[:need]}
    return plain


def sheet_pdf(letter, questions, nickname, side):
    """The PDF of a sheet already saved, drawn again from its questions, as base64.
    Its fingerprint, and so its QR, come out as when it was made."""
    spec, pdf = core.draw(letter, questions, nickname, side)
    return {"qr_payload": spec["qr_payload"], "pdf": base64.b64encode(pdf).decode()}


def _qr_position(img):
    """(centre in pixels, found) of a QR that cannot be read. OpenCV often finds its
    three corner squares when the code itself is too damaged to decode (a fold
    across sheet L did that), and that position is as good as a decoded one for
    straightening the page. Not found: the top right of an upright photo, where the
    QR is printed; then the cropper insists on finding all ten answer boxes."""
    import cv2
    h, w = img.shape[:2]
    s = min(1.0, 1000 / max(h, w))
    small = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else img
    try:
        ok, pts = cv2.QRCodeDetector().detect(small)
    except (AttributeError, cv2.error):
        ok, pts = False, None
    if ok and pts is not None:
        c = pts.reshape(-1, 2).mean(0) / s
        return [float(c[0]), float(c[1])], True
    return [w * 0.88, h * 0.08], False


def crop_photo(pixels, width, height, spec, payload, centre):
    """Crop a photo of the sheet `spec`, taken by the phone, as the step 4 page does:
    RGBA pixels, and the QR the page read (payload, centre in pixels). Returns the
    ten answer crops and the working crops as base64 PNGs, keyed by question id,
    or {"ok": False, "reason": ...} saying what to do."""
    import cv2
    import numpy as np
    img = cv2.cvtColor(np.frombuffer(pixels, np.uint8).reshape(height, width, 4), cv2.COLOR_RGBA2BGR)
    if spec.get("qr_payload") != payload:
        return {"ok": False, "reason": "This photo is of a different sheet. Take it again."}
    decoded = True
    if centre is None:
        # The sheet was chosen by hand because its QR could not be read (torn, folded
        # or written on). Where the QR is still tells which way up the page is.
        centre, decoded = _qr_position(img)
    try:
        got = core.crop(img, spec, centre, decoded)
    except core.CannotCrop as e:
        # The parent gets what to do; what the cropper saw goes in "detail", for whoever
        # looks at a saved photo of it later
        return {"ok": False, "reason": "The answer boxes could not be found in this photo. Lay the page flat in "
                "even light, with the whole page in the frame, and take it again.",
                "detail": str(e).split(" -> ")[0]}
    png = lambda im: base64.b64encode(cv2.imencode(".png", im)[1].tobytes()).decode()
    return {"ok": True, "answers": {k: png(v) for k, v in got["answers"].items()},
            "working": {k: png(v) for k, v in got["working"].items()}, "quality": got["quality"]}


def mark_answers(spec, answers):
    """Marks for a paper with mark.py, as on the computer. `answers` are the database
    rows: number, reading, sure, confirmed_reading. A held answer not yet confirmed is
    left unmarked. Returns [{number, right, diagnosis, diagnosis_source, cause}]."""
    by_number = {a["number"]: a for a in answers}
    readings, held = {}, []
    for q in spec["questions"]:
        a = by_number.get(q["number"]) or {}
        readings[q["id"]] = a.get("confirmed_reading") if a.get("confirmed_reading") is not None else (a.get("reading") or "")
        if not a.get("sure", True) and a.get("confirmed_reading") is None:
            held.append(q["id"])
    paper = mark.mark_paper(spec, readings, unsure=held)
    return [{"number": q["number"], "right": q["right"], "diagnosis": q["diagnosis"],
             "diagnosis_source": q["diagnosis_source"], **({"cause": q["cause"]} if q.get("cause") else {})}
            for q in paper["questions"]]


def progress(level, sheets, papers, answers, again=None):
    """What the record says, for the progress screen: each standard asked, with its
    status and counts; how much of the child's grade has been tried; and what the
    next sheet would ask about, and why."""
    marked = papers_from_db(sheets, papers, answers)
    rec = skills.record(marked, again)
    rows = [{"standard": code, "status": skills.status(r), "right": r["right"], "wrong": r["wrong"],
             "skill": r.get("description"), "why_wrong": list(dict.fromkeys(r["diagnoses"]))[-2:]}
            for code, r in sorted(rec.items())]
    cover = skills.coverage(rec, level) or []
    nxt = core.plan(marked, level, 1, again=again)
    return {"standards": rows,
            "grade_total": len(cover), "grade_tried": sum(1 for c in cover if c["n"]),
            "next": [{"standard": p["standard"], "reason": p["reason"], "why": p["why"]} for p in nxt["picks"]]}


def progress_svg(level, sheets, papers, answers, again=None):
    """The record as pictures, the same graph.py draws on the computer
    (cache/graph_by_grade.svg and cache/graph.svg): by grade, which fits a
    screen, and the wide dependency view."""
    marked = papers_from_db(sheets, papers, answers)
    rec, comp = skills.record(marked, again), skills.component_record(marked)
    return {"by_grade": graph.to_svg_by_grade(rec, comp, grades=(level,)), "dependencies": graph.to_svg(rec, comp)}
