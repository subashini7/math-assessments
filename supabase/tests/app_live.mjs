// The app's data calls (app/data.js), run against the real
// project as two signed-in parents, with the same supabase-js the page loads.
//
//     cd supabase && npm run test:app
//
// The two test
// parents and everything they make are deleted afterwards, even when a check fails.
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { randomBytes } from "node:crypto";
import { createClient } from "@supabase/supabase-js";

const HERE = dirname(fileURLToPath(import.meta.url));
const data = await import(join(HERE, "..", "..", "app", "data.js"));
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
async function fails(fn) {
  try { await fn(); return null; } catch (e) { return e.message; }
}
async function admin(method, path, body) {
  const r = await fetch(`${URL_}${path}`, { method, headers: { apikey: SECRET, "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body) });
  return { status: r.status, body: await r.json().catch(() => null) };
}

const run = randomBytes(4).toString("hex");
const made = [];
async function parent(n) {
  const email = `app-test-${run}-${n}@example.com`, password = randomBytes(18).toString("base64url");
  const r = await admin("POST", "/auth/v1/admin/users", { email, password, email_confirm: true });
  if (r.status >= 300) throw new Error(`making ${n}: ${r.status}`);
  made.push(r.body.id);
  // A client of its own, as each parent's browser would have
  const sb = createClient(URL_, PUB, { auth: { persistSession: false, autoRefreshToken: false } });
  const s = await sb.auth.signInWithPassword({ email, password });
  if (s.error) throw new Error(`signing in ${n}: ${s.error.message}`);
  return sb;
}

const families = [];
try {
  const A = await parent("a"), B = await parent("b");

  // Two tabs (or ten) asking at the same moment must still make one family: the
  // first real sign-in made two this way.
  const at_once = await Promise.all(Array.from({ length: 10 }, () => data.startFamily(A)));
  check(new Set(at_once).size === 1, "ten calls at the same moment make one family, not several", JSON.stringify([...new Set(at_once)]));
  const famA = await data.startFamily(A);
  families.push(famA);
  check(famA && (await data.startFamily(A)) === famA, "a parent's first visit makes a family, the next visit finds it");
  const famB = await data.startFamily(B);
  families.push(famB);
  check((await data.listChildren(A)).length === 0, "a new family has no children");

  const zoe = await data.addChild(A, famA, "  Zoë  ", "5");
  check(zoe.nickname === "Zoë" && zoe.level === "5", "adding a child trims the name", JSON.stringify(zoe));
  const sam = await data.addChild(A, famA, "Sam", "Mathematics I");
  const list = await data.listChildren(A);
  check(list.map((c) => c.nickname).join() === "Zoë,Sam", "children are listed oldest first", JSON.stringify(list));

  check(/already have a child called zoë/.test(await fails(() => data.addChild(A, famA, " zoë ", "3")) ?? ""),
    "a second child with the same name is refused, whatever the capitals and spaces");
  check(/already have a child called ZOË/.test(await fails(() => data.changeChild(A, sam.id, "ZOË", "4")) ?? ""),
    "renaming a child to a brother's or sister's name is refused");
  check(/first name/.test(await fails(() => data.addChild(A, famA, "   ", "3")) ?? ""), "an empty name is refused, with a reason");
  check(/30 characters/.test(await fails(() => data.addChild(A, famA, "x".repeat(31), "3")) ?? ""), "a name over 30 characters is refused");
  check(await fails(() => data.addChild(A, famA, "Kim", "grade 9")), "a level that is not one of the app's is refused");
  check(await fails(() => data.addChild(A, famB, "Kim", "3")), "a child cannot be added to another family");

  const renamed = await data.changeChild(A, zoe.id, "Zoe", "6");
  check(renamed.nickname === "Zoe" && renamed.level === "6", "a child can be renamed and moved up a level");

  const ben = await data.addChild(B, famB, "Ben", "1");
  check((await data.addChild(B, famB, "Zoë", "2")).nickname === "Zoë", "another family can use the same name");
  check((await data.listChildren(B)).map((c) => c.nickname).join() === "Ben,Zoë", "each family sees only its own children");
  check(/could not be found/.test(await fails(() => data.changeChild(A, ben.id, "X", "1")) ?? ""),
    "renaming another family's child fails as 'not found'");
  check(/could not be found/.test(await fails(() => data.removeChild(A, ben.id)) ?? ""),
    "removing another family's child fails as 'not found'");
  check((await data.listChildren(B)).length === 2, "and the other family's children are untouched");

  await data.removeChild(A, sam.id);
  check((await data.listChildren(A)).map((c) => c.nickname).join() === "Zoe", "a child can be removed");

  check(data.levelName("K") === "Kindergarten" && data.levelName("7") === "Grade 7" && data.levelName("HS") === "High school, all courses",
    "levels are named the way students.py names them");

  // Screen 2: save a sheet made in the browser, read it back, and shape it for Python
  const ten = Array.from({ length: 10 }, (_, i) => ({ standard: "5.NF.A.1", template: "5.NF.A.1:t", reason: "coverage",
    why: "never asked", text: `Q${i + 1}`, answer: String(i), accept: [String(i)], figure: null }));
  const sheetB = { letter: "B", qr_payload: "mpt:test=B&h=12345678", seed: 42, questions: ten,
    spec: { test_id: "B", qr_payload: "mpt:test=B&h=12345678", side: 25, questions: ten.map((q, i) => ({ id: `B${i + 1}`, number: i + 1, ...q })) } };
  const saved = await data.saveSheet(A, zoe.id, sheetB);
  check(typeof saved === "string", "a sheet made in the browser is saved with its questions");
  const got = await data.childSheets(A, zoe.id);
  check(got.length === 1 && got[0].letter === "B" && got[0].questions.length === 10 && got[0].qr_payload === sheetB.qr_payload,
    "the child's sheets come back with their questions", JSON.stringify(got.map((s) => [s.letter, s.questions.length])));
  const forPy = data.forPython(got);
  check(forPy.sheets[0].questions.map((q) => q.text).join() === ten.map((q) => q.text).join() &&
        forPy.papers.length === 0 && forPy.answers.length === 0, "and are put in question order for Python");
  check(/saved meanwhile/.test(await fails(() => data.saveSheet(A, zoe.id, sheetB)) ?? ""),
    "saving the same letter twice is refused, with a reason");
  check(await fails(() => data.saveSheet(A, ben.id, { ...sheetB, letter: "C", qr_payload: "x" })),
    "a sheet cannot be saved for another family's child");
  check((await data.childSheets(B, zoe.id)).length === 0, "another family cannot read the child's sheets");
  const sums = await data.sheetSummaries(A);
  check(sums.length === 1 && sums[0].child_id === zoe.id && sums[0].letter === "B" && data.sheetState(sums[0]) === "not marked yet",
    "the cards' sheet lists show each sheet and where it has got to", JSON.stringify(sums));
  check((await data.sheetSummaries(B)).every((x) => x.child_id !== zoe.id), "and another family's lists do not include it");
  const again = await data.sheetToReprint(A, sums[0].id);
  check(again.qr_payload === sheetB.qr_payload && again.questions.map((q) => q.text).join() === ten.map((q) => q.text).join(),
    "a sheet to print again comes back with its QR and its questions in order");
  check(await fails(() => data.sheetToReprint(B, sums[0].id)), "another family cannot fetch it to print");
  check(data.sheetState({ papers: [{ status: "to_confirm" }] }) === "answers to confirm" &&
        data.sheetState({ papers: [{ status: "uploaded" }, { status: "marked" }] }) === "marked",
    "a sheet's state reads right once it is photographed and marked");

  // Screens 3 to 7: photograph, read (the server's step simulated), mark, confirm, report, retake
  const PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==";
  const found = await data.sheetForPayload(A, sheetB.qr_payload);
  check(found && found.id === saved && found.children.nickname === "Zoe", "a photo's QR finds the family's sheet and its child");
  check((await data.sheetForPayload(B, sheetB.qr_payload)) === null, "another family's photo of it finds nothing");
  const crops = Object.fromEntries(sheetB.spec.questions.flatMap((q) => [[`${q.id}.png`, PNG], [`${q.id}_working.png`, PNG]]));
  const paperId = await data.uploadPaper(A, famA, saved, crops);
  check(typeof paperId === "string", "the crops are uploaded and the paper recorded");
  check(await fails(() => data.uploadPaper(B, famA, saved, { "x.png": PNG })), "another family cannot upload into this family's folder");
  const rr = await fetch(`${URL_}/rest/v1/rpc/record_readings`, { method: "POST", headers: { apikey: SECRET, "Content-Type": "application/json" },
    body: JSON.stringify({ paper: paperId, readings: sheetB.spec.questions.map((q) => ({ number: q.number, reading: String(q.number - 1),
      sure: q.number !== 4, read_by: q.number === 4 ? "opus" : "haiku" })) }) });
  check(rr.ok, "the server stores the readings", String(rr.status));
  let pp = await data.paperWithAnswers(A, paperId);
  check(pp.answers.length === 10 && pp.answers[3].sure === false && pp.sheet.letter === "B", "the paper comes back with its ten readings");
  const marks = pp.answers.map((x) => ({ number: x.number, right: x.reading === String(x.number - 1), diagnosis: null }));
  check((await data.saveMarks(A, paperId, marks)) === "to_confirm", "with an answer held, the marked paper waits to be confirmed");
  check(await fails(() => data.saveMarks(B, paperId, marks)), "another family cannot mark it");
  await data.confirmAnswer(A, paperId, 4, " 3 ");
  check((await data.saveMarks(A, paperId, marks)) === "marked", "once confirmed, the paper is marked");
  pp = await data.paperWithAnswers(A, paperId);
  check(pp.answers[3].confirmed_reading === "3" && pp.answers[3].right === true && pp.status === "marked", "the confirmed answer is marked");
  const urls = await data.cropUrls(A, pp.photo_path, ["B1.png"]);
  check(urls["B1.png"]?.startsWith("http"), "the family can see its crops through a short-lived link");
  check(!(await data.cropUrls(B, pp.photo_path, ["B1.png"]))["B1.png"], "another family cannot");
  await data.reportConfusing(A, famA, pp, 3, "");
  pp = await data.paperWithAnswers(A, paperId);
  check(pp.answers[2].voided === true, "a question marked confusing no longer counts");
  const listed = await A.storage.from("photos").list(pp.photo_path);
  check(listed.data?.length === 20, "the ten answer and ten working crops are in the family's folder", String(listed.data?.length));
  await data.deletePaper(A, pp);
  check((await A.storage.from("photos").list(pp.photo_path)).data?.length === 0, "taking it again removes the old crops");
  check((await data.childSheets(A, zoe.id))[0].papers.length === 0, "and the old paper with its answers");

  await A.auth.signOut();
  check(/signed out|JWT|permission/i.test((await fails(() => data.listChildren(A))) ?? "") ||
        (await data.listChildren(A).catch(() => [])).length === 0, "after signing out, nothing can be read");
} catch (e) {
  check(false, "the test itself ran", e.stack?.split("\n").slice(0, 3).join(" | "));
} finally {
  for (const f of families) await fetch(`${URL_}/rest/v1/families?id=eq.${f}`, { method: "DELETE", headers: { apikey: SECRET } });
  for (const id of made) await admin("DELETE", `/auth/v1/admin/users/${id}`);
  const left = await admin("GET", "/auth/v1/admin/users?per_page=1000");
  const stray = (left.body?.users ?? []).filter((u) => u.email?.startsWith(`app-test-${run}`));
  check(stray.length === 0, "the test parents and their data were deleted afterwards", `${stray.length} left`);
}
console.log(failed ? `\n${failed} check(s) failed` : "\nthe app's data calls work");
process.exit(failed ? 1 : 0);
