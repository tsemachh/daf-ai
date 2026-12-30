#!/usr/bin/env python3
"""Send new slide images (sl-*) and printed pages (tz-*) from site/static to R2, then delete them here. Run after
slides_publish.py / slide_swap.py / tzurat/publish.py and BEFORE pushing the pages that use them.
How: the files go to the branch "img" (one commit, force-pushed, so they never enter main's history); asking the site
for each one makes it copy the file into the bucket "daf-img" (functions/_middleware.js); each answer is compared byte
for byte, and only then is the local file deleted. A changed picture needs a new file name: names are cached for a week."""
import glob, os, subprocess, sys, tempfile, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = os.path.join(R, "site", "static")
SITE = "https://daf.tsemach.dev/"
def files(): return sorted(f for p in ("sl-*.webp", "tz-*.png") for f in glob.glob(os.path.join(S, p)))
def git(*a, **k): return subprocess.run(["git", "-C", R, *a], check=True, capture_output=True, text=True, **k).stdout.strip()
def ok(f):
    try:
        q = urllib.request.Request(SITE + os.path.basename(f) + f"?t={int(time.time())}", headers={"User-Agent": "daf-img-push"})
        r = urllib.request.urlopen(q, timeout=40)
        return (r.headers.get("x-img") or "").startswith("r2") and r.read() == open(f, "rb").read()
    except Exception:
        return False
left = files(); total = len(left)
if not left: sys.exit("no new images")
for n in range(4):
    env = dict(os.environ, GIT_INDEX_FILE=os.path.join(tempfile.mkdtemp(), "i"))   # own index: the working tree is not touched
    for f in left:
        git("update-index", "--add", "--cacheinfo", "100644", git("hash-object", "-w", f), os.path.basename(f), env=env)
    c = git("commit-tree", git("write-tree", env=env), "-m", "[CF-Pages-Skip] images on their way to R2")
    git("push", "-q", "--force", "origin", f"{c}:refs/heads/img")
    time.sleep(6)
    with ThreadPoolExecutor(12) as p: res = list(zip(left, p.map(ok, left)))
    for f, good in res:
        if good: os.remove(f)
    left = files()
    if not left: break
    time.sleep(45)   # another session pushed the branch meanwhile, or GitHub still answers from its cache
print(f"{total - len(left)} of {total} images are in R2" + (f"; NOT there: {[os.path.basename(f) for f in left]}" if left else ""))
sys.exit(bool(left))
