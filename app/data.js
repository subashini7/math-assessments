// What the app reads and writes, as functions of a Supabase client. No page code
// here, so the same functions run in the browser and in a test from Node.
//
// Every call goes through the database's own access rules: a parent can only ever
// reach their own family's rows, whatever this code asks for.

// The same levels as students.py and the children table: a grade, then from high
// school a course.
export const LEVELS = [
  ["K", "Kindergarten"],
  ["1", "Grade 1"], ["2", "Grade 2"], ["3", "Grade 3"], ["4", "Grade 4"],
  ["5", "Grade 5"], ["6", "Grade 6"], ["7", "Grade 7"], ["8", "Grade 8"],
  ["Mathematics I", "Mathematics I"], ["Mathematics II", "Mathematics II"], ["Mathematics III", "Mathematics III"],
  ["Algebra I", "Algebra I"], ["Geometry", "Geometry"], ["Algebra II", "Algebra II"],
  ["Calculus", "Calculus"], ["AP Statistics", "AP Statistics"],
  ["HS", "High school, all courses"],
];
export const levelName = (code) => (LEVELS.find(([c]) => c === code) ?? [code, code])[1];
export const NICKNAME_MAX = 30;

// Why a nickname cannot be used, or null if it can.
export function nicknameProblem(name) {
  const n = (name ?? "").trim();
  if (!n) return "Write a first name or nickname.";
  if (n.length > NICKNAME_MAX) return `Keep it to ${NICKNAME_MAX} characters.`;
  return null;
}

// Sends the sign-in email. `back` is the page the link should open.
export async function sendSignInLink(sb, email, back) {
  const { error } = await sb.auth.signInWithOtp({ email: email.trim(), options: { emailRedirectTo: back } });
  if (error) throw new Error(friendly(error));
}

// The signed-in parent's family id, made on their first visit.
export async function startFamily(sb) {
  const { data, error } = await sb.rpc("start_family");
  if (error) throw new Error(friendly(error));
  return data;
}

export async function listChildren(sb) {
  const { data, error } = await sb.from("children").select("id, nickname, level, covered, created_at, ask_again").order("created_at");
  if (error) throw new Error(friendly(error));
  return data;
}

// `covered`: the grade-5 sections the class has covered, or null for all of them.
export async function addChild(sb, family, nickname, level, covered = null) {
  const problem = nicknameProblem(nickname);
  if (problem) throw new Error(problem);
  const { data, error } = await sb.from("children")
    .insert({ family_id: family, nickname: nickname.trim(), level, covered }).select("id, nickname, level, covered, created_at").single();
  if (error) throw new Error(friendly(error, nickname.trim()));
  return data;
}

export async function changeChild(sb, id, nickname, level, covered = null) {
  const problem = nicknameProblem(nickname);
  if (problem) throw new Error(problem);
  const { data, error } = await sb.from("children")
    .update({ nickname: nickname.trim(), level, covered }).eq("id", id).select("id, nickname, level, covered, created_at, ask_again");
  if (error) throw new Error(friendly(error, nickname.trim()));
  if (!data.length) throw new Error("That child could not be found. Reload the page.");
  return data[0];
}

// Deletes the child and every sheet, photo record and mark of theirs, and their crops.
export async function removeChild(sb, id) {
  await removeChildsCrops(sb, id);
  const { data, error } = await sb.from("children").delete().eq("id", id).select("id");
  if (error) throw new Error(friendly(error));
  if (!data.length) throw new Error("That child could not be found. Reload the page.");
}

// A child's sheets, oldest first, each with its questions, and any photographed
// papers with their answers. One request; the access rules apply to every part.
export async function childSheets(sb, childId) {
  const { data, error } = await sb.from("sheets")
    .select("id, letter, qr_payload, spec, seed, made_at, questions(number, body), papers(id, status, done_on, created_at, answers(*))")
    .eq("child_id", childId).order("made_at");
  if (error) throw new Error(friendly(error));
  return data;
}

