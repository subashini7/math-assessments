"""Step 3 of Plan.md: which model should read the handwriting, and what it costs.

    python3 scripts/reading_test.py check            # confirm saved readings by eye, in the browser
    python3 scripts/reading_test.py check --n 200    # take the sample up to 200 answers
    python3 scripts/reading_test.py run haiku        # send each checked answer to Haiku 5.5
    python3 scripts/reading_test.py run opus         # and to Opus 5.5
    python3 scripts/reading_test.py score            # compare options B, C and D

1. **check** picks answers from every student's marked papers and shows each one: the
   answer box, the working beside it, the question, and the reading saved when the
   paper was marked. Most saved readings were made by Claude, so they are not the key
   until a person has looked. Press Enter if the reading is right, type the correct
   one if not, or mark it "can't tell". It saves as you go.

2. **run** sends only the two crops and the question text, never a name or a whole
   page, and never the expected answer. The model gives a reading and says whether it
   is sure. It stops at --max-dollars (default $1), and picks up where it stopped.

3. **score** works out all three options from the two runs. Option C needs no run of
   its own: it is Haiku's reading where Haiku was sure, and Opus's where it was not,
   paying for both. The same prompt went to each model, so this is what C would do.

The number that matters most is **confident misreadings that change the mark**: the
model was sure, it was wrong, and the child's record would get a wrong result. A
misreading that leaves the mark the same (a "–7" read as "-7") is counted apart.

The API key is read from ANTHROPIC_API_KEY or from .env (git-ignored) as
ANTHROPIC_API_KEY=... Set a monthly spending limit on the key in the Console as well.

Everything this writes is under students/reading_test/, which is git-ignored: it holds
children's handwriting.
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent.parent))   # the library is in the repository root
import argparse, concurrent.futures as cf, hashlib, json, math, os, random, re, sys, threading, time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import mark
import students

HERE = Path(__file__).resolve().parent.parent   # the repository root, where .env is
OUT = students.ROOT / "reading_test"
KEY = OUT / "key.json"
RUNS = OUT / "runs"

MODELS = {"haiku": "claude-haiku-5-5", "opus": "claude-opus-5-5"}
# Dollars per million tokens (input, output), for prompts under 100K tokens. Thinking
# tokens are billed as output. Checked December 7, 2026.
PRICE = {"claude-haiku-5-5": (0.10, 0.50), "claude-opus-5-5": (4.00, 20.00)}
ANSWERS_PER_SHEET = 10

SYSTEM = """You read a child's handwritten answer on a printed maths practice sheet.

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
or covered, say sure = false."""

SCHEMA = {
    "type": "object",
    "properties": {
        "reading": {"type": "string", "description": "exactly what is in the answer box"},
        "sure": {"type": "boolean"},
        "other_reading": {"type": "string", "description": "the other way it could be read; empty if sure"},
    },
    "required": ["reading", "sure", "other_reading"],
    "additionalProperties": False,
}
PROMPT_VERSION = hashlib.sha1((SYSTEM + json.dumps(SCHEMA, sort_keys=True)).encode()).hexdigest()[:8]


# --- the sample and its key -------------------------------------------------

def specs_by_qr(who):
    out = {}
    for f in who.tests.rglob("Math_Practice_Test_*.json"):
        spec = json.loads(f.read_text())
        if spec.get("qr_payload"):
            out[spec["qr_payload"]] = spec
    return out


def all_answers():
    """Every marked answer that has both crops, keyed "<folder>/<sha1>/<id>"."""
    out = {}
    for who in students.everyone():
        specs = specs_by_qr(who)
        for p in sorted(who.papers.glob("*.json")):
            paper = json.loads(p.read_text())
            prep = who.prepared / paper.get("sha1", p.stem)
            meta = json.loads((prep / "meta.json").read_text()) if (prep / "meta.json").exists() else {}
            spec = specs.get(meta.get("qr"))
            if not spec:
                continue
            spec_q = {q["id"]: q for q in spec["questions"]}
            for q in paper.get("questions", []):
                if q["id"] in spec_q and (prep / f"{q['id']}.png").exists() and q.get("reading") is not None:
                    out[f"{who.dir.name}/{prep.name}/{q['id']}"] = {
                        "student": who.dir.name, "sha1": prep.name, "qid": q["id"],
                        "text": q.get("text") or spec_q[q["id"]].get("text", ""),
                        "saved": str(q["reading"]), "marked_right": q.get("right"),
                        "spec_q": spec_q[q["id"]],
                    }
    return out


def load_key():
    return json.loads(KEY.read_text()) if KEY.exists() else {"order": [], "checked": {}}


def save_key(key):
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = KEY.with_suffix(".tmp")
    tmp.write_text(json.dumps(key, indent=1, ensure_ascii=False))
    tmp.replace(KEY)


def extend_sample(key, answers, n, seed=7):
    """Take the sample up to n answers. Students take turns, so a child with few
    papers is not drowned out by one with many. Once in the sample, an answer stays."""
    rng = random.Random(seed)
    have = set(key["order"])
    queues = {}
    for k in sorted(answers):
        if k not in have:
            queues.setdefault(answers[k]["student"], []).append(k)
    for q in queues.values():
        rng.shuffle(q)
    while len(key["order"]) < n and any(queues.values()):
        for s in sorted(queues):
            if queues[s] and len(key["order"]) < n:
                key["order"].append(queues[s].pop())
    return key


# --- check: a local page for confirming readings by eye ---------------------

PAGE = """<!doctype html><meta charset=utf-8><title>Check readings</title>
<meta name=viewport content="width=device-width,initial-scale=1">
<style>
body{font:16px system-ui,sans-serif;margin:0 auto;max-width:760px;padding:16px;background:#fafafa;color:#222}
.top{display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap}
.q{background:#fff;border:1px solid #ddd;border-radius:8px;padding:16px;margin-top:12px}
.q p{margin:0 0 12px}.lab{font-size:13px;color:#666;margin:8px 0 4px}
img{max-width:100%;border:1px solid #ccc;image-rendering:auto;display:block}
img.box{width:100%;max-width:560px}
input{font:22px ui-monospace,monospace;padding:6px 8px;width:100%;box-sizing:border-box;margin-top:12px}
.btns{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}
button{font:15px system-ui;padding:8px 14px;border-radius:6px;border:1px solid #999;background:#fff;cursor:pointer}
button.main{background:#1f5fbf;color:#fff;border-color:#1f5fbf}
.done{color:#2a7a2a}.muted{color:#777;font-size:14px}
</style>
<div class=top><h2 style=margin:0>Check the saved readings</h2><span id=count></span></div>
<p class=muted>Write exactly what the child wrote in the answer box, not what they meant.
Enter keeps the reading as shown. Keys: Enter = save, Alt+U = can't tell, Alt+B = back.</p>
<div id=card class=q></div>
<script>
let items=[],i=0;
async function load(){items=await (await fetch('items')).json();
  i=items.findIndex(x=>!x.checked);if(i<0)i=items.length;show();}
function show(){
  const done=items.filter(x=>x.checked).length;
  document.getElementById('count').textContent=done+' of '+items.length+' checked';
  const c=document.getElementById('card');
  if(i>=items.length){c.innerHTML='<p class=done>All checked. Run: python3 scripts/reading_test.py run haiku</p>'+
    (items.length?'<button onclick="i=items.length-1;show()">Back</button>':'');return;}
  const it=items[i],k=it.checked;
  c.innerHTML=`<p class=muted>${i+1}. ${it.id}${k?' &middot; checked: '+(k.status=='unclear'?"can't tell":'"'+esc(k.reading)+'"'):''}</p>
   <p>${esc(it.text)}</p>
   <div class=lab>Answer box</div><img class=box src="img/${it.id}.png">
   <div class=lab>Working</div><img src="img/${it.id}_working.png">
   <input id=r value="${esc(k?k.reading:it.saved)}" autocomplete=off spellcheck=false>
   <div class=muted>Saved reading: "${esc(it.saved)}"</div>
   <div class=btns><button class=main onclick=save('ok')>Save (Enter)</button>
   <button onclick=save('unclear')>Can't tell</button>
   <button onclick="i=Math.max(0,i-1);show()">Back</button>
   <button onclick="i++;show()">Skip</button></div>`;
  const r=document.getElementById('r');r.focus();r.select();
  r.onkeydown=e=>{if(e.key=='Enter')save('ok');
    if(e.altKey&&e.code=='KeyU'){e.preventDefault();save('unclear')}
    if(e.altKey&&e.code=='KeyB'){e.preventDefault();i=Math.max(0,i-1);show()}};}
async function save(status){const it=items[i],reading=document.getElementById('r').value;
  const res=await fetch('save',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({id:it.id,reading,status})});
  if(!res.ok){alert('Not saved: '+await res.text());return;}
  it.checked={reading,status};i++;show();}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
load();
</script>"""


def check(args):
    answers = all_answers()
    key = extend_sample(load_key(), answers, args.n)
    save_key(key)
    lock = threading.Lock()
    id_re = re.compile(r"[\w-]+/[0-9a-f]+/[A-Z]{1,3}\d{1,2}")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body, kind="text/plain; charset=utf-8"):
            body = body if isinstance(body, bytes) else body.encode()
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/":
                return self.send(200, PAGE, "text/html; charset=utf-8")
            if self.path == "/items":
                rows = [{"id": k, "text": answers[k]["text"], "saved": answers[k]["saved"],
                         "checked": key["checked"].get(k)} for k in key["order"] if k in answers]
                return self.send(200, json.dumps(rows, ensure_ascii=False), "application/json")
            m = re.fullmatch(r"/img/(" + id_re.pattern + r")(_working)?\.png", self.path)
            if m and m[1] in answers:
                a = answers[m[1]]
                f = students.ROOT / a["student"] / "cache" / "prepared" / a["sha1"] / f"{a['qid']}{m[2] or ''}.png"
                if f.exists():
                    return self.send(200, f.read_bytes(), "image/png")
            self.send(404, "not found")

        def do_POST(self):
            if self.path != "/save":
                return self.send(404, "not found")
            d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if d.get("id") not in answers or d.get("status") not in ("ok", "unclear"):
                return self.send(400, "bad item")
            with lock:
                # Re-read first: another run may have grown the sample since this
                # page started, and saving the old copy would undo that.
                fresh = load_key()
                key["order"] = fresh["order"] + [k for k in key["order"] if k not in set(fresh["order"])]
                key["checked"] = {**fresh["checked"], **key["checked"]}
                key["checked"][d["id"]] = {"reading": d["reading"].strip(), "status": d["status"],
                                           "changed": d["reading"].strip() != answers[d["id"]]["saved"]}
                save_key(key)
            self.send(200, "ok")

    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)   # this computer only
    url = f"http://127.0.0.1:{args.port}/"
    done = sum(k in key["checked"] for k in key["order"])
    print(f"{len(key['order'])} answers in the sample, {done} checked. Saving to {KEY}")
    print(f"Open {url}  (Ctrl+C to stop)")
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()


# --- run: send each checked answer to one model -----------------------------

def load_env():
    if os.environ.get("ANTHROPIC_API_KEY"):
        return
    env = HERE / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            m = re.fullmatch(r"\s*(?:export\s+)?ANTHROPIC_API_KEY\s*=\s*['\"]?([^'\"\s]+)['\"]?\s*", line)
            if m:
                os.environ["ANTHROPIC_API_KEY"] = m[1]
                return
    sys.exit("No API key. Put ANTHROPIC_API_KEY=... in .env (it is git-ignored), "
             "and set a spending limit on the key in the Console.")


def png(path):
    import base64
    return {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                        "data": base64.standard_b64encode(path.read_bytes()).decode()}}


def request(a, model, effort):
    prep = students.ROOT / a["student"] / "cache" / "prepared" / a["sha1"]
    content = [{"type": "text", "text": f"Question: {a['text']}\n\nThe answer box:"},
               png(prep / f"{a['qid']}.png")]
    if (prep / f"{a['qid']}_working.png").exists():
        content += [{"type": "text", "text": "The child's working:"}, png(prep / f"{a['qid']}_working.png")]
    return dict(model=model, max_tokens=4000, system=SYSTEM,
                output_config={"effort": effort, "format": {"type": "json_schema", "schema": SCHEMA}},
                messages=[{"role": "user", "content": content}])


def read_one(client, k, a, model, effort):
    import anthropic
    t = time.time()
    try:
        r = client.messages.create(**request(a, model, effort))
    except (anthropic.AuthenticationError, anthropic.PermissionDeniedError) as e:
        return {"id": k, "error": f"the key was refused: {e.message}", "fatal": True}
    except anthropic.BadRequestError as e:
        return {"id": k, "error": f"bad request: {e.message}"}
    except anthropic.APIStatusError as e:
        return {"id": k, "error": f"{e.status_code}: {e.message}", "retry": True}
    except anthropic.APIConnectionError:
        return {"id": k, "error": "network", "retry": True}
    pin, pout = PRICE[model]
    cost = (r.usage.input_tokens * pin + r.usage.output_tokens * pout) / 1e6
    row = {"id": k, "model": model, "effort": effort, "prompt": PROMPT_VERSION,
           "input_tokens": r.usage.input_tokens, "output_tokens": r.usage.output_tokens,
           "cost": cost, "seconds": round(time.time() - t, 2), "stop": r.stop_reason}
    text = next((b.text for b in r.content if b.type == "text"), None)
    if r.stop_reason != "end_turn" or text is None:
        # A refusal or a cut-off reply: the app would hold it for a person.
        return {**row, "reading": None, "sure": False, "other_reading": ""}
    return {**row, **json.loads(text)}


def run(args):
    load_env()
    import anthropic
    model = MODELS[args.model]
    key = load_key()
    todo_all = [k for k in key["order"] if key["checked"].get(k)]
    if not todo_all:
        sys.exit("Nothing checked yet. Run: python3 scripts/reading_test.py check")
    RUNS.mkdir(parents=True, exist_ok=True)
    out = RUNS / f"{args.model}_{args.effort}.jsonl"
    done = {}
    if out.exists():
        for line in out.read_text().splitlines():
            row = json.loads(line)
            if row.get("prompt") == PROMPT_VERSION and "error" not in row:
                done[row["id"]] = row
    todo = [k for k in todo_all if k not in done][: args.limit]
    spent = sum(r["cost"] for r in done.values())
    print(f"{model}, effort {args.effort}: {len(done)} done before, {len(todo)} to send, "
          f"${spent:.4f} spent so far on this prompt")
    if not todo:
        return
    answers = all_answers()
    client = anthropic.Anthropic(max_retries=4)
    with out.open("a") as f, cf.ThreadPoolExecutor(args.workers) as pool:
        futures = [pool.submit(read_one, client, k, answers[k], model, args.effort)
                   for k in todo if k in answers]
        for n, fut in enumerate(cf.as_completed(futures), 1):
            row = fut.result()
            if "error" in row:
                print(f"  {row['id']}: {row['error']}")
            else:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                spent += row["cost"]
            if n % 10 == 0:
                print(f"  {n}/{len(futures)}  ${spent:.4f}")
            stop = ("Stopping." if row.get("fatal") else
                    f"Reached ${args.max_dollars:.2f}. Stopping; run again to go on."
                    if spent >= args.max_dollars else None)
            if stop:
                print(stop)
                for other in futures:
                    other.cancel()
                break
    print(f"Done. ${spent:.4f} spent in all on this prompt. Next: python3 scripts/reading_test.py score")


# --- score: options B, C and D ----------------------------------------------

def norm(s):
    """Same writing: ignore spaces and which dash or times sign was typed."""
    s = re.sub(r"\s+", "", str(s or ""))
    return s.replace("−", "-").replace("–", "-").replace("—", "-")


def upper95(bad, n):
    """Clopper-Pearson upper 95% bound for a rate seen `bad` times in n."""
    if n == 0:
        return 1.0
    lo, hi = bad / n, 1.0
    for _ in range(60):
        p = (lo + hi) / 2
        tail = sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(bad + 1))
        lo, hi = (p, hi) if tail > 0.025 else (lo, p)
    return hi


def load_run(name):
    f = RUNS / f"{name}.jsonl"
    rows = {}
    if f.exists():
        for line in f.read_text().splitlines():
            r = json.loads(line)
            if r.get("prompt") == PROMPT_VERSION and "error" not in r:
                rows[r["id"]] = r
    return rows


def score(args):
    key = load_key()
    answers = all_answers()
    haiku, opus = load_run(f"haiku_{args.effort}"), load_run(f"opus_{args.effort}")
    if not haiku and not opus:
        sys.exit(f"No runs at effort {args.effort} with the current prompt. Run: python3 scripts/reading_test.py run haiku")
    keyed = [k for k in key["order"] if key["checked"].get(k) and k in answers]

    def option_c(k):
        h = haiku.get(k)
        if h is None or k not in opus:
            return None
        if h["sure"]:
            return h
        o = opus[k]
        return {**o, "cost": h["cost"] + o["cost"], "seconds": h["seconds"] + o["seconds"], "escalated": True}

    options = [("B  Haiku for everything", haiku.get), ("C  Haiku, Opus when unsure", option_c),
               ("D  Opus for everything", opus.get)]
    changed = sum(key["checked"][k].get("changed", False) for k in keyed)
    unclear = sum(key["checked"][k]["status"] == "unclear" for k in keyed)
    print(f"{len(keyed)} answers checked by a person: {changed} saved readings corrected, "
          f"{unclear} that nobody can read.")
    print(f"Prompt {PROMPT_VERSION}, effort {args.effort}. A sheet is {ANSWERS_PER_SHEET} answers.\n")

    head = f"{'':28}{'n':>5}{'read right':>12}{'held':>7}  {'sure, wrong':<14}{'mark changes':<22}{'¢/sheet':>8}{'s/answer':>10}"
    print(head)
    worst = {}
    for name, get in options:
        rows = [(k, get(k)) for k in keyed if get(k) is not None]
        if not rows:
            print(f"{name:28}  (no results)")
            continue
        right = held = sure_wrong = mark_wrong = 0
        bad = []
        for k, r in rows:
            truth = key["checked"][k]
            if not r["sure"] or r["reading"] is None:
                held += 1
                continue
            if truth["status"] == "unclear":
                # A person could not read it and the model was sure: as bad as a misreading.
                sure_wrong += 1; mark_wrong += 1
                bad.append((k, r["reading"], "(a person could not read it)"))
                continue
            if norm(r["reading"]) == norm(truth["reading"]):
                right += 1
                continue
            sure_wrong += 1
            q = answers[k]["spec_q"]
            if mark.judge(q, r["reading"])[0] != mark.judge(q, truth["reading"])[0]:
                mark_wrong += 1
                bad.append((k, r["reading"], truth["reading"]))
        n = len(rows)
        cost = sum(r["cost"] for _, r in rows) / n * ANSWERS_PER_SHEET * 100
        secs = sum(r["seconds"] for _, r in rows) / n
        bound = upper95(mark_wrong, n)
        print(f"{name:28}{n:>5}{right / n:>12.0%}{held / n:>7.0%}  "
              f"{f'{sure_wrong} ({sure_wrong / n:.1%})':<14}{f'{mark_wrong} ({mark_wrong / n:.1%}, ≤{bound:.1%})':<22}"
              f"{cost:>8.2f}{secs:>10.1f}")
        worst[name] = bad
    print("\n'held' goes to a person to confirm. '≤' is the 95% upper bound on the rate that "
          "changes a mark: with these numbers it could be that high.")
    need = math.ceil(math.log(0.05) / math.log(1 - 1 / 200))
    print(f"To show fewer than 1 in 200 with no mistakes seen takes about {need} checked answers.")
    for name, bad in worst.items():
        if bad:
            print(f"\n{name.split()[0]}: sure, wrong, and the mark changes:")
            for k, got, want in bad:
                print(f"  {k}: read {got!r}, it says {want!r}" if not want.startswith("(") else f"  {k}: read {got!r} {want}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check", help="confirm saved readings by eye")
    p.add_argument("--n", type=int, default=100, help="answers in the sample (it only grows)")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--no-open", action="store_true", help="do not open the browser")
    p = sub.add_parser("run", help="send each checked answer to a model")
    p.add_argument("model", choices=sorted(MODELS))
    p.add_argument("--effort", default="low", choices=["low", "medium", "high"])
    p.add_argument("--limit", type=int, help="send at most this many")
    p.add_argument("--max-dollars", type=float, default=1.0)
    p.add_argument("--workers", type=int, default=4)
    p = sub.add_parser("score", help="compare options B, C and D")
    p.add_argument("--effort", default="low", choices=["low", "medium", "high"])
    args = ap.parse_args()
    {"check": check, "run": run, "score": score}[args.cmd](args)


if __name__ == "__main__":
    main()
