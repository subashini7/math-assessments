// An export can be restored: the last part of step 7, against the real project.
//
//     cd supabase && npm run test:backup
//
// Makes two test families with awkward data, exports, deletes the families and one
// parent's account (as if the project had been lost), restores, and checks that
// every row came back the same and that the parent who lost their account can sign
// in to a new one and see their child. Then checks that restoring again is refused.
// Only the test's own families are restored or deleted; other data is not touched.
// Everything the test made is deleted at the end, even when a check fails.
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { randomBytes } from "node:crypto";
import { exportAll, restoreAll, only, TABLES } from "../backup.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
for (const line of readFileSync(join(HERE, "..", "..", ".env"), "utf8").split("\n")) {
  const m = line.match(/^\s*([A-Z_]+)\s*=\s*"?([^"]*)"?\s*$/);
  if (m && !process.env[m[1]]) process.env[m[1]] = m[2];
}
const URL_ = process.env.SUPABASE_URL, PUB = process.env.SUPABASE_PUBLISHABLE_KEY, SECRET = process.env.SUPABASE_SECRET_KEY;

let failed = 0;
function check(ok, what, detail = "") {
  console.log(`${ok ? "ok  " : "FAIL"} ${what}${!ok && detail ? `\n       ${detail}` : ""}`);
  if (!ok) failed++;
}
async function call(method, path, body, headers = {}, key = SECRET, token) {
  const h = { apikey: key, ...headers };
  if (token) h.Authorization = `Bearer ${token}`;
  if (body !== undefined) h["Content-Type"] = "application/json";
  const r = await fetch(`${URL_}${path}`, { method, headers: h, body: body === undefined ? undefined : JSON.stringify(body) });
  const text = await r.text();
  let parsed = text;
  try { parsed = JSON.parse(text); } catch {}
  return { status: r.status, body: parsed };
}
async function insert(table, rows) {
  // A batch must give every row the same columns; rows that differ go one at a time.
  if (Array.isArray(rows) && new Set(rows.map((r) => Object.keys(r).sort().join())).size > 1) {
    const out = [];
    for (const row of rows) out.push(...(await insert(table, [row])));
    return out;
  }
  const r = await call("POST", `/rest/v1/${table}`, rows, { Prefer: "return=representation" });
  if (r.status >= 300) throw new Error(`seeding ${table}: ${r.status} ${JSON.stringify(r.body).slice(0, 200)}`);
  return r.body;
}

const run = randomBytes(4).toString("hex");
const email = (n) => `backup-test-${run}-${n}@example.com`;
const made = { users: new Set(), families: [] };

async function parent(n) {
  const r = await call("POST", "/auth/v1/admin/users", { email: email(n), password: randomBytes(18).toString("base64url"), email_confirm: true });
  if (r.status >= 300) throw new Error(`making ${n}: ${r.status}`);
  made.users.add(r.body.id);
  return r.body.id;
}

// Rows in a fixed order, user ids mapped, generated ids dropped: what must match
function comparable(part, ids = {}) {
  const out = {};
  for (const [t] of TABLES) {
    out[t] = part.tables[t].map((row) => {
      const r = { ...row };
      if (t === "family_members") r.user_id = ids[r.user_id] ?? r.user_id;
      if (t === "reading_requests") delete r.id;
      return JSON.stringify(r, Object.keys(r).sort());
    }).sort();
  }
  return out;
}

