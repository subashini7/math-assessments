"""Between the app's database rows and core.py, in the browser.

The app reads a child's sheets, papers and answers from Supabase and passes them
here as plain lists of dicts; this turns them into what core.py expects and makes
the next sheets. Nothing here touches the network or a file.
"""
import base64
import html
import random

import core
import sheetlib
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
        for q in sheet["spec"].get("questions", []):
            a = marks.get(q["number"])
            if a is None:
                continue
            held = not a.get("sure", True) and a.get("confirmed_reading") is None
            voided = bool(a.get("voided"))
            qs.append({
                "id": q["id"], "number": q["number"], "text": q.get("text"),
                "standard": q["standard"], "skill": q.get("skill"),
                "learning_component_ids": q.get("learning_component_ids") or [],
                **{k: q[k] for k in ("template", "reason", "why") if q.get(k)},
                "reading": a.get("confirmed_reading") or a.get("reading"),
                "expected": q.get("answer"),
                "right": None if (held or voided) else a.get("right"),
                "diagnosis": a.get("diagnosis"), "diagnosis_source": a.get("diagnosis_source"),
                **({"cause": a["cause"]} if a.get("cause") else {}),
                "needs_review": held, "confirmed": not held,
                **({"voided": True} if voided else {}),
            })
        out.append({"paper": sheet["letter"], "test_id": sheet["letter"], "route": "qr-crops",
                    "date": p.get("done_on") or (p.get("created_at") or "")[:10], "questions": qs})
    return out


def next_sheets(level, nickname, sheets, papers, answers, how_many=1, seed=None):
    """The next `how_many` sheets for a child: plan, fill and draw, as new_sheet.py
    and make_tests.py do on the computer.

    `sheets` are the child's saved sheets, each with "letter", "spec" and
    "questions" (the question bodies). Returns {"sheets": [...], "unmarked": [...],
    "short": None or why the plan ran short}, each sheet with its letter, seed,
    qr_payload, spec, questions (to save), a plain list for the preview, and the
    PDF as base64."""
    seed = seed if seed is not None else random.SystemRandom().randrange(10 ** 9)
    marked = papers_from_db(sheets, papers, answers)
    planned = core.plan(marked, level, how_many)
    if len(planned["picks"]) < core.QUESTIONS_PER_SHEET * how_many:
        return {"sheets": [], "unmarked": [], "short": (
            f"Only {len(planned['picks'])} things to ask about have questions written for them; "
            f"{core.QUESTIONS_PER_SHEET * how_many} are needed.")}
    done = {p["test_id"] for p in marked}
    made = [s["questions"] for s in sheets if s.get("questions")]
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
    return {"sheets": out, "unmarked": sorted(s["letter"] for s in sheets if s["letter"] not in done),
            "short": None}


def sheet_pdf(letter, questions, nickname, side):
    """The PDF of a sheet already saved, drawn again from its questions, as base64.
    Its fingerprint, and so its QR, come out as when it was made."""
    spec, pdf = core.draw(letter, questions, nickname, side)
    return {"qr_payload": spec["qr_payload"], "pdf": base64.b64encode(pdf).decode()}
