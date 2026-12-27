#!/usr/bin/env python3
"""aid_pack.py — one compact file for checking a finished page against the study aids collected later.

    python3 tools/aid_pack.py <slug> <daf> --cache ../daf-ai-sources   ->  <cache>/<slug>/<daf>/aidcheck.md

The page (every text field with its patch path, without srctext and markup) followed by the aids that exist
(Kollel Iyun Hadaf points and tables, Sinai booklet, Daf Spoiler). Private cache only. Brief: tasks/aid-check-brief.md
"""
import argparse, json, os, re

ap = argparse.ArgumentParser(); ap.add_argument('slug'); ap.add_argument('daf'); ap.add_argument('--cache', required=True); ap.add_argument('--only', help='only this aid, e.g. sinai (when it arrives after a first check)')
a = ap.parse_args(); d = json.load(open(f'data/{a.slug}/{a.daf}.json')); base = f'{a.cache}/{a.slug}/{a.daf}'
SKIP = {'srctext', 'seg', 'p', 'type', 'hideable', 'id', 'ref', 'amud', 'src', 'view', 'at', 'cls', 'nokey', 'color', 'key'}
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<br>', ' / ', s).replace('<b>', '').replace('</b>', '')).strip()
out = [f'# {a.slug} {a.daf} — PAGE']


def walk(o, path):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in SKIP: continue
            walk(v, f'{path}.{k}' if path else k)
    elif isinstance(o, list):
        if o and all(not isinstance(x, (dict, list)) for x in o):
            out.append(f'{path}: ' + ' | '.join(clean(str(x)) for x in o))
        else:
            for i, v in enumerate(o): walk(v, f'{path}[{i}]')
    elif isinstance(o, str) and re.search('[\u05d0-\u05ea]', o):
        out.append(f'{path}: {clean(o)}')


for s in d['sections']:
    out.append(f"\n## {s['id']} ({s.get('ref')})")
    for i, st in enumerate(s.get('steps', [])):
        out.append(f"{s['id']}.steps[{i}] [{st.get('seg')}] {st.get('tag','')} «{clean(st.get('short',''))}» {clean(st.get('body',''))}")
        walk({k: v for k, v in st.items() if k not in ('tag', 'short', 'body')}, f"{s['id']}.steps[{i}]")
    walk({k: v for k, v in s.items() if k not in ('steps', 'next', 'prev')}, s['id'])
out.append('\n## quiz')
for i, q in enumerate(d.get('quiz', [])):
    out.append(f"quiz[{i}] ({q.get('s')}) {clean(q['q'])} || " + ' | '.join(('*' if j == q['a'] else '') + clean(o) for j, o in enumerate(q['o'])) + f" || {clean(q.get('e',''))}")
n = 0
for f, t in (('dafyomi_co_il_points.txt', 'KOLLEL IYUN HADAF — POINT BY POINT'), ('dafyomi_co_il_tables.txt', 'KOLLEL IYUN HADAF — TABLES'),
             ('sinai.txt', 'SINAI — RAV URI BRILLIANT'), ('dafspoiler.txt', 'DAF SPOILER'), ('extra_commentary.txt', 'PRINTED COMMENTARY (Rashbam / Mefaresh / Rosh) — a primary source, by segment')):
    if (not a.only or f.startswith(a.only)) and os.path.exists(f'{base}/{f}'):
        n += 1; out += ['', f'# {t}', re.sub(r'\n\s*\n+', '\n', open(f'{base}/{f}', encoding='utf8').read())]
open(f'{base}/aidcheck.md', 'w').write('\n'.join(out)); print(a.slug, a.daf, 'aids', n, 'chars', len('\n'.join(out)))
