#!/usr/bin/env python3
"""split section sX at step k (steps k.. become a new section after it). p shifted, stages split, quiz/nav renumbered.
usage: split_section.py page.json X k "new title" ["new flow"]"""
import json, sys
p, X, k, title = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
flow = sys.argv[5] if len(sys.argv) > 5 else ''
d = json.load(open(p)); S = d['sections']; a = S[X-1]
book = a['ref'].split('.')[0]
tail = a['steps'][k:]; a['steps'] = a['steps'][:k]
for st in tail:
    if isinstance(st.get('p'), int):
        if st['p'] >= k: st['p'] -= k
        else: st.pop('p')
def segs_ref(steps): return f"{book}.{steps[0]['seg']}-{steps[-1]['seg']}"
end = a['ref'].split('-')[-1]
end = end if '.' in end else a['ref'].split('.')[1] .split('-')[0].split('.')[0] + '.' + end
first_new = tail[0]['seg']
a['ref'] = f"{book}.{a['steps'][0]['seg'] if not a['ref'].split('.',1)[1].startswith(a['steps'][0]['seg'].split('.')[0]) else a['ref'].split('.',1)[1].split('-')[0]}-{a['steps'][-1]['seg']}"
new = {'id': 'x', 'kind': 'sugya', 'amud': a['amud'].split(' · ')[0], 'ref': f"{book}.{first_new}-{end}", 'title': title,
       'flow': flow or a['flow'], 'steps': tail, 'new_sugya': True}
if a.get('stages'):
    st = a['stages']; a['stages'] = [x for x in st if x['at'] < k]
    ns = [{**x, 'at': x['at'] - k} for x in st if x['at'] >= k]
    if ns: new['stages'] = ns
    if len(a['stages']) < 2: a.pop('stages')
if a.get('ends_next'): new['ends_next'] = True; a.pop('ends_next')
S.insert(X, new)
for i, s in enumerate(S): s['id'] = f's{i+1}'
for q in d['quiz']:
    n = int(q['s'][1:]); q['s'] = f's{n+1}' if n > X else q['s']
d['nav'] = [{'id': s['id'], 'amud': s['amud'].split(' · ')[0], 'title': s['title']} for s in S]
d['card']['stats_html'][0] = f'<span>{len(S)} סוגיות</span>'
d['srctext'] = {}
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
print([(s['id'], s['ref'], len(s['steps']), len(s.get('stages', []))) for s in S])
