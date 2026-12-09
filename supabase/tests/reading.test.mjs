// The server's reader (functions/read-answers/reading.ts) against a stand-in AI:
// the same instructions and answer format as the option C that was measured
// (scripts/reading_test.py), and option C's routes.
//
//     cd supabase && npm run test:reading
import { execFileSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as R from "../functions/read-answers/reading.ts";

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, "..", "..");
let failed = 0;
function check(ok, what, detail = "") {
  console.log(`${ok ? "ok  " : "FAIL"} ${what}${!ok && detail ? `\n       ${detail}` : ""}`);
  if (!ok) failed++;
}

// What reading_test.py sends, from Python itself
const py = JSON.parse(execFileSync(join(ROOT, ".venv", "bin", "python"), ["-c", `
import json, sys
sys.path.insert(0, "scripts"); sys.argv = ["x"]
import reading_test as t
print(json.dumps({"system": t.SYSTEM, "schema": t.SCHEMA}))`], { cwd: ROOT, encoding: "utf8" }));
check(R.SYSTEM === py.system, "the instructions are exactly those option C was measured with");
check(JSON.stringify(R.SCHEMA) === JSON.stringify(py.schema), "and so is the answer format");

const answer = { question: "Work out 6 × 7", answerPng: "AAAA", workingPng: "BBBB" };
const req = R.request(answer, R.MODELS.haiku);
check(req.model === "claude-haiku-5-5" && req.max_tokens === 4000 && req.system === R.SYSTEM &&
      req.output_config.effort === "low" && req.output_config.format.type === "json_schema" &&
      req.messages[0].content.length === 4 && req.messages[0].content[0].text === "Question: Work out 6 × 7\n\nThe answer box:" &&
      req.messages[0].content[3].source.data === "BBBB",
  "the request is the one reading_test.py measured: question, answer box, working");
check(R.request({ ...answer, workingPng: undefined }, "m").messages[0].content.length === 2, "without working, just the answer box");
check(R.plain("Write &gt;, &lt; or = in the gap.<br/>327 __ 305") === "Write >, < or = in the gap.\n327 __ 305",
  "a question's markup becomes plain text");

// A stand-in client: answers by model, in order
function fake(replies) {
  const calls = [];
  return {
    calls,
    messages: {
      async create(params) {
        calls.push(params.model);
        const r = replies[params.model].shift();
        if (r instanceof Error) throw r;
        return r;
      },
    },
  };
}
const said = (reading, sure, other = "") => ({ stop_reason: "end_turn", content: [{ type: "text", text: JSON.stringify({ reading, sure, other_reading: other }) }] });

let c = fake({ "claude-haiku-5-5": [said("42", true)], "claude-opus-5-5": [] });
let r = await R.readAnswer(c, answer);
check(r.reading === "42" && r.sure && r.read_by === "haiku" && c.calls.join() === "claude-haiku-5-5", "Haiku sure: Haiku's reading, Opus not asked");

c = fake({ "claude-haiku-5-5": [said("8.3", false, "83")], "claude-opus-5-5": [said("8.3", true)] });
r = await R.readAnswer(c, answer);
check(r.reading === "8.3" && r.sure && r.read_by === "opus" && c.calls.length === 2, "Haiku unsure: Opus reads it");

c = fake({ "claude-haiku-5-5": [said("0.25", false, "0.23")], "claude-opus-5-5": [said("0.25", false, "0.23")] });
r = await R.readAnswer(c, answer);
check(r.reading === "0.25" && !r.sure && r.other_reading === "0.23" && r.read_by === "opus", "both unsure: held, with Opus's reading to confirm");

c = fake({ "claude-haiku-5-5": [new Error("network")], "claude-opus-5-5": [{ stop_reason: "refusal", content: [] }] });
r = await R.readAnswer(c, answer);
check(!r.sure && r.reading === "", "a failed call or a refusal is held for a person, never guessed");

c = fake({ "claude-haiku-5-5": [{ stop_reason: "max_tokens", content: [{ type: "text", text: '{"reading": "4' }] }], "claude-opus-5-5": [said("4", true)] });
r = await R.readAnswer(c, answer);
check(r.reading === "4" && r.read_by === "opus", "a cut-off reply counts as unsure, so Opus reads it");

c = fake({ "claude-haiku-5-5": Array.from({ length: 10 }, (_, i) => said(String(i), true)), "claude-opus-5-5": [] });
const all = await R.readAll(c, Array.from({ length: 10 }, (_, i) => ({ ...answer, question: `Q${i}` })));
check(all.length === 10 && all.every((x) => x.sure), "ten answers are all read");

console.log(failed ? `\n${failed} check(s) failed` : "\nthe reader works as option C was measured");
process.exit(failed ? 1 : 0);
