#!/usr/bin/env python3
"""fetch_extra_commentary.py <slug> <from> <to> --cache ../daf-ai-sources <Sefaria title> [<Sefaria title> …]
The commentary printed beside the Gemara where it is not Rashi (Rashbam on Pesachim 99b-121, the Mefaresh and Rosh on Tamid).
Writes <cache>/<slug>/<daf>/extra_commentary.txt, by the same segment numbers as pack.md."""
import json, re, sys, time, urllib.parse
sys.path.insert(0, __import__('os').path.dirname(__file__))
from fetch_sources import get
a = sys.argv[1:]; i = a.index('--cache'); C = a[i + 1]; del a[i:i + 2]
slug, lo, hi, titles = a[0], int(a[1]), int(a[2]), a[3:]
flat = lambda x: [z for y in x for z in flat(y)] if isinstance(x, list) else ([x] if x else [])
for d in range(lo, hi + 1):
    out = []
    for t in titles:
        for am in 'ab':
            try: he = json.loads(get(f'https://www.sefaria.org/api/texts/{urllib.parse.quote(t.replace(" ", "_"))}.{d}{am}?lang=he&context=0&commentary=0&pad=0')).get('he') or []
            except Exception as e: print('skip', t, d, am, e); continue
            for n, seg in enumerate(he, 1):
                x = ' | '.join(re.sub(r'<[^>]+>|[\u0591-\u05c7]', '', y).strip() for y in flat(seg))
                if x: out.append(f'[{d}{am}.{n}] {t}: {x}')
            time.sleep(0.2)
    if out: open(f'{C}/{slug}/{d}/extra_commentary.txt', 'w', encoding='utf8').write('\n'.join(out) + '\n')
    print(slug, d, len(out), 'segments')
