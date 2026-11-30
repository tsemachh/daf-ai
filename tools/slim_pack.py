#!/usr/bin/env python3
"""Write a reviewer's pack: only the segments the page actually teaches.

usage: slim_pack.py --cache C --slug shabbat --daf N
reads  C/<slug>/<daf>/pack.md and data/<slug>/<daf>.json
writes C/<slug>/<daf>/review_pack.md

Drops the next daf's opening, the previous daf's summary, the Sinai summary and
any segment outside the page's section refs. The writer still gets the full pack.
"""
import argparse, json, os, re

ap = argparse.ArgumentParser()
ap.add_argument('--cache', required=True)
ap.add_argument('--slug', required=True)
ap.add_argument('--daf', required=True, type=int)
a = ap.parse_args()

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
page = json.load(open(os.path.join(root, 'data', a.slug, f'{a.daf}.json'), encoding='utf-8'))
src = os.path.join(a.cache, a.slug, str(a.daf), 'pack.md')
lines = open(src, encoding='utf-8').read().split('\n')

SEG = re.compile(r'(\d+)([ab])\.(\d+)')
key = lambda s: (lambda m: (int(m[1]), m[2], int(m[3])))(SEG.fullmatch(s))


def span(ref):
    ids = SEG.findall(ref.split('.', 1)[1]) if '.' in ref else []
    ids = [f'{d}{x}.{n}' for d, x, n in ids]
    if not ids: return None
    return key(ids[0]), key(ids[-1])


spans = [sp for s in page.get('sections', []) if (sp := span(s.get('ref', '')))]
if page.get('to_next') and (sp := span(page['to_next'])): spans.append(sp)  # so the reviewer can still judge the hand-off
want = lambda sid: any(lo <= key(sid) <= hi for lo, hi in spans)

out, keep, cur = [], True, False
for ln in lines:
    if ln.startswith('## '):
        h = ln[3:]
        # amud headers like "## 96a" or "## 95b — the END of the PREVIOUS daf…" stay; next-daf / previous-daf / sinai go
        keep = not re.search(r'NEXT daf|Previous daf|Sinai|סיני', h)
        if keep: out.append(ln)
        continue
    m = re.match(r'\[(\d+[ab]\.\d+)\]', ln)
    if m:
        keep_seg = keep and want(m[1])
        if keep_seg: out.append(ln)
        cur = keep_seg
        continue
    if ln.startswith('  '):
        if cur: out.append(ln)
        continue
    if keep: out.append(ln)

dst = os.path.join(a.cache, a.slug, str(a.daf), 'review_pack.md')
open(dst, 'w', encoding='utf-8').write('\n'.join(out))
print(dst, os.path.getsize(dst), 'bytes (full pack', os.path.getsize(src), ')')
