-- Screens 3 to 7: photographing a sheet, reading it, marking it, confirming, and
-- "this question is confusing".
--
-- Reading the handwriting needs the AI key, so it happens in the read-answers
-- server function, which stores what it read with record_readings. Marking
-- (right or wrong, and why) runs on the phone with the same mark.py as on the
-- computer, and is stored with save_marks. So a parent can set the marks of their
-- own family's papers; never another family's. (Decided December 9, 2026: one
-- marking code, identical to the computer's, rather than a second copy on the
-- server.)

-- What the server read, for one paper. Only the server calls it (service_role).
create function public.record_readings(paper uuid, readings jsonb) returns void
  language plpgsql security definer set search_path = '' as $$
  begin
    delete from public.answers where paper_id = paper;
    insert into public.answers (paper_id, number, reading, read_by, sure)
      select paper, (r ->> 'number')::smallint, r ->> 'reading', r ->> 'read_by', (r ->> 'sure')::boolean
      from jsonb_array_elements(readings) r;
  end $$;
revoke all on function public.record_readings(uuid, jsonb) from public, anon, authenticated;
grant execute on function public.record_readings(uuid, jsonb) to service_role;

-- The marks the phone worked out, for a paper of the caller's own family:
-- [{number, right, diagnosis, diagnosis_source, cause}]. A held answer not yet
-- confirmed stays unmarked; the paper is "marked" once none is left, and its
-- crops can then go.
create function public.save_marks(paper uuid, marks jsonb) returns text
  language plpgsql security definer set search_path = '' as $$
  declare held int; state text;
  begin
    if not public.is_my_paper(paper) then
      raise exception 'not your paper';
    end if;
    update public.answers a set
        "right" = case when not a.sure and a.confirmed_reading is null then null
                       else (m ->> 'right')::boolean end,
        diagnosis = m ->> 'diagnosis',
        diagnosis_source = m ->> 'diagnosis_source',
        cause = nullif(m ->> 'cause', '')
      from jsonb_array_elements(marks) m
      where a.paper_id = paper and a.number = (m ->> 'number')::smallint;
    select count(*) into held from public.answers
      where paper_id = paper and not sure and confirmed_reading is null and not voided;
    state := case when held > 0 then 'to_confirm' else 'marked' end;
    update public.papers set status = state, marked_at = case when held > 0 then null else now() end
      where id = paper;
    return state;
  end $$;
revoke all on function public.save_marks(uuid, jsonb) from public, anon;
grant execute on function public.save_marks(uuid, jsonb) to authenticated;

-- A paper can be taken again: deleting it takes its answers with it.
grant delete on public.papers to authenticated;
create policy "delete own papers" on public.papers for delete to authenticated
  using (public.is_my_sheet(sheet_id));

-- A family's own crops can be removed: a retake, or removing a child.
create policy "delete own family's photos" on storage.objects for delete to authenticated
  using (bucket_id = 'photos'
         and (storage.foldername(name))[1] in (select f::text from public.my_families() f));

-- "This question is confusing": which question, so its template can be fixed.
create table public.confusing_reports (
  id bigint generated always as identity primary key,
  family_id uuid not null references public.families on delete cascade,
  sheet_id uuid references public.sheets on delete set null,
  number smallint check (number between 1 and 10),
  standard text,
  template text,
  note text check (length(note) <= 500),
  at timestamptz not null default now()
);
alter table public.confusing_reports enable row level security;
grant select, insert on public.confusing_reports to authenticated;
grant all on public.confusing_reports to service_role;
create policy "own reports" on public.confusing_reports for select to authenticated
  using (family_id in (select public.my_families()));
create policy "report own questions" on public.confusing_reports for insert to authenticated
  with check (family_id in (select public.my_families())
              and (sheet_id is null or public.is_my_sheet(sheet_id)));
