// Python for the app, in a background worker so the page stays responsive while it
// loads (about 10 s on an older phone, less once cached) and while it works.
//
// Messages in:  { id, call: a function in bridge.py, args: {...}, bytes? }. A photo's
//               pixels come as `bytes` (a transferred buffer, not JSON) and reach
//               the function as its `pixels` argument.
// Messages out: { stage: "..." } while loading, then { ready: true } or { failed: "..." };
//               { id, result } or { id, error } for each call.
// A module worker, loading Pyodide's module build: importScripts of pyodide.js
// failed in Chrome with nothing but "failed to load".
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";

// The sheet code, from this same site: the app and the Python are published together
// from one repository, so they always match. bridge.py is beside this file.
const REPO = new URL("../", self.location.href).href;
const FILES = ["core.py", "crop.py", "graph.py", "mark.py", "pictures.py", "prereq.py", "qr_read.py",
  "sheetlib.py", "skills.py", "students.py",
  "cache/components.json", "cache/prereqs.json", "cache/syllabus.json",
  "templates/__init__.py", "templates/hs.py", "templates/gradeK.py", "templates/grade1.py", "templates/grade2.py",
  "templates/grade3.py", "templates/grade4.py", "templates/grade5.py", "templates/grade6.py", "templates/grade7.py",
  "templates/grade8.py", "templates/grade_hs_algebra1.py", "templates/grade_hs_algebra1b.py",
  "templates/grade_hs_algebra2.py", "templates/grade_hs_geometry.py", "templates/grade_hs_more.py"];

let py = null;

async function start() {
  try {
    postMessage({ stage: "Starting Python" });
    py = await loadPyodide({ indexURL: PYODIDE });     // a worker cannot always work this out
    postMessage({ stage: "Loading the maths libraries" });
    await py.loadPackage(["numpy", "opencv-python", "pillow", "micropip"]);
    postMessage({ stage: "Loading the PDF maker" });
    await py.pyimport("micropip").install("reportlab==5.0.1");
    postMessage({ stage: "Loading the sheet maker" });
    const texts = await Promise.all([...FILES.map((f) => REPO + f), "bridge.py"].map((url) =>
      fetch(url).then((r) => { if (!r.ok) throw new Error(`${url.split("/").pop()}: ${r.status}`); return r.text(); })));
    for (const dir of ["/code", "/code/templates", "/code/cache"]) py.FS.mkdir(dir);
    FILES.forEach((f, i) => py.FS.writeFile("/code/" + f, texts[i]));
    py.FS.writeFile("/code/bridge.py", texts[texts.length - 1]);
    await py.runPythonAsync(`
import json, os, sys
os.chdir("/code"); sys.path.insert(0, "/code")
import bridge, templates
templates.load()

def call(name, args, with_bytes=False):
    kwargs = json.loads(args)
    if with_bytes:
        kwargs["pixels"] = _bytes.to_py()
    return json.dumps(getattr(bridge, name)(**kwargs))
`);
    postMessage({ ready: true });
  } catch (e) {
    postMessage({ failed: String(e.message || e).slice(0, 300) });
  }
}
const ready = start();

self.onmessage = async ({ data }) => {
  const { id, call, args, bytes } = data;
  await ready;
  try {
    if (!py) throw new Error("Python did not load");
    if (bytes) py.globals.set("_bytes", bytes);
    const out = py.globals.get("call")(call, JSON.stringify(args), !!bytes);
    if (bytes) py.globals.delete("_bytes");
    postMessage({ id, result: JSON.parse(out) });
  } catch (e) {
    postMessage({ id, error: String(e.message || e).split("\n").filter(Boolean).slice(-1)[0] });
  }
};
