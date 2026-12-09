"""Serve the repository on this Mac, for trying the app and pages before they are
published, with caching turned off so a reload always gets the current files.

    python3 scripts/serve.py            # http://localhost:8766/app/
    python3 scripts/serve.py 8000

Python's own http.server lets the browser keep JavaScript modules (main.js and
what it imports), so a reload could run an old copy after a fix. Only this Mac can
reach it: it listens on 127.0.0.1, because students/ is in this folder too.
"""
import functools
import http.server
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class NoCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8766
    handler = functools.partial(NoCache, directory=str(ROOT))
    print(f"serving {ROOT} at http://localhost:{port}/app/ (no caching); Ctrl+C to stop", flush=True)
    http.server.ThreadingHTTPServer(("127.0.0.1", port), handler).serve_forever()
