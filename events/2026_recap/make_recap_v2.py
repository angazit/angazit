"""Elki 2026 recap v2 - "one year, all of this" (fast cut + wall of pictures).
    python3 make_recap_v2.py <media_dir> <out.mp4 | -> [--sheet sheet.jpg]
Camera = [cx, cy, zoom]. 100 BPM: 1 beat = 0.6 s; every cut is on a beat or half beat.
To add an event: add a chapter to CH and its pictures to BURST / WALL_A / WALL_B.
"""
import sys, math, os, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
M, OUT = sys.argv[1:3]
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
W, H, FPS, B = 1080, 1920, 30, 0.6
IVORY = (255, 248, 240)
ease = lambda t: 0.5-0.5*math.cos(math.pi*max(0., min(1., t)))
P = {  # every picture used, with its crop
 "arch":("chuppah_empty.jpg",.5,.42,1.06), "archflowers":("chuppah_empty.jpg",.30,.22,1.9), "aerial":("aerial.jpg",.47,.68,1.45), "sea":("aerial.jpg",.45,.42,1.5),
 "pink":("pink.jpg",.5,.35,1.08), "pinkclose":("pink.jpg",.40,.22,1.9), "lilac":("lilac_table.jpg",.5,.55,1.05), "candle":("lilac_table.jpg",.43,.70,1.9),
 "chili":("mx_chili.png",.36,.5,1.05), "bowl":("mx_bowl.png",.5,.5,1.05), "vases":("mx_vases.png",.5,.66,1.1), "row":("mx_row.png",.45,.5,1.05), "lake":("mx_lake.png",.55,.6,1.05), "mxtable":("mx_table.png",.38,.5,1.05),
 "ny1":("ny1.jpg",.40,.72,1.25), "ny2":("ny2.jpg",.44,.52,1.04), "ny3":("ny3.jpg",.30,.80,1.12), "nyfloor":("ny2.jpg",.35,.95,1.75),
 "star":("d_star.png",.5,.62,1.05), "bmtable":("d_table.png",.5,.5,1.03), "bmcandles":("d_table.png",.62,.42,1.8),
 "orchid":("jaffa2.jpg",.60,.42,1.18), "orchidclose":("jaffa2.jpg",.62,.27,2.3), "checker":("jaffa1.jpg",.5,.68,1.35), "candelabra":("jaffa1.jpg",.50,.50,2.4), "blue":("jaffa3.jpg",.5,.22,1.12), "singer":("jaffa3.jpg",.493,.765,3.1),
 "violin":("violin.png",.48,.38,1.05), "menorah":("menorah.png",.45,.45,1.05), "noahtable":("noah/030.png",.5,.5,1.0), "wave":("noah/030.png",.36,.36,2.0),
 "portrait":("elki.jpg",.49,.45,1.0), "chuppahflowers":("elki.jpg",.13,.40,2.1),
}
BURST = ["arch","chili","blue","pinkclose","star","orchidclose","violin","ny2","candle","wave"]      # half a beat each
CH = [ # (label, [(picture, beats, end-zoom factor)])
 ("Beach Wedding",   [("aerial",1.5,1.08),("arch",1.5,1.07),("archflowers",1,1.05)]),
 ("Mexican Birthday",[("DUO:chili:bowl",1.5,1),("vases",1.5,1.07),("DUO:row:lake",1,1)]),
 ("New York",        [("ny2",1.5,1.07),("ny3",1.5,1.06),("nyfloor",1,1.05)]),
 ("Lilac Wedding",   [("pink",1.5,1.07),("lilac",1.5,1.08),("candle",1,1.05)]),
 ("Bar Mitzvah",     [("star",2,1.10),("bmtable",2,1.08)]),
 ("Noah\u2019s Ark", [("violin",1,1.05),("menorah",1,1.05),("CLIP",2,1)]),
 ("The Jaffa",       [("orchid",1.5,1.07),("candelabra",1,1.05),("checker",1.5,.92)]),
]
PAUSE = 6
WALL_A = ["pink","ny2","archflowers","checker",  "row","wave","orchid","lilac",  "blue","candle","star","chili",  "arch","bmtable","violin","ny3"]; FA = 5     # 4 x 4, opens out of the last burst picture
SWAP_A = [(2,"vases"),(12,"menorah"),(7,"singer"),(0,"candelabra"),(10,"aerial"),(9,"nyfloor"),(3,"pinkclose"),(14,"bowl")]
WALL_B = ["aerial","chili","candelabra","pink","violin",  "ny2","lilac","orchidclose","bmtable","arch",  "wave","vases","portrait","blue","ny3",
          "star","archflowers","row","checker","pinkclose",  "orchid","menorah","candle","nyfloor","bowl"]; FB0, FB1 = 13, 12      # 5 x 5, blue ceiling -> portrait
