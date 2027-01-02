#!/usr/bin/env python3
"""pack_daf.py — one compact, segment-aligned study pack per daf (the ONLY input the writer reads).

    python tools/pack_daf.py --cache <daf-ai-sources> --slug berachot --daf 2 [--out pack.md]

Per segment of both amudim: G = Gemara (niqqud stripped), S = Hebrew Steinsaltz (HTML stripped),
R = Rashi, M = auto-detected shakla-vetarya moves (hints). Then:
  * the first segments of the NEXT daf (to finish a sugya that runs over the page break),
  * the previous daf's last sugya from data/ (for the "המשך מדף" opening),
  * the Sinai summary (sinai.txt), if cached — a cross-check of the flow, never copied.
English Steinsaltz, vocalised text and raw API metadata are left out on purpose (token cost).
"""
import argparse, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NIQ = re.compile(r'[֑-ׇ]')
TAG = re.compile(r'<[^>]+>')
MARKERS = ['מיתיבי', 'איתיביה', 'איתיבי', 'ורמינהו', 'מאי טעמא', 'מנא הני מילי', 'מנהני מילי',
           'למאי נפקא מינה', 'וליגמר', 'בשלמא', 'הכא במאי עסקינן', 'לא קשיא', 'שאני', 'דלמא', 'דילמא',
           'ממאי', 'איכא דאמרי', 'לישנא אחרינא', 'תא שמע', 'תניא נמי הכי', 'תניא כוותיה', 'תיובתא',
           'קשיא', 'שמע מינה', 'ואיבעית אימא', 'איבעיא להו', 'תיקו', 'והא ', 'ולא?', 'אמר מר',
           'פשיטא', 'מהו דתימא', 'קא משמע לן', 'מתני׳', 'גמ׳', 'הדרן']
NEXT_SEGS = 8


def clean(t):
    t = NIQ.sub('', TAG.sub('', t or '')).replace('־', '-')
    return re.sub(r'\s+', ' ', t).strip()


def load(path):
    if not os.path.exists(path):
        return None
    j = json.load(open(path, encoding='utf-8'))
    return j['segments'] if 'segments' in j else j.get('he')


def amud(cache, slug, daf, a):
    d = os.path.join(cache, slug, str(daf))
    g = load(os.path.join(d, f'sefaria_he_{a}.json'))
    if g is None:
        return None
    s = load(os.path.join(d, f'steinsaltz_he_{a}.json')) or []
    r = load(os.path.join(d, f'rashi_he_{a}.json')) or []
    if slug == 'shekalim':   # Yerushalmi: קרבן העדה sits in Rashi's place, פני משה is the second view
        x = load(os.path.join(d, f'extra_he_{a}.json')) or []
        r = [[y for y in (r[i] if i < len(r) else []) if y] + ['פני משה: ' + clean(y) for y in (x[i] if i < len(x) else []) if y] for i in range(len(g))]
    return g, s, r


def seg_lines(label, i, g, s, r):
    out = [f'[{label}.{i}] G: {clean(g)}']
    if s:
        out.append(f'  S: {clean(s)}')
    rr = r if isinstance(r, list) else [r]
    rt = ' | '.join(clean(x) for x in rr if x)
    if rt:
        out.append(f'  R: {rt}')
    cg = clean(g)   # a marker must end at a word end: ״תיקו״ is not ״תיקום״
    m = [k.strip() for k in MARKERS if re.search(re.escape(k) + ('' if not k[-1].isalpha() else r'(?![א-ת])'), cg)]
    if m:
        out.append(f'  M: {", ".join(dict.fromkeys(m))}')
    return out


