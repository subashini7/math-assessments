-- No two children in one family with the same name. They would be impossible to
-- tell apart in the list and on the sheets, so a repeat is a mistake (the first real
-- family added "student2" twice). Capitals and spaces at the ends do not make a
-- different name. Other families may use the same name.
create unique index one_name_per_family on public.children (family_id, lower(btrim(nickname)));
