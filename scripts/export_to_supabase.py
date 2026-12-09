"""Write a SQL script that puts a student's sheets and marked papers into Supabase,
for the child of the same name there.

    python3 scripts/export_to_supabase.py --student student2

Writes students/<name>/supabase_import.sql. Run it in the Supabase SQL Editor. It
holds the child's answers, so it stays in students/, which git does not commit.

What the script does, in one transaction:
  - finds the one child whose nickname is the student's printed name, and stops
    if there is not exactly one;
  - deletes that child's sheets in Supabase, with their questions, papers and
    answers (sheets made in the app while trying it);
  - adds every sheet made from templates, with its questions, and every marked
    paper with its answers: readings, marks, diagnoses and causes.

Sheets written by hand (sheets.py) and the oldest sheets under tests/legacy/ are
not exported; the app plans only from sheets made from templates.
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent.parent))   # the library is in the repository root
import argparse, json, uuid

import skills
import students


def collect(who):
    """(child name, sheets, papers, answers) as rows for the app's tables."""
    sheets, by_spec = [], {}
    for f in sorted(who.questions.glob("*.json")):
        letter = f.stem
        spec_file = who.tests / f"Math_Practice_Test_{letter}.json"
        if not spec_file.exists():
            continue                                   # made, but never written out
        made = json.loads(f.read_text())
        spec = json.loads(spec_file.read_text())
        sid = str(uuid.uuid4())
        sheets.append({
            "id": sid, "letter": letter, "qr_payload": spec["qr_payload"], "spec": spec,
            "seed": made.get("seed"), "made_at": (made.get("made") or "") + "T12:00:00Z" if made.get("made") else None,
            "questions": [{"number": i + 1, "standard": q["standard"], "template": q.get("template"),
                           "reason": q.get("reason"), "body": q} for i, q in enumerate(made["questions"])],
        })
        by_spec[spec_file.name] = sid
    papers, answers = [], []
    for p in skills.load_papers(who):
        sid = by_spec.get(p.get("spec"))
        if p.get("route") != "qr-crops" or sid is None:
            continue
        pid = str(uuid.uuid4())
        qs = p["questions"]
        held = [q for q in qs if q.get("needs_review") and not q.get("confirmed")]
        papers.append({"id": pid, "sheet_id": sid, "status": "to_confirm" if held else "marked",
                       "done_on": p.get("date"), "created_at": (p.get("date") or "") + "T12:00:00Z",
                       "marked_at": None if held else (p.get("date") or "") + "T12:00:00Z"})
        for q in qs:
            answers.append({
                "paper_id": pid, "number": q["number"], "reading": q.get("reading"), "read_by": "claude",
                "sure": not (q.get("needs_review") and not q.get("confirmed")),
                "right": q.get("right"), "diagnosis": q.get("diagnosis"),
                "diagnosis_source": q.get("diagnosis_source"), "cause": q.get("cause"),
                "voided": bool(q.get("voided")),
            })
    return who.printed_name, sheets, papers, answers


def sql(child, sheets, papers, answers):
    """The script, with the data as JSON inside dollar quotes, so nothing needs escaping."""
    def blob(rows):
        text = json.dumps(rows, ensure_ascii=False)
        assert "$data$" not in text
        return f"$data${text}$data$::jsonb"
    sheet_rows = [{k: v for k, v in s.items() if k != "questions"} for s in sheets]
    question_rows = [{"sheet_id": s["id"], **q} for s in sheets for q in s["questions"]]
    name = child.replace("'", "''")
    return f"""-- Puts {child}'s sheets and marked papers into Supabase, for the child called
-- '{name}'. Made by scripts/export_to_supabase.py. Replaces that child's sheets in
-- Supabase (with their questions, papers and answers). One transaction: all or nothing.
do $import$
declare
  child uuid;
  found int;
begin
  select count(*) into found from public.children where nickname = '{name}';
  if found <> 1 then
    raise exception 'expected one child called {name}, found %', found;
  end if;
  select id into child from public.children where nickname = '{name}';

  delete from public.sheets where child_id = child;

  insert into public.sheets (id, child_id, letter, qr_payload, spec, seed, made_at)
  select r.id, child, r.letter, r.qr_payload, r.spec, r.seed, coalesce(r.made_at, now())
  from jsonb_to_recordset({blob(sheet_rows)})
    as r(id uuid, letter text, qr_payload text, spec jsonb, seed bigint, made_at timestamptz);

  insert into public.questions (sheet_id, number, standard, template, reason, body)
  select r.sheet_id, r.number, r.standard, r.template, r.reason, r.body
  from jsonb_to_recordset({blob(question_rows)})
    as r(sheet_id uuid, number smallint, standard text, template text, reason text, body jsonb);

  insert into public.papers (id, sheet_id, status, done_on, created_at, marked_at)
  select r.id, r.sheet_id, r.status, r.done_on, r.created_at, r.marked_at
  from jsonb_to_recordset({blob(papers)})
    as r(id uuid, sheet_id uuid, status text, done_on date, created_at timestamptz, marked_at timestamptz);

  insert into public.answers (paper_id, number, reading, read_by, sure, "right", diagnosis, diagnosis_source, cause, voided)
  select r.paper_id, r.number, r.reading, r.read_by, r.sure, r."right", r.diagnosis, r.diagnosis_source, r.cause, r.voided
  from jsonb_to_recordset({blob(answers)})
    as r(paper_id uuid, number smallint, reading text, read_by text, sure boolean, "right" boolean,
         diagnosis text, diagnosis_source text, cause text, voided boolean);

  raise notice '{name}: % sheets, % questions, % papers, % answers',
    {len(sheets)}, {len(question_rows)}, {len(papers)}, {len(answers)};
end
$import$;
"""


def main():
    who = students.current()
    argparse.ArgumentParser(description=__doc__.split("\n")[0]).parse_args()
    child, sheets, papers, answers = collect(who)
    out = who.dir / "supabase_import.sql"
    out.write_text(sql(child, sheets, papers, answers))
    print(f"{len(sheets)} sheets, {len(papers)} marked papers, {len(answers)} answers -> {out}")


if __name__ == "__main__":
    main()
