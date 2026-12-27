#!/usr/bin/env python3
"""Before a masechet is written: collect what the agreed sources have on it (owner's rule, 2026-12-27).

Into the private cache, per daf:  dafyomi_co_il_points/tables.txt (Kollel Iyun Hadaf), dafspoiler.txt,
sinai.txt (Rav Uri Brilliant's booklet, split per daf; its page images are kept as the whole booklet in
<slug>/_booklet/), and a list of Simon Wolf's sheets. Prints what each source covers and which dapim lack it.
All of it is a cross-check: paraphrase, never copy.

usage: python tools/collect_masechet.py eruvin --cache ../daf-ai-sources --sinai <booklet.pdf | url>
FIRST look for the booklet: open two lesson pages of the masechet (https://www.sinai.org.il/ -> its list -> a daf,
e.g. daf-yomi-psachim-3) with WebFetch and take the Dropbox link there; the link on the list page can be dead.
Without --sinai the report says so: "not looked for" is not "does not exist".
The booklet's link is on every daf page of sinai.org.il (Dropbox). The site blocks scripts, so read that page with
WebFetch (https://www.sinai.org.il/?p=<id from data/shiurim.json>) and pass the link here (…?dl=1).
"""
import argparse, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_sources as F  # noqa: E402
from fetch_dafyomi_com import heb  # noqa: E402
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIDI = re.compile(r"[\u200e\u200f\u202a-\u202e\u2066-\u2069]")


def last_daf(slug, cache):
    have = [int(x) for x in os.listdir(os.path.join(cache, slug)) if x.isdigit()] if os.path.isdir(os.path.join(cache, slug)) else []
    return max(have) if have else 0


def split_booklet(pdf, slug, cache, src):
    """The booklet has a heading line 'דף ב' for every daf; the table of contents repeats them with dots."""
    pages = BIDI.sub("", subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout).split("\f")
    out, cur = {}, None
    for n, pg in enumerate(pages, 1):
        for ln in pg.splitlines():
            m = re.match(r"^\s*דף\s+([א-ת]{1,3}(?:[\"״'׳][א-ת])?)\s*(?:[(:–-].*)?$", ln)
            if m and "...." not in ln:
                d = heb(re.sub(r"[\"״'׳]", "", m.group(1)))
                if d > 180: continue
                if cur is None or d >= cur:   # the booklet skips some dapim
                    cur = d
                    out.setdefault(d, {"p": n, "t": []})
            if cur is not None and ln.strip() and "...." not in ln:
                out[cur]["t"].append(ln.strip())
    for d, x in out.items():
        dst = os.path.join(cache, slug, str(d))
        if os.path.isdir(dst):
            open(os.path.join(dst, "sinai.txt"), "w", encoding="utf8").write(f"# {src} (booklet page {x['p']})\n\n" + "\n".join(x["t"]) + "\n")
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("slug"); ap.add_argument("--cache", default=os.path.join(ROOT, "..", "daf-ai-sources")); ap.add_argument("--sinai"); ap.add_argument("--last", type=int)
    a = ap.parse_args(); cache = os.path.abspath(a.cache); last = a.last or last_daf(a.slug, cache); dapim = range(2, last + 1); rep = {}
    for d in dapim:
        os.makedirs(os.path.join(cache, a.slug, str(d)), exist_ok=True)
        F.fetch_aids(a.slug, d, cache)
    if a.sinai:
        bk = os.path.join(cache, a.slug, "_booklet"); os.makedirs(bk, exist_ok=True); pdf = os.path.join(bk, "sinai.pdf")
        if a.sinai.startswith("http"): subprocess.run(["curl", "-sL", "-m", "120", "-o", pdf, a.sinai], check=True)
        else: subprocess.run(["cp", a.sinai, pdf], check=True)
        split_booklet(pdf, a.slug, cache, "Sinai booklet, sinai.org.il")
    for name in ("dafyomi_co_il_points.txt", "dafyomi_co_il_tables.txt", "sinai.txt", "dafspoiler.txt"):
        got = [d for d in dapim if os.path.exists(os.path.join(cache, a.slug, str(d), name))]
        rep[name] = {"dapim": len(got), "missing": [d for d in dapim if d not in got]}
    sw = json.load(open(os.path.join(ROOT, "data", "swdaf.json"), encoding="utf8")).get(a.slug, {})
    rep["simon_wolf"] = {"dapim": len(sw), "files": sum(len(v) for v in sw.values())}
    json.dump(rep, open(os.path.join(cache, a.slug, "_sources.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    if not a.sinai and not rep["sinai.txt"]["dapim"]: print("!! NO --sinai GIVEN: Rav Uri Brilliant's booklet was not looked for (see the usage note)")
    if a.sinai and not rep["sinai.txt"]["dapim"]: print("!! --sinai gave no text: the link returned a web page or an empty file; take the link from a lesson page")
    for k, v in rep.items(): print(k, v["dapim"], "of", len(dapim), ("missing " + str(v["missing"][:30])) if v.get("missing") else "")


if __name__ == "__main__":
    main()
