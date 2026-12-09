// The privacy checks again, against the real Supabase project, through the same
// API a browser would use.
//
//     cd supabase && npm run test:live
//
// Needs SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY and SUPABASE_SECRET_KEY in
// math-assessments/.env. Creates three test parents (two in family A, one in B)
// with the secret key, signs each in with a password, tries to reach the other
// family's data, and deletes the test parents and everything they own afterwards,
// even when a check fails.
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { randomBytes } from "node:crypto";

const HERE = dirname(fileURLToPath(import.meta.url));
for (const line of readFileSync(join(HERE, "..", "..", ".env"), "utf8").split("\n")) {
  const m = line.match(/^\s*([A-Z_]+)\s*=\s*"?([^"]*)"?\s*$/);
  if (m && !process.env[m[1]]) process.env[m[1]] = m[2];
}
const URL_ = process.env.SUPABASE_URL;
const PUB = process.env.SUPABASE_PUBLISHABLE_KEY;
const SECRET = process.env.SUPABASE_SECRET_KEY;
if (!URL_ || !PUB || !SECRET) throw new Error("SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY and SUPABASE_SECRET_KEY are needed in .env");

let failed = 0;
function check(ok, what, detail = "") {
  console.log(`${ok ? "ok  " : "FAIL"} ${what}${!ok && detail ? `\n       ${detail}` : ""}`);
  if (!ok) failed++;
}

