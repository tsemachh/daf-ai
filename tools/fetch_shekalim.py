#!/usr/bin/env python3
"""fetch_shekalim.py — Shekalim is Yerushalmi printed with the Bavli: same cache layout as every masechet.

    python tools/fetch_shekalim.py --cache ../daf-ai-sources [--breaks breaks.json]

Sefaria has the tractate as "Jerusalem Talmud Shekalim" (chapter.halacha.segment). Its "William Davidson Edition -
Hebrew" is the Vilna text with the amud breaks marked inside ("[דף ו.]"), and Steinsaltz follows it segment by segment.
The segments are long (67 words on average), so each is cut at Steinsaltz's own sentence ends, found by matching his
bold words to the text. Written per amud: sefaria_he (G), steinsaltz_he (S), rashi_he = קרבן העדה (the page's main
commentary, in Rashi's place), extra_he = פני משה. Also site/static/yeru-shekalim.json: each of our segments -> Sefaria's segment and the
cut inside it, so that the page can show the texts straight from Sefaria (site/yeru.js); no commentary text in it.
Two amud breaks (13b, 15b) are not marked at Sefaria: breaks.json gives their first words, from the printed page.
"""
import argparse, difflib, html, json, os, re, urllib.request
from urllib.parse import quote
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = [4, 5, 3, 5, 4, 4, 3, 4]
MARK = re.compile(r'\[דף ([א-ת]+)([.:])\]')
LAT = dict(zip('אבגדהוזחטיכל', [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30]))
# two lines that Steinsaltz explains but Sefaria's copy of the text lacks; words from the printed page (checked 2/1/2027
# against the whole tractate: every other line missing there is in parentheses in print, and Steinsaltz leaves it out)
ADD = {'5.1.3': 'אמר רבי יונה כתיב לכן אחלק לו ברבים ואת עצומים יחלק שלל זה רבי עקיבא שהתקין מדרש ההלכות והגדות ',
       '4.1.3': 'מתניתא דרבי ישמעאל דרבי ישמעאל אמר אין העומר בא מן הסוריא '}
DROP = re.compile(r'[^א-ת]')


def get(ref, ver):
    u = f'https://www.sefaria.org/api/v3/texts/{ref}?version={quote(ver)}'
    return json.load(urllib.request.urlopen(u, timeout=90))['versions'][0]['text']


def strip(s):
    s = re.sub(r'(?i)<br\s*/?>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def norm(w):
    w = DROP.sub('', w)
    return {'ר': 'רבי', 'ור': 'ורבי', 'דר': 'דרבי', 'לר': 'לרבי', 'שר': 'שרבי'}.get(w, w)


def split_seg(g, s, lo=14, hi=48):
    """g: text with @@n@@ amud marks; s: Steinsaltz html -> [(g part, s part)]"""
    gw = g.split()
    gi = [(norm(w), i) for i, w in enumerate(gw) if norm(w) and not w.startswith('@@')]
    toks = []          # Steinsaltz as plain chars with a flag: bold or not
    bold = False; plain = ''; flags = []
    for part in re.split(r'(<[^>]+>)', s):
        if part.startswith('<'):
            if re.match(r'<b>|<strong', part): bold = True
            elif re.match(r'</b>|</strong', part): bold = False
            continue
        t = html.unescape(part); plain += t; flags += [bold] * len(t)
    sw = [(norm(m.group()), m.start(), m.end()) for m in re.finditer(r"[א-ת][א-ת'\"׳״]*", plain) if any(flags[m.start():m.end()]) and norm(m.group())]
    sm = difflib.SequenceMatcher(None, [x[0] for x in gi], [x[0] for x in sw], autojunk=False)
    pair = {}          # char position in plain (word start) -> g word index
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): pair[sw[b + k][1]] = gi[a + k][1]
    pos = sorted(pair)
    cuts = []          # (g index where the new part starts, char index in plain)
    for m in re.finditer(r'[.?!:;]["\'״)\]]*\s', plain):
        prv = [p for p in pos if p < m.start()][-1:]
        nxt = [p for p in pos if p >= m.end()][:1]
        if prv and nxt and pair[nxt[0]] == pair[prv[0]] + 1 or (prv and nxt and 0 < pair[nxt[0]] - pair[prv[0]] <= 2):
            cuts.append((pair[prv[0]] + 1 if pair[nxt[0]] - pair[prv[0]] > 1 else pair[nxt[0]], m.end(), m.group()[0]))
    # amud marks are always cuts
    forced = [i for i, w in enumerate(gw) if w.startswith('@@')]
    use = []; last = 0
    bounds = forced + [len(gw)]
    for f in bounds:
        start = last
        while f - start > hi:
            c = [x for x in cuts if start + lo <= x[0] <= f - lo]
            near = [x for x in c if x[0] <= start + hi] or c[:1]
            if not near: break
            best = max(near, key=lambda x: (x[2] in '.?', x[0]))
            use.append((best[0], best[1])); start = best[0]
        if f < len(gw):
            nx = [x for x in cuts if x[0] in (f, f + 1)]
            p = nx[0][1] if nx else next((q for q in pos if pair[q] >= f), len(plain))
            use.append((f, p)); last = f
    use = sorted(set(use)); out = []; a = b = 0
    for gi_, pi in use + [(len(gw), len(plain))]:
        nw = lambda i: sum(1 for w in gw[:i] if not w.startswith('@@'))
        if gi_ > a: out.append([' '.join(gw[a:gi_]), re.sub(r'\s+', ' ', plain[b:pi]).strip(), [nw(a), nw(gi_), b, pi]])
        elif out: out[-1][1] = (out[-1][1] + ' ' + plain[b:pi]).strip(); out[-1][2][3] = pi
        a, b = gi_, pi
    return out


