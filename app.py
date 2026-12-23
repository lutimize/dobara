"""The admission desk screen.  python app.py [--reader patram] [--live]   then open http://127.0.0.1:8321

Without --live it shows pages from the recording. With --live it also reads pages you add.
"""
import argparse
import io
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, unquote, urlparse

from PIL import Image

from dobara import marksheet
from dobara.readers import MODELS, NotRecorded, open_reader

ROOT = Path(__file__).resolve().parent
LIMIT = 15_000_000
lock = Lock()
done = {}  # sample pages already judged


def as_json(result):
    fields = []
    for name, d in result["decisions"].items():
        said = {}
        for e in d.evidence:
            said.setdefault(e.source, [])
            if e.value not in said[e.source]:
                said[e.source].append(e.value)
        fields.append({"field": name, "status": d.status, "value": d.value, "reasons": d.reasons,
                       "evidence": [{"place": k, "values": v} for k, v in said.items()]})
    return {"fields": fields, "note": result["note"], "document_type": result["document_type"],
            "seconds": round(result["seconds"], 1), "calls": result["calls"]}


class Desk(BaseHTTPRequestHandler):
    reader = None

    def send(self, body, kind="application/json", status=200):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        pages = {p["file"]: p for p in PAGES}
        if url.path == "/":
            return self.send((ROOT / "web/index.html").read_bytes(), "text/html; charset=utf-8")
        if url.path.startswith("/page/"):
            name = unquote(url.path[6:])
            if name in pages:
                return self.send((ROOT / "data/marksheets" / name).read_bytes(), "image/png")
        if url.path == "/api/pages":
            listed = []
            for p in PAGES:
                try:
                    decisions = self.read(p)["decisions"].values()
                except NotRecorded:
                    continue
                listed.append({"file": p["file"], "condition": p["condition"], "layout": p["layout"],
                               "review": sum(d.status != "accept" for d in decisions)})
            return self.send({"reader": self.reader.name, "model": MODELS[self.reader.name], "live": self.reader.live is not None,
                              "pages": listed})
        if url.path == "/api/read":
            name = parse_qs(url.query).get("file", [""])[0]
            if name in pages:
                try:
                    return self.send(as_json(self.read(pages[name])))
                except NotRecorded as error:
                    return self.send({"error": str(error)}, status=404)
        return self.send({"error": "not found"}, status=404)

    def read(self, page):
        with lock:
            if page["file"] not in done:
                done[page["file"]] = marksheet.read_page(Image.open(ROOT / "data/marksheets" / page["file"]), self.reader,
                                                         tag="data/marksheets/" + page["file"])
            return done[page["file"]]

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        if urlparse(self.path).path != "/api/read" or not 0 < size <= LIMIT:
            return self.send({"error": "Send one page image, up to 15 MB."}, status=400)
        body = self.rfile.read(size)
        if self.reader.live is None:
            return self.send({"error": "This desk is showing a recording. Start it with --live to read new pages."}, status=409)
        try:
            image = Image.open(io.BytesIO(body))
            image.load()
        except Exception:  # Pillow raises many types for a broken file
            return self.send({"error": "That file is not an image this desk can open."}, status=400)
        with lock:
            return self.send(as_json(marksheet.read_page(image, self.reader, tag="added page")))

    def log_message(self, *args):
        pass


PAGES = [p for split in ("test", "dev") for p in json.loads((ROOT / "data/marksheets" / split / "truth.json").read_text(encoding="utf-8"))]

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--reader", choices=MODELS, default="patram")
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--quant", choices=["4bit", "none"], default="4bit")
    ap.add_argument("--port", type=int, default=8321)
    a = ap.parse_args()
    Desk.reader = open_reader(a.reader, a.live, a.quant)
    print(f"http://127.0.0.1:{a.port}")
    ThreadingHTTPServer(("127.0.0.1", a.port), Desk).serve_forever()
