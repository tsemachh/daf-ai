#!/usr/bin/env python3
"""slide_swap.py <slug> <daf> <old webp name prefix, e.g. sl-eruvin-19-06> <fixed.png> — put a corrected slide in place of one, under a new hashed name"""
import glob, hashlib, io, os, sys
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); slug, daf, pre, png = sys.argv[1:5]
old = glob.glob(f'{R}/site/static/{pre}-*.webp'); assert len(old) == 1, old
b = io.BytesIO(); Image.open(png).convert('RGB').save(b, 'WEBP', quality=80, method=6)
new = f'{pre}-{hashlib.sha1(b.getvalue()).hexdigest()[:6]}.webp'; f = f'{R}/data/{slug}/{daf}.json'; s = open(f, encoding='utf8').read(); o = os.path.basename(old[0])
assert s.count(o) >= 1; open(f, 'w', encoding='utf8').write(s.replace(o, new)); os.remove(old[0]); open(f'{R}/site/static/{new}', 'wb').write(b.getvalue()); print(o, '->', new)
