import glob,cv2,numpy as np
from fontTools.ttLib import TTFont
from fontTools.merge import Merger
from PIL import Image,ImageDraw,ImageFont
from bidi.algorithm import get_display
import os
def font(fam,w,size):
    if fam=='open-sans':
        f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf',size)
        try: f.set_variation_by_axes([w,100] if f.get_variation_axes()[0]["maximum"]>=700 else [100,w])
        except Exception: pass
        return f
    p=f'/tmp/slide-fonts/{fam}-{w}.ttf'
    if not os.path.exists(p):
        t=TTFont(glob.glob(f'/tmp/slide-fonts/fontsource-{fam}*/package/files/*hebrew-{w}-normal.woff2')[0]); t.flavor=None; t.save(p)
    return ImageFont.truetype(p,size)
def erase(im,box,r=5):
    a=np.array(im.convert('RGB')); x0,y0,x1,y1=box; g=cv2.cvtColor(a[y0:y1,x0:x1],cv2.COLOR_RGB2GRAY).astype(int)
    bg=cv2.medianBlur(g.astype('uint8'),51).astype(int); m=((bg-g)>14).astype('uint8')*255
    m=cv2.dilate(m,np.ones((5,5),'uint8')); full=np.zeros(a.shape[:2],'uint8'); full[y0:y1,x0:x1]=m
    return Image.fromarray(cv2.inpaint(a,full,r,cv2.INPAINT_TELEA))
def text(im,s,x,y,f,fill,anchor='ms'):
    ImageDraw.Draw(im).text((x,y),s,direction='rtl',font=f,fill=fill,anchor=anchor)
