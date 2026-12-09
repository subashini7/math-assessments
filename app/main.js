// Screen 1: sign in with an emailed link, then the family's children: add, rename,
// change level, remove. Screen 2: "Next sheet" makes a child's next sheet here in
// Python (in a background worker), saves it, and opens the PDF to print or keep.
// Data calls are in data.js.
import { createClient } from "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.119.2/+esm";
import { SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY } from "./config.js";
import * as data from "./data.js";

const sb = createClient(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, {
  auth: { flowType: "pkce", persistSession: true, detectSessionInUrl: true },
});
const $ = (id) => document.getElementById(id);
// The link in the email brings the parent back to this page
const HERE = location.origin + location.pathname;

let family = null;
let children = [];
let sheetsOf = {};               // child id -> their sheets, oldest first (no contents)
let signedInAs = null;          // the user whose screen is showing

function show(section) {
  for (const id of ["loading", "signed-out", "link-sent", "signed-in"]) $(id).hidden = id !== section;
}
// Shows a message, or clears it. Only the error/ok styling changes: replacing the
// whole class list once stripped "row-msg", the card could no longer find its
// message line, and "Print again" stopped before doing anything.
function say(el, text, kind = "error") {
  el.textContent = text ?? "";
  el.classList.add("msg");
  el.classList.remove("error", "ok");
  if (text) el.classList.add(kind);
}
function fillLevels(select, chosen) {
  select.replaceChildren(...data.LEVELS.map(([code, name]) => {
    const o = new Option(name, code);
    o.selected = code === chosen;
    return o;
  }));
}
async function busy(button, fn) {
  button.disabled = true;
  try { return await fn(); } finally { button.disabled = false; }
}

// ------------------------------------------------------------ signed out
$("sign-in").addEventListener("submit", async (e) => {
  e.preventDefault();
  const email = $("email").value.trim();
  const msg = $("sign-in-msg");
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return say(msg, "That does not look like an email address.");
  say(msg, "");
  try {
    await busy(e.submitter, () => data.sendSignInLink(sb, email, HERE));
    $("sent-to").textContent = email;
    show("link-sent");
  } catch (err) {
    say(msg, err.message);
  }
});
$("different-email").addEventListener("click", () => show("signed-out"));

// ------------------------------------------------------------ signed in
$("sign-out").addEventListener("click", async () => {
  await sb.auth.signOut();
});

async function enter(session) {
  if (signedInAs === session.user.id) return;
  signedInAs = session.user.id;
  $("who-email").textContent = session.user.email ?? "";
  $("who").hidden = false;
  show("signed-in");
  startPython();                  // loads while the parent looks at the list
  fillLevels($("new-level"), "1");
  try {
    family = await data.startFamily(sb);
    children = await data.listChildren(sb);
    await loadSummaries();
    say($("children-msg"), "");
  } catch (err) {
    say($("children-msg"), err.message);
  }
  drawChildren();
}

function drawChildren() {
  const list = $("children");
  list.replaceChildren(...children.map(childRow));
  $("no-children").hidden = children.length > 0;
}

function childRow(child) {
  const li = $("child-row").content.firstElementChild.cloneNode(true);
  const view = li.querySelector(".view"), editor = li.querySelector(".editor");
  li.querySelector(".name").textContent = child.nickname;
  li.querySelector(".level").textContent = data.levelName(child.level);
  const name = editor.querySelector(".e-name"), level = editor.querySelector(".e-level"), msg = editor.querySelector(".msg");

  li.querySelector(".edit").addEventListener("click", () => {
    name.value = child.nickname;
    fillLevels(level, child.level);
    say(msg, "");
    view.hidden = true;
    editor.hidden = false;
    name.focus();
  });
  editor.querySelector(".cancel").addEventListener("click", () => {
    editor.hidden = true;
    view.hidden = false;
  });
  editor.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const saved = await busy(e.submitter, () => data.changeChild(sb, child.id, name.value, level.value));
      children = children.map((c) => (c.id === saved.id ? saved : c));
      drawChildren();
    } catch (err) {
      say(msg, err.message);
    }
  });
  li.querySelector(".remove").addEventListener("click", () => askRemove(child));
  li.querySelector(".next").addEventListener("click", (e) => nextSheet(child, li, e.currentTarget));
  const toggle = li.querySelector(".sheets-toggle"), list = li.querySelector(".sheet-list");
  toggle.addEventListener("click", () => {
    list.hidden = !list.hidden;
    toggle.setAttribute("aria-expanded", String(!list.hidden));
  });
  fillSheets(li, child);
  return li;
}

function askRemove(child) {
  const d = $("confirm-remove");
  $("remove-name").textContent = child.nickname;
  $("remove-name-2").textContent = child.nickname;
  d.returnValue = "";
  d.onclose = async () => {
    if (d.returnValue !== "remove") return;
    try {
      await data.removeChild(sb, child.id);
      children = children.filter((c) => c.id !== child.id);
      drawChildren();
      say($("children-msg"), `${child.nickname} was removed.`, "ok");
    } catch (err) {
      say($("children-msg"), err.message);
    }
  };
  d.showModal();
}