SWAP_B = [(0,"chuppahflowers"),(19,"singer"),(6,"noahtable"),(24,"ny1"),(4,"bmcandles"),(20,"sea"),(15,"mxtable"),(2,"lake")]
OPENW, ENDW, PORT, LOGO = 5, 5.5, 3.5, 4

@lru_cache(None)
def load(n): return Image.open(f"{M}/{n}").convert("RGB")
def fit(im,cx,cy,z,w=W,h=H):
    iw,ih=im.size; z=max(z,1)
    if iw/ih>w/h: bh=ih/z; bw=bh*w/h
    else: bw=iw/z; bh=bw*h/w
    x=min(max(cx*iw-bw/2,0),iw-bw); y=min(max(cy*ih-bh/2,0),ih-bh)
    return im.resize((w,h),Image.LANCZOS,box=(x,y,x+bw,y+bh),reducing_gap=3.)
def pic(k,mul=1.,w=W,h=H): n,cx,cy,z=P[k]; return fit(load(n),cx,cy,z*mul,w,h)
CLIP=sorted(os.listdir(f"{M}/noah"))
def shot(k,zf,t,d):
    e=ease(t/d) if d>1.5 else t/d
    if k=="CLIP": return load("noah/"+CLIP[min(int(t*FPS),len(CLIP)-1)]).resize((W,H),Image.LANCZOS)
    if k.startswith("DUO"):
        f=Image.new("RGB",(W,H))
        for j,q in enumerate(k.split(":")[1:]): f.paste(fit(load(P[q][0]),.5+(.05 if j else -.05)*(2*e-1),.5,1.06,W,960),(0,960*j))
        return f
    a,b=(1/zf,1) if zf<1 else (1,zf)
    return pic(k,a+(b-a)*e)
