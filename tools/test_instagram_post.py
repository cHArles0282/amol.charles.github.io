#!/usr/bin/env python3
"""End-to-end test of instagram_post.py against a local fake Graph API and image host.
Run: python3 tools/test_instagram_post.py   (no network or credentials needed)"""
import json, os, pathlib, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

calls, counter = [], [0]

class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, obj, code=200, ctype="application/json"):
        body = json.dumps(obj).encode() if ctype == "application/json" else b""
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_HEAD(self):
        calls.append(("HEAD", self.path))
        self._send(None, 200, "image/jpeg")
    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query); calls.append(("GET", u.path, q))
        if "status_code" in q.get("fields", [""])[0]:
            return self._send({"status_code": "FINISHED"})
        if "permalink" in q.get("fields", [""])[0]:
            return self._send({"permalink": "https://www.instagram.com/p/TEST/"})
        return self._send({"username": "kousalya_official", "media_count": 0})
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); q = parse_qs(self.rfile.read(n).decode())
        calls.append(("POST", self.path, q)); counter[0] += 1
        assert q["access_token"] == ["test-token"]
        self._send({"id": f"id{counter[0]}"})

srv = ThreadingHTTPServer(("127.0.0.1", 0), Fake); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
root = pathlib.Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory() as d:
    state = pathlib.Path(d) / "posted.json"
    env = dict(os.environ, IG_USER_ID="17840000", IG_ACCESS_TOKEN="test-token", POSTED_FILE=str(state),
               SITE_URL=f"http://127.0.0.1:{port}", GRAPH_BASE=f"http://127.0.0.1:{port}/v21.0")
    run = lambda *a: subprocess.run([sys.executable, str(root / "tools/instagram_post.py"), *a], env=env, capture_output=True, text=True)

    r = run("--now", "2026-11-30T00:00:00+00:00")           # before the first post
    assert "Nothing due" in r.stdout, r.stdout + r.stderr
    r = run("--now", "2026-12-01T04:00:00+00:00")           # topic due 2026-12-01 09:00 IST
    print(r.stdout); assert r.returncode == 0, r.stderr
    posts = [c for c in calls if c[0] == "POST"]
    items = [c for c in posts if c[2].get("is_carousel_item") == ["true"]]
    parent = [c for c in posts if c[2].get("media_type") == ["CAROUSEL"]]
    pub = [c for c in posts if c[1].endswith("/media_publish")]
    assert len(items) == 8 and len(parent) == 1 and len(pub) == 1, posts
    assert all(c[2]["image_url"][0].startswith(f"http://127.0.0.1:{port}/") for c in items)
    assert parent[0][2]["children"] == [",".join(f"id{i}" for i in range(1, 9))]
    assert pub[0][2]["creation_id"] == ["id9"]
    assert sum(1 for c in calls if c[0] == "HEAD") == 8
    rec = json.loads(state.read_text()); assert list(rec) == ["1"] and rec["1"]["media_id"] == "id10", rec
    r = run("--now", "2026-12-01T04:00:00+00:00")           # same day again: must not repost
    assert "Nothing due" in r.stdout, r.stdout
    r = run("--now", "2026-12-12T04:00:00+00:00")           # 3 posts missed: catch up one at a time
    assert "3 posts due" in r.stdout and r.returncode == 0, r.stdout + r.stderr
    assert len(json.loads(state.read_text())) == 2
    r = run("--check"); assert "@kousalya_official" in r.stdout, r.stdout + r.stderr
print("ALL TESTS PASSED")
