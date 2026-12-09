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
  const { data, error } = await sb.from("children").select("id, nickname, level, created_at").order("created_at");
  if (error) throw new Error(friendly(error));
  return data;
}

export async function addChild(sb, family, nickname, level) {
  const problem = nicknameProblem(nickname);
  if (problem) throw new Error(problem);
  const { data, error } = await sb.from("children")
    .insert({ family_id: family, nickname: nickname.trim(), level }).select("id, nickname, level, created_at").single();
  if (error) throw new Error(friendly(error, nickname.trim()));
  return data;
}

export async function changeChild(sb, id, nickname, level) {
  const problem = nicknameProblem(nickname);
  if (problem) throw new Error(problem);
  const { data, error } = await sb.from("children")
    .update({ nickname: nickname.trim(), level }).eq("id", id).select("id, nickname, level, created_at");
  if (error) throw new Error(friendly(error, nickname.trim()));
  if (!data.length) throw new Error("That child could not be found. Reload the page.");
  return data[0];
}

// Deletes the child and every sheet, photo record and mark of theirs.
export async function removeChild(sb, id) {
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
  const { data, error } = await sb.from("sheets").select("id, child_id, letter, made_at, papers(status)").order("made_at");
  if (error) throw new Error(friendly(error));
  return data;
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