# --- wall: tiles at half size, 9:16, thin black gutters
TW,TH,G=540,960,14
@lru_cache(None)
def tile(k): return pic(k,1.,TW,TH)
@lru_cache(12)
def wall(which,state):
    names=list(WALL_A if which=="A" else WALL_B); n=int(len(names)**.5)
    for i,k in (SWAP_A if which=="A" else SWAP_B)[:state]: names[i]=k
    f=Image.new("RGB",(n*TW+(n+1)*G,n*TH+(n+1)*G))
    for i,k in enumerate(names): f.paste(tile(k),(G+i%n*(TW+G),G+i//n*(TH+G)))
    return f
def tbox(which,i): n=4 if which=="A" else 5; x=G+i%n*(TW+G); y=G+i//n*(TH+G); return (x,y,TW)
def full(which,z=1.):
    n=4 if which=="A" else 5; ww=n*TW+(n+1)*G; hh=n*TH+(n+1)*G; w=ww/z; w=min(w,hh*W/H); h=w*H/W; return ((ww-w)/2,(hh-h)/2,w)
def view(a,b,e):
    if abs(a[2]-b[2])<1: return tuple(a[k]+(b[k]-a[k])*e for k in range(3))
    w=a[2]*(b[2]/a[2])**e; q=(w-a[2])/(b[2]-a[2]); return (a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q,w)
def draw(which,state,v,focus):
    f=wall(which,state).resize((W,H),Image.LANCZOS if v[2]>1080 else Image.BICUBIC,box=(v[0],v[1],v[0]+v[2],v[1]+v[2]*H/W),reducing_gap=3.)
    s=W/v[2]
    if s>1.0:    # close to one tile: lay the full-resolution picture over it
        k,i=focus; x,y,_=tbox(which,i); f.paste(pic(k).resize((round(TW*s),round(TH*s)),Image.LANCZOS),(round((x-v[0])*s),round((y-v[1])*s)))
    return f
# --- timeline
t0=len(BURST)*B/2; t1=t0+OPENW*B; SH=[]; LAB=[]; t=t1
for name,sh in CH:
    a=t
    for k,b,z in sh: SH.append((t,b*B,k,z)); t+=b*B
    LAB.append((a,t,name))
tp=t; tw=tp+PAUSE*B; tq=tw+ENDW*B; tl=tq+PORT*B; total=tl+LOGO*B
_l=Image.open(f"{ROOT}/brand/logo_square.png").convert("L"); bg=_l.getpixel((5,5))
LG=_l.point(lambda v:0 if v<=bg+6 else min(255,int((v-bg)*255/(255-bg)))).convert("RGB")
def logo(t):
    s=int(1080*(.95+.05*ease(t/(LOGO*B)))); f=Image.new("RGB",(W,H)); f.paste(LG.resize((s,s),Image.LANCZOS),((W-s)//2,(H-s)//2)); return f
def blue(t): e=ease(t/(PAUSE*B)); return fit(load("jaffa3.jpg"),.5,.06+.16*e,1.40-.28*e)
def base(t):
    if t<t0: i=int(t/(B/2)+1e-6); return pic(BURST[i],1.0+.05*(t-i*B/2)/(B/2) if i<len(BURST)-1 else 1.0)
    if t<t1:
        l=t-t0; e=ease(l/(1.6*B)); st=max(0,min(8,int((l-1.6*B)/(B/2.5))+1)) if l>1.6*B else 0
        return draw("A",st,view(tbox("A",FA),full("A",1+.05*(1-l/(OPENW*B))),e),(BURST[-1],FA))
    if t<tp:
        s=[x for x in SH if x[0]<=t+1e-6][-1]; return shot(s[2],s[3],t-s[0],s[1])
    if t<tw:
        l=t-tp; f=blue(l)
        if l<.6: s=SH[-1]; f=Image.blend(shot(s[2],s[3],s[1],s[1]),f,ease(l/.6))
        return f
    if t<tq:
        l=t-tw; d=ENDW*B; out=1.5*B; inn=1.5*B; st=max(0,min(8,int((l-out)/(B/3))+1)) if l>out else 0; fv=full("B")
        if l<d-inn: return draw("B",st,view(tbox("B",FB0),fv,ease(l/out)),("blue",FB0))
        return draw("B",st,view(fv,tbox("B",FB1),ease((l-d+inn)/inn)),("portrait",FB1))
    if t<tl: return pic("portrait",1+.05*ease((t-tq)/(PORT*B)))
    l=t-tl; f=logo(l); return f if l>=.7 else Image.blend(pic("portrait",1.05),f,ease(l/.7))
F=lambda n,s:ImageFont.truetype(f"{ROOT}/brand/fonts/{n}.ttf",s)
@lru_cache(None)
def layer(kind,txt):
    L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); c=IVORY+(255,)
    if kind=="title":
        f=F("Cormorant",330); d.text((W/2,960),"2026",font=f,fill=c,anchor="ms",stroke_width=3,stroke_fill=c); d.text((W/2,1130),txt,font=F("Pinyon",140),fill=c,anchor="ms",stroke_width=2,stroke_fill=c); yc,pk,r=990,165,420
    else:
        s=190
        while d.textlength(txt,font=F("Pinyon",s))>920: s-=4
        d.text((W/2,1400),txt,font=F("Pinyon",s),fill=c,anchor="ms",stroke_width=2,stroke_fill=c); yc,pk,r=1360,115,190
    a=L.split()[3]; band=Image.new("L",(1,H)); band.putdata([int(pk*math.exp(-((k-yc)/r)**2)) for k in range(H)]); band=band.resize((W,H))
    sh=Image.new("RGBA",(W,H),(12,8,6,0)); sh.putalpha(ImageChops.lighter(band,a.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.75)))); return Image.alpha_composite(sh,L)
TX=[(t0+1.0*B,t1,("title","one year, all of this"),.35)]+[(a,b,("lab",n),.15) for a,b,n in LAB]
def frame(t):
    f=base(t)
    for a,b,arg,fd in TX:
        if a<=t<b:
            k=min(ease((t-a+1/FPS)/fd),1-ease((t-(b-.15))/.15)); l=layer(*arg).copy(); l.putalpha(l.split()[3].point(lambda v:int(v*k))); f=Image.alpha_composite(f.convert("RGBA"),l).convert("RGB")
    return f
def work(k): return frame(k/FPS).tobytes()
def thumb(x):
    m=frame(x).resize((216,384)); ImageDraw.Draw(m).text((5,4),f"{x:.1f}s",fill="yellow",stroke_width=2,stroke_fill="black"); return m
if __name__=="__main__":
    from multiprocessing import Pool
    print(f"total {total:.1f}s, {len(BURST)+len(SH)+4} shots, {len(CH)} chapters; wall {t0:.1f}, chapters {t1:.1f}, pause {tp:.1f}, wall {tw:.1f}, portrait {tq:.1f}, logo {tl:.1f}")
    with Pool(4) as p:
        if "--sheet" in sys.argv:
            ts=[i*B/2+.1 for i in range(len(BURST))]+[t0+x for x in(.25,.5,.8,1.4,2.7)]+[a+d*.5 for a,d,_,_ in SH]+[tp+.3,tp+1.5,tw-.1]+[tw+x for x in(.3,.6,1.2,2.2,2.7,3.0)]+[tq+1,total-1]
            th=p.map(thumb,ts); R=-(-len(th)//11); sh=Image.new("RGB",(11*220,R*388),"white")
            for k,m in enumerate(th): sh.paste(m,(k%11*220,k//11*388))
            sh.save(sys.argv[sys.argv.index("--sheet")+1],quality=90)
        if OUT!="-":
            ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","fast","-crf","17","-vf","scale=out_color_matrix=bt709","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
            for b in p.imap(work,range(round(total*FPS)),chunksize=6): ff.stdin.write(b)
            ff.stdin.close(); assert ff.wait()==0; print("done")
