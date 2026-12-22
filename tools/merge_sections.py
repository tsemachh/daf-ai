#!/usr/bin/env python3
"""merge section sY into sX (adjacent, Y=X+1): steps (p shifted), ref, flow, post, stages, quiz, nav; renumber.
usage: merge_sections.py page.json X"""
import json, sys
p, X = sys.argv[1], int(sys.argv[2])
d = json.load(open(p)); S = d['sections']; a, b = S[X-1], S[X]
off = len(a['steps'])
for st in b['steps']:
    if isinstance(st.get('p'), int): st['p'] += off
a['steps'] += b['steps']
def _end(ref):
    body = ref.split('.', 1)[1]
    start, _, end = body.partition('-')
    if not end: return start
    return end if '.' in end else start.split('.')[0] + '.' + end
a['ref'] = a['ref'].split('-')[0] + '-' + _end(b['ref'])
if b.get('post'): a['post'] = (a.get('post') or '') + b['post']
if a.get('stages') or b.get('stages'):
    st = a.get('stages') or [{'at': 0, 't': a['title']}]
    for x in (b.get('stages') or [{'at': 0, 't': b['title']}]): st.append({**x, 'at': x['at'] + off})
    a['stages'] = st
a['flow'] = a['flow'].rstrip() + ' ' + b['flow']
if b.get('ends_next'): a['ends_next'] = True
if b.get('skip'): a['skip'] = a.get('skip', []) + b['skip']
del S[X]
for i, s in enumerate(S): s['id'] = f's{i+1}'
for q in d['quiz']:
    n = int(q['s'][1:]); q['s'] = f's{n-1}' if n > X else q['s']
d['nav'] = [{'id': s['id'], 'amud': s['amud'].split(' · ')[0], 'title': s['title']} for s in S]
d['card']['stats_html'][0] = f'<span>{len(S)} סוגיות</span>'
d['srctext'] = {}
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
print([(s['id'], s['ref'], len(s['steps'])) for s in S])
