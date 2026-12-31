"""Prepare the special pictures for make_recap_v6.py.   python3 prep_v6.py <scratch_dir with media/, wv/, ig/model/lama.onnx>"""
import sys, os, glob, numpy as np, onnxruntime as ort
from PIL import Image, ImageFilter, ImageChops
D=sys.argv[1]; M=D+"/media/"; W,H=1080,1920; IV=(255,248,240)
S=ort.InferenceSession(D+"/ig/model/lama.onnx",providers=["CPUExecutionProvider"]); N=[i.name for i in S.get_inputs()]
def lama(a,m):   # 512 x 512 picture + mask -> filled picture
    o=S.run(None,dict(zip(N,[(a.transpose(2,0,1)[None]/255).astype("f"),m[None,None].astype("f")])))[0][0]
    o=(o*255 if o.max()<=1.5 else o).transpose(1,2,0).clip(0,255); k=np.asarray(Image.fromarray((m*255).astype("uint8")).filter(ImageFilter.GaussianBlur(2)),float)[...,None]/255; k=np.maximum(k,m[...,None])
    return (a*(1-k)+o*k).astype("uint8")
dil=lambda m,n: np.asarray(Image.fromarray((m*255).astype("uint8")).filter(ImageFilter.MaxFilter(n)))>0
# whole flower arch: the photo at full width, its own sky continued upwards
c=Image.open(M+"chuppah_empty.jpg").convert("RGB"); a=np.asarray(c).copy(); y,x=560,1138; w=a[y:y+512,x:x+512].copy(); m=np.zeros((512,512),bool); m[640-y:705-y,1585-x:1650-x]=1; a[y:y+512,x:x+512]=lama(w,m)
c=Image.fromarray(a).crop((26,6,1650,2062)); h=round(c.height*W/c.width); c=c.resize((W,h),Image.LANCZOS); top=H-h; a=np.asarray(c,float)
row=np.asarray(Image.fromarray(a[2:14].mean(0,keepdims=True).astype("uint8")).resize((12,1),Image.BOX).resize((W,1),Image.BICUBIC),float); r=np.random.default_rng(1); f=np.zeros((H,W,3)); f[:top]=row; f[top:]=a
k=np.linspace(0,1,40)[:,None,None]; f[top:top+40]=row*(1-k)+a[:40]*k; f[:top]+=r.normal(0,1.3,(top,W,1)); Image.fromarray(f.clip(0,255).astype("uint8")).save(M+"arch_full.png")
# sketch on ivory, artwork and Savoy group on black
def card(src,bg,w,cy,out,mul=False):
    p=Image.open(M+src).convert("RGB"); p=p.resize((w,round(p.height*w/p.width)),Image.LANCZOS)
    if mul: p=ImageChops.multiply(p.filter(ImageFilter.UnsharpMask(2,80,2)).point(lambda v:min(255,int(v*1.02))),Image.new("RGB",p.size,bg))
    f=Image.new("RGB",(W,H),bg); f.paste(p,((W-w)//2,cy-p.height//2)); f.save(M+out)
card("pen/03.png",IV,1020,900,"sketch_card.png",True); card("pen/08.png",(0,0,0),1000,1190,"art_card.png"); card("savoy_group.jpg",(0,0,0),W,620,"savoy_card.png")
# Jaffa hall without the client's projected name
p=Image.open(M+"jf_hall.jpg").convert("RGB"); p=p.resize((2000,round(p.height*2000/p.width)),Image.LANCZOS); a=np.asarray(p).copy(); y,x=1760,730; w=a[y:y+512,x:x+512]; q=w.astype(int)
m=(q[...,2]>q[...,0]*.80)&(q[...,1]>70); b=np.zeros_like(m); b[1925-y:2110-y,780-x:1215-x]=1; a[y:y+512,x:x+512]=lama(w.copy(),dil(m&b,11)); Image.fromarray(a).save(M+"jf_hall_clean.png")
# wave clip without the old caption, slowed down
os.makedirs(D+"/wvc",exist_ok=True)
for i,n in enumerate(range(16,43)):
    a=np.asarray(Image.open(f"{D}/wv/{n:03d}.png").convert("RGB")).copy(); y,x=640,104; m=np.zeros((512,512),bool); m[838-y:872-y,270-x:452-x]=1; m[888-y:958-y,192-x:528-x]=1; a[y:y+512,x:x+512]=lama(a[y:y+512,x:x+512].copy(),m); Image.fromarray(a).save(f"{D}/wvc/{i:03d}.png")
