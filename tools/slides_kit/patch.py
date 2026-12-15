# usage: patch.py in.png out.png '<json list of {rect:[x0,y0,x1,y1], text, size, weight, align:center|right|left, x, y(top), color?, mask?:true}>'
import sys, json, numpy as np, asyncio, base64, io, os
from PIL import Image
from playwright.sync_api import sync_playwright
src, out, spec = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
import tempfile; _T = tempfile.mkdtemp()
im = Image.open(src).convert('RGB'); W, H = im.size; a = np.array(im).astype(int)
for p in spec:
    x0, y0, x1, y1 = p['rect']
    reg = a[y0:y1, x0:x1]
    lum = reg.mean(axis=2); sat = reg.max(axis=2) - reg.min(axis=2)
    bgmask = lum > 200
    bg = np.median(reg[bgmask], axis=0) if bgmask.sum() else np.array([240, 235, 222])
    p['bg'] = [int(v) for v in bg]
    if p.get('mask'):
        m = (lum < 150) & (sat < 45)
        # grow the mask by 1px to catch anti-aliasing
        g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        g2 = g.copy(); g2[1:] |= g[:-1]; g2[:-1] |= g[1:]; g2[:, 1:] |= g[:, :-1]; g2[:, :-1] |= g[:, 1:]
        reg[g2] = bg
    else:
        reg[:] = bg
Image.fromarray(a.astype('uint8')).save(_T+'/p.png')
b64 = base64.b64encode(open(_T+'/p.png', 'rb').read()).decode()
_R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')   # run from the repo, or a copy elsewhere
if not os.path.exists(os.path.join(_R, 'site', 'fonts')): _R = '/home/claude/daf-ai'
font = 'file://' + os.path.join(_R, 'site', 'fonts', 'assistant-hebrew.woff2')
divs = ''
for p in spec:
    if not p.get('text'): continue
    st = f"position:absolute;top:{p['y']}px;font:{p.get('weight',700)} {p['size']}px/1 A,sans-serif;color:{p.get('color','#222')};white-space:nowrap;direction:rtl;"
    al = p.get('align', 'center')
    if al == 'center': st += f"left:{p['x']}px;transform:translateX(-50%);"
    elif al == 'right': st += f"right:{W-p['x']}px;"
    else: st += f"left:{p['x']}px;"
    divs += f'<div style="{st}">{p["text"]}</div>'
html = f"<html><head><meta charset=utf-8><style>@font-face{{font-family:A;src:url({font});font-weight:100 900}}body{{margin:0;width:{W}px;height:{H}px;position:relative;background:url(data:image/png;base64,{b64})}}</style></head><body>{divs}</body></html>"
open(_T+'/p.html', 'w', encoding='utf8').write(html)
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': W, 'height': H}); pg.goto('file://'+_T+'/p.html'); pg.evaluate("document.fonts.load('700 30px A','אב')"); pg.wait_for_timeout(900)
    pg.screenshot(path=out); b.close()
print(out, [p['bg'] for p in spec])
