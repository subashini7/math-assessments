// read-answers: read the handwriting on one photographed paper.
//
// POST { paper: <paper id> } with the signed-in parent's session (supabase-js
// functions.invoke sends it). The paper must be the parent's own: it is looked up
// as the parent, so the database's access rules decide. Then, as the server:
//   - at most DAILY_LIMIT papers a family a day (the AI costs money);
//   - the answer and working crops are fetched from the private photos bucket;
//   - each answer is read with option C (reading.ts) - the AI key never leaves here;
//   - the readings are stored with record_readings.
// Returns { readings: [{ number, reading, sure, other_reading, read_by }] }.
// Marking is not done here: the phone marks with mark.py (save_marks).
import Anthropic from "npm:@anthropic-ai/sdk@1.14.0";
import { createClient } from "npm:@supabase/supabase-js@2.119.2";
import { type Answer, plain, readAll } from "./reading.ts";

const DAILY_LIMIT = 15;
const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const reply = (status: number, body: unknown) =>
  new Response(JSON.stringify(body), { status, headers: { ...CORS, "Content-Type": "application/json" } });

// The project's keys, as Supabase provides them to functions: the older single
// variable, or the newer JSON set ({"default": "sb_..."}) of a project on the new
// API keys.
function projectKey(single: string, set: string): string | undefined {
  const one = Deno.env.get(single);
  if (one) return one;
  try {
    const all = JSON.parse(Deno.env.get(set) ?? "{}");
    return all.default ?? Object.values(all)[0];
  } catch {
    return undefined;
  }
}

function base64(bytes: Uint8Array): string {
  let s = "";
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(s);
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: CORS });
  if (req.method !== "POST") return reply(405, { error: "POST only" });
  const url = Deno.env.get("SUPABASE_URL")!;
  const anon = projectKey("SUPABASE_ANON_KEY", "SUPABASE_PUBLISHABLE_KEYS");
  const service = projectKey("SUPABASE_SERVICE_ROLE_KEY", "SUPABASE_SECRET_KEYS");
  if (!url || !anon || !service) return reply(500, { error: "The server is missing the project's keys." });
  const key = Deno.env.get("ANTHROPIC_API_KEY");
  if (!key) return reply(500, { error: "The reader is not set up yet (no AI key on the server)." });

  let paperId: string;
  try {
    paperId = (await req.json()).paper;
  } catch {
    return reply(400, { error: "Send { paper: <id> }." });
  }

  // As the parent: their own paper, or nothing
  const asParent = createClient(url, anon, {
    global: { headers: { Authorization: req.headers.get("Authorization") ?? "" } },
    auth: { persistSession: false },
  });
  const { data: paper, error } = await asParent.from("papers")
    .select("id, photo_path, sheet:sheets(spec, child:children(family_id))").eq("id", paperId).maybeSingle();
  if (error) return reply(401, { error: "Sign in again." });
  if (!paper || !paper.photo_path) return reply(404, { error: "That paper was not found." });
  const family = (paper as any).sheet.child.family_id as string;
  const spec = (paper as any).sheet.spec;

  const admin = createClient(url, service, { auth: { persistSession: false } });
  const since = new Date(Date.now() - 24 * 3600 * 1000).toISOString();
  const { count } = await admin.from("reading_requests").select("id", { count: "exact", head: true })
    .eq("family_id", family).gte("at", since);
  if ((count ?? 0) >= DAILY_LIMIT) {
    return reply(429, { error: `${DAILY_LIMIT} sheets have been read for this family in the last day. Try again tomorrow.` });
  }
  await admin.from("reading_requests").insert({ family_id: family, paper_id: paperId });

  // The crops, uploaded by the phone as <photo_path>/<question id>.png and _working.png
  async function crop(name: string): Promise<string | undefined> {
    const { data } = await admin.storage.from("photos").download(`${paper!.photo_path}/${name}`);
    return data ? base64(new Uint8Array(await data.arrayBuffer())) : undefined;
  }
  const questions = spec.questions as { id: string; number: number; text: string }[];
  const answers: Answer[] = [];
  for (const q of questions) {
    const answerPng = await crop(`${q.id}.png`);
    if (!answerPng) return reply(400, { error: `The crop for question ${q.number} is missing. Take the photo again.` });
    answers.push({ question: plain(q.text), answerPng, workingPng: await crop(`${q.id}_working.png`) });
  }

  const readings = await readAll(new Anthropic({ apiKey: key }) as any, answers);
  const rows = readings.map((r, i) => ({ number: questions[i].number, ...r }));
  const { error: saveError } = await admin.rpc("record_readings", {
    paper: paperId, readings: rows.map(({ number, reading, sure, read_by }) => ({ number, reading, sure, read_by })),
  });
  if (saveError) return reply(500, { error: "The readings could not be saved. Try again." });
  return reply(200, { readings: rows });
});
