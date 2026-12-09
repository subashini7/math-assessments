// Reading one handwritten answer, the way option C was measured (Plan.md step 3):
// Claude Haiku 5.5 first; Claude Opus 5.5 when Haiku is not sure; held for a person
// when Opus is not sure either. SYSTEM and SCHEMA are exactly those of
// scripts/reading_test.py (prompt version checked by supabase/tests/reading.test.mjs),
// so the app reads as the measured option did.
//
// No imports: the server function passes in its Anthropic client, so this file can
// be tested with a stand-in.

export const SYSTEM = `You read a child's handwritten answer on a printed maths practice sheet.

You get the question, a crop of the answer box, and a crop of the child's working.
Write down exactly what is in the answer box. Do not correct, complete or tidy it:
a missing decimal point, a dropped zero, a wrong or missing unit, or a comma where a
point belongs is what the teacher needs to see. Use the working only to settle what
an unclear mark in the answer box is, never to replace what the child wrote there.

Write it as plain text:
- fractions as 3/4, mixed numbers as 2 1/4, powers as cm² or cm³
- a minus sign as -, a times sign as ×, and <, >, = as written
- a unit or word the child wrote, after the number, as written
- an empty box as an empty string

A person confirms every answer you are not sure of, and that takes their time. So
say sure = false only when the doubt could change the answer itself: a different
digit, sign, decimal point, fraction, letter, unit or word that answers the
question. Then give that other reading.

Say sure = true when the answer is clear, even if something small is not:
- upper or lower case, spacing, or how a sign or symbol is drawn
- a label word after a number that runs off the edge ("204 mark" for 204 markers):
  write what is visible
- a stray mark, a crossing-out the child clearly abandoned, or a box line touching
  the writing

If the part that matters (the number, its sign, a denominator, a unit) is cut off
or covered, say sure = false.`;

export const SCHEMA = {
  type: "object",
  properties: {
    reading: { type: "string", description: "exactly what is in the answer box" },
    sure: { type: "boolean" },
    other_reading: { type: "string", description: "the other way it could be read; empty if sure" },
  },
  required: ["reading", "sure", "other_reading"],
  additionalProperties: false,
};

export const MODELS = { haiku: "claude-haiku-5-5", opus: "claude-opus-5-5" };
export const EFFORT = "low";

export interface Answer {
  question: string;          // the question as printed, as plain text
  answerPng: string;         // base64 PNG of the answer box crop
  workingPng?: string;       // base64 PNG of the working crop, if there is one
}

export interface Reading {
  reading: string;
  sure: boolean;
  other_reading: string;
  read_by: "haiku" | "opus";
}

// A minimal view of the Anthropic client: messages.create(params) -> response
export interface Client {
  messages: { create(params: Record<string, unknown>): Promise<any> };
}

// The question's text from a sheet's spec, as plain text: no markup or entities.
export function plain(text: string): string {
  return text.replace(/<br\s*\/?>/gi, "\n").replace(/<[^>]+>/g, "")
    .replace(/&nbsp;| /g, " ").replace(/&gt;/g, ">").replace(/&lt;/g, "<").replace(/&amp;/g, "&")
    .replace(/[ \t]+/g, " ").trim();
}

export function request(a: Answer, model: string) {
  const image = (data: string) => ({ type: "image", source: { type: "base64", media_type: "image/png", data } });
  const content: unknown[] = [{ type: "text", text: `Question: ${a.question}\n\nThe answer box:` }, image(a.answerPng)];
  if (a.workingPng) content.push({ type: "text", text: "The child's working:" }, image(a.workingPng));
  return {
    model, max_tokens: 4000, system: SYSTEM,
    output_config: { effort: EFFORT, format: { type: "json_schema", schema: SCHEMA } },
    messages: [{ role: "user", content }],
  };
}

// One model's reading. A refusal, a cut-off reply or a failed call counts as not
// sure, so the answer is held for a person rather than guessed.
export async function readWith(client: Client, a: Answer, which: "haiku" | "opus"): Promise<Reading> {
  try {
    const r = await client.messages.create(request(a, MODELS[which]));
    const text = r.content?.find((b: any) => b.type === "text")?.text;
    if (r.stop_reason !== "end_turn" || !text) return { reading: "", sure: false, other_reading: "", read_by: which };
    const got = JSON.parse(text);
    return { reading: String(got.reading ?? ""), sure: !!got.sure, other_reading: String(got.other_reading ?? ""), read_by: which };
  } catch (err) {
    console.error(`${which} could not read an answer:`, (err as Error)?.message ?? err);
    return { reading: "", sure: false, other_reading: "", read_by: which };
  }
}

// Option C: Haiku; if Haiku is not sure, Opus; if Opus is not sure, held (sure =
// false, with Opus's reading shown to the person as the likely one).
export async function readAnswer(client: Client, a: Answer): Promise<Reading> {
  const h = await readWith(client, a, "haiku");
  if (h.sure) return h;
  return await readWith(client, a, "opus");
}

// Many answers, a few at a time.
export async function readAll(client: Client, answers: Answer[], atOnce = 5): Promise<Reading[]> {
  const out: Reading[] = new Array(answers.length);
  let next = 0;
  async function worker() {
    while (next < answers.length) {
      const i = next++;
      out[i] = await readAnswer(client, answers[i]);
    }
  }
  await Promise.all(Array.from({ length: Math.min(atOnce, answers.length) }, worker));
  return out;
}
