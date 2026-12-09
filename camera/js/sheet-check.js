// Pure checks on a decoded QR, shared by the live scanner and the final photo.
// No DOM here, so the same file runs under Node for testing.
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.SheetCheck = factory();
})(this, function () {
  // Payloads printed by make_tests_v2.py. Current sheets carry a fingerprint
  // (&h=), older ones a version (&v=). Any other QR is not one of our sheets.
  const PAYLOAD = /^mpt:test=([A-Za-z]+)&(h=[0-9a-f]{8}|v=\d+)$/;

  // The marking pipeline decodes with OpenCV, which needs roughly 3 photo
  // pixels per QR module; 4 leaves a margin for blur.
  const MIN_PX_PER_MODULE = 4;
  // Opposite sides of the QR differ in length when the phone is tilted. The
  // sheets that failed to decode were shot at a steep angle.
  const MAX_SKEW = 1.35;

  function parsePayload(text) {
    const m = PAYLOAD.exec(text || "");
    if (!m) return null;
    return { payload: text, test: m[1], key: m[2] };
  }

  // Brightness cut-offs for keepBlackPrint, most reliable first.
  const PRINT_CUTS = [120, 140, 100];

  // Coloured marker over the QR's white margin hides it from the decoder (seen
  // on Test CC). The print is near-black in every channel and marker is not, so
  // a pixel stays black only if its brightest channel is dark. Returns a new
  // RGBA array. math-assessments/qr_read.py has the same fallback.
  function keepBlackPrint(rgba, cut) {
    const out = new Uint8ClampedArray(rgba.length);
    for (let i = 0; i < rgba.length; i += 4) {
      const v = Math.max(rgba[i], rgba[i + 1], rgba[i + 2]) > cut ? 255 : 0;
      out[i] = out[i + 1] = out[i + 2] = v;
      out[i + 3] = 255;
    }
    return out;
  }

  const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);

  // Side lengths in the image's own pixels. `scale` maps the decoded image
  // back to the photo when decoding ran on a downscaled copy.
  function geometry(code, scale) {
    const L = code.location;
    const s = scale || 1;
    const sides = [
      dist(L.topLeftCorner, L.topRightCorner),
      dist(L.topRightCorner, L.bottomRightCorner),
      dist(L.bottomRightCorner, L.bottomLeftCorner),
      dist(L.bottomLeftCorner, L.topLeftCorner),
    ].map((v) => v * s);
    const modules = 17 + 4 * code.version;
    const side = sides.reduce((a, b) => a + b, 0) / 4;
    const skew = Math.max(sides[0] / sides[2], sides[2] / sides[0],
                          sides[1] / sides[3], sides[3] / sides[1]);
    // The QR is printed upright, so its own top edge points along the page's
    // x axis. Quarter turns (clockwise) the photo needs to stand the page up.
    const u = { x: L.topRightCorner.x - L.topLeftCorner.x, y: L.topRightCorner.y - L.topLeftCorner.y };
    const angle = Math.atan2(u.y, u.x) * 180 / Math.PI;      // 0 = upright
    const turns = ((Math.round(-angle / 90) % 4) + 4) % 4;
    return { pxPerModule: side / modules, skew, angle, turns };
  }

  // Everything the review screen shows. `ok` gates the Save button: the photo
  // must contain one of our sheets, and the same one that was seen live.
  function review(code, scale, expected) {
    const checks = [];
    const parsed = code ? parsePayload(code.data) : null;
    checks.push({ id: "read", pass: !!code,
                  text: code ? "QR code read from the photo" : "QR code could not be read from the photo" });
    if (code) {
      checks.push({ id: "ours", pass: !!parsed,
                    text: parsed ? `Practice sheet: Test ${parsed.test}` : `Not a practice-sheet QR: "${code.data}"` });
    }
    if (parsed && expected) {
      const same = parsed.payload === expected;
      checks.push({ id: "same", pass: same,
                    text: same ? "Same sheet as in the viewfinder" : "A different sheet from the one in the viewfinder" });
    }
    let geo = null;
    if (code) {
      geo = geometry(code, scale);
      checks.push({ id: "size", pass: geo.pxPerModule >= MIN_PX_PER_MODULE, advisory: true,
                    text: geo.pxPerModule >= MIN_PX_PER_MODULE
                      ? "QR is large enough for the marking step"
                      : "QR is small: move closer so the sheet fills the frame" });
      checks.push({ id: "angle", pass: geo.skew <= MAX_SKEW, advisory: true,
                    text: geo.skew <= MAX_SKEW
                      ? "Photo is taken straight on"
                      : "Photo is at an angle: hold the phone flat, directly above the sheet" });
    }
    const ok = checks.filter((c) => !c.advisory).every((c) => c.pass);
    return { ok, checks, parsed, geo };
  }

  // Test_K_h601d86eb_20261010-1830.jpg - the letter first, so inbox/
  // orientation.json overrides keyed on "Test_K" still apply.
  function filename(parsed, date) {
    const d = date || new Date();
    const p = (n) => String(n).padStart(2, "0");
    const stamp = `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}-${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}`;
    return `Test_${parsed.test}_${parsed.key.replace("=", "")}_${stamp}.jpg`;
  }

  return { parsePayload, keepBlackPrint, PRINT_CUTS, geometry, review, filename, MIN_PX_PER_MODULE, MAX_SKEW };
});
