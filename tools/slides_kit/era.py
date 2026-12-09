import sys, json, numpy as np, cv2
# usage: era.py in out '[[x0,y0,x1,y1],...]'  replace text pixels in rects by the local mean of non-text pixels (no smear, no brightening)
im=cv2.imread(sys.argv[1]); out=im.copy(); P=45
H,W=im.shape[:2]
for x0,y0,x1,y1 in json.loads(sys.argv[3]):
    X0,Y0,X1,Y1=max(0,x0-P),max(0,y0-P),min(W,x1+P),min(H,y1+P)
    big=im[Y0:Y1,X0:X1].astype(np.float32)
    cl=cv2.morphologyEx(big,cv2.MORPH_CLOSE,np.ones((17,17),np.uint8))
    txt=(cl.mean(2)-big.mean(2))>11
    txt=cv2.dilate(txt.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)
    if len(sys.argv)>4: txt[y0-Y0:y1-Y0,x0-X0:x1-X0]=True
    w=(~txt).astype(np.float32)
    num=cv2.GaussianBlur(big*w[...,None],(0,0),18); den=np.maximum(cv2.GaussianBlur(w,(0,0),18),1e-6)
    bg=num/den[...,None]
    inner=np.zeros_like(txt); inner[y0-Y0:y1-Y0,x0-X0:x1-X0]=True
    if len(sys.argv)>4: txt=txt|inner
    m=txt&inner
    rng=np.random.default_rng(1); bg=bg+rng.normal(0,1.2,bg.shape[:2])[...,None]
    big[m]=bg[m]; out[Y0:Y1,X0:X1]=np.clip(big,0,255).round().astype(np.uint8)
cv2.imwrite(sys.argv[2],out)
