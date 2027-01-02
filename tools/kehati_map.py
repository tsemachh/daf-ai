#!/usr/bin/env python3
"""kehati_map.py — map every Mishnah segment on the pages to its Mishnah (chapter:mishnah) via Sefaria's links API,
so a page can link to Kehati's commentary on Sefaria (reader note #147, owner 2026-12-21; Kehati is copyrighted
— link only, never copy). Writes data/kehati.json {"Temurah.2a.1": "Mishnah Temurah 1:1", …}. Incremental:
segments already mapped are skipped, so the nightly run only asks about new pages.

    python tools/kehati_map.py [slug …]
"""
import glob, json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import build  # noqa: E402

OUT = f'{ROOT}/data/kehati.json'


# Shekalim is Yerushalmi: its halachot hold several mishnayot each, so the first mishnah of each halacha is set by hand
SHK = {'1.1': '1:1', '1.2': '1:2', '1.3': '1:3', '1.4': '1:5', '2.1': '2:1', '2.2': '2:2', '2.3': '2:3', '2.4': '2:5', '2.5': '2:5',
       '3.1': '3:1', '3.2': '3:2', '3.3': '3:3', '4.1': '4:1', '4.2': '4:2', '4.3': '4:5', '4.4': '4:6', '4.5': '4:9',
       '5.1': '5:1', '5.2': '5:2', '5.3': '5:3', '5.4': '5:6', '6.1': '6:1', '6.2': '6:3', '6.3': '6:4', '6.4': '6:5',
       '7.1': '7:1', '7.2': '7:2', '7.3': '7:4', '8.1': '8:1', '8.2': '8:4', '8.3': '8:6', '8.4': '8:8'}


def ask(seg):
    if seg.startswith('Shekalim.'):
        am, i = seg.split('.')[1:]
        L = json.load(open(f'{ROOT}/site/static/yeru-shekalim.json', encoding='utf-8'))['seg'][am]
        p = L[int(i) - 1][0].split('.')
        first = p[2] == '1' and (int(i) == 1 or L[int(i) - 2][0] != L[int(i) - 1][0])
        return seg, 'Mishnah Shekalim ' + SHK[p[0] + '.' + p[1]] if first else ''
    url = f'https://www.sefaria.org/api/links/{seg}?with_text=0'
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'daf-ai'}), timeout=20) as r:
            links = json.load(r)
    except Exception:
        return seg, None
    own = 'Mishnah ' + seg.split('.')[0].replace('_', ' ') + ' '   # this tractate's own Mishnah, not one it quotes
    ms = sorted({l['ref'] for l in links if l.get('category') == 'Mishnah' and l['ref'].startswith(own)})
    return seg, (ms[0] if ms else '')


def main(slugs):
    m = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
    todo = []
    for f in sorted(glob.glob(f'{ROOT}/data/*/*.json')):
        slug = os.path.basename(os.path.dirname(f))
        if slugs and slug not in slugs:
            continue
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        if not isinstance(d, dict) or 'sections' not in d:
            continue
        segs = build.mishna_segs(d)
        book = next((s['ref'].split('.')[0] for s in d['sections'] if s.get('ref')), None)
        if not book:
            continue
        steps = {str(st.get('seg')) for s in d['sections'] for st in s.get('steps', [])}
        todo += [f'{book}.{x}' for x in segs if x in steps and f'{book}.{x}' not in m]
    todo = sorted(set(todo))
    with ThreadPoolExecutor(6) as ex:
        for seg, ref in ex.map(ask, todo):
            if ref is not None:
                m[seg] = ref
    json.dump(dict(sorted(m.items())), open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    open(OUT, 'a').write('\n')
    print('asked', len(todo), '| mapped', sum(1 for v in m.values() if v), 'of', len(m))


if __name__ == '__main__':
    main(set(sys.argv[1:]))
