"""Photos for v12: crop, clean and sharpen the pictures that arrived on 1 January.
    python3 prep_v12.py <media_dir> <src_dir> <weights.pth> <new_dir> <jaffa_dir> <lama.onnx> [part of 4]
"""
import sys, numpy as np, onnxruntime as ort
from PIL import Image, ImageFilter, ImageDraw
new,jaffa,lama=sys.argv[4:7]; part=int(sys.argv[7]) if len(sys.argv)>7 else None
sys.argv=sys.argv[:4]
import prep_v8 as v8
M,S=sys.argv[1:3]
L=ort.InferenceSession(lama,providers=["CPUExecutionProvider"]); N=[i.name for i in L.get_inputs()]
def erase(im,box):      # fills a box from what is around it
    x0,y0,x1,y1=box; cx,cy=(x0+x1)//2,(y0+y1)//2; X=max(0,min(im.width-512,cx-256)); Y=max(0,min(im.height-512,cy-256)); a=np.asarray(im.crop((X,Y,X+512,Y+512)),float); m=np.zeros((512,512),bool); m[max(0,y0-Y):y1-Y,max(0,x0-X):x1-X]=1
    o=L.run(None,dict(zip(N,[(a.transpose(2,0,1)[None]/255).astype("f"),m[None,None].astype("f")])))[0][0]; o=(o*255 if o.max()<=1.5 else o).transpose(1,2,0).clip(0,255)
    k=np.asarray(Image.fromarray((m*255).astype("u1")).filter(ImageFilter.GaussianBlur(3)),float)[...,None]/255; k=np.maximum(k,m[...,None]); im.paste(Image.fromarray((a*(1-k)+o*k).astype("u1")),(X,Y)); return im
ERASE={15:[(500,40,690,225),(670,40,860,175)]}            # projected company name
FACES={22:((478,200,574,318),(640,206,730,318),(803,212,890,326),(957,214,1042,326),(480,402,574,530),(642,404,732,528),(803,418,890,530),(957,418,1046,530))}
# name: photo, x, y, width, height (height None = 9:16; wide ones are glided across)
C={"n_pearl":(30,50,0,900,None),"n_m4":(29,30,16,828,820),"n_bowl":(27,400,0,915,915),"n_chili":(26,50,0,1112,839),"n_roses":(28,300,0,703,None),"n_frida":(34,330,0,660,641),
 "n_hats":(31,0,70,824,None),"n_cigar":(23,0,90,736,None),"n_candle":(19,0,20,870,None),"n_band":(15,20,6,1233,859),"n_drums":(12,245,0,895,None),
 "n_wall":(5,100,0,1060,857),"n_lounge":(7,30,0,1100,871),"n_library":(8,70,0,900,None),"n_redtable":(22,232,195,785,None),"n_berries":(25,315,0,900,None),
 "n_ark":(17,212,262,728,None),"n_candles":(6,150,182,498,None),
 "j_arches":("J1",0,0,900,None),"j_red":("J2",140,0,900,None)}
def still(k):
    i,x,y,w,h=C[k]; h=h or round(w*16/9)
    m=Image.open(f"{jaffa}/{i[1]}.jpg" if isinstance(i,str) else f"{new}/{i:02d}.jpg").convert("RGB")
    for b in ERASE.get(i,()): m=erase(m,b)
    if i in FACES:
        q=Image.new("L",m.size,0); d=ImageDraw.Draw(q); [d.rectangle(r,fill=255) for r in FACES[i]]; m.paste(m.filter(ImageFilter.GaussianBlur(9)),(0,0),q.filter(ImageFilter.GaussianBlur(3)))
    m=m.crop((x,y,min(x+w,m.width),min(y+h,m.height))); u=v8.up(m); H=2100; u.resize((round(u.width*H/u.height),H),Image.LANCZOS).save(f"{M}/{k}.jpg",quality=95,subsampling=0); print(k,flush=True)
if __name__=="__main__":
    J=[(still,k) for k in C]
    for n,j in enumerate(J):
        if part is None or n%4==part: j[0](*j[1:])
