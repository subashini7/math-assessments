-- The app's tables, and who may see and change each row.
--
-- Every row belongs to one family, through the child it is about. A family sees and
-- changes only its own rows, and that is enforced here, by row level security, not
-- only by the screens: a signed-in parent calling the database directly gets the
-- same answer as the app would show them.
--
-- Who writes what:
--   a parent (role authenticated): their family, via start_family(); their
--     children; the sheets they make; a paper when they upload a photo; and, on a
--     held answer, what it really says, or that the question was confusing.
--   the server (role service_role, which bypasses these rules): readings, marks,
--     diagnoses and causes. A parent cannot set an answer right or wrong.
--   nobody signed out (role anon): nothing.
--
-- Nothing about a child beyond a nickname and a level is stored.

-- ---------------------------------------------------------------- tables

create table public.families (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz not null default now()
);

-- Who belongs to a family. Two parents can share one; inviting the second is
-- done by the server, so there is no way to add yourself to another family.
create table public.family_members (
  family_id uuid not null references public.families on delete cascade,
  user_id uuid not null references auth.users on delete cascade,
  primary key (family_id, user_id)
);
create index on public.family_members (user_id);

create table public.children (
  id uuid primary key default gen_random_uuid(),
  family_id uuid not null references public.families on delete cascade,
  -- A first name or nickname, as printed on the sheet. Nothing else.
  nickname text not null check (length(btrim(nickname)) between 1 and 30),
  -- The same levels as students.py: a grade, then a course from high school.
  level text not null check (level in (
    'K', '1', '2', '3', '4', '5', '6', '7', '8',
    'Mathematics I', 'Mathematics II', 'Mathematics III',
    'Algebra I', 'Geometry', 'Algebra II', 'Calculus', 'AP Statistics', 'HS')),
  created_at timestamptz not null default now()
);
create index on public.children (family_id);

-- One printed sheet. Its spec is what marking reads (answers, accepted forms, box
-- positions), so it never changes once made: there is no update rule.
create table public.sheets (
  id uuid primary key default gen_random_uuid(),
  child_id uuid not null references public.children on delete cascade,
  letter text not null check (letter ~ '^[A-Z]{1,3}$'),
  qr_payload text not null,         -- mpt:test=<letter>&h=<fingerprint>
  spec jsonb not null,              -- as make_tests.py writes it
  seed bigint,                      -- the seed new_sheet.py used
  made_at timestamptz not null default now(),
  unique (child_id, letter),
  unique (child_id, qr_payload)
);

-- The questions on a sheet as they came from the templates, with why each was
-- asked. The planner reads these to avoid asking the same thing twice.
create table public.questions (
  sheet_id uuid not null references public.sheets on delete cascade,
  number smallint not null check (number between 1 and 10),
  standard text not null,
  template text,
  reason text,                      -- failure, coverage, readiness, review
  body jsonb not null,              -- text, answer, accepted forms, figure, wrong answers
  primary key (sheet_id, number)
);

-- A photographed sheet, and where marking it has got to.
create table public.papers (
  id uuid primary key default gen_random_uuid(),
  sheet_id uuid not null references public.sheets on delete cascade,
  status text not null default 'uploaded' check (status in (
    'uploaded',                     -- photo in storage, not read yet
    'cannot_crop',                  -- the reason is in `problem`
    'to_confirm',                   -- read; some answers wait for a person
    'marked')),                     -- every answer settled
  problem text,
  -- Where the photo is in the private "photos" bucket: <family id>/<paper id>.jpg.
  -- The server deletes the photo and clears this once the paper is marked.
  photo_path text,
  done_on date,                     -- from the camera's file name, else the upload day
  created_at timestamptz not null default now(),
  marked_at timestamptz
);
create index on public.papers (sheet_id);

-- What was written in each answer box, and the mark.
create table public.answers (
  paper_id uuid not null references public.papers on delete cascade,
  number smallint not null check (number between 1 and 10),
  reading text,                     -- what the reader saw
  read_by text,                     -- haiku, opus or person
  sure boolean not null default true,         -- false: held for a person
  confirmed_reading text,           -- what the person says it really says
  "right" boolean,                  -- null while held
  diagnosis text,
  diagnosis_source text,            -- spec, or read from the working
  cause text check (cause in ('units', 'slip')),
  voided boolean not null default false,      -- "this question is confusing"
  primary key (paper_id, number)
);

-- One row each time a family sends a photo to be read, for the daily limit. The
-- server checks it before calling the reader; the AI key never leaves the server.
create table public.reading_requests (
  id bigint generated always as identity primary key,
  family_id uuid not null references public.families on delete cascade,
  paper_id uuid references public.papers on delete set null,
  at timestamptz not null default now()
);
create index on public.reading_requests (family_id, at);

-- Answers waiting for a person, for the confirm screen. security_invoker makes
-- the view apply the reader's own access rules, not its owner's.
create view public.readings_to_confirm with (security_invoker = true) as
  select a.paper_id, a.number, a.reading, a.read_by, p.sheet_id, s.child_id
  from public.answers a
  join public.papers p on p.id = a.paper_id
  join public.sheets s on s.id = p.sheet_id
  where not a.sure and a.confirmed_reading is null and not a.voided;