// Every child's sheets, without their contents: for the lists on the cards.
export async function sheetSummaries(sb) {
  const { data, error } = await sb.from("sheets").select("id, child_id, letter, made_at, papers(id, status)").order("made_at");
  if (error) throw new Error(friendly(error));
  return data;
}

// Sheets not marked yet, newest first: to choose from when a sheet's QR cannot be read.
export async function unmarkedSheets(sb) {
  const { data, error } = await sb.from("sheets")
    .select("id, letter, qr_payload, made_at, children(nickname), papers(id, status)")
    .order("made_at", { ascending: false });
  if (error) throw new Error(friendly(error));
  return data.filter((s) => !s.papers.some((p) => p.status === "marked" || p.status === "to_confirm"));
}

// One sheet as saved, to print it again: its QR, layout and questions in order.
export async function sheetToReprint(sb, id) {
  const { data, error } = await sb.from("sheets").select("letter, qr_payload, spec, questions(number, body)").eq("id", id).single();
  if (error) throw new Error(friendly(error));
  return { ...data, questions: [...data.questions].sort((a, b) => a.number - b.number).map((q) => q.body) };
}

// Where a sheet has got to, in words.
export function sheetState(sheet) {
  if (sheet.papers.some((p) => p.status === "marked")) return "marked";
  if (sheet.papers.some((p) => p.status === "to_confirm")) return "answers to confirm";
  if (sheet.papers.length) return "photographed";
  return "not marked yet";
}

// What bridge.py's next_sheets takes, from childSheets' result.
export function forPython(sheets) {
  return {
    sheets: sheets.map((s) => ({
      id: s.id, letter: s.letter, spec: s.spec,
      questions: [...s.questions].sort((a, b) => a.number - b.number).map((q) => q.body),
    })),
    papers: sheets.flatMap((s) => s.papers.map(({ answers, ...p }) => ({ ...p, sheet_id: s.id }))),
    answers: sheets.flatMap((s) => s.papers.flatMap((p) => p.answers)),
  };
}

// Saves a sheet made by bridge.py, with its ten questions, in one step.
export async function saveSheet(sb, childId, sheet) {
  const { data, error } = await sb.rpc("save_sheet", {
    child: childId, letter: sheet.letter, qr_payload: sheet.qr_payload, spec: sheet.spec,
    seed: sheet.seed, questions: sheet.questions,
  });
  if (error) throw new Error(friendly(error));
  return data;
}

// ---------------------------------------------------------------- photographed papers

// The family's sheet a photo's QR names, with its child and any papers; or null.
export async function sheetForPayload(sb, payload) {
  const { data, error } = await sb.from("sheets")
    .select("id, letter, qr_payload, spec, child_id, children(nickname), papers(id, status, photo_path)")
    .eq("qr_payload", payload).limit(1);
  if (error) throw new Error(friendly(error));
  return data[0] ?? null;
}

// Uploads a paper's crops into the family's private folder, then records the paper.
// crops: { "<file name>": base64 PNG }. Returns the paper's id.
export async function uploadPaper(sb, family, sheetId, crops) {
  const folder = `${family}/${crypto.randomUUID()}`;
  for (const [name, b64] of Object.entries(crops)) {
    const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
    const { error } = await sb.storage.from("photos").upload(`${folder}/${name}`, bytes, { contentType: "image/png" });
    if (error) {
      await removeFolder(sb, folder);
      throw new Error(`The photo could not be uploaded (${error.message}). Try again.`);
    }
  }
  const { data, error } = await sb.from("papers")
    .insert({ sheet_id: sheetId, photo_path: folder, done_on: new Date().toISOString().slice(0, 10) }).select("id").single();
  if (error) {
    await removeFolder(sb, folder);
    throw new Error(friendly(error));
  }
  return data.id;
}

// The server reads the handwriting (option C). Returns the readings.
export async function readAnswers(sb, paperId) {
  const { data, error } = await sb.functions.invoke("read-answers", { body: { paper: paperId } });
  if (error) {
    let why = error.message;
    try { why = (await error.context.json()).error ?? why; } catch {}
    throw new Error(why);
  }
  return data.readings;
}

