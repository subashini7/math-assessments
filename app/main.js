// Screen 1: sign in with an emailed link, then the family's children: add, rename,
// change level, remove. Screen 2: "Next sheet" makes a child's next sheet here in
// Python (in a background worker), saves it, and opens the PDF to print or keep.
// Data calls are in data.js.
import { createClient } from "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.119.2/+esm";
import { SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY } from "./config.js";
import * as data from "./data.js";
import { sectionsFor, coveredToStore, coveredSummary } from "./sections.js";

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
  for (const id of ["loading", "signed-out", "link-sent", "signed-in", "camera-view", "check-view", "paper-view", "progress-view"])
    $(id).hidden = id !== section;
  if (section !== "camera-view") stopCamera();
  window.scrollTo(0, 0);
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
// The checklist of sections the class has covered, for a level that has them (grade
// 5); hidden for any other. `covered` null means every section is ticked.
function drawSections(box, level, covered) {
  const groups = sectionsFor(level);
  box.hidden = !groups;
  if (!groups) return box.replaceChildren();
  const legend = document.createElement("legend");
  legend.textContent = "Sections covered in class";
  const note = document.createElement("p");
  note.className = "quiet small";
  note.textContent = "Untick what the class has not covered yet. New questions come only from ticked sections; earlier mistakes and review still come back.";
  const parts = [legend, note];
  for (const [domain, list] of groups) {
    const h = document.createElement("div");
    h.className = "domain small";
    h.textContent = domain;
    parts.push(h);
    for (const [code, name] of list) {
      const row = document.createElement("label");
      row.className = "tick";
      const box1 = document.createElement("input");
      box1.type = "checkbox";
      box1.value = code;
      box1.checked = !covered || covered.includes(code);
      const text = document.createElement("span");
      text.textContent = `${name} `;
      const c = document.createElement("span");
      c.className = "quiet small";
      c.textContent = code;
      text.append(c);
      row.append(box1, text);
      parts.push(row);
    }
  }
  box.replaceChildren(...parts);
}
const ticked = (box) => [...box.querySelectorAll("input:checked")].map((i) => i.value);
// Redraws the checklist when the level changes, keeping what was ticked.
function followLevel(select, box) {
  select.addEventListener("change", () => {
    const now = box.hidden ? null : ticked(box);
    drawSections(box, select.value, now && now.length ? now : null);
  });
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
  drawSections($("new-sections"), "1", null);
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
  li.querySelector(".level").textContent = [data.levelName(child.level), coveredSummary(child.level, child.covered)]
    .filter(Boolean).join(" · ");
  const name = editor.querySelector(".e-name"), level = editor.querySelector(".e-level"), msg = editor.querySelector(".msg");
  const sections = editor.querySelector(".e-sections");
  followLevel(level, sections);

  li.querySelector(".edit").addEventListener("click", () => {
    name.value = child.nickname;
    fillLevels(level, child.level);
    drawSections(sections, child.level, child.covered);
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
      const covered = coveredToStore(level.value, ticked(sections));
      const saved = await busy(e.submitter, () => data.changeChild(sb, child.id, name.value, level.value, covered));
      children = children.map((c) => (c.id === saved.id ? saved : c));
      drawChildren();
    } catch (err) {
      say(msg, err.message);
    }
  });
  li.querySelector(".remove").addEventListener("click", () => askRemove(child));
  li.querySelector(".next").addEventListener("click", (e) => nextSheet(child, li, e.currentTarget));
  li.querySelector(".progress").addEventListener("click", () => openProgress(child));
  const toggle = li.querySelector(".sheets-toggle"), list = li.querySelector(".sheet-list");
  toggle.addEventListener("click", () => {
    list.hidden = !list.hidden;
    sheetsLabel(toggle, list);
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

followLevel($("new-level"), $("new-sections"));

$("add-child").addEventListener("submit", async (e) => {
  e.preventDefault();
  const msg = $("add-msg");
  const problem = data.nicknameProblem($("new-name").value);
  if (problem) return say(msg, problem);
  try {
    const covered = coveredToStore($("new-level").value, ticked($("new-sections")));
    const added = await busy(e.submitter, () => data.addChild(sb, family, $("new-name").value, $("new-level").value, covered));
    children.push(added);
    drawChildren();
    $("new-name").value = "";
    drawSections($("new-sections"), $("new-level").value, null);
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
// A call into bridge.py. A photo's pixels go as `bytes`, handed over, not copied.
function python(call, args, bytes) {
  return new Promise((resolve, reject) => {
    const id = nextCall++;
    pending.set(id, { resolve, reject });
    if (bytes) worker.postMessage({ id, call, args, bytes }, [bytes.buffer]);
    else worker.postMessage({ id, call, args });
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

// "Show sheets (n)" or "Hide sheets (n)", with an arrow that turns as the list opens.
function sheetsLabel(toggle, list) {
  toggle.querySelector(".label").textContent = `${list.hidden ? "Show" : "Hide"} sheets (${toggle.dataset.count})`;
  toggle.setAttribute("aria-expanded", String(!list.hidden));
}

// The "Show sheets (n)" link and its list, newest first, each with "Print again".
function fillSheets(li, child) {
  const mine = sheetsOf[child.id] ?? [];
  const toggle = li.querySelector(".sheets-toggle"), list = li.querySelector(".sheet-list");
  toggle.dataset.count = mine.length;
  sheetsLabel(toggle, list);
  toggle.hidden = mine.length === 0;
  // Newest first: by when made, then by letter (sheets made on the same day, or
  // imported with one date, still come out F, E, D ...; "AA" after "Z").
  const newestFirst = [...mine].sort((x, y) =>
    (y.made_at ?? "").localeCompare(x.made_at ?? "") ||
    y.letter.length - x.letter.length || y.letter.localeCompare(x.letter));
  list.replaceChildren(...newestFirst.map((s) => {
    const item = document.createElement("li");
    item.innerHTML = '<span class="what"><span class="letter"></span> <span class="quiet small"></span></span>' +
      '<span class="acts"><button class="results-link link" hidden>Results</button><button class="again link">Print again</button>' +
      '<a class="open" target="_blank" rel="noopener" hidden>Open</a><a class="download" hidden>Download</a></span>';
    item.querySelector(".letter").textContent = `Sheet ${s.letter}`;
    item.querySelector(".quiet").textContent =
      `${new Date(s.made_at).toLocaleDateString(undefined, { day: "numeric", month: "short" })} · ${data.sheetState(s)}`;
    item.querySelector(".again").addEventListener("click", (e) => printAgain(child, s, li, item, e.currentTarget));
    const paper = s.papers.find((p) => p.status === "marked" || p.status === "to_confirm");
    if (paper) {
      const r = item.querySelector(".results-link");
      r.hidden = false;
      r.addEventListener("click", () => openPaper(paper.id));
    }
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
    // The name printed on it then (none, on sheets printed without one), so the QR
    // matches the paper even if the child has been renamed since
    const got = await python("sheet_pdf", { letter: s.letter, questions: s.questions,
      nickname: s.spec.student ?? null, side: s.spec.side ?? 40 });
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
    const got = await python("next_sheets", { level: child.level, nickname: child.nickname, how_many: 1,
      again: child.ask_again ?? [], covered: child.covered ?? null, ...data.forPython(saved) });
    if (got.short) throw new Error(got.short);
    const sheet = got.sheets[0];
    await data.saveSheet(sb, child.id, sheet);
    const url = pdfUrl(sheet.pdf);
    const box = li.querySelector(".made-now");
    box.querySelector(".made-what").textContent = `Sheet ${sheet.letter} is ready.` +
      (got.unmarked.length ? ` It asks about other things than ${got.unmarked.length > 1 ? "sheets" : "sheet"} ` +
        `${got.unmarked.join(", ")}, which ${got.unmarked.length > 1 ? "are" : "is"} not marked yet.` : "");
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

// ============================================================ screens 3 to 7
const REASONS = {
  "failure": "went wrong before", "failure-prereq": "what it builds on", "failure-practice": "more practice",
  "coverage": "never asked", "readiness": "ready for the next step", "review": "review",
};
// A question's text as printed, as plain text (never inserted as HTML)
function plainText(html) {
  return new DOMParser().parseFromString(String(html).replace(/<br\s*\/?>/gi, "\n"), "text/html").body.textContent;
}
const pngUrl = (b64) => `data:image/png;base64,${b64}`;

for (const b of document.querySelectorAll(".back-to-children")) {
  b.addEventListener("click", async () => {
    show("signed-in");
    await loadSummaries();
    drawChildren();
  });
}

// ------------------------------------------------------------ screen 3: the camera
let stream = null, scanTimer = null, lastSeen = 0;
let chosen = null;       // the sheet chosen by hand when its QR cannot be read
let unmarked = [];
const video = $("video"), scanCanvas = document.createElement("canvas");
const scanCtx = scanCanvas.getContext("2d", { willReadFrequently: true });

function live(kind, text) { $("live").className = `pill ${kind}`; $("live").textContent = text; }

$("photograph").addEventListener("click", async () => {
  show("camera-view");
  say($("camera-msg"), "");
  $("shutter").disabled = true;
  chosen = null;
  $("no-qr").open = false;
  fillSheetChoice();
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: false,
      video: { facingMode: { ideal: "environment" }, width: { ideal: 4032 }, height: { ideal: 3024 } } });
  } catch (err) {
    return say($("camera-msg"), err.name === "NotAllowedError"
      ? "The camera was not allowed. Allow it for this site in the browser's settings, then try again."
      : "No camera could be opened on this device.");
  }
  video.srcObject = stream;
  await video.play().catch(() => {});
  live("", "Looking for the QR code…");
  scanTimer = setInterval(scan, 200);
});

// The sheets a damaged QR could belong to, labelled as their footer prints them
async function fillSheetChoice() {
  const pick = $("no-qr-sheet");
  pick.replaceChildren(new Option("Choose the sheet…", ""));
  try { unmarked = await data.unmarkedSheets(sb); } catch { unmarked = []; }
  for (const s of unmarked) {
    const code = (s.qr_payload.match(/[hv]=(\w+)$/) || [])[1] ?? "";
    pick.append(new Option(`Test ${s.letter} · ${code} (${s.children?.nickname ?? ""})`, s.id));
  }
}

$("no-qr-sheet").addEventListener("change", (e) => {
  chosen = unmarked.find((s) => s.id === e.target.value) ?? null;
  if (stream) $("shutter").disabled = !chosen && performance.now() - lastSeen > 900;
  if (chosen) live("good", `Sheet ${chosen.letter} chosen: hold the page upright and take the photo`);
});

function stopCamera() {
  clearInterval(scanTimer); scanTimer = null;
  if (stream) stream.getTracks().forEach((t) => t.stop());
  stream = null;
}
document.addEventListener("visibilitychange", () => { if (document.hidden) stopCamera(); });

// A few times a second: is a practice sheet's QR in view, and is the phone flat?
function scan() {
  const w = video.videoWidth, h = video.videoHeight;
  if (!w) return;
  const s = Math.min(1, 960 / Math.max(w, h));
  scanCanvas.width = Math.round(w * s); scanCanvas.height = Math.round(h * s);
  scanCtx.drawImage(video, 0, 0, scanCanvas.width, scanCanvas.height);
  const img = scanCtx.getImageData(0, 0, scanCanvas.width, scanCanvas.height);
  const code = jsQR(img.data, img.width, img.height, { inversionAttempts: "dontInvert" });
  const sheet = code && SheetCheck.parsePayload(code.data);
  if (sheet) {
    lastSeen = performance.now();
    const tilted = SheetCheck.geometry(code, 1 / s).skew > SheetCheck.MAX_SKEW;
    live(tilted ? "warn" : "good", tilted ? `Sheet ${sheet.test}: hold the phone flatter` : `Sheet ${sheet.test}: ready`);
  } else if (performance.now() - lastSeen > 900) {
    live(chosen ? "good" : "", chosen ? `Sheet ${chosen.letter} chosen: hold the page upright and take the photo`
      : code ? "That QR code is not a practice sheet" : "Looking for the QR code…");
  }
  $("shutter").disabled = !chosen && performance.now() - lastSeen > 900;
}

let taken = null;        // { sheet, crops: {name: b64}, quality }

$("shutter").addEventListener("click", async () => {
  if (!stream) return;
  $("shutter").disabled = true;
  // The full frame, at most 2000 px, smoothed (as the step 4 page measured it)
  const w = video.videoWidth, h = video.videoHeight, s = Math.min(1, 2000 / Math.max(w, h));
  const c = document.createElement("canvas");
  c.width = Math.round(w * s); c.height = Math.round(h * s);
  const ctx = c.getContext("2d", { willReadFrequently: true });
  ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = "high";
  ctx.drawImage(video, 0, 0, c.width, c.height);
  const frame = ctx.getImageData(0, 0, c.width, c.height);
  // Its QR, read on a half-size copy
  const s2 = Math.min(1, 1000 / Math.max(c.width, c.height));
  const small = document.createElement("canvas");
  small.width = Math.round(c.width * s2); small.height = Math.round(c.height * s2);
  const sctx = small.getContext("2d", { willReadFrequently: true });
  sctx.imageSmoothingEnabled = true; sctx.imageSmoothingQuality = "high";
  sctx.drawImage(c, 0, 0, small.width, small.height);
  const d = sctx.getImageData(0, 0, small.width, small.height);
  const code = jsQR(d.data, d.width, d.height, { inversionAttempts: "attemptBoth" });
  if (!code || !SheetCheck.parsePayload(code.data)) {
    if (chosen) {
      // Read the sheet chosen by hand; the cropper finds where its QR is
      stopCamera();
      return checkPhoto(chosen.qr_payload, null, frame);
    }
    $("shutter").disabled = false;
    return say($("camera-msg"), "The QR code could not be read in that photo. Hold still and try again, " +
      "or if the code is torn, folded or written on, choose the sheet below.");
  }
  const L = code.location, pts = [L.topLeftCorner, L.topRightCorner, L.bottomRightCorner, L.bottomLeftCorner];
  const centre = [pts.reduce((a, p) => a + p.x, 0) / 4 / s2, pts.reduce((a, p) => a + p.y, 0) / 4 / s2];
  stopCamera();
  await checkPhoto(code.data, centre, frame);
});

$("retake").addEventListener("click", () => $("photograph").click());

// The crops of the photo, made here, shown before anything is sent
async function checkPhoto(payload, centre, frame) {
  show("check-view");
  $("send").hidden = true;
  $("crops").replaceChildren();
  say($("check-msg"), "");
  $("check-failed").hidden = true;
  $("check-title").textContent = "Checking the photo…";
  $("check-status").textContent = "";
  try {
    const sheet = await data.sheetForPayload(sb, payload);
    if (!sheet) throw new Error("This sheet is not one of your children's sheets. Only sheets made in this app can be marked here.");
    $("check-title").textContent = `Sheet ${sheet.letter} · ${sheet.children.nickname}`;
    if (!pyReady) $("check-status").textContent = "Getting the sheet maker ready…";
    await whenPythonReady();
    if (pyFailed) throw new Error(`The sheet maker could not start: ${pyFailed}. Reload the page to try again.`);
    $("check-status").textContent = "Cutting out the answers…";
    const got = await python("crop_photo", { width: frame.width, height: frame.height, spec: sheet.spec, payload, centre },
      frame.data);
    $("check-status").textContent = "";
    if (!got.ok) {
      offerPhoto(frame, sheet.letter, got.detail);
      throw new Error(got.reason);
    }
    const crops = {};
    for (const [id, b64] of Object.entries(got.answers)) crops[`${id}.png`] = b64;
    for (const [id, b64] of Object.entries(got.working)) crops[`${id}_working.png`] = b64;
    taken = { sheet, crops };
    $("crops").replaceChildren(...sheet.spec.questions.map((q) => {
      const f = document.createElement("figure");
      f.innerHTML = '<figcaption></figcaption><img alt="">';
      f.querySelector("figcaption").textContent = `${q.number}`;
      f.querySelector("img").src = pngUrl(got.answers[q.id]);
      f.querySelector("img").alt = `Answer ${q.number}`;
      return f;
    }));
    const before = sheet.papers.filter((p) => p.status !== "cannot_crop");
    $("check-status").textContent = "Check every answer is in its box, then send it." +
      (before.length ? ` Sheet ${sheet.letter} was photographed before; sending this replaces it.` : "");
    $("send").hidden = false;
  } catch (err) {
    say($("check-msg"), err.message);
  }
}

// A photo the answers could not be cut from, kept on the phone: "Save this photo"
// downloads it, so it can be sent in and looked at. Nothing is uploaded.
function offerPhoto(frame, letter, detail) {
  const c = document.createElement("canvas");
  c.width = frame.width; c.height = frame.height;
  c.getContext("2d").putImageData(frame, 0, 0);
  c.toBlob((blob) => {
    if (!blob) return;
    const a = $("save-photo");
    if (a.href.startsWith("blob:")) URL.revokeObjectURL(a.href);
    a.href = URL.createObjectURL(blob);
    const t = new Date(), two = (n) => String(n).padStart(2, "0");
    a.download = `sheet-${letter}-not-cropped-${t.getFullYear()}${two(t.getMonth() + 1)}${two(t.getDate())}-` +
      `${two(t.getHours())}${two(t.getMinutes())}${two(t.getSeconds())}.jpg`;
    $("check-detail").textContent = detail ? `(What it found: ${detail}.)` : "";
    $("check-failed").hidden = false;
  }, "image/jpeg", 0.9);
}

$("send").addEventListener("click", async () => {
  if (!taken) return;
  const { sheet, crops } = taken;
  $("send").disabled = true; $("retake").disabled = true;
  const status = $("check-status");
  try {
    for (const p of sheet.papers) await data.deletePaper(sb, p);     // a retake replaces the last one
    status.textContent = "Sending the answers…";
    const paperId = await data.uploadPaper(sb, family, sheet.id, crops);
    status.textContent = "Reading the handwriting. This takes about a minute…";
    await data.readAnswers(sb, paperId);
    status.textContent = "Marking…";
    await markAndSave(paperId);
    const local = {};
    for (const [name, b64] of Object.entries(crops)) local[name] = pngUrl(b64);
    taken = null;
    await openPaper(paperId, local);
  } catch (err) {
    say($("check-msg"), err.message);
  } finally {
    $("send").disabled = false; $("retake").disabled = false;
  }
});

// ------------------------------------------------------------ marking, on this device
async function markAndSave(paperId) {
  await whenPythonReady();
  if (pyFailed) throw new Error(`The sheet maker could not start: ${pyFailed}. Reload the page to try again.`);
  const paper = await data.paperWithAnswers(sb, paperId);
  const marks = await python("mark_answers", { spec: paper.sheet.spec, answers: paper.answers });
  return await data.saveMarks(sb, paperId, marks);
}

// ------------------------------------------------------------ screens 4, 5, 7: the results
async function openPaper(paperId, localCrops = null) {
  show("paper-view");
  say($("paper-msg"), "");
  $("paper-title").textContent = "Loading…";
  $("results").replaceChildren();
  $("to-confirm").hidden = true;
  let paper;
  try {
    paper = await data.paperWithAnswers(sb, paperId);
  } catch (err) {
    return say($("paper-msg"), err.message);
  }
  const qs = paper.sheet.spec.questions;
  const crops = localCrops ?? await data.cropUrls(sb, paper.photo_path, qs.map((q) => `${q.id}.png`));
  const byNumber = Object.fromEntries(paper.answers.map((a) => [a.number, a]));
  $("paper-title").textContent = `Sheet ${paper.sheet.letter} · ${paper.sheet.children.nickname}`;
  const counted = paper.answers.filter((a) => !a.voided && a.right !== null);
  const held = paper.answers.filter((a) => !a.sure && a.confirmed_reading === null && !a.voided);
  $("paper-score").textContent = `${counted.filter((a) => a.right).length} of ${counted.length} right` +
    (held.length ? ` · ${held.length} to check` : "");

  // Screen 4: the answers held for a person, with the likely reading filled in
  $("to-confirm").hidden = held.length === 0;
  $("confirm-list").replaceChildren(...held.map((a) => {
    const q = qs.find((x) => x.number === a.number);
    const li = document.createElement("li");
    li.innerHTML = '<div class="q"></div><img alt=""><form><input required><button class="primary">Confirm</button></form><p class="msg"></p>';
    li.querySelector(".q").textContent = `${a.number}. ${plainText(q.text)}`;
    if (crops[`${q.id}.png`]) li.querySelector("img").src = crops[`${q.id}.png`]; else li.querySelector("img").remove();
    const input = li.querySelector("input");
    input.value = a.reading ?? "";
    input.setAttribute("aria-label", `What answer ${a.number} says`);
    li.querySelector("form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        await busy(e.submitter, async () => {
          await data.confirmAnswer(sb, paper.id, a.number, input.value);
          await markAndSave(paper.id);
        });
        await openPaper(paper.id, localCrops);
      } catch (err) {
        say(li.querySelector(".msg"), err.message);
      }
    });
    return li;
  }));

  // Screen 5: every question, with what was read and what went wrong
  $("results").replaceChildren(...qs.map((q) => {
    const a = byNumber[q.number] ?? {};
    const li = document.createElement("li");
    li.innerHTML = '<div class="head"><span class="q"></span><span class="verdict"></span></div><img alt=""><div class="detail"></div>' +
      '<button class="link report">Report a problem</button><p class="msg"></p>';
    li.querySelector(".q").textContent = `${q.number}. ${plainText(q.text)}`;
    // "verdict", not "mark": .mark is the logo in the header, a 28px navy square
    const mark = li.querySelector(".verdict");
    const isHeld = !a.sure && a.confirmed_reading === null && !a.voided;
    [mark.textContent, mark.className] = a.voided ? ["not counted", "verdict void"] : isHeld ? ["to check", "verdict held"]
      : a.right ? ["✓ right", "verdict right"] : ["✗ wrong", "verdict wrong"];
    if (crops[`${q.id}.png`]) li.querySelector("img").src = crops[`${q.id}.png`]; else li.querySelector("img").remove();
    const read = a.confirmed_reading ?? a.reading;
    const lines = [`Read: ${read === "" || read == null ? "(blank)" : read}`, `Expected: ${plainText(q.answer)}`];
    if (a.right === false && !a.voided) lines.push(a.diagnosis && a.diagnosis !== "-> send working to model"
      ? `What went wrong: ${a.diagnosis}` : "What went wrong: not worked out yet.");
    if (a.voided) lines.push("Reported as unclear, so it does not count.");
    li.querySelector(".detail").textContent = lines.join(" · ");
    // Screen 7, made plain: "Report a problem" asks which. A wrong reading is
    // corrected and marked again; an unclear question stops counting and is reported.
    const report = li.querySelector(".report");
    if (a.voided) report.remove();
    else report.addEventListener("click", () => {
      const d = $("report");
      $("report-number").textContent = q.number;
      $("report-reading").value = read ?? "";
      d.returnValue = "";
      d.onclose = async () => {
        try {
          if (d.returnValue === "reading") {
            const text = $("report-reading").value;
            if (!text.trim() && text !== "") return;
            await data.confirmAnswer(sb, paper.id, q.number, text);
          } else if (d.returnValue === "unclear") {
            await data.reportConfusing(sb, family, paper, q.number, "");
          } else return;
          await markAndSave(paper.id);
          await openPaper(paper.id, localCrops);
        } catch (err) {
          say(li.querySelector(".msg"), err.message);
        }
      };
      d.showModal();
      $("report-reading").focus();
    });
    return li;
  }));
}

// ------------------------------------------------------------ screen 6: progress
async function openProgress(child) {
  show("progress-view");
  $("progress-title").textContent = `${child.nickname}'s progress`;
  $("progress-body").replaceChildren();
  $("progress-pictures").hidden = true;
  const status = $("progress-status");
  status.className = "quiet small";
  status.textContent = pyReady ? "Working it out…" : "Getting the sheet maker ready…";
  try {
    await whenPythonReady();
    if (pyFailed) throw new Error(`The sheet maker could not start: ${pyFailed}. Reload the page to try again.`);
    status.textContent = "Working it out…";
    const sheets = await data.childSheets(sb, child.id);
    const args = { level: child.level, again: child.ask_again ?? [], ...data.forPython(sheets) };
    const pr = await python("progress", args);
    // The pictures graph.py draws on the computer, shown as images (never as markup)
    if (pr.standards.length) {
      const pics = await python("progress_svg", args);
      const svgUrl = (text) => URL.createObjectURL(new Blob([text], { type: "image/svg+xml" }));
      const byGrade = svgUrl(pics.by_grade);
      $("by-grade").src = byGrade;
      $("by-grade-link").href = byGrade;
      $("dependencies-link").href = svgUrl(pics.dependencies);
      $("progress-pictures").hidden = false;
    }
    status.textContent = pr.standards.length
      ? `${data.levelName(child.level)}: ${pr.grade_tried} of ${pr.grade_total} standards tried so far.`
      : "Nothing marked yet. Photograph a finished sheet to start the record.";
    const group = (title, rows, line) => {
      if (!rows.length) return null;
      const d = document.createElement("div");
      d.className = "group";
      d.innerHTML = "<h2></h2><ul></ul>";
      d.querySelector("h2").textContent = title;
      d.querySelector("ul").replaceChildren(...rows.map((r) => {
        const li = document.createElement("li");
        li.innerHTML = '<span class="std"></span> <span class="txt"></span>';
        li.querySelector(".std").textContent = r.standard;
        li.querySelector(".txt").textContent = line(r);
        return li;
      }));
      return d;
    };
    const by = (st) => pr.standards.filter((r) => st.includes(r.status));
    // The next sheet first; the skill-by-skill lists folded away under the picture
    const details = document.createElement("details");
    details.className = "skill-lists";
    details.innerHTML = "<summary>Skill by skill</summary>";
    details.append(...[
      group("Needs work", by(["weak", "shaky"]), (r) => `${r.skill ?? ""} · ${r.right} right, ${r.wrong} wrong` +
        (r.why_wrong.length ? ` · ${r.why_wrong.join("; ")}` : "")),
      group("Going well", by(["ok"]), (r) => `${r.skill ?? ""} · ${r.right} right` + (r.wrong ? `, ${r.wrong} wrong` : "")),
      group("Mastered", by(["mastered"]), (r) => r.skill ?? ""),
    ].filter(Boolean));
    $("progress-body").replaceChildren(...[
      group("The next sheet will ask about", pr.next, (r) => `${REASONS[r.reason] ?? r.reason} · ${r.why}`),
      pr.standards.length ? details : null,
    ].filter(Boolean));
  } catch (err) {
    status.className = "msg error";
    status.textContent = err.message;
  }
}
