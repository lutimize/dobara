"""The desk screen as static files, for a web page that needs no server:  python build_demo.py  -> site/

Same screen, same decisions, from the Patram recording. Page images are reduced to JPEG.
"""
import json
import shutil
from pathlib import Path

from PIL import Image

from app import PAGES, ROOT, as_json
from dobara import marksheet
from dobara.readers import MODELS, open_reader

OUT = ROOT / "site"
PATHS = [('fetch("/api/pages")', 'fetch("api/pages.json")'),
         ('src="/page/"+p.file', 'src="page/"+p.file.replace(".png",".jpg")'),
         ('fetch("/api/read?file="+encodeURIComponent(p.file))', 'fetch("api/"+p.file.replace(".png",".json"))')]

html = (ROOT / "web/index.html").read_text(encoding="utf-8")
for old, new in PATHS:
    assert html.count(old) == 1, old
    html = html.replace(old, new)

shutil.rmtree(OUT, ignore_errors=True)
reader, listed = open_reader("patram", False, "4bit"), []
for p in PAGES:
    if not p["file"].startswith("test/"):
        continue
    image = Image.open(ROOT / "data/marksheets" / p["file"])
    result = marksheet.read_page(image, reader, tag="data/marksheets/" + p["file"])
    listed.append({"file": p["file"], "condition": p["condition"], "layout": p["layout"],
                   "review": sum(d.status != "accept" for d in result["decisions"].values())})
    for path in (OUT / "api" / p["file"], OUT / "page" / p["file"]):
        path.parent.mkdir(parents=True, exist_ok=True)
    (OUT / "api" / p["file"]).with_suffix(".json").write_text(json.dumps(as_json(result), ensure_ascii=False), encoding="utf-8")
    image = image.convert("RGB")
    image.thumbnail((1300, 1800))
    image.save((OUT / "page" / p["file"]).with_suffix(".jpg"), quality=80)
(OUT / "api/pages.json").write_text(json.dumps({"reader": "patram", "model": MODELS["patram"], "live": False, "pages": listed}), encoding="utf-8")
(OUT / "index.html").write_text(html, encoding="utf-8", newline="\n")
print(len(listed), "pages ->", OUT)
