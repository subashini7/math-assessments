// Export every family's records to one JSON file, and restore them from it.
//
//     node backup.mjs export <file>      # everything, as of now
//     node backup.mjs restore <file>     # put it back
//
// The free plan keeps no backups, so this is the backup. The file holds children's
// nicknames and work: keep it outside the repository, which is public.
//
// What is exported: every row of the app's tables, and the email of every parent in
// a family. Not exported: photos, which are deleted once a paper is marked anyway,
// and passwords, which Supabase does not give out.
//
// Restore puts the rows back with their ids and timestamps. A parent is found by
// email; one with no account any more (a new project, say) gets a new account with
// that email and signs in by resetting their password, and their family is linked to
// it. Restore never overwrites: if any family in the file already exists, it stops
// before writing anything.
//
// Needs SUPABASE_URL and SUPABASE_SECRET_KEY in math-assessments/.env, or in the
// file MATH_SHEETS_ENV names.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { randomBytes } from "node:crypto";

const HERE = dirname(fileURLToPath(import.meta.url));
// The keys: from MATH_SHEETS_ENV if set (the scheduled copy keeps its own), else
// math-assessments/.env. Values already in the environment win.
const ENV_FILE = process.env.MATH_SHEETS_ENV || join(HERE, "..", ".env");
if (existsSync(ENV_FILE)) {
  for (const line of readFileSync(ENV_FILE, "utf8").split("\n")) {
    const m = line.match(/^\s*([A-Z_]+)\s*=\s*"?([^"]*)"?\s*$/);
    if (m && !process.env[m[1]]) process.env[m[1]] = m[2];
  }
}
const URL_ = process.env.SUPABASE_URL;
const SECRET = process.env.SUPABASE_SECRET_KEY;

// Parents before children: the order rows must be restored in.
export const TABLES = [
  ["families", "id"],
  ["family_members", "family_id,user_id"],
  ["children", "id"],
  ["sheets", "id"],
  ["questions", "sheet_id,number"],
  ["papers", "id"],
  ["answers", "paper_id,number"],
  ["reading_requests", "id"],
];
const FORMAT = 1;
const PAGE = 1000;

async function call(method, path, body, headers = {}) {
  const h = { apikey: SECRET, ...headers };
  if (body !== undefined) h["Content-Type"] = "application/json";
  const r = await fetch(`${URL_}${path}`, { method, headers: h, body: body === undefined ? undefined : JSON.stringify(body) });
  const text = await r.text();
  let parsed = text;
  try { parsed = JSON.parse(text); } catch {}
  if (r.status >= 300) throw new Error(`${method} ${path.split("?")[0]}: ${r.status} ${JSON.stringify(parsed).slice(0, 300)}`);
  return parsed;
}

async function readAll(table, order) {
  const out = [];
  for (let from = 0; ; from += PAGE) {
    const rows = await call("GET", `/rest/v1/${table}?select=*&order=${order.split(",").map((c) => `${c}.asc`).join(",")}`,
      undefined, { "Range-Unit": "items", Range: `${from}-${from + PAGE - 1}` });
    out.push(...rows);
    if (rows.length < PAGE) return out;
  }
}

async function allUsers() {
  const users = [];
  for (let page = 1; ; page++) {
    const r = await call("GET", `/auth/v1/admin/users?page=${page}&per_page=1000`);
    users.push(...(r.users ?? []));
    if ((r.users ?? []).length < 1000) return users;
  }
}

export async function exportAll() {
  const tables = {};
  for (const [t, order] of TABLES) tables[t] = await readAll(t, order);
  const members = new Set(tables.family_members.map((m) => m.user_id));
  const users = (await allUsers()).filter((u) => members.has(u.id)).map((u) => ({ id: u.id, email: u.email }));
  const missing = [...members].filter((id) => !users.some((u) => u.id === id));
  if (missing.length) throw new Error(`${missing.length} family member(s) have no account to export`);
  return { format: FORMAT, exported_at: new Date().toISOString(), users, tables };
}