$("add-child").addEventListener("submit", async (e) => {
  e.preventDefault();
  const msg = $("add-msg");
  const problem = data.nicknameProblem($("new-name").value);
  if (problem) return say(msg, problem);
  try {
    const added = await busy(e.submitter, () => data.addChild(sb, family, $("new-name").value, $("new-level").value));
    children.push(added);
    drawChildren();
    $("new-name").value = "";
    say(msg, `${added.nickname} was added.`, "ok");
  } catch (err) {
    say(msg, err.message);
  }
});

// ------------------------------------------------------------ Python, in a worker
let worker = null, pyReady = false, pyFailed = null, pyStage = "";
let readyWaiters = [];
const pending = new Map();
let nextCall = 1;

function startPython() {
  if (worker) return;
  worker = new Worker("python-worker.js", { type: "module" });
  worker.onmessage = ({ data: m }) => {
    if (m.stage) pyStage = m.stage;
    if (m.ready) pyReady = true;
    if (m.failed) pyFailed = m.failed;
    if (m.ready || m.failed) { readyWaiters.forEach((w) => w()); readyWaiters = []; }
    if (m.id) {
      const p = pending.get(m.id);
      pending.delete(m.id);
      m.error ? p.reject(new Error(m.error)) : p.resolve(m.result);
    }
    showPython();
  };
  // A module worker whose imports fail reports no message; most often it is the
  // connection, or something blocking cdn.jsdelivr.net
  worker.onerror = (e) => {
    pyFailed = e.message || "Python could not be downloaded (check the connection, or anything blocking cdn.jsdelivr.net)";
    readyWaiters.forEach((w) => w()); readyWaiters = [];
    showPython();
  };
}
function python(call, args) {
  return new Promise((resolve, reject) => {
    const id = nextCall++;
    pending.set(id, { resolve, reject });
    worker.postMessage({ id, call, args });
  });
}
function whenPythonReady() {
  return pyReady || pyFailed ? Promise.resolve() : new Promise((r) => readyWaiters.push(r));
}
function showPython() {
  const el = $("py-status");
  if (pyFailed) {
    el.textContent = `The sheet maker could not start: ${pyFailed}. Reload the page to try again.`;
    el.className = "msg error";
  } else if (!pyReady) {
    el.textContent = `Getting the sheet maker ready: ${pyStage.toLowerCase() || "starting"}… The first time on a device this can take a minute.`;
    el.className = "quiet small";
  } else {
    el.textContent = "";
  }
}

// ------------------------------------------------------------ a child's sheets
async function loadSummaries() {
  sheetsOf = {};
  for (const s of await data.sheetSummaries(sb)) (sheetsOf[s.child_id] ??= []).push(s);
}

// The "Sheets (n)" link and its list, newest first, each with "Print again".
function fillSheets(li, child) {
  const mine = sheetsOf[child.id] ?? [];
  const toggle = li.querySelector(".sheets-toggle"), list = li.querySelector(".sheet-list");
  toggle.textContent = `Sheets (${mine.length})`;
  toggle.hidden = mine.length === 0;
  // Newest first: by when made, then by letter (sheets made on the same day, or
  // imported with one date, still come out F, E, D ...; "AA" after "Z").
  const newestFirst = [...mine].sort((x, y) =>
    (y.made_at ?? "").localeCompare(x.made_at ?? "") ||
    y.letter.length - x.letter.length || y.letter.localeCompare(x.letter));
  list.replaceChildren(...newestFirst.map((s) => {
    const item = document.createElement("li");
    item.innerHTML = '<span class="what"><span class="letter"></span> <span class="quiet small"></span></span>' +
      '<span class="acts"><button class="again link">Print again</button>' +
      '<a class="open" target="_blank" rel="noopener" hidden>Open</a><a class="download" hidden>Download</a></span>';
    item.querySelector(".letter").textContent = `Sheet ${s.letter}`;
    item.querySelector(".quiet").textContent =
      `${new Date(s.made_at).toLocaleDateString(undefined, { day: "numeric", month: "short" })} · ${data.sheetState(s)}`;
    item.querySelector(".again").addEventListener("click", (e) => printAgain(child, s, li, item, e.currentTarget));
    return item;
  }));
}

