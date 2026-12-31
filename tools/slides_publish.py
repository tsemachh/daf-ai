"""Publish a NotebookLM slide deck (PDF export) onto a daf page.
usage: slides_publish.py <slug> <daf> <deck.pdf> <map> [--drop 9,13] [--replace 2=fixed.png,5=other.png]
map: which slides belong to which sugya, 1-based, e.g. "intro:1 s1:2-4 s2:5-6 s3:7-9 s4:10-11 s5:12-13 end:14-15"
Writes site/static/sl-<slug>-<daf>-NN.webp and data/<slug>/<daf>.json["slides"]."""
import json, os, re, subprocess, sys, tempfile, glob
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
slug, daf, pdf, mp = sys.argv[1:5]
drop = set()
if "--drop" in sys.argv:
    drop = {int(x) for x in sys.argv[sys.argv.index("--drop") + 1].split(",")}
rep = {}
if "--replace" in sys.argv:   # slides fixed by hand (erased figure, corrected label): 1-based slide number = image path
    rep = {int(a): b for a, b in (x.split("=", 1) for x in sys.argv[sys.argv.index("--replace") + 1].split(","))}
tmp = tempfile.mkdtemp()
subprocess.run(["pdfimages", "-png", pdf, os.path.join(tmp, "i")], check=True)
imgs = [f for f in sorted(glob.glob(os.path.join(tmp, "i-*.png"))) if Image.open(f).mode != "L" and Image.open(f).width > 600]
for old in glob.glob(os.path.join(ROOT, "site", "static", f"sl-{slug}-{daf}-*.webp")):  # NOTE: a patched slide must get a new file name (…v2) — images are browser-cached for a week
    os.remove(old)
files = {}
for n, f in enumerate(imgs, 1):
    if n in drop:
        continue
    import hashlib, io
    buf = io.BytesIO(); Image.open(rep.get(n, f)).convert("RGB").save(buf, "WEBP", quality=76, method=6)
    name = f"sl-{slug}-{daf}-{n:02d}-{hashlib.sha1(buf.getvalue()).hexdigest()[:6]}.webp"   # content hash: images are cached by the browser and the service worker
    open(os.path.join(ROOT, "site", "static", name), "wb").write(buf.getvalue())
    files[n] = name
groups = {}
for part in mp.split():
    k, r = part.split(":")
    a, _, b = r.partition("-")
    groups[k] = [files[i] for i in range(int(a), int(b or a) + 1) if i in files]
    if not groups[k]: del groups[k]   # every slide of this group was dropped
dp = (os.path.join(ROOT, "data_rambam", slug.split("-", 1)[1], f"{daf}.json") if slug.startswith("rambam-")
      else os.path.join(ROOT, "data", slug, f"{daf}.json"))   # rambam-<work> pages live in data_rambam/<work>/
d = json.load(open(dp, encoding="utf8"))
d["slides"] = {"src": "NotebookLM", "w": Image.open(imgs[0]).width, "h": Image.open(imgs[0]).height, "g": groups}
txt = json.dumps(d, ensure_ascii=False, indent=1)
txt = re.sub(r"\[\s+(-?[\d.]+),\s+(-?[\d.]+),\s+(-?[\d.]+),\s+(-?[\d.]+)\s+\]", r"[\1,\2,\3,\4]", txt)
open(dp, "w", encoding="utf8").write(txt + "\n")
print("NEXT: python3 tools/img_push.py (images go to R2, not to git)")
print(len(imgs), "slides;", {k: len(v) for k, v in groups.items()}, "size", sum(os.path.getsize(os.path.join(ROOT, "site", "static", v)) for v in files.values()) // 1024, "KB")
