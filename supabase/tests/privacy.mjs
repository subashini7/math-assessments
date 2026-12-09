// Two families must not see or change each other's data, even calling the
// database directly.
//
//     cd supabase && npm install && npm test
//
// Runs the migrations in a Postgres that lives in this process (PGlite), with the
// parts of Supabase they rely on recreated: the anon, authenticated and
// service_role roles, auth.uid() from the signed-in user, and the storage tables.
// Then it signs in as each parent in turn, the way a request from the app would
// arrive, and tries every way of reaching the other family's rows.
//
// The same checks have to pass against the real Supabase project too: see
// supabase/README.md.
import { PGlite } from "@electric-sql/pglite";
import { readFileSync, readdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const db = await PGlite.create();

// ------------------------------------------------------------ Supabase, as far as the rules need it
await db.exec(`
  create role anon nologin;
  create role authenticated nologin;
  create role service_role nologin bypassrls;
  grant usage on schema public to anon, authenticated, service_role;

  create schema auth;
  create table auth.users (id uuid primary key);
  -- As in Supabase: the signed-in user's id, from the request's JWT.
  create function auth.uid() returns uuid language sql stable as $$
    select nullif(coalesce(current_setting('request.jwt.claim.sub', true),
                           current_setting('request.jwt.claims', true)::jsonb ->> 'sub'), '')::uuid $$;
  grant usage on schema auth to anon, authenticated, service_role;
  grant execute on function auth.uid() to anon, authenticated, service_role;

  create schema storage;
  create table storage.buckets (id text primary key, name text not null, public boolean not null default false);
  create table storage.objects (
    id uuid primary key default gen_random_uuid(),
    bucket_id text references storage.buckets, name text not null, owner uuid default auth.uid());
  alter table storage.objects enable row level security;
  create function storage.foldername(name text) returns text[] language sql immutable as $$
    select (string_to_array(name, '/'))[1:array_length(string_to_array(name, '/'), 1) - 1] $$;
  grant usage on schema storage to authenticated, service_role;
  grant select, insert, update, delete on storage.objects to authenticated;
  grant all on storage.objects, storage.buckets to service_role;
`);

const migrations = join(HERE, "..", "migrations");
for (const f of readdirSync(migrations).filter((f) => f.endsWith(".sql")).sort()) {
  await db.exec(readFileSync(join(migrations, f), "utf8"));
}

// ------------------------------------------------------------ helpers
let failed = 0;
function check(ok, what, detail = "") {
  console.log(`${ok ? "ok  " : "FAIL"} ${what}${!ok && detail ? `\n       ${detail}` : ""}`);
  if (!ok) failed++;
}

// Run `fn` as a request from `user` (null: signed out), then undo everything it did,
// so each check starts from the same data.
async function as(user, fn, { keep = false } = {}) {
  await db.exec("begin");
  try {
    await db.exec(`set local role ${user ? "authenticated" : "anon"}`);
    await db.query("select set_config('request.jwt.claim.sub', $1, true)", [user ?? ""]);
    return await fn();
  } finally {
    await db.exec(keep ? "commit" : "rollback");
  }
}

// The error message, or null if it worked. A savepoint keeps one refused statement
// from aborting the rest of the request.
async function refused(fn) {
  await db.exec("savepoint attempt");
  try {
    await fn();
    await db.exec("release savepoint attempt");
    return null;
  } catch (e) {
    await db.exec("rollback to savepoint attempt");
    return e.message;
  }
}

const q = async (sql, params) => (await db.query(sql, params)).rows;
const count = async (sql, params) => (await db.query(sql, params)).affectedRows ?? 0;

// ------------------------------------------------------------ two families
const A1 = "aaaaaaaa-0000-0000-0000-000000000001";   // a parent in family A
const A2 = "aaaaaaaa-0000-0000-0000-000000000002";   // the other parent in family A
const B1 = "bbbbbbbb-0000-0000-0000-000000000001";   // the parent in family B
await db.query("insert into auth.users (id) values ($1), ($2), ($3)", [A1, A2, B1]);

const famA = await as(A1, async () => (await q("select public.start_family() as id"))[0].id, { keep: true });
const famB = await as(B1, async () => (await q("select public.start_family() as id"))[0].id, { keep: true });
check(famA && famB && famA !== famB, "each new parent gets a family of their own");
const famA_again = await as(A1, async () => (await q("select public.start_family() as id"))[0].id);
check(famA_again === famA, "starting again returns the same family, not a second one");
await db.query("insert into public.family_members (family_id, user_id) values ($1, $2)", [famA, A2]);
check(await db.query("insert into public.family_members (family_id, user_id) values ($1, $2)", [famB, A1]).then(() => false, () => true),
  "a parent cannot be in two families, even when written by the server");

// Everything else is written the way the server would: as the database owner.
async function seed(fam, nickname) {
  const [child] = await q("insert into public.children (family_id, nickname, level) values ($1, $2, '5') returning id", [fam, nickname]);
  const [sheet] = await q(
    "insert into public.sheets (child_id, letter, qr_payload, spec) values ($1, 'A', 'mpt:test=A&h=00000000', '{}') returning id",
    [child.id]);
  await q("insert into public.questions (sheet_id, number, standard, body) values ($1, 1, '5.NBT.B.5', '{}'), ($1, 2, '5.NF.A.1', '{}')", [sheet.id]);
  const [paper] = await q(
    "insert into public.papers (sheet_id, status, photo_path) values ($1, 'to_confirm', $2) returning id",
    [sheet.id, `${fam}/p.jpg`]);
  await q(`insert into public.answers (paper_id, number, reading, read_by, sure, "right")
           values ($1, 1, '42', 'haiku', true, true), ($1, 2, '8.3', 'opus', false, null)`, [paper.id]);
  await q("insert into public.reading_requests (family_id, paper_id) values ($1, $2)", [fam, paper.id]);
  await q("insert into storage.objects (bucket_id, name) values ('photos', $1)", [`${fam}/p.jpg`]);
  return { child: child.id, sheet: sheet.id, paper: paper.id };
}
const a = await seed(famA, "Ann");
const b = await seed(famB, "Ben");

// ------------------------------------------------------------ what each parent can see
const TABLES = {
  "public.families": "id", "public.family_members": "family_id", "public.children": "id",
  "public.sheets": "id", "public.questions": "sheet_id", "public.papers": "id",
  "public.answers": "paper_id", "public.reading_requests": "family_id",
  "public.readings_to_confirm": "paper_id", "storage.objects": "name",
};
const MINE = {
  A: { fam: famA, ...a, folder: `${famA}/` },
  B: { fam: famB, ...b, folder: `${famB}/` },
};
for (const [who, user, other] of [["A", A1, "B"], ["A", A2, "B"], ["B", B1, "A"]]) {
  const theirs = MINE[other];
  const theirIds = new Set([theirs.fam, theirs.child, theirs.sheet, theirs.paper]);
  await as(user, async () => {
    for (const [table, col] of Object.entries(TABLES)) {
      const rows = await q(`select ${col}::text as v from ${table}`);
      const leaked = rows.filter((r) => theirIds.has(r.v) || r.v.startsWith(theirs.folder));
      check(rows.length > 0 && leaked.length === 0,
        `${who} (${user.slice(-1)}) sees own rows in ${table} and none of ${other}'s`,
        `${rows.length} rows, ${leaked.length} of them ${other}'s`);
    }
    const direct = await q("select id from public.children where id = $1", [theirs.child]);
    check(direct.length === 0, `${who} asking for ${other}'s child by id gets nothing`);
    const fns = await q("select public.is_my_child($1) c, public.is_my_sheet($2) s, public.is_my_paper($3) p",
      [theirs.child, theirs.sheet, theirs.paper]);
    check(!fns[0].c && !fns[0].s && !fns[0].p, `${who}'s ownership checks say no to ${other}'s rows`);
  });
}

// ------------------------------------------------------------ what a parent can change
await as(A1, async () => {
  check(await refused(() => q("insert into public.children (family_id, nickname, level) values ($1, 'X', '3')", [famB])),
    "A cannot add a child to B's family");
  check((await count("update public.children set nickname = 'X' where id = $1", [b.child])) === 0,
    "A cannot rename B's child");
  check((await count("delete from public.children where id = $1", [b.child])) === 0,
    "A cannot delete B's child");
  check(await refused(() => q("update public.children set family_id = $1 where id = $2", [famB, a.child])),
    "A cannot move their own child into B's family");
  check(await refused(() => q("insert into public.family_members (family_id, user_id) values ($1, $2)", [famB, A1])),
    "A cannot join B's family");
  check(await refused(() => q("insert into public.sheets (child_id, letter, qr_payload, spec) values ($1, 'Z', 'x', '{}')", [b.child])),
    "A cannot make a sheet for B's child");
  check(await refused(() => q("insert into public.questions (sheet_id, number, standard, body) values ($1, 9, 'x', '{}')", [b.sheet])),
    "A cannot add a question to B's sheet");
  check(await refused(() => q("insert into public.papers (sheet_id) values ($1)", [b.sheet])),
    "A cannot upload a paper against B's sheet");
  check(await refused(() => q("insert into public.papers (sheet_id, photo_path) values ($1, $2)", [a.sheet, `${famB}/x.jpg`])),
    "A cannot point a paper at a photo in B's folder");
  check((await count("update public.answers set confirmed_reading = '1' where paper_id = $1", [b.paper])) === 0,
    "A cannot confirm B's answers");
  check((await count("delete from public.families where id = $1", [famB])) === 0,
    "A cannot delete B's family");
  check(await refused(() => q("insert into storage.objects (bucket_id, name) values ('photos', $1)", [`${famB}/x.jpg`])),
    "A cannot upload a photo into B's folder");
  check(await refused(() => q("insert into public.reading_requests (family_id) values ($1)", [famA])),
    "A cannot write to the daily-limit log (only the server can)");
});

await as(A1, async () => {
  check(await refused(() => q(`update public.answers set "right" = true where paper_id = $1`, [a.paper])),
    "A cannot mark their own answer right (only the server marks)");
  check(await refused(() => q("update public.papers set status = 'marked' where id = $1", [a.paper])),
    "A cannot change a paper's status");
  check(await refused(() => q("update public.sheets set spec = '{}' where id = $1", [a.sheet])),
    "A cannot change a sheet once made");
  check(await refused(() => q("insert into public.children (family_id, nickname, level) values ($1, $2, '5')", [famA, "x".repeat(31)])),
    "a nickname longer than 30 characters is refused");
  check(await refused(() => q("insert into public.children (family_id, nickname, level) values ($1, 'Kim', 'grade 9')", [famA])),
    "a level that is not one of the app's levels is refused");
});

// What a parent is meant to be able to do still works
await as(A1, async () => {
  check((await count("insert into public.children (family_id, nickname, level) values ($1, 'Cal', '2')", [famA])) === 1,
    "A can add a child");
  check((await count("update public.children set nickname = 'Annie' where id = $1", [a.child])) === 1,
    "A can rename their child");
  check((await count("update public.answers set confirmed_reading = '8.3' where paper_id = $1 and number = 2", [a.paper])) === 1,
    "A can confirm their own held answer");
  check((await q("select * from public.readings_to_confirm")).length === 0,
    "and it leaves the confirm list");
  check((await count("update public.answers set voided = true where paper_id = $1 and number = 1", [a.paper])) === 1,
    "A can mark a question confusing");
  check((await count("insert into public.sheets (child_id, letter, qr_payload, spec) values ($1, 'B', 'mpt:test=B&h=1', '{}')", [a.child])) === 1,
    "A can make a sheet for their child");
  check((await count("insert into public.papers (sheet_id, photo_path) values ($1, $2)", [a.sheet, `${famA}/q.jpg`])) === 1,
    "A can upload a paper");
  check((await count("insert into storage.objects (bucket_id, name) values ('photos', $1)", [`${famA}/q.jpg`])) === 1,
    "A can upload a photo into their own folder");
});

// Saving a sheet with its questions, in one step
const TEN = JSON.stringify(Array.from({ length: 10 }, (_, i) => ({ standard: "5.NF.A.1", template: "5.NF.A.1:t", reason: "coverage", text: `Q${i + 1}` })));
await as(A1, async () => {
  const [{ id }] = await q("select public.save_sheet($1, 'C', 'mpt:test=C&h=2', '{}', 7, $2) as id", [a.child, TEN]);
  const qs = await q("select number, reason, body ->> 'text' as text from public.questions where sheet_id = $1 order by number", [id]);
  check(qs.length === 10 && qs[0].number === 1 && qs[9].text === "Q10" && qs[0].reason === "coverage",
    "A can save a sheet and its ten questions in one step", JSON.stringify(qs.slice(0, 2)));
  check(await refused(() => q("select public.save_sheet($1, 'D', 'mpt:test=D&h=2', '{}', 7, $2)", [b.child, TEN])),
    "A cannot save a sheet for B's child");
  const before = (await q("select count(*)::int n from public.sheets"))[0].n;
  check(await refused(() => q("select public.save_sheet($1, 'E', 'mpt:test=E&h=2', '{}', 7, '[{}]')", [a.child])),
    "a sheet without ten questions is refused");
  check(await refused(() => q("select public.save_sheet($1, 'C', 'mpt:test=C&h=2', '{}', 7, $2)", [a.child, TEN])),
    "the same letter twice for one child is refused");
  check((await q("select count(*)::int n from public.sheets"))[0].n === before, "and a refused save leaves no sheet behind");
});
await as(null, async () => {
  check(await refused(() => q("select public.save_sheet($1, 'F', 'x', '{}', 7, $2)", [a.child, TEN])),
    "someone signed out cannot save a sheet");
});

// Marking (December 9): the phone marks, through save_marks, own papers only
const MARKS = JSON.stringify([{ number: 1, right: false, diagnosis: "x", diagnosis_source: "spec" }, { number: 2, right: true }]);
await as(A1, async () => {
  const [{ s }] = await q("select public.save_marks($1, $2) as s", [a.paper, MARKS]);
  const rows = await q(`select number, "right", diagnosis from public.answers where paper_id = $1 order by number`, [a.paper]);
  check(rows[0].right === false && rows[0].diagnosis === "x" && rows[1].right === null && s === "to_confirm",
    "A can save marks for their own paper; a held answer stays unmarked and the paper waits to be confirmed", JSON.stringify([s, rows]));
  check(await refused(() => q("select public.save_marks($1, $2)", [b.paper, MARKS])), "A cannot save marks for B's paper");
  check(await refused(() => q("select public.record_readings($1, '[]')", [a.paper])), "A cannot write readings (only the server can)");
  check((await count("delete from public.papers where id = $1", [b.paper])) === 0, "A cannot delete B's paper");
  check(await refused(() => q("delete from storage.objects where name = $1", [`${famB}/p.jpg`])) ||
        (await count("delete from storage.objects where name = $1", [`${famB}/p.jpg`])) === 0, "A cannot delete B's photos");
  check((await count("delete from storage.objects where name = $1", [`${famA}/p.jpg`])) === 1, "A can delete their own photos");
  check((await count("delete from public.papers where id = $1", [a.paper])) === 1, "A can delete their own paper, to take it again");
  check((await q("select count(*)::int n from public.answers where paper_id = $1", [a.paper]))[0].n === 0, "and its answers go with it");
  check((await count("insert into public.confusing_reports (family_id, sheet_id, number, template) values ($1, $2, 3, 't')", [famA, a.sheet])) === 1,
    "A can report a confusing question on their own sheet");
  check(await refused(() => q("insert into public.confusing_reports (family_id, sheet_id, number) values ($1, $2, 3)", [famB, b.sheet])),
    "A cannot report on B's sheet");
  check(await refused(() => q("insert into public.confusing_reports (family_id, sheet_id, number) values ($1, $2, 3)", [famA, b.sheet])),
    "A cannot attach a report to B's sheet");
});
await as(B1, async () => {
  check((await q("select count(*)::int n from public.confusing_reports"))[0].n === 0, "B cannot see A's reports");
});
await as(null, async () => {
  check(await refused(() => q("select public.save_marks($1, $2)", [a.paper, MARKS])), "someone signed out cannot save marks");
});
await db.exec("reset role");
await db.query("select public.record_readings($1, $2)", [a.paper, JSON.stringify([{ number: 1, reading: "7", read_by: "haiku", sure: true }])]);
check((await db.query("select reading from public.answers where paper_id = $1", [a.paper])).rows[0].reading === "7",
  "the server can write readings");

// Deleting a family takes everything of theirs, and nothing of anyone else's
await as(A1, async () => {
  check((await count("delete from public.families where id = $1", [famA])) === 1, "A can delete their family");
});
await as(A1, async () => {
  await db.exec("reset role");
  await q("delete from public.families where id = $1", [famA]);
  const left = await q(`select (select count(*) from public.children)::int c, (select count(*) from public.sheets)::int s,
                               (select count(*) from public.answers)::int a`);
  check(left[0].c === 1 && left[0].s === 1 && left[0].a === 2, "deleting A's family leaves B's data whole",
    JSON.stringify(left[0]));
});

// ------------------------------------------------------------ signed out
await as(null, async () => {
  for (const table of ["public.families", "public.children", "public.answers", "public.papers"]) {
    const err = await refused(() => q(`select * from ${table}`));
    check(err, `someone signed out cannot read ${table}`);
  }
  check(await refused(() => q("select public.start_family()")), "someone signed out cannot start a family");
});

console.log(failed ? `\n${failed} check(s) failed` : "\nall privacy checks passed");
process.exit(failed ? 1 : 0);