try {
  const [a1, a2, b1] = [await parent("a1"), await parent("a2"), await parent("b1")];
  const [famA, famB] = await insert("families", [{}, {}]);
  made.families.push(famA.id, famB.id);
  await insert("family_members", [{ family_id: famA.id, user_id: a1 }, { family_id: famA.id, user_id: a2 },
                                  { family_id: famB.id, user_id: b1 }]);
  const kids = await insert("children", [
    { family_id: famA.id, nickname: "Zoë", level: "5" },
    { family_id: famA.id, nickname: "O'Neil", level: "Mathematics I" },
    { family_id: famB.id, nickname: "Ben", level: "1" }]);
  const spec = { title: "Math Practice Test A", questions: [{ id: "A1", text: "Work out 3 × ½ – 2", answer: "–1/2",
                 regions: { answer: [0.5, 0.1, 0.24, 0.04] }, figure: { kind: "tiles", rects: [[0, 0, 2, 1]] } }],
                 side: 25, nested: { deep: [1, 2.5, null, true, "x\ny"] } };
  const sheets = await insert("sheets", kids.map((k, i) => ({ child_id: k.id, letter: ["A", "B", "AA"][i],
    qr_payload: `mpt:test=${"ABA"[i]}&h=0000000${i}`, spec, seed: 123456789012 + i })));
  await insert("questions", sheets.flatMap((s) => [1, 2, 10].map((n) => ({ sheet_id: s.id, number: n, standard: "5.NF.A.1",
    template: "5.NF.A.1:add", reason: n === 1 ? "failure" : null, body: { text: `Q${n} "quoted"`, accept: ["1/2", "0.5"] } }))));
  const papers = await insert("papers", [
    { sheet_id: sheets[0].id, status: "marked", done_on: "2026-12-01", marked_at: "2026-12-02T10:00:00+00:00" },
    { sheet_id: sheets[0].id, status: "to_confirm", photo_path: `${famA.id}/p.jpg` },
    { sheet_id: sheets[2].id, status: "cannot_crop", problem: "answer boxes found in one column only -> ask for retake" }]);
  await insert("answers", [
    { paper_id: papers[0].id, number: 1, reading: "–1/2", read_by: "haiku", sure: true, right: true },
    { paper_id: papers[0].id, number: 2, reading: "3,75", read_by: "opus", sure: true, right: false,
      diagnosis: 'Wrote "3,75": a comma for the point,\nthen dropped the unit', diagnosis_source: "read from the working crop", cause: "units" },
    { paper_id: papers[1].id, number: 1, reading: "8.3", read_by: "opus", sure: false, confirmed_reading: null, right: null, voided: false }]);
  await insert("reading_requests", [{ family_id: famA.id, paper_id: papers[0].id }, { family_id: famB.id, paper_id: null }]);

  // Export, and keep the part that is this test's
  const before = only(await exportAll(), made.families);
  const n = Object.fromEntries(TABLES.map(([t]) => [t, before.tables[t].length]));
  check(n.families === 2 && n.family_members === 3 && n.children === 3 && n.sheets === 3 && n.questions === 9 &&
        n.papers === 3 && n.answers === 3 && n.reading_requests === 2 && before.users.length === 3,
        "the export has every row and every parent", JSON.stringify(n));

  // Lose it: the families, everything under them, and parent B's account
  for (const f of made.families) await call("DELETE", `/rest/v1/families?id=eq.${f}`);
  await call("DELETE", `/auth/v1/admin/users/${b1}`);
  made.users.delete(b1);
  const gone = await call("GET", `/rest/v1/children?select=id&family_id=in.(${made.families.join(",")})`);
  check(Array.isArray(gone.body) && gone.body.length === 0, "the families are gone before restoring");

  // Restore
  const got = await restoreAll(before);
  for (const id of Object.values(got.user_ids)) made.users.add(id);
  check(got.accounts_made.length === 1 && got.accounts_made[0] === email("b1"),
    "the parent who lost their account gets a new one; the others keep theirs", JSON.stringify(got.accounts_made));
  check(got.user_ids[a1] === a1 && got.user_ids[a2] === a2 && got.user_ids[b1] !== b1, "accounts matched by email");

  const after = only(await exportAll(), made.families);
  const x = comparable(before, got.user_ids), y = comparable(after);
  for (const [t] of TABLES) {
    check(JSON.stringify(x[t]) === JSON.stringify(y[t]), `${t}: every row restored exactly (${x[t].length})`,
      `expected ${x[t][0]?.slice(0, 160)}\n       got      ${y[t][0]?.slice(0, 160)}`);
  }

  // The new account can sign in and sees its child, and only that
  const pw = randomBytes(18).toString("base64url");
  await call("PUT", `/auth/v1/admin/users/${got.user_ids[b1]}`, { password: pw });
  const s = await call("POST", "/auth/v1/token?grant_type=password", { email: email("b1"), password: pw }, {}, PUB);
  const kidsB = await call("GET", "/rest/v1/children?select=nickname", undefined, {}, PUB, s.body.access_token);
  check(s.status === 200 && JSON.stringify(kidsB.body) === JSON.stringify([{ nickname: "Ben" }]),
    "parent B signs in to the new account and sees Ben, and no one else", `${s.status} ${JSON.stringify(kidsB.body)}`);

  // Restoring over existing families is refused, and changes nothing
  let refused = null;
  try { await restoreAll(before); } catch (e) { refused = e.message; }
  const again = only(await exportAll(), made.families);
  check(refused && /already exist/.test(refused) && JSON.stringify(comparable(again)) === JSON.stringify(y),
    "restoring again is refused and changes nothing", refused ?? "it was not refused");
} catch (e) {
  check(false, "the test itself ran", e.stack?.split("\n").slice(0, 3).join(" | "));
} finally {
  for (const f of made.families) await call("DELETE", `/rest/v1/families?id=eq.${f}`);
  for (const id of made.users) await call("DELETE", `/auth/v1/admin/users/${id}`);
  const left = await call("GET", "/auth/v1/admin/users?per_page=1000");
  const stray = (left.body?.users ?? []).filter((u) => u.email?.startsWith(`backup-test-${run}`));
  const rows = await call("GET", `/rest/v1/families?select=id&id=in.(${made.families.join(",") || "00000000-0000-0000-0000-000000000000"})`);
  check(stray.length === 0 && Array.isArray(rows.body) && rows.body.length === 0,
    "the test's parents and families were deleted afterwards", `${stray.length} accounts, ${rows.body?.length} families left`);
}
console.log(failed ? `\n${failed} check(s) failed` : "\nexport and restore work");
process.exit(failed ? 1 : 0);