// A paper with its sheet, its child and its answers, in question order.
export async function paperWithAnswers(sb, paperId) {
  const { data, error } = await sb.from("papers")
    .select("id, status, photo_path, done_on, sheet:sheets(id, letter, spec, child_id, children(nickname)), answers(*)")
    .eq("id", paperId).single();
  if (error) throw new Error(friendly(error));
  data.answers.sort((a, b) => a.number - b.number);
  return data;
}

export async function saveMarks(sb, paperId, marks) {
  const { data, error } = await sb.rpc("save_marks", { paper: paperId, marks });
  if (error) throw new Error(friendly(error));
  return data;                          // "marked" or "to_confirm"
}

// What a held answer really says, as the parent reads it.
export async function confirmAnswer(sb, paperId, number, text) {
  const { data, error } = await sb.from("answers").update({ confirmed_reading: text.trim() })
    .eq("paper_id", paperId).eq("number", number).select("number");
  if (error) throw new Error(friendly(error));
  if (!data.length) throw new Error("That answer could not be found. Reload the page.");
}

// "This question is confusing": it no longer counts, and the template is reported.
export async function reportConfusing(sb, family, paper, number, note) {
  const q = paper.sheet.spec.questions.find((x) => x.number === number) ?? {};
  const { error } = await sb.from("answers").update({ voided: true }).eq("paper_id", paper.id).eq("number", number);
  if (error) throw new Error(friendly(error));
  const { error: e2 } = await sb.from("confusing_reports").insert({
    family_id: family, sheet_id: paper.sheet.id, number, standard: q.standard ?? null,
    template: q.template ?? null, note: (note ?? "").slice(0, 500) || null });
  if (e2) throw new Error(friendly(e2));
}

// A short-lived link to show a crop from the private folder.
export async function cropUrls(sb, folder, names) {
  const { data, error } = await sb.storage.from("photos").createSignedUrls(names.map((n) => `${folder}/${n}`), 3600);
  if (error) return {};
  return Object.fromEntries(data.filter((d) => d.signedUrl).map((d) => [d.path.split("/").pop(), d.signedUrl]));
}

async function removeFolder(sb, folder) {
  const { data } = await sb.storage.from("photos").list(folder, { limit: 100 });
  if (data?.length) await sb.storage.from("photos").remove(data.map((f) => `${folder}/${f.name}`));
}

// A paper and its crops, so the sheet can be taken again.
export async function deletePaper(sb, paper) {
  if (paper.photo_path) await removeFolder(sb, paper.photo_path);
  const { error } = await sb.from("papers").delete().eq("id", paper.id);
  if (error) throw new Error(friendly(error));
}

// Every paper's crops for a child, before the child is removed (the database
// removes their rows itself; files in storage are not rows).
export async function removeChildsCrops(sb, childId) {
  const { data } = await sb.from("sheets").select("papers(photo_path)").eq("child_id", childId);
  for (const s of data ?? []) for (const p of s.papers) if (p.photo_path) await removeFolder(sb, p.photo_path);
}

// Supabase's messages, in words a parent can act on.
function friendly(error, name) {
  const m = error.message ?? String(error);
  if (/rate limit|too many|seconds/i.test(m)) return "Too many sign-in emails in a short time. Wait a few minutes and try again.";
  if (/not authorized|signups not allowed/i.test(m)) return "This email address cannot sign in yet.";
  if (/invalid.*email|email.*invalid/i.test(m)) return "That does not look like an email address.";
  if (/check constraint.*nickname/i.test(m)) return `Keep the name to ${NICKNAME_MAX} characters.`;
  if (/one_name_per_family/.test(m)) return `You already have a child called ${name ?? "that"}.`;
  if (/sheets_child_id_letter_key|sheets_child_id_qr_payload_key/.test(m))
    return "A sheet with that letter was saved meanwhile, perhaps in another tab. Make the sheet again.";
  if (/JWT|session|not authenticated/i.test(m)) return "You have been signed out. Sign in again.";
  if (/Failed to fetch|NetworkError/i.test(m)) return "Could not reach the server. Check the connection and try again.";
  return m;
}
