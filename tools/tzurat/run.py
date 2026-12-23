# align + publish every identified amud of a published daf that has no printed page yet
import json,sys,os,subprocess,re,collections
from multiprocessing import Pool
R=json.load(open(sys.argv[1])); only=set(sys.argv[2].split(',')) if len(sys.argv)>2 else None
ROOT='/home/claude/daf-ai'; os.makedirs('/tmp/tz/out',exist_ok=True)
best={}
for i,k,s,s2,n in R:
    if not k: continue
    k=tuple(k)
    if k not in best or s>best[k][1]: best[k]=(i,s,s2)
def job(a):
    (sl,d,am),(i,s,s2)=a; o=f'/tmp/tz/out/{sl}-{d}{am}'
    r=subprocess.run(['python3','tools/tzurat/align_pdf.py',sl,str(d),am,f'/tmp/tz/pdf/{i}.pdf',o],cwd=ROOT,capture_output=True,text=True)
    m=re.search(r'pdf words (\d+), source words (\d+), matched (\d+)',r.stderr); 
    return sl,d,am,i,s,s2,[int(x) for x in m.groups()] if m else None,'' if r.returncode==0 else r.stderr[-200:]
J=[]
for k,v in best.items():
    f=f'{ROOT}/data/{k[0]}/{k[1]}.json'
    if not os.path.exists(f) or (only and k[0] not in only): continue
    if k[2] in (json.load(open(f)).get('tzurat') or {}): continue
    J.append((k,v))
J.sort(); print('jobs',len(J))
with Pool(2) as p: A=p.map(job,J,chunksize=4)
low=[]; ok=0
for sl,d,am,i,s,s2,m,e in A:      # publish.py edits the daf's JSON, so one at a time
    q=m[2]/m[1] if m and m[1] else 0
    if e or q<.8: low.append((sl,d,am,i,s,s2,m,round(q,2),e[-90:]))
    if e or q<.6: continue
    r=subprocess.run(['python3','tools/tzurat/publish.py',sl,str(d),am,f'/tmp/tz/out/{sl}-{d}{am}.png',f'/tmp/tz/out/{sl}-{d}{am}.json'],cwd=ROOT,capture_output=True,text=True)
    if r.returncode: low.append((sl,d,am,'PUBLISH',r.stderr[-200:]))
    else: ok+=1
print('published',ok); print('check:'); [print(' ',x) for x in low]
