-- One family per parent, even when two pages ask at the same moment.
--
-- start_family() checked "does this parent have a family?" and then made one. Two
-- calls at the same moment (the sign-in link opened a second tab while the first
-- was still open) both found none, and the first real parent got two families six
-- microseconds apart, their child in one of them. Now each parent's calls take
-- turns, and the table refuses a second family for anyone.

-- A parent already in more than one family keeps the one with the most children
-- (the oldest if equal); the others lose this parent, and a family left with no
-- parent and no children is deleted.
with ranked as (
  select m.family_id, m.user_id,
         row_number() over (partition by m.user_id
                            order by (select count(*) from public.children c where c.family_id = m.family_id) desc,
                                     f.created_at, f.id) as n
  from public.family_members m join public.families f on f.id = m.family_id
)
delete from public.family_members m using ranked r
  where m.family_id = r.family_id and m.user_id = r.user_id and r.n > 1;
delete from public.families f
  where not exists (select 1 from public.family_members m where m.family_id = f.id)
    and not exists (select 1 from public.children c where c.family_id = f.id);

alter table public.family_members add constraint one_family_per_parent unique (user_id);

create or replace function public.start_family() returns uuid
  language plpgsql security definer set search_path = '' as $$
  declare fam uuid;
  begin
    if auth.uid() is null then
      raise exception 'sign in first';
    end if;
    -- Calls for the same parent take turns until this transaction ends, so the
    -- second finds the family the first made.
    perform pg_advisory_xact_lock(hashtextextended('start_family:' || auth.uid()::text, 0));
    select family_id into fam from public.family_members where user_id = auth.uid();
    if fam is null then
      insert into public.families default values returning id into fam;
      insert into public.family_members (family_id, user_id) values (fam, auth.uid());
    end if;
    return fam;
  end $$;