def build(cache, slug, daf):
    meta_p = os.path.join(cache, slug, str(daf), 'meta.json')
    meta = json.load(open(meta_p, encoding='utf-8')) if os.path.exists(meta_p) else {}
    out = [f'# {meta.get("tractate_he", slug)} {daf} ({meta.get("tractate", "")})',
           'Format: [<daf><amud>.<seg>] G=Gemara S=Steinsaltz R=Rashi M=detected moves (hints only)' + (' · This is Yerushalmi: there is no Rashi. R = קרבן העדה, and after ״פני משה:״ the second commentary. Write ״קרבן העדה״ / ״פני משה״ by name, never ״רש״י״' if slug == 'shekalim' else ''), '']
    for a in 'ab':
        am = amud(cache, slug, daf, a)
        if not am:
            continue
        g, s, r = am
        out.append(f'## {daf}{a}')
        for i, seg in enumerate(g, 1):
            out += seg_lines(f'{daf}{a}', i, seg, s[i-1] if i-1 < len(s) else '', r[i-1] if i-1 < len(r) else [])
        out.append('')
    nx = amud(cache, slug, daf + 1, 'a')
    if nx:
        g, s, r = nx
        out.append(f'## {daf+1}a — opening of the NEXT daf: if the last sugya runs over, hold it whole on ONE page — here (`ends_next`) if most of it is on this daf, else leave its start for tomorrow (`to_next`)')
        for i, seg in enumerate(g[:NEXT_SEGS], 1):
            out += seg_lines(f'{daf+1}a', i, seg, s[i-1] if i-1 < len(s) else '', r[i-1] if i-1 < len(r) else [])
        out.append('')
    prev = os.path.join(ROOT, 'data', slug, f'{daf-1}.json')
    if os.path.exists(prev) and json.load(open(prev, encoding='utf-8')).get('to_next'):
        tn = json.load(open(prev, encoding='utf-8'))['to_next']   # e.g. "Bekhorot.51b.12-14": left for this page
        m = re.match(r'^[A-Za-z_]+\.(\d+)([ab])\.(\d+)(?:-(?:\d+([ab])\.)?(\d+))?$', tn)   # also the long form 3b.13-3b.19 and across the amud, 40a.19-40b.6
        if m:
            pa = amud(cache, slug, int(m[1]), m[2])
            if pa:
                out.append(f'## {m[1]}{m[2]} — the END of the PREVIOUS daf, left for this page ({tn}): this sugya starts there — hold it here whole: `ref` from {m[1]}{m[2]}.{m[3]}, those steps tagged "… · דף {m[1]}", `"starts_prev": true`')
                spans = [(m[2], int(m[3]), None)] if not m[4] or m[4] == m[2] else [(m[2], int(m[3]), None), (m[4], 1, int(m[5]))]
                if len(spans) == 1 and m[5]: spans = [(m[2], int(m[3]), int(m[5]))]
                for am_, lo, hi in spans:
                    pa = amud(cache, slug, int(m[1]), am_)
                    if not pa: continue
                    g, s_, r_ = pa
                    for i in range(lo, (hi or len(g)) + 1):
                        out += seg_lines(f'{m[1]}{am_}', i, g[i-1], s_[i-1] if i-1 < len(s_) else '', r_[i-1] if i-1 < len(r_) else [])
                out.append('')
    if os.path.exists(prev):
        p = json.load(open(prev, encoding='utf-8'))
        last = [x for x in p['sections'] if x.get('steps')][-1]
        out += [f'## Previous daf ({daf-1}) — its last sugya', f'title: {clean(last["title"])}',
                f'ref: {last.get("ref", "")}  ends_next: {bool(last.get("ends_next"))}  cont: {last.get("cont", "")}',
                f'flow: {clean(last.get("flow", ""))}', f'last step: {clean(last["steps"][-1]["body"])}', '']
    dsp = os.path.join(cache, slug, str(daf), 'dafspoiler.txt')
    if os.path.exists(dsp):
        out += ['## Daf Spoiler summary (Rav Naftali Ramati, used with permission) — a case framing per topic; use it to check `unlock` and to find application cases; paraphrase, never copy',
                re.sub(r'\n{2,}', '\n', re.sub(r'[ \t]{2,}', ' ', open(dsp, encoding='utf-8').read().strip())), '']
    sinai = os.path.join(cache, slug, str(daf), 'sinai.txt')
    if os.path.exists(sinai):
        out += ['## Sinai summary (cross-check of flow and conclusions; paraphrase, never copy)',
                re.sub(r'\n{2,}', '\n', open(sinai, encoding='utf-8').read().strip()), '']
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', required=True)
    ap.add_argument('--slug', required=True)
    ap.add_argument('--daf', type=int, required=True)
    ap.add_argument('--out')
    a = ap.parse_args()
    out = a.out or os.path.join(a.cache, a.slug, str(a.daf), 'pack.md')
    open(out, 'w', encoding='utf-8').write(build(a.cache, a.slug, a.daf))
    print(out, os.path.getsize(out), 'bytes')