-- ---------------------------------------------------------------- ownership
-- Each answers one question for the person signed in. They are security definer so
-- they can look across tables without the rules below calling each other in a loop;
-- each only ever reports on auth.uid()'s own family.

create function public.my_families() returns setof uuid
  language sql stable security definer set search_path = '' as $$
    select family_id from public.family_members where user_id = auth.uid()
  $$;

create function public.is_my_child(child uuid) returns boolean
  language sql stable security definer set search_path = '' as $$
    select exists (
      select 1 from public.children c
      join public.family_members m on m.family_id = c.family_id
      where c.id = child and m.user_id = auth.uid())
  $$;

create function public.is_my_sheet(sheet uuid) returns boolean
  language sql stable security definer set search_path = '' as $$
    select exists (
      select 1 from public.sheets s
      join public.children c on c.id = s.child_id
      join public.family_members m on m.family_id = c.family_id
      where s.id = sheet and m.user_id = auth.uid())
  $$;

create function public.is_my_paper(paper uuid) returns boolean
  language sql stable security definer set search_path = '' as $$
    select exists (
      select 1 from public.papers p
      join public.sheets s on s.id = p.sheet_id
      join public.children c on c.id = s.child_id
      join public.family_members m on m.family_id = c.family_id
      where p.id = paper and m.user_id = auth.uid())
  $$;

-- A new parent's first call: their family, made if they have none yet.
create function public.start_family() returns uuid
  language plpgsql security definer set search_path = '' as $$
  declare fam uuid;
  begin
    if auth.uid() is null then
      raise exception 'sign in first';
    end if;
    select family_id into fam from public.family_members where user_id = auth.uid() limit 1;
    if fam is null then
      insert into public.families default values returning id into fam;
      insert into public.family_members (family_id, user_id) values (fam, auth.uid());
    end if;
    return fam;
  end $$;

-- ---------------------------------------------------------------- privileges
-- Start from nothing, then grant each role exactly what it needs. Supabase grants
-- everything on new tables by default; the row rules below would still hold, but
-- table grants are the first line.

revoke all on all tables in schema public from anon, authenticated, public;
revoke all on all functions in schema public from anon, authenticated, public;

grant select on public.families, public.family_members, public.children, public.sheets,
  public.questions, public.papers, public.answers, public.reading_requests,
  public.readings_to_confirm to authenticated;
grant insert, update (nickname, level), delete on public.children to authenticated;
grant delete on public.families to authenticated;
grant insert on public.sheets, public.questions to authenticated;
grant insert (sheet_id, photo_path, done_on) on public.papers to authenticated;
grant update (confirmed_reading, voided) on public.answers to authenticated;
grant execute on function public.my_families(), public.is_my_child(uuid), public.is_my_sheet(uuid),
  public.is_my_paper(uuid), public.start_family() to authenticated;

grant all on all tables in schema public to service_role;
grant execute on all functions in schema public to service_role;

-- ---------------------------------------------------------------- row rules

alter table public.families enable row level security;
alter table public.family_members enable row level security;
alter table public.children enable row level security;
alter table public.sheets enable row level security;
alter table public.questions enable row level security;
alter table public.papers enable row level security;
alter table public.answers enable row level security;
alter table public.reading_requests enable row level security;

create policy "own family" on public.families for select to authenticated
  using (id in (select public.my_families()));
-- Deleting the family deletes every child, sheet, paper and answer in it.
create policy "delete own family" on public.families for delete to authenticated
  using (id in (select public.my_families()));

create policy "own family's members" on public.family_members for select to authenticated
  using (family_id in (select public.my_families()));

create policy "own children" on public.children for select to authenticated
  using (family_id in (select public.my_families()));
create policy "add own children" on public.children for insert to authenticated
  with check (family_id in (select public.my_families()));
create policy "change own children" on public.children for update to authenticated
  using (family_id in (select public.my_families()))
  with check (family_id in (select public.my_families()));
create policy "delete own children" on public.children for delete to authenticated
  using (family_id in (select public.my_families()));

create policy "own sheets" on public.sheets for select to authenticated
  using (public.is_my_child(child_id));
create policy "add own sheets" on public.sheets for insert to authenticated
  with check (public.is_my_child(child_id));

create policy "own questions" on public.questions for select to authenticated
  using (public.is_my_sheet(sheet_id));
create policy "add own questions" on public.questions for insert to authenticated
  with check (public.is_my_sheet(sheet_id));

create policy "own papers" on public.papers for select to authenticated
  using (public.is_my_sheet(sheet_id));
create policy "upload own papers" on public.papers for insert to authenticated
  with check (public.is_my_sheet(sheet_id)
              and (photo_path is null
                   or split_part(photo_path, '/', 1) in (select f::text from public.my_families() f)));

create policy "own answers" on public.answers for select to authenticated
  using (public.is_my_paper(paper_id));
create policy "confirm own answers" on public.answers for update to authenticated
  using (public.is_my_paper(paper_id))
  with check (public.is_my_paper(paper_id));

create policy "own requests" on public.reading_requests for select to authenticated
  using (family_id in (select public.my_families()));
