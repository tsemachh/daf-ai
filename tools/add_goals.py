#!/usr/bin/env python3
"""Add stage goals (`g`, writer-brief §8) to published pages. Changes nothing else.
usage: python tools/add_goals.py <slug> <file.py>...   each file defines G = {daf: {section id: [goal text per stage, None = keep]}}
Checks: one text per stage, ≤25 words, every ״quote״ appears in the sugya; prints problems and writes only clean pages."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
nk = lambda s: re.sub(r'[^א-ת0-9 ]', '', re.sub(r'\s+', ' ', re.sub(r'[\u0591-\u05c7]|<[^>]+>', '', s)))
slug, allg, bad = sys.argv[1], {}, 0
for f in sys.argv[2:]:
    ns = {}; exec(open(f, encoding='utf8').read(), ns)
    for d, x in ns['G'].items(): allg.setdefault(d, {}).update(x)
for d, x in sorted(allg.items()):
    p = os.path.join(ROOT, 'data', slug, f'{d}.json'); raw = open(p, encoding='utf8').read(); J = json.loads(raw); err = []
    for sid, gs in x.items():
        s = next(s for s in J['sections'] if s['id'] == sid); st = s.get('stages') or []
        if len(st) != len(gs): err.append(f'{sid}: {len(gs)} goals for {len(st)} stages'); continue
        txt = nk(json.dumps(s, ensure_ascii=False))
        for i, g in enumerate(gs):
            if not g: continue
            if len(g.split()) > 25: err.append(f'{sid}[{i}] {len(g.split())} words')
            for q in re.findall('״([^״]+)״', g):
                if nk(q).strip() not in txt: err.append(f'{sid}[{i}] quote not in sugya: {q}')
            st[i]['g'] = 'מטרה: ' + g
    left = [f"{s['id']}[{i}]" for s in J['sections'] for i, t in enumerate(s.get('stages') or []) if 'g' not in t]
    if err: bad += 1; print(d, 'NOT WRITTEN', err); continue
    out = raw   # insert as text, so the rest of the file stays byte for byte
    for sid, gs in x.items():
        for t in next(q for q in J['sections'] if q['id'] == sid)['stages']:
            if 'g' not in t or json.dumps(t['g'], ensure_ascii=False) in out: continue
            key = lambda k: '"%s": %s' % (k, json.dumps(t[k], ensure_ascii=False))
            m = [y for y in re.finditer(re.escape(key('a')), out) if key('q') in out[max(0, y.start() - 400):y.start()]]
            if len(m) != 1: err.append(f'{sid}: stage not found once: {t["q"]}'); continue
            pad = re.search(r'\n( *)$', out[:m[0].start()])
            out = out[:m[0].end()] + (',\n' + pad[1] if pad else ', ') + key('g') + out[m[0].end():]
    if err or json.loads(out) != J: bad += 1; print(d, 'NOT WRITTEN', err or 'mismatch'); continue
    open(p, 'w', encoding='utf8').write(out)
    if left: print(d, 'stages still without a goal', left)
print(len(allg) - bad, 'pages written,', bad, 'with problems')
