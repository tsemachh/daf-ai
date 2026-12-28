#!/usr/bin/env python3
"""pub.py <slug> <daf>… : publish reviewed decks from <deck>/review.txt (map/slides/drop/hold/replace lines)."""
import re,sys,os,glob,subprocess
slug=sys.argv[1]
for n in sys.argv[2:]:
    w=f'/home/claude/sl/{slug}{n}'; t=open(w+'/review.txt').read()
    g=lambda k:(re.search(rf'^[-*\s`]*{k}:?`?:?\s*(.*)$',t,re.M) or [None,''])[1].strip().strip('`')
    mp=' '.join(re.findall(r'(?:intro|end|s\d+):\d+(?:-\d+)?(?:,\d+(?:-\d+)?)*',g('map')))
    N=len(glob.glob(w+'/s-*.png')); cov=[]
    for p in mp.split():
        for r in p.split(':')[1].split(','):
            a,_,b=r.partition('-'); cov+=range(int(a),int(b or a)+1)
    drop=set(re.findall(r'\b\d+\b',g('drop'))) if 'none' not in g('drop').lower() else set()
    if 'none' not in g('hold').lower() and g('hold'): print('HOLD',n,g('hold')); continue
    if sorted(set(cov)|{int(x) for x in drop})!=list(range(1,N+1)) or len(cov)!=len(set(cov)): print('MAP?',n,mp,N); continue
    rep=[f'{a}={b}' for a,b in re.findall(r'(\d+)\s*=\s*`?(/home/claude/sl/\S+?\.png)',t)]
    rep=list(dict.fromkeys(rep)); miss=[x for x in rep if not os.path.exists(x.split('=')[1])]
    if miss: print('MISSING',n,miss); continue
    c=['python3','tools/slides_publish.py',slug,n,w+'/deck.pdf',mp]+(['--drop',','.join(sorted(drop))] if drop else [])+(['--replace',','.join(rep)] if rep else [])
    r=subprocess.run(c,cwd='/home/claude/daf-ai',capture_output=True,text=True); print(n,N,'drop',drop,'rep',len(rep),(r.stdout+r.stderr).strip()[-120:])
    if 'none' not in g('ask').lower(): print('  ASK',g('ask'))
