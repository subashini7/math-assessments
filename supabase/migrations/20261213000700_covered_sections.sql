-- The sections (clusters of standards) a grade-5 child's class has covered, chosen
-- by whoever added the child. Null: every section, which is how the planner has
-- always worked. New material on a sheet then comes only from these sections;
-- retests and review are not limited (see skills.plan_tests, `covered`).
-- Only grade 5 has sections for now (decided December 13, 2026).
alter table public.children add column covered text[]
  check (covered is null or (cardinality(covered) >= 1 and covered <@ array[
    '5.OA.A', '5.OA.B', '5.NBT.A', '5.NBT.B', '5.NF.A', '5.NF.B',
    '5.MD.A', '5.MD.B', '5.MD.C', '5.G.A', '5.G.B']::text[]));

grant update (covered) on public.children to authenticated;