// One request. `as` is a signed-in user's token, "server" for the secret key, or
// null for someone signed out. Returns {status, body}.
async function call(as, method, path, body, headers = {}) {
  const key = as === "server" ? SECRET : PUB;
  const h = { apikey: key, ...headers };
  if (as && as !== "server") h.Authorization = `Bearer ${as}`;
  let payload = body;
  if (body !== undefined && !(body instanceof Uint8Array)) {
    h["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }
  const r = await fetch(`${URL_}${path}`, { method, headers: h, body: payload });
  const text = await r.text();
  let parsed = text;
  try { parsed = JSON.parse(text); } catch {}
  return { status: r.status, body: parsed };
}
const rest = (as, method, table, body, query = "", prefer = "return=representation") =>
  call(as, method, `/rest/v1/${table}${query}`, body, { Prefer: prefer });
const ok2xx = (r) => r.status >= 200 && r.status < 300;
const rows = (r) => (Array.isArray(r.body) ? r.body : []);

const run = randomBytes(4).toString("hex");
const users = {};                     // name -> {id, token}
const fams = {};
const created = { users: [], families: [], photos: [] };

async function makeParent(name) {
  const email = `privacy-test-${run}-${name}@example.com`;
  const password = randomBytes(18).toString("base64url");
  const r = await call("server", "POST", "/auth/v1/admin/users", { email, password, email_confirm: true });
  if (!ok2xx(r)) throw new Error(`could not create test parent ${name}: ${r.status} ${JSON.stringify(r.body).slice(0, 200)}`);
  created.users.push(r.body.id);
  const s = await call(null, "POST", "/auth/v1/token?grant_type=password", { email, password });
  if (!ok2xx(s)) throw new Error(`could not sign in ${name}: ${s.status}`);
  users[name] = { id: r.body.id, token: s.body.access_token };
}

async function seed(fam, nickname) {
  const one = async (table, body) => {
    const r = await rest("server", "POST", table, body);
    if (!ok2xx(r)) throw new Error(`seeding ${table}: ${r.status} ${JSON.stringify(r.body).slice(0, 200)}`);
    return rows(r)[0];
  };
  const child = await one("children", { family_id: fam, nickname, level: "5" });
  const sheet = await one("sheets", { child_id: child.id, letter: "A", qr_payload: "mpt:test=A&h=00000000", spec: {} });
  await one("questions", [{ sheet_id: sheet.id, number: 1, standard: "5.NBT.B.5", body: {} },
                          { sheet_id: sheet.id, number: 2, standard: "5.NF.A.1", body: {} }]);
  const photo = `${fam}/p.jpg`;
  const paper = await one("papers", { sheet_id: sheet.id, status: "to_confirm", photo_path: photo });
  await one("answers", [{ paper_id: paper.id, number: 1, reading: "42", read_by: "haiku", sure: true, right: true },
                        { paper_id: paper.id, number: 2, reading: "8.3", read_by: "opus", sure: false, right: null }]);
  await one("reading_requests", { family_id: fam, paper_id: paper.id });
  const up = await call("server", "POST", `/storage/v1/object/photos/${photo}`, new Uint8Array([255, 216, 255, 217]),
    { "Content-Type": "image/jpeg" });
  if (!ok2xx(up)) throw new Error(`seeding a photo: ${up.status} ${JSON.stringify(up.body).slice(0, 200)}`);
  created.photos.push(photo);
  return { child: child.id, sheet: sheet.id, paper: paper.id, photo };
}

try {
  for (const n of ["A1", "A2", "B1"]) await makeParent(n);

  const a1 = await call(users.A1.token, "POST", "/rest/v1/rpc/start_family", {});
  const b1 = await call(users.B1.token, "POST", "/rest/v1/rpc/start_family", {});
  fams.A = a1.body; fams.B = b1.body;
  created.families.push(fams.A, fams.B);
  check(ok2xx(a1) && ok2xx(b1) && fams.A !== fams.B, "each new parent gets a family of their own",
    `${a1.status} ${b1.status}`);
  const again = await call(users.A1.token, "POST", "/rest/v1/rpc/start_family", {});
  check(again.body === fams.A, "starting again returns the same family");
  await rest("server", "POST", "family_members", { family_id: fams.A, user_id: users.A2.id });

  const a = await seed(fams.A, "Ann");
  const b = await seed(fams.B, "Ben");
  const mine = { A: { fam: fams.A, ...a }, B: { fam: fams.B, ...b } };

  // What each parent can see
  const TABLES = {
    families: "id", family_members: "family_id", children: "id", sheets: "id", questions: "sheet_id",
    papers: "id", answers: "paper_id", reading_requests: "family_id", readings_to_confirm: "paper_id",
  };
  for (const [who, name, other] of [["A", "A1", "B"], ["A", "A2", "B"], ["B", "B1", "A"]]) {
    const t = users[name].token;
    const theirs = mine[other];
    const ids = new Set([theirs.fam, theirs.child, theirs.sheet, theirs.paper]);
    for (const [table, col] of Object.entries(TABLES)) {
      const r = await rest(t, "GET", table, undefined, `?select=${col}`);
      const got = rows(r);
      const leaked = got.filter((x) => ids.has(x[col]));
      check(ok2xx(r) && got.length > 0 && leaked.length === 0,
        `${name} sees own rows in ${table} and none of ${other}'s`, `${r.status}, ${got.length} rows, ${leaked.length} leaked`);
    }
    const direct = await rest(t, "GET", "children", undefined, `?id=eq.${theirs.child}`);
    check(rows(direct).length === 0, `${name} asking for ${other}'s child by id gets nothing`);
    const photo = await call(t, "GET", `/storage/v1/object/authenticated/photos/${theirs.photo}`);
    check(!ok2xx(photo), `${name} cannot download ${other}'s photo`, `${photo.status}`);
    const ownPhoto = await call(t, "GET", `/storage/v1/object/authenticated/photos/${mine[who].photo}`);
    check(ok2xx(ownPhoto), `${name} can download their own family's photo`, `${ownPhoto.status}`);
    const list = await call(t, "POST", `/storage/v1/object/list/photos`, { prefix: `${theirs.fam}/` });
    check(rows(list).length === 0, `${name} cannot list ${other}'s photos`, `${list.status} ${JSON.stringify(list.body).slice(0, 120)}`);
  }

  // What a parent can change
  const A = users.A1.token;
  let r;
  r = await rest(A, "POST", "children", { family_id: fams.B, nickname: "X", level: "3" });
  check(!ok2xx(r), "A cannot add a child to B's family", `${r.status}`);
  r = await rest(A, "PATCH", "children", { nickname: "X" }, `?id=eq.${b.child}`);
  check(rows(r).length === 0, "A cannot rename B's child", `${r.status} ${JSON.stringify(r.body).slice(0, 120)}`);
  r = await rest(A, "DELETE", "children", undefined, `?id=eq.${b.child}`);
  check(rows(r).length === 0, "A cannot delete B's child", `${r.status}`);
  r = await rest(A, "PATCH", "children", { family_id: fams.B }, `?id=eq.${a.child}`);
  check(!ok2xx(r), "A cannot move their own child into B's family", `${r.status}`);
  r = await rest(A, "POST", "family_members", { family_id: fams.B, user_id: users.A1.id });
  check(!ok2xx(r), "A cannot join B's family", `${r.status}`);
  r = await rest(A, "POST", "sheets", { child_id: b.child, letter: "Z", qr_payload: "x", spec: {} });
  check(!ok2xx(r), "A cannot make a sheet for B's child", `${r.status}`);
  r = await rest(A, "POST", "papers", { sheet_id: b.sheet });
  check(!ok2xx(r), "A cannot upload a paper against B's sheet", `${r.status}`);
  r = await rest(A, "POST", "papers", { sheet_id: a.sheet, photo_path: `${fams.B}/x.jpg` });
  check(!ok2xx(r), "A cannot point a paper at a photo in B's folder", `${r.status}`);
  r = await rest(A, "PATCH", "answers", { confirmed_reading: "1" }, `?paper_id=eq.${b.paper}`);
  check(rows(r).length === 0, "A cannot confirm B's answers", `${r.status}`);
  r = await rest(A, "DELETE", "families", undefined, `?id=eq.${fams.B}`);
  check(rows(r).length === 0, "A cannot delete B's family", `${r.status}`);
  r = await call(A, "POST", `/storage/v1/object/photos/${fams.B}/x.jpg`, new Uint8Array([1]), { "Content-Type": "image/jpeg" });
  check(!ok2xx(r), "A cannot upload a photo into B's folder", `${r.status}`);
  r = await rest(A, "POST", "reading_requests", { family_id: fams.A });
  check(!ok2xx(r), "A cannot write to the daily-limit log", `${r.status}`);
  r = await rest(A, "PATCH", "answers", { right: true }, `?paper_id=eq.${a.paper}`);
  check(!ok2xx(r), "A cannot mark their own answer right", `${r.status}`);
  r = await rest(A, "PATCH", "papers", { status: "marked" }, `?id=eq.${a.paper}`);
  check(!ok2xx(r), "A cannot change a paper's status", `${r.status}`);
  r = await rest(A, "PATCH", "sheets", { spec: {} }, `?id=eq.${a.sheet}`);
  check(!ok2xx(r), "A cannot change a sheet once made", `${r.status}`);

  // What a parent is meant to be able to do
  r = await rest(A, "PATCH", "answers", { confirmed_reading: "8.3" }, `?paper_id=eq.${a.paper}&number=eq.2`);
  check(rows(r).length === 1, "A can confirm their own held answer", `${r.status}`);
  r = await rest(A, "POST", "children", { family_id: fams.A, nickname: "Cal", level: "2" });
  check(ok2xx(r), "A can add a child", `${r.status}`);
  r = await call(A, "POST", `/storage/v1/object/photos/${fams.A}/q.jpg`, new Uint8Array([255, 216, 255, 217]), { "Content-Type": "image/jpeg" });
  if (ok2xx(r)) created.photos.push(`${fams.A}/q.jpg`);
  check(ok2xx(r), "A can upload a photo into their own folder", `${r.status} ${JSON.stringify(r.body).slice(0, 120)}`);

  // Signed out
  for (const table of ["families", "children", "answers", "papers"]) {
    r = await rest(null, "GET", table, undefined, "?select=*");
    check(!ok2xx(r) || rows(r).length === 0, `someone signed out cannot read ${table}`, `${r.status}`);
  }
  r = await call(null, "POST", "/rest/v1/rpc/start_family", {});
  check(!ok2xx(r), "someone signed out cannot start a family", `${r.status}`);
} catch (e) {
  check(false, "the test itself ran", e.message);
} finally {
  // Everything the test made goes, whatever happened above
  if (created.photos.length) await call("server", "DELETE", "/storage/v1/object/photos", { prefixes: created.photos });
  for (const f of created.families.filter(Boolean)) await rest("server", "DELETE", "families", undefined, `?id=eq.${f}`);
  for (const id of created.users) await call("server", "DELETE", `/auth/v1/admin/users/${id}`);
  const left = await call("server", "GET", `/auth/v1/admin/users?per_page=200`);
  const stray = (left.body?.users ?? []).filter((u) => u.email?.startsWith(`privacy-test-${run}`));
  check(stray.length === 0, "the test parents and their data were deleted afterwards", `${stray.length} left`);
}

console.log(failed ? `\n${failed} check(s) failed` : "\nall live privacy checks passed");
process.exit(failed ? 1 : 0);
