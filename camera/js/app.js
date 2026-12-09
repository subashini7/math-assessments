// Camera -> live QR check -> capture -> check the captured photo -> download.
(function () {
  const $ = (id) => document.getElementById(id);
  const video = $("video"), liveStatus = $("liveStatus"), shutter = $("shutter");
  const still = $("still"), checksList = $("checks"), saveBtn = $("save");

  const SCAN_EDGE = 960;          // live frames are decoded at this size: fast enough to run often
  const SCAN_EVERY_MS = 180;
  const SEEN_FOR_MS = 900;        // keep the shutter enabled briefly between successful frames
  // The photo is decoded at decreasing sizes until one works; the largest
  // first, since a small QR needs every pixel.
  const STILL_EDGES = [2400, 1600, 1100];
  // The saved photo: 2000 px on the long side at JPEG quality 0.8 is about
  // 300-400 KB instead of ~2 MB. Tested on real sheets: the QR still decodes,
  // all ten answer boxes still register, and decimal points stay legible.
  // 1600 px was where cropping began to fail, so 2000 keeps a margin.
  const SAVE_EDGE = 2000;
  const SAVE_QUALITY = 0.8;

  let stream = null, scanTimer = null, cutIndex = 0;
  let lastSeen = null;            // { parsed, at }
  let captured = null;            // { canvas, parsed }

  const scanCanvas = document.createElement("canvas");
  const scanCtx = scanCanvas.getContext("2d", { willReadFrequently: true });

  function showError(msg) {
    $("error").textContent = msg;
    $("error").hidden = !msg;
  }

  function setLive(kind, text) {
    liveStatus.className = `pill ${kind}`;
    liveStatus.textContent = text;
  }

  // Decode `source` (video or canvas) drawn at most `edge` px on its long side.
  // If the plain image does not read, try again with only the black print kept,
  // once per cut-off in `cuts`.
  function decodeAt(source, w, h, edge, cuts = SheetCheck.PRINT_CUTS) {
    const scale = Math.min(1, edge / Math.max(w, h));
    const dw = Math.round(w * scale), dh = Math.round(h * scale);
    scanCanvas.width = dw; scanCanvas.height = dh;
    scanCtx.drawImage(source, 0, 0, dw, dh);
    const img = scanCtx.getImageData(0, 0, dw, dh);
    let code = jsQR(img.data, dw, dh, { inversionAttempts: "dontInvert" });
    for (const cut of code ? [] : cuts) {
      const hit = jsQR(SheetCheck.keepBlackPrint(img.data, cut), dw, dh, { inversionAttempts: "dontInvert" });
      // The harsh cut can yield an empty or garbled code, so only ours counts.
      if (hit && SheetCheck.parsePayload(hit.data)) { code = hit; break; }
    }
    return code ? { code, scale: 1 / scale } : null;
  }

  async function startCamera() {
    showError("");
    $("startCamera").hidden = true;
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      showError("This browser cannot use the camera. Open the page in Safari or Chrome over https.");
      return;
    }
    try {
      // Ask for the rear camera at its highest resolution; the browser picks
      // the nearest it supports. 4:3 suits a portrait A4 page better than 16:9.
      stream = await navigator.mediaDevices.getUserMedia({
        audio: false,
        video: { facingMode: { ideal: "environment" }, width: { ideal: 4032 }, height: { ideal: 3024 } },
      });
    } catch (e) {
      $("startCamera").hidden = false;
      setLive("bad", "Camera not available");
      showError(e.name === "NotAllowedError"
        ? "Camera permission was refused. Allow camera access for this site, then tap Start camera."
        : `Could not start the camera (${e.name}).`);
      return;
    }
    video.srcObject = stream;
    await video.play().catch(() => {});
    setLive("waiting", "Looking for the QR code…");
    scanTimer = setInterval(scanFrame, SCAN_EVERY_MS);
  }

  function stopCamera() {
    clearInterval(scanTimer); scanTimer = null;
    if (stream) stream.getTracks().forEach((t) => t.stop());
    stream = null;
  }

  function scanFrame() {
    const w = video.videoWidth, h = video.videoHeight;
    if (!w || !h) return;
    // One cut-off per frame keeps the live view quick. Move to the next only when
    // this one fails, so the shutter stays enabled once a cut-off works.
    const cuts = SheetCheck.PRINT_CUTS;
    const hit = decodeAt(video, w, h, SCAN_EDGE, [cuts[cutIndex]]);
    if (!hit) cutIndex = (cutIndex + 1) % cuts.length;
    const parsed = hit && SheetCheck.parsePayload(hit.code.data);
    const now = performance.now();
    if (parsed) {
      lastSeen = { parsed, at: now };
      const geo = SheetCheck.geometry(hit.code, hit.scale);
      const tilted = geo.skew > SheetCheck.MAX_SKEW;
      setLive(tilted ? "warn" : "good",
              tilted ? `Test ${parsed.test} — hold the phone flatter` : `Test ${parsed.test} — ready`);
    } else if (hit) {
      setLive("bad", "That QR code is not a practice sheet");
    } else if (!lastSeen || now - lastSeen.at > SEEN_FOR_MS) {
      lastSeen = null;
      setLive("waiting", "Looking for the QR code…");
    }
    shutter.disabled = !lastSeen;
  }

  // The full-resolution frame, so the saved photo has every pixel the camera gave.
  function grabFrame() {
    const c = document.createElement("canvas");
    c.width = video.videoWidth; c.height = video.videoHeight;
    c.getContext("2d").drawImage(video, 0, 0);
    return c;
  }

  // Quarter turns clockwise, so the saved page is upright.
  function rotate(src, turns) {
    if (!turns) return src;
    const c = document.createElement("canvas");
    const odd = turns % 2 === 1;
    c.width = odd ? src.height : src.width;
    c.height = odd ? src.width : src.height;
    const ctx = c.getContext("2d");
    ctx.translate(c.width / 2, c.height / 2);
    ctx.rotate(turns * Math.PI / 2);
    ctx.drawImage(src, -src.width / 2, -src.height / 2);
    return c;
  }

  // Scale down (never up) so the long side is at most `edge` pixels.
  function shrink(src, edge) {
    const scale = Math.min(1, edge / Math.max(src.width, src.height));
    if (scale === 1) return src;
    const c = document.createElement("canvas");
    c.width = Math.round(src.width * scale); c.height = Math.round(src.height * scale);
    const ctx = c.getContext("2d");
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = "high";
    ctx.drawImage(src, 0, 0, c.width, c.height);
    return c;
  }

  function renderChecks(result) {
    checksList.innerHTML = "";
    for (const c of result.checks) {
      const li = document.createElement("li");
      li.className = c.pass ? "pass" : (c.advisory ? "warn" : "fail");
      li.textContent = c.text;
      checksList.appendChild(li);
    }
  }

  function capture() {
    if (!lastSeen) return;
    const expected = lastSeen.parsed.payload;
    let frame = grabFrame();
    stopCamera();
    $("scan").hidden = true; $("review").hidden = false;
    $("saveNote").hidden = true;
    checksList.innerHTML = "<li class='waiting'>Checking the photo…</li>";

    // Let the screen repaint before the (slow) full-size decode.
    setTimeout(() => {
      let hit = null;
      for (const edge of STILL_EDGES) {
        hit = decodeAt(frame, frame.width, frame.height, edge);
        if (hit) break;
      }
      let result = SheetCheck.review(hit && hit.code, hit && hit.scale, expected);
      if (result.ok) {
        // Stand the page up, shrink it to the size that will be saved, and
        // check the QR again on exactly those pixels - so "the QR reads" is
        // true of the file, not just of the full-size frame.
        frame = shrink(rotate(frame, result.geo.turns), SAVE_EDGE);
        const again = decodeAt(frame, frame.width, frame.height, Math.max(frame.width, frame.height));
        result = SheetCheck.review(again && again.code, again && again.scale, expected);
      }
      still.width = frame.width; still.height = frame.height;
      still.getContext("2d").drawImage(frame, 0, 0);
      renderChecks(result);
      captured = result.ok ? { canvas: frame, parsed: result.parsed } : null;
      saveBtn.disabled = !result.ok;
    }, 30);
  }

  function save() {
    if (!captured) return;
    const name = SheetCheck.filename(captured.parsed);
    captured.canvas.toBlob((blob) => {
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url; a.download = name;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 4000);
      $("saveNote").textContent = `Saved as ${name}. Move it into the inbox/ folder on the computer.`;
      $("saveNote").hidden = false;
    }, "image/jpeg", SAVE_QUALITY);
  }

  function retake() {
    captured = null; lastSeen = null;
    saveBtn.disabled = true; shutter.disabled = true;
    $("review").hidden = true; $("scan").hidden = false;
    startCamera();
  }

  shutter.addEventListener("click", capture);
  saveBtn.addEventListener("click", save);
  $("retake").addEventListener("click", retake);
  $("startCamera").addEventListener("click", startCamera);
  // Leaving the page (or locking the phone) should release the camera.
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) stopCamera();
    else if (!$("scan").hidden && !stream) startCamera();
  });

  startCamera();
})();
