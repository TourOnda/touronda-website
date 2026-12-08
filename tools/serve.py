"""Local preview that behaves like Cloudflare Pages (clean URLs, 404.html).
Run: python3 tools/serve.py   then open http://localhost:8000"""
import http.server, os, sys
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site")
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def send_head(self):
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        fs = os.path.join(ROOT, path.lstrip("/"))
        if path != "/" and not os.path.splitext(path)[1] and not os.path.isdir(fs) and os.path.isfile(fs + ".html"):
            self.path = path + ".html"
        elif not os.path.exists(fs):
            self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
            return open(os.path.join(ROOT, "404.html"), "rb")
        return super().send_head()
    def log_message(self, *a): pass

print(f"Serving {ROOT} at http://localhost:{PORT}")
http.server.ThreadingHTTPServer(("", PORT), H).serve_forever()
