#!/usr/bin/env python3
"""apply_review.py — apply the reviewer's patches (§5c) and its glossary entries, without a model.

    python tools/apply_review.py data/<slug>/<daf>.json <cache>/<slug>/<daf>/review.json
    python tools/apply_review.py data/<slug>/<daf>.json <cache>/<slug>/<daf>/review.json --revert <cache>/<slug>/<daf>/verdicts.json

review.json: {"patches": [{"where": "s3.steps[4].body" | "s3.flow" | "s6.steps[5]" | "quiz[2]" | …,
"op": "replace" | "insert_after", "severity": "ERROR|OMISSION|THIN|DOUBTFUL", "why": "<source quote>", "new": …}],
"glossary": {…}}

1. Quote check (2026-12-21): a content patch is applied only when its `why` holds a run of >=3 words that appears in
   pack.md, or names a segment ([64a.3]) that is in it (same folder as review.json), after dropping niqqud, punctuation and geresh/gershayim. A patch whose
   `why` starts with "not in source" (a claim on the page that no source line supports) is applied without a
   quote. Structural fields (ref, amud, nav, stage `at`, titles…) are exempt — check_page.py checks those —
   and so is a null patch (it only removes a field).
   Any other patch without a matching quote is demoted to DOUBTFUL — not applied, listed for the report.
2. DOUBTFUL patches are NOT applied. Inserts are applied last, from the end of each section backwards, so
   earlier indexes in other patches stay valid. Glossary keys that already exist are left alone.
3. Every applied patch is recorded in applied.json (where, old, new) and its new text — without `why` — in
   verify.json, the input of the blind verify pass (§5b2). `--revert verdicts.json` puts back the old value of
   every patch the verifier marked "unsupported" or "contradicts" (verdicts: [{"i": <index in verify.json>,
   "verdict": "supported|unsupported|contradicts", "quote": "…"}]).
"""
import copy, json, os, re, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOK = re.compile(r'([^.\[\]]+)|\[(\d+)\]')
MISSING = '__missing__'


def resolve(d, where):
    parts = [m.group(1) if m.group(1) is not None else int(m.group(2)) for m in TOK.finditer(where)]
    if isinstance(parts[0], str) and parts[0] != 'quiz' and parts[0] not in d:   # section id
        sec = next(s for s in d['sections'] if s['id'] == parts[0])
        obj, parts = sec, parts[1:]
    else:
        obj = d
    for p in parts[:-1]:
        obj = obj[p]
    return obj, parts[-1]


def norm(s):
    s = re.sub(r'[\u0591-\u05C7]', '', s or '')                    # niqqud and cantillation
    s = re.sub(r'[^0-9A-Za-z\u05D0-\u05EA]+', ' ', s)              # punctuation, ״ ׳ quotes, tags' brackets
    return ' '.join(s.split())


# structural fields (where a sugya starts and ends, its amud, the nav mirror, stage boundaries) are checked by
# check_page.py, not by a source quote
STRUCT = re.compile(r'^(nav\b|sections\[|storyline$|card\b|meta\b)|\.(ref|amud|starts_prev|ends_next|to_next|cont|new_sugya|at|stages|title|short|flow|statemap|type|hideable|p)$')
SEG = re.compile(r'\b\d{1,3}[ab]\.\d{1,3}\b')


def quoted(why, pack_n, pack_segs, n=3):
    """a run of >=3 words of the source, or a segment ref ([64a.3]) that exists in the pack"""
    if any(m in pack_segs for m in SEG.findall(why or '')):
        return True
    w = norm(re.sub(r'<[^>]+>', ' ', why or '')).split()
    return any(' ' + ' '.join(w[i:i + n]) + ' ' in pack_n for i in range(len(w) - n + 1))