// The same sheet as before, drawn again from its saved questions. It must give the
// same QR, or it would not match the paper's record, and is not printed if not.
// The tab it opens is a convenience: a browser may refuse it (some do after the
// first), so the row also gets ordinary Open and Download links, which always work.
async function printAgain(child, summary, li, item, button) {
  const msg = li.querySelector(".row-msg");
  say(msg, "");
  let tab = null;
  try {
    tab = window.open("", "_blank");
    if (tab) tab.document.write(`<p style="font:16px system-ui;padding:24px">Getting sheet ${summary.letter} ready…</p>`);
  } catch (err) {
    console.warn("could not open a tab for the sheet", err);
    tab = null;
  }
  button.disabled = true;
  button.textContent = "Getting it ready…";
  try {
    await whenPythonReady();
    if (pyFailed) throw new Error(`The sheet maker could not start: ${pyFailed}. Reload the page to try again.`);
    const s = await data.sheetToReprint(sb, summary.id);
    // The name printed on it then, in case the child has been renamed since
    const got = await python("sheet_pdf", { letter: s.letter, questions: s.questions,
      nickname: s.spec.student ?? child.nickname, side: s.spec.side ?? 40 });
    if (got.qr_payload !== s.qr_payload) throw new Error(`Sheet ${s.letter} would not print the same as before, so it was not printed.`);
    const url = pdfUrl(got.pdf);
    const open = item.querySelector(".open"), dl = item.querySelector(".download");
    open.href = url;
    dl.href = url;
    dl.download = `Math_Practice_Test_${s.letter}_${(s.spec.student ?? child.nickname).replace(/[^\p{L}\p{N}_-]+/gu, "_")}.pdf`;
    open.hidden = dl.hidden = false;
    button.hidden = true;
    try {
      if (tab && !tab.closed) tab.location.href = url;
    } catch (err) {
      console.warn("could not show the sheet in its tab", err);
    }
  } catch (err) {
    console.error("Print again failed", err);
    if (tab) try { tab.close(); } catch {}
    say(msg, err.message);
  } finally {
    button.disabled = false;
    button.textContent = "Print again";
  }
}

// ------------------------------------------------------------ the next sheet
function pdfUrl(b64) {
  const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
  return URL.createObjectURL(new Blob([bytes], { type: "application/pdf" }));
}

// One click: make the child's next sheet, save it, open it to print or keep.
async function nextSheet(child, li, button) {
  const msg = li.querySelector(".row-msg");
  say(msg, "");
  // Opened now, while the click still counts as the parent's: a tab opened after
  // the sheet is made would be blocked as a pop-up.
  const tab = window.open("", "_blank");
  if (tab) tab.document.write('<p style="font:16px system-ui;padding:24px">Making the next sheet…</p>');
  const label = button.textContent;
  button.disabled = true;
  button.textContent = pyReady ? "Making…" : "Getting ready…";
  try {
    await whenPythonReady();
    if (pyFailed) throw new Error(`The sheet maker could not start: ${pyFailed}. Reload the page to try again.`);
    button.textContent = "Making…";
    const saved = await data.childSheets(sb, child.id);
    const got = await python("next_sheets", { level: child.level, nickname: child.nickname, how_many: 1, ...data.forPython(saved) });
    if (got.short) throw new Error(got.short);
    const sheet = got.sheets[0];
    await data.saveSheet(sb, child.id, sheet);
    const url = pdfUrl(sheet.pdf);
    const box = li.querySelector(".made-now");
    box.querySelector(".made-what").textContent = `Sheet ${sheet.letter} is ready.` +
      (got.unmarked.length ? ` Sheet ${got.unmarked.join(", ")} is not marked yet.` : "");
    box.querySelector(".open").href = url;
    box.querySelector(".open").target = "_blank";
    const dl = box.querySelector(".download");
    dl.href = url;
    dl.download = `Math_Practice_Test_${sheet.letter}_${child.nickname.replace(/[^\p{L}\p{N}_-]+/gu, "_")}.pdf`;
    box.hidden = false;
    if (tab) tab.location.href = url;
    await loadSummaries();
    fillSheets(li, child);
  } catch (err) {
    if (tab) tab.close();
    say(msg, err.message);
  } finally {
    button.disabled = false;
    button.textContent = label;
  }
}

// ------------------------------------------------------------ start
// A link that failed (expired, or opened in another browser) comes back with an error
const back = new URLSearchParams(location.search + "&" + location.hash.slice(1));
if (back.get("error_description")) {
  say($("sign-in-msg"), /expired|invalid/i.test(back.get("error_description"))
    ? "That sign-in link has expired or was already used. Send a new one."
    : back.get("error_description"));
  history.replaceState(null, "", HERE);
}

sb.auth.onAuthStateChange((event, session) => {
  // Let the current call finish before the next request (supabase-js advice)
  setTimeout(() => {
    if (session) {
      if (event === "SIGNED_IN" || event === "INITIAL_SESSION") {
        if (location.search.includes("code=")) history.replaceState(null, "", HERE);
        enter(session);
      }
    } else {
      family = null;
      children = [];
      signedInAs = null;
      sheetsOf = {};
      $("who").hidden = true;
      show("signed-out");
    }
  }, 0);
});
