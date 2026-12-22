#!/usr/bin/env python3
"""check_verdicts.py <cache>/<slug>/<daf>: the blind verifier's verdicts cover verify.json, and each quote is really in pack.md."""
import json, re, sys
b = sys.argv[1].rstrip('/') + '/'
n = lambda s: re.sub(r'\s+', ' ', re.sub(r'[^\u05d0-\u05ea0-9 ]', ' ', re.sub(r'<[^>]+>', '', s))).strip()
pack = n(open(b + 'pack.md', encoding='utf8').read()); ver = {x['i']: x for x in json.load(open(b + 'verify.json'))}
v = json.load(open(b + 'verdicts.json')); bad = []
for x in v:
    q = x.get('quote') or ''; q = ' | '.join(q) if isinstance(q, list) else q
    parts = [n(q)] + [n(p) for p in re.split(r'[|/;…"״:.,()\[\]–—-]', q)]
    if not any(len(p.split()) >= 3 and (p in pack or any(' '.join(p.split()[i:i+3]) in pack for i in range(len(p.split())-2))) for p in parts): bad.append((x['i'], ver.get(x['i'], {}).get('where'), q[:120]))
print('items', len(ver), 'verdicts', len(v), 'covered', set(ver) == {x['i'] for x in v}, '| not supported:', [x['i'] for x in v if x['verdict'] != 'supported'], '| quote not found:', bad)