def save(obj, path):
    json.dump(obj, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(path, 'a', encoding='utf-8').write('\n')


def apply(page, review):
    d = json.load(open(page, encoding='utf-8'))
    r = json.load(open(review, encoding='utf-8'))
    folder = os.path.dirname(os.path.abspath(review))
    pack_p = os.path.join(folder, 'pack.md')
    raw = open(pack_p, encoding='utf-8').read() if os.path.exists(pack_p) else None
    ex_p = os.path.join(folder, 'extra_commentary.txt')   # Rashbam / Mefaresh / Rosh: primary too
    if raw and os.path.exists(ex_p): raw += '\n' + open(ex_p, encoding='utf-8').read()
    pack_n = ' ' + norm(raw) + ' ' if raw else None
    pack_segs = set(SEG.findall(raw or ''))
    done, skipped, demoted, unsourced = Counter(), [], [], 0
    inserts, applied = [], []
    for p in r.get('patches', []):
        if p.get('severity') == 'DOUBTFUL':
            skipped.append(p['where']); continue
        if isinstance(p.get('new'), str) and re.match(r'\s*(replace|change|add|delete|remove|insert)\b', p['new'], re.I):   # an instruction, not the final text (Shabbat 14, 2026-12-27)
            demoted.append(p['where']); continue
        why = (p.get('why') or '').strip()
        if why.lower().startswith('not in source'):
            unsourced += 1
        elif pack_n is not None and p.get('new') is not None and not STRUCT.search(p['where']) and not quoted(why, pack_n, pack_segs):
            demoted.append(p['where']); continue
        if p.get('op', 'replace') == 'insert_after':
            inserts.append(p); continue
        obj, key = resolve(d, p['where'])
        old = copy.deepcopy(obj[key]) if (isinstance(obj, dict) and key in obj) or (isinstance(obj, list) and key < len(obj)) else MISSING
        if p['new'] is None and isinstance(obj, dict):   # a null patch removes the field (e.g. a dropped unlock)
            obj.pop(key, None)
        else:
            obj[key] = p['new']
        applied.append({'where': p['where'], 'op': 'replace', 'severity': p['severity'], 'old': old, 'new': p['new']})
        done[p['severity']] += 1
    for p in sorted(inserts, key=lambda p: [int(x) for x in re.findall(r'\d+', p['where'])], reverse=True):
        obj, key = resolve(d, p['where'])
        obj.insert(key + 1, p['new'])
        applied.append({'where': p['where'], 'op': 'insert_after', 'severity': p['severity'], 'new': p['new']})
        done[p['severity']] += 1
    gl_p = f'{ROOT}/data/glossary.json'
    gl = json.load(open(gl_p, encoding='utf-8'))
    added = [k for k, v in r.get('glossary', {}).items() if k not in gl]
    for k in added:   # site format {"t": type, "d": text}; accept {"type","text"} too
        v = r['glossary'][k]
        t = v.get('t') or v.get('type')
        gl[k] = {'t': t if t in ('תנא', 'אמורא', 'מושג', 'מונח', 'מקום') else 'מושג', 'd': v.get('d') or v.get('text')}
    if added:
        save(gl, gl_p)
    save(d, page)
    save(applied, os.path.join(folder, 'applied.json'))
    save([{'i': i, 'where': a['where'], 'new': a['new']} for i, a in enumerate(applied)], os.path.join(folder, 'verify.json'))
    if pack_n is None:
        print('WARNING: no pack.md beside review.json — quotes NOT checked')
    print('applied', dict(done), '| demoted (no source quote):', len(demoted), demoted,
          '| "not in source":', unsourced, '| DOUBTFUL left for the report:', skipped, '| glossary added:', added)


def revert(page, review, verdicts_p):
    d = json.load(open(page, encoding='utf-8'))
    folder = os.path.dirname(os.path.abspath(review))
    applied = json.load(open(os.path.join(folder, 'applied.json'), encoding='utf-8'))
    bad = {v['i']: v for v in json.load(open(verdicts_p, encoding='utf-8')) if v.get('verdict') in ('unsupported', 'contradicts')}
    for i in sorted(bad, reverse=True):          # undo in reverse order of application
        a = applied[i]
        obj, key = resolve(d, a['where'])
        if a['op'] == 'insert_after':
            lst = obj
            for j in range(len(lst) - 1, -1, -1):
                if lst[j] == a['new']:
                    del lst[j]; break
        elif a['old'] == MISSING:
            obj.pop(key, None)
        else:
            obj[key] = a['old']
    save(d, page)
    print('reverted', len(bad), 'of', len(applied), '→ DOUBTFUL for the report:', [applied[i]['where'] for i in sorted(bad)])


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--revert' in a:
        revert(a[0], a[1], a[a.index('--revert') + 1])
    else:
        apply(a[0], a[1])