export async function restoreAll(data) {
  if (data.format !== FORMAT) throw new Error(`this file is format ${data.format}; this script reads format ${FORMAT}`);
  const fams = data.tables.families.map((f) => f.id);
  if (fams.length) {
    const exist = await call("GET", `/rest/v1/families?select=id&id=in.(${fams.join(",")})`);
    if (exist.length) throw new Error(`${exist.length} of the file's families already exist; nothing was restored`);
  }
  // Parents: the same account if it is still there, else a new one with that email.
  const byEmail = new Map((await allUsers()).map((u) => [u.email?.toLowerCase(), u.id]));
  const newId = {};
  const made = [];
  for (const u of data.users) {
    let id = byEmail.get(u.email.toLowerCase());
    if (!id) {
      const r = await call("POST", "/auth/v1/admin/users",
        { email: u.email, password: randomBytes(24).toString("base64url"), email_confirm: true });
      id = r.id;
      made.push(u.email);
    }
    newId[u.id] = id;
  }
  const counts = {};
  for (const [t] of TABLES) {
    let rows = data.tables[t];
    if (t === "family_members") rows = rows.map((m) => ({ ...m, user_id: newId[m.user_id] }));
    // reading_requests.id is generated by the database and nothing refers to it
    if (t === "reading_requests") rows = rows.map(({ id, ...rest }) => rest);
    for (let i = 0; i < rows.length; i += 500) {
      await call("POST", `/rest/v1/${t}`, rows.slice(i, i + 500), { Prefer: "return=minimal" });
    }
    counts[t] = rows.length;
  }
  return { counts, accounts_made: made, user_ids: newId };
}

// The part of an export that belongs to the given families, with only their parents.
export function only(data, familyIds) {
  const fams = new Set(familyIds);
  const t = data.tables;
  const children = new Set(t.children.filter((c) => fams.has(c.family_id)).map((c) => c.id));
  const sheets = new Set(t.sheets.filter((s) => children.has(s.child_id)).map((s) => s.id));
  const papers = new Set(t.papers.filter((p) => sheets.has(p.sheet_id)).map((p) => p.id));
  const members = t.family_members.filter((m) => fams.has(m.family_id));
  const users = new Set(members.map((m) => m.user_id));
  return {
    ...data,
    users: data.users.filter((u) => users.has(u.id)),
    tables: {
      families: t.families.filter((f) => fams.has(f.id)),
      family_members: members,
      children: t.children.filter((c) => children.has(c.id)),
      sheets: t.sheets.filter((s) => children.has(s.child_id)),
      questions: t.questions.filter((q) => sheets.has(q.sheet_id)),
      papers: t.papers.filter((p) => sheets.has(p.sheet_id)),
      answers: t.answers.filter((a) => papers.has(a.paper_id)),
      reading_requests: t.reading_requests.filter((r) => fams.has(r.family_id)),
    },
  };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [cmd, file] = process.argv.slice(2);
  if (!URL_ || !SECRET) throw new Error("SUPABASE_URL and SUPABASE_SECRET_KEY are needed in .env");
  if (!["export", "restore"].includes(cmd) || !file) {
    console.error("usage: node backup.mjs export <file> | restore <file>");
    process.exit(2);
  }
  if (cmd === "export") {
    const data = await exportAll();
    writeFileSync(file, JSON.stringify(data, null, 1), { mode: 0o600 });
    console.log(`exported ${Object.entries(data.tables).map(([t, r]) => `${r.length} ${t}`).join(", ")}, ${data.users.length} parents -> ${file}`);
  } else {
    const got = await restoreAll(JSON.parse(readFileSync(file, "utf8")));
    console.log(`restored ${Object.entries(got.counts).map(([t, n]) => `${n} ${t}`).join(", ")}`);
    if (got.accounts_made.length) {
      console.log(`made ${got.accounts_made.length} account(s) for parents who had none; they sign in by resetting their password`);
    }
  }
}
