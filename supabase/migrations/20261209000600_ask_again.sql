-- A child's "ask again" list (see skills.ask_again): skills answered before, but
-- never in the way a newer question template asks. The planner counts a listed
-- part as not yet asked until a question from that template is marked. Only the
-- import from the computer (scripts/export_to_supabase.py) sets it; a parent can
-- read it with their child (the table's select grant) but not change it (the update
-- grant is nickname and level only).
alter table public.children add column ask_again jsonb not null default '[]'::jsonb;
