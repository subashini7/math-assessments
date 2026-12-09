-- Save a sheet and its ten questions together: either both are saved or neither.
-- Saved separately, a failure in between would leave a sheet with no questions,
-- which the planner would count as asked and the photo step could not mark.
--
-- It runs as the caller (security invoker), so the access rules decide, exactly as
-- for a direct insert: a parent can save a sheet only for their own child.

create function public.save_sheet(child uuid, letter text, qr_payload text, spec jsonb,
                                  seed bigint, questions jsonb)
  returns uuid
  language plpgsql security invoker set search_path = '' as $$
  declare sheet uuid;
  begin
    if jsonb_typeof(questions) <> 'array' or jsonb_array_length(questions) <> 10 then
      raise exception 'a sheet has 10 questions';
    end if;
    insert into public.sheets (child_id, letter, qr_payload, spec, seed)
      values (child, letter, qr_payload, spec, seed)
      returning id into sheet;
    insert into public.questions (sheet_id, number, standard, template, reason, body)
      select sheet, (n)::smallint, q ->> 'standard', q ->> 'template', q ->> 'reason', q
      from jsonb_array_elements(questions) with ordinality as t(q, n);
    return sheet;
  end $$;

revoke all on function public.save_sheet(uuid, text, text, jsonb, bigint, jsonb) from public, anon;
grant execute on function public.save_sheet(uuid, text, text, jsonb, bigint, jsonb) to authenticated;
