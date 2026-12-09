# Math Sheet Camera

A phone camera page for photographing finished math practice sheets. It only lets you save a photo once the sheet's QR code has been read from that photo, so every saved picture can be matched to its answer key.

## How it works

1. **Viewfinder.** The rear camera opens and the page looks for the QR code several times a second. The **Take photo** button stays disabled until it reads a practice-sheet QR (`mpt:test=…`). A warning appears if the phone is tilted.
2. **Check the photo.** After you take the picture, the full-resolution photo is decoded again. It must contain a practice-sheet QR, and it must be the same sheet seen in the viewfinder. Two advisory checks warn when the QR is too small or the shot is at an angle; both make the marking step less reliable.
3. **Save.** The photo is turned upright (from the QR code's own orientation), shrunk to 2000 px on its long side at JPEG quality 0.8 (about 300–400 KB instead of ~2 MB; the QR is checked again on the shrunk image, which is the one saved), and downloaded as `Test_<letter>_<id>_<date-time>.jpg`, e.g. `Test_K_h601d86eb_20261010-183000.jpg`. Move it into `math-assessments/inbox/` on the computer.

Nothing is uploaded: decoding happens in the browser and the photo goes only to the phone's downloads.

## Usage notes

- Needs camera permission, so it must be served over HTTPS (GitHub Pages) or from `localhost`.
- Lay the sheet flat in good light and hold the phone directly above it, with the whole page inside the dashed guide.
- On iPhone, downloads land in the Files app under Downloads. Use AirDrop or iCloud Drive to move them to the Mac.

## Running locally

No build step: it's plain HTML/CSS/JS.

```bash
python3 -m http.server 8000
```

Then open `http://localhost:8000`. A phone can't use the camera over plain `http://` to another machine, so test on the phone through the GitHub Pages URL.

## Files

| | |
|---|---|
| `index.html` | The two screens: viewfinder and photo review. |
| `js/app.js` | Camera, live scanning, capture, rotation and download. |
| `js/sheet-check.js` | Pure checks on a decoded QR: payload format, QR size in pixels per module, tilt, rotation, file name. Has no browser dependencies, so it also runs under Node. |
| `js/vendor/jsQR.js` | [jsQR](https://github.com/cozmo/jsQR) 1.4.0, Apache-2.0 (licence in `jsQR.LICENSE`). Vendored so the page works without a CDN. |
