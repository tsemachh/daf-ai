# identify each PDF by its own text: score its word pairs against every amud of every tractate in the source cache
import json,re,sys,glob,os,subprocess,html,pickle
from collections import defaultdict,Counter
from multiprocessing import Pool
SRC='/home/claude/daf-ai-sources'; FIN=str.maketrans("ךםןףץ","כמנפצ")
def norm(w): return re.sub(r"[^א-ת]","",re.sub(r"[֑-ׇ]","",w)).translate(FIN)
def index():
    ix=defaultdict(set); size={}
    for f in glob.glob(SRC+'/*/*/sefaria_he_[ab].json'):
        p=f.split('/'); k=(p[-3],int(p[-2]),f[-6]); 
        try: segs=json.load(open(f))['segments']
        except Exception: continue
        W=[norm(w) for t in segs for w in re.sub(r"<[^>]+>","",t).split()]; W=[w for w in W if w]
        g=set(zip(W,W[1:],W[2:])); size[k]=len(g)
        for x in g: ix[x].add(k)
    return ix,size
def words(pdf):
    x=subprocess.run(['pdftohtml','-xml','-i','-q','-stdout','-zoom','1.5',pdf],capture_output=True,text=True,errors='replace').stdout
    out=[]
    for m in re.finditer(r'<text [^>]*>(.*?)</text>',x,re.S): out+=[norm(w) for w in html.unescape(re.sub(r'<[^>]+>','',m[1]))[::-1].split()]
    return [w for w in out if w]
def one(pdf):
    W=words(pdf); c=Counter()
    for t in set(zip(W,W[1:],W[2:])):
        ks=IX.get(t)
        if ks and len(ks)<=3:
            for k in ks: c[k]+=1
    if not c: return os.path.basename(pdf)[:-4],None,0,0,len(W)
    (k,n),*r=c.most_common(2); return os.path.basename(pdf)[:-4],k,round(n/max(1,SZ[k]),2),round(r[0][1]/max(1,SZ[k]),2) if r else 0,len(W)
if __name__=='__main__':
    IX,SZ=index(); IX=dict(IX); print('amudim indexed',len(SZ))
    ids=sys.argv[2:] or sorted(glob.glob('/tmp/tz/pdf/*.pdf'),key=lambda f:int(os.path.basename(f)[:-4]))
    with Pool(2) as p: R=p.map(one,ids,chunksize=8)
    json.dump(R,open(sys.argv[1],'w')); 
    for r in R[::max(1,len(R)//40)]: print(r)
