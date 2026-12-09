// The deployed read-answers function on a real marked sheet: its readings against
// the ones a person checked. Costs about a cent each run (Haiku, Opus when unsure).
//
//     cd supabase && npm run test:reading-live -- student2 D
//
// Uses that student's local crops and marked paper (students/, never committed),
// a test parent and child it creates, and deletes them afterwards.
import { readFileSync, readdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { randomBytes } from "node:crypto";
import { execFileSync } from "node:child_process";
import { createClient } from "@supabase/supabase-js";

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, "..", "..");
const data = await import(join(ROOT, "app", "data.js"));
for (const line of readFileSync(join(ROOT, ".env"), "utf8").split("\n")) {
  const m = line.match(/^\s*([A-Z_]+)\s*=\s*"?([^"]*)"?\s*$/);
  if (m && !process.env[m[1]]) process.env[m[1]] = m[2];
}
const URL_ = process.env.SUPABASE_URL, PUB = process.env.SUPABASE_PUBLISHABLE_KEY, SECRET = process.env.SUPABASE_SECRET_KEY;
const [student = "student2", letter = "D"] = process.argv.slice(2);

const S = join(ROOT, "students", student);
const spec = JSON.parse(readFileSync(join(S, "tests", `Math_Practice_Test_${letter}.json`), "utf8"));
const paperFile = readdirSync(join(S, "cache", "papers")).map((f) => JSON.parse(readFileSync(join(S, "cache", "papers", f), "utf8")))
  .find((p) => p.test_id === letter && p.route === "qr-crops");
const prep = join(S, "cache", "prepared", paperFile.sha1);
const crops = {};
for (const q of spec.questions) {
  crops[`${q.id}.png`] = readFileSync(join(prep, `${q.id}.png`)).toString("base64");
  crops[`${q.id}_working.png`] = readFileSync(join(prep, `${q.id}_working.png`)).toString("base64");
}

async function admin(method, path, body) {
  const r = await fetch(`${URL_}${path}`, { method, headers: { apikey: SECRET, "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body) });
  return { status: r.status, body: await r.json().catch(() => null) };
}

let userId = null, family = null, failed = 0;
try {
  const email = `reading-test-${randomBytes(4).toString("hex")}@example.com`, password = randomBytes(18).toString("base64url");
  userId = (await admin("POST", "/auth/v1/admin/users", { email, password, email_confirm: true })).body.id;
  const A = createClient(URL_, PUB, { auth: { persistSession: false, autoRefreshToken: false } });
  await A.auth.signInWithPassword({ email, password });
  family = await data.startFamily(A);
  const child = await data.addChild(A, family, "Reading test", "1");
  const sheetId = await data.saveSheet(A, child.id, { letter, qr_payload: spec.qr_payload, spec, seed: 0, questions: spec.questions });
  const paperId = await data.uploadPaper(A, family, sheetId, crops);

  const t = Date.now();
  const readings = await data.readAnswers(A, paperId);
  console.log(`read by the deployed function in ${((Date.now() - t) / 1000).toFixed(1)} s\n`);
  const checked = Object.fromEntries(paperFile.questions.map((q) => [q.number, q.reading]));
  // Case and spacing do not count, as the instructions and marking say
  const norm = (x) => String(x ?? "").toLowerCase().replace(/\s+/g, " ").trim();
  let same = 0;
  for (const r of readings) {
    const agree = norm(r.reading) === norm(checked[r.number]);
    same += agree;
    console.log(`${String(r.number).padStart(2)}  ${r.read_by.padEnd(5)} ${r.sure ? "sure  " : "HELD  "} ${JSON.stringify(r.reading).padEnd(20)}` +
      ` checked: ${JSON.stringify(checked[r.number]).padEnd(18)} ${agree ? "" : r.sure ? "<- differs" : "<- held for a person"}`);
  }
  const sureWrong = readings.filter((r) => r.sure && norm(r.reading) !== norm(checked[r.number])).length;
  console.log(`\n${same} of ${readings.length} read as checked; ${readings.filter((r) => !r.sure).length} held; ${sureWrong} read differently while sure`);

  // Marked on this side with the same Python as the phone, and saved
  const paper = await data.paperWithAnswers(A, paperId);
  const marks = JSON.parse(execFileSync(join(ROOT, ".venv", "bin", "python"), ["-c", `
import json, sys
sys.path[:0] = ["${ROOT}", "${join(ROOT, "app")}"]
import bridge
d = json.load(sys.stdin)
print(json.dumps(bridge.mark_answers(d["spec"], d["answers"])))`], { input: JSON.stringify({ spec, answers: paper.answers }), encoding: "utf8" }));
  const state = await data.saveMarks(A, paperId, marks);
  console.log(`marked: ${marks.filter((m) => m.right).length} right, state ${state} (the checked paper had ${paperFile.questions.filter((q) => q.right).length} right)`);
  if (sureWrong) failed++;
} catch (e) {
  console.log("FAIL", e.message);
  failed++;
} finally {
  if (family) {
    const { body } = await admin("GET", `/storage/v1/object/list/photos`, undefined);
    const list = await fetch(`${URL_}/storage/v1/object/list/photos`, { method: "POST",
      headers: { apikey: SECRET, "Content-Type": "application/json" }, body: JSON.stringify({ prefix: `${family}/` }) }).then((r) => r.json());
    for (const folder of list ?? []) {
      const files = await fetch(`${URL_}/storage/v1/object/list/photos`, { method: "POST",
        headers: { apikey: SECRET, "Content-Type": "application/json" }, body: JSON.stringify({ prefix: `${family}/${folder.name}/` }) }).then((r) => r.json());
      if (files?.length) await fetch(`${URL_}/storage/v1/object/photos`, { method: "DELETE",
        headers: { apikey: SECRET, "Content-Type": "application/json" }, body: JSON.stringify({ prefixes: files.map((f) => `${family}/${folder.name}/${f.name}`) }) });
    }
    await fetch(`${URL_}/rest/v1/families?id=eq.${family}`, { method: "DELETE", headers: { apikey: SECRET } });
  }
  if (userId) await admin("DELETE", `/auth/v1/admin/users/${userId}`);
}
process.exit(failed ? 1 : 0);
