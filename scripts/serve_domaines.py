#!/usr/bin/env python3
"""Serveur local qui imite Vercel pour les sites de domaines/ :
URL propres (/formation-barbier -> formation-barbier.html), redirections de vercel.json,
404.html, et /api/lead simulé (affiche la demande dans le terminal, puis renvoie vers /merci).
Usage : python3 scripts/serve_domaines.py domaines/lusineacademiedebarbier.com 3460
"""
import http.server, json, pathlib, sys, urllib.parse

ROOT = pathlib.Path(sys.argv[1]).resolve()
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 3460
CFG = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
REDIRS = {r["source"]: r["destination"] for r in CFG.get("redirects", []) if "has" not in r}


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(ROOT), **k)

    def _redirect(self, loc, code=308):
        self.send_response(code)
        self.send_header("Location", loc)
        self.end_headers()

    def do_GET(self):
        raw = self.path.split("?")[0]
        q = ("?" + self.path.split("?", 1)[1]) if "?" in self.path else ""
        dec = urllib.parse.unquote(raw)
        for cand in (raw, dec):
            if cand in REDIRS:
                return self._redirect(REDIRS[cand])
        if raw.endswith(".html"):
            return self._redirect(raw[:-5] + q if raw != "/index.html" else "/" + q)
        f = ROOT / dec.lstrip("/")
        if raw != "/" and not f.exists() and (ROOT / (dec.lstrip("/") + ".html")).exists():
            self.path = raw + ".html" + q
        elif raw != "/" and not f.exists():
            body = (ROOT / "404.html").read_bytes()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            return self.wfile.write(body)
        return super().do_GET()

    def do_POST(self):
        if self.path.split("?")[0] != "/api/lead":
            return self.send_error(404)
        n = int(self.headers.get("Content-Length", 0))
        data = dict(urllib.parse.parse_qsl(self.rfile.read(n).decode("utf-8")))
        print("\n=== /api/lead (simulé, rien n'est envoyé) ===")
        for k, v in data.items():
            print(f"  {k}: {v}")
        if "application/json" in self.headers.get("Accept", ""):
            out = json.dumps({"ok": True, "redirect": "/merci"}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            return self.wfile.write(out)
        return self._redirect("/merci", 303)


if __name__ == "__main__":
    print(f"{ROOT.name} sur http://localhost:{PORT}")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
