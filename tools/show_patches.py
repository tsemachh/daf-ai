#!/usr/bin/env python3
"""show_patches.py <slug> <from> <to> [--cache dir] [--file review.aids.json] — print a review's patches as a word diff, for a human read before apply_review.py"""
import difflib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apply_review import resolve
a = sys.argv; C = a[a.index('--cache') + 1] if '--cache' in a else '../daf-ai-sources'; F = a[a.index('--file') + 1] if '--file' in a else 'review.aids.json'
for n in range(int(a[2]), int(a[3]) + 1):
    p = f'{C}/{a[1]}/{n}/{F}'
    if not os.path.exists(p): print('MISSING', n); continue
    r = json.load(open(p)); d = json.load(open(f'data/{a[1]}/{n}.json'))
    for x in r['patches']:
        try: o, k = resolve(d, x['where']); old = o[k]
        except Exception as e: old = f'?? {e!r}'
        s = lambda v: re.sub('</?b>', '', v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)).split()
        A, B = s(old), s(x['new']) if x['new'] is not None else []
        out = []
        for t, i, j, u, v in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
            if t == 'equal': w = A[i:j]; out.append(' '.join(w if len(w) < 14 else w[:6] + ['…'] + w[-6:]))
            else: out.append(f"[-{' '.join(A[i:j])}-]" * (j > i) + f"{{+{' '.join(B[u:v])}+}}" * (v > u))
        print(f"\n#{n} {x['severity']}{' SLIDE' if x.get('slide') else ''} {x['op']} {x['where']}\n  {' '.join(out) if x['op'] == 'replace' else 'NEW ' + ' '.join(B)}\n  WHY {x['why'][:260]}")
    if r.get('manual'): print('MANUAL', n, json.dumps(r['manual'], ensure_ascii=False))