def place(comments, parts):
    """give each comment of a segment to the part its opening words come from (in order)"""
    res = [[] for _ in parts]; cur = 0
    words = [[norm(w) for w in p[0].split()] for p in parts]
    for ci, c in enumerate(comments):
        head = [norm(w) for w in re.split(r'[.:]', strip(c))[0].split() if norm(w) not in ('מתני', 'גמ', '', 'הלכה')][:5]
        best, bs = cur, 0
        for i in range(cur, len(parts)):
            s = sum(1 for w in head if w in words[i]) / max(1, len(head))
            for j in range(len(words[i]) - 1):
                if len(head) > 1 and words[i][j:j + 2] == head[:2]: s += 1; break
            if s > bs + .25: best, bs = i, s
        cur = best; res[cur].append((ci, strip(c)))
    return res


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--cache', required=True); ap.add_argument('--breaks'); ap.add_argument('--raw', help='a saved download, to work offline')
    a = ap.parse_args(); raw = {}
    if a.raw and os.path.exists(a.raw): raw = json.load(open(a.raw))
    else:
        for p, n in enumerate(H, 1):
            for h in range(1, n + 1):
                r = f'{p}.{h}'; raw[r] = dict(g=get(f'Jerusalem_Talmud_Shekalim.{r}', 'hebrew|William Davidson Edition - Hebrew'),
                    s=get(f'Steinsaltz_on_Jerusalem_Talmud_Shekalim.{r}', 'hebrew'), k=get(f'Korban_HaEdah_on_Jerusalem_Talmud_Shekalim.{r}', 'hebrew'), m=get(f'Penei_Moshe_on_Jerusalem_Talmud_Shekalim.{r}', 'hebrew'))
        if a.raw: json.dump(raw, open(a.raw, 'w'), ensure_ascii=False)
    breaks = json.load(open(a.breaks)) if a.breaks else {}
    am = {}; cur = None; smap = {'first': {}, 'seg': {}, 'add': ADD}
    for r, v in raw.items():
        for n, g in enumerate(v['g'], 1):
            g = ADD.get(f'{r}.{n}', '') + strip(g)
            def rep(m):
                d = sum(LAT[c] for c in m[1]); return f"@@{d}{'a' if m[2] == '.' else 'b'}@@ "
            g = MARK.sub(rep, g)
            for k, b in breaks.items():
                if b['seg'] == f'{r}.{n}':
                    assert g.count(b['words']) == 1, (k, g.count(b['words'])); g = g.replace(b['words'], f'@@{k}@@ ' + b['words'])
            parts = split_seg(g, v['s'][n - 1] if n - 1 < len(v['s']) else '')
            kh = place(v['k'][n - 1] if n - 1 < len(v['k']) else [], parts); pm = place(v['m'][n - 1] if n - 1 < len(v['m']) else [], parts)
            for i, (gp, sp, off) in enumerate(parts):
                m = re.search(r'@@(\d+[ab])@@', gp)
                if m: cur = m[1]; smap['first'][cur] = f'{r}.{n}'
                gp = re.sub(r'\s*@@\d+[ab]@@\s*', ' ', gp).strip()
                if not gp:   # a mark alone at the end of a segment
                    continue
                x = am.setdefault(cur, []); x.append((gp, sp, [c for _, c in kh[i]], [c for _, c in pm[i]])); smap['seg'].setdefault(cur, []).append([f'{r}.{n}', *off, [j for j, _ in kh[i]]])
    for k, x in am.items():
        d, ab = int(k[:-1]), k[-1]; o = os.path.join(a.cache, 'shekalim', str(d)); os.makedirs(o, exist_ok=True)
        for name, j in (('sefaria_he', 0), ('steinsaltz_he', 1), ('rashi_he', 2), ('extra_he', 3)):
            json.dump({'ref': f'Shekalim.{k}' if j == 0 else f"{('', 'Steinsaltz', 'Korban_HaEdah', 'Penei_Moshe')[j]}_on_Shekalim.{k}", 'segments': [y[j] for y in x]},
                      open(os.path.join(o, f'{name}_{ab}.json'), 'w'), ensure_ascii=False, indent=1)
        json.dump({'tractate_he': 'שקלים', 'tractate': 'Shekalim', 'slug': 'shekalim', 'daf': d, 'yerushalmi': True}, open(os.path.join(o, 'meta.json'), 'w'), ensure_ascii=False)
    json.dump(smap, open(os.path.join(ROOT, 'site', 'static', 'yeru-shekalim.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
    for k, x in am.items(): print(k, len(x), 'words', [len(y[0].split()) for y in x], 'ק״ה', sum(len(y[2]) for y in x), 'פ״מ', sum(len(y[3]) for y in x))


if __name__ == '__main__':
    main()
