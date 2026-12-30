"""Elki 2026 recap - "A year in colour".
    python3 make_recap.py <media_dir> <out.mp4> [--sheet sheet.jpg] [--still t out.png]
Six colour strips open the film; each colour then widens to a full frame; the strips return at the end.
Camera = [cx, cy, zoom] (0-1 of the photo; zoom 1 = largest 9:16 window). All cuts sit on a 100 BPM grid.
"""
import sys, math, os, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
M, OUT = sys.argv[1:3]
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
W, H, FPS, BEAT = 1080, 1920, 30, 0.6
IVORY, GOLD = (255, 248, 240), (232, 215, 174)
ease = lambda t: 0.5 - 0.5 * math.cos(math.pi * max(0., min(1., t)))

# src, beats, from, to, transition, (script, caps) ; "strip" = the new colour widens in from the right
S = [
 ("chuppah_empty.jpg", 4, (.5,.42,1.10), (.5,.46,1.02), "open",  ("Ivory", "A WEDDING BY THE SEA")),
 ("aerial.jpg",        3, (.46,.50,1.35),(.47,.70,1.50),"cut",   None),
 ("pink.jpg",          3, (.50,.30,1.16),(.50,.42,1.04),"strip", ("Rose", "A TABLE BY CANDLELIGHT")),
 ("lilac_table.jpg",   3, (.50,.60,1.02),(.50,.52,1.14),"cut",   None),
 ("mx_duo",            3, None, None,                   "strip", ("Chilli", "A MEXICAN BIRTHDAY")),
 ("mx_vases.png",      2, (.50,.66,1.16),(.50,.66,1.06),"cut",   None),
 ("jaffa2.jpg",        4, (.55,.62,1.12),(.60,.34,1.25),"strip", ("Orchid", "THE JAFFA, TEL AVIV")),
 ("ny2.jpg",           3, (.42,.50,1.02),(.50,.52,1.10),"strip", ("Amber", "AN EVENING IN NEW YORK")),
 ("ny3.jpg",           2, (.30,.80,1.10),(.33,.80,1.16),"cut",   None),
 ("d_star.png",        3, (.50,.60,1.02),(.48,.66,1.16),"cut",   ("", "A BAR MITZVAH")),
 ("jaffa1.jpg",        3, (.50,.72,1.40),(.50,.60,1.22),"cut",   None),
 ("jaffa3.jpg",        4, (.50,.10,1.35),(.50,.30,1.10),"dissolve",("Blue", "THE JAFFA, TEL AVIV")),
 ("violin.png",        2, (.50,.40,1.03),(.45,.36,1.14),"cut",   None),
 ("noah_clip",         4, None, None,                   "cut",   ("", "NOAH\u2019S ARK, AFTER CHAGALL")),
 ("elki.jpg",          5, (.49,.45,1.00),(.49,.45,1.06),"finale",None),
]
# strip: src, camera, focus x of the slice in the 1080 frame
STRIPS = [("chuppah_empty.jpg",(.5,.42,1.10),225),("pink.jpg",(.5,.30,1.16),500),("mx_duo",None,430),
          ("jaffa2.jpg",(.62,.34,1.25),560),("ny2.jpg",(.42,.5,1.02),420),("jaffa3.jpg",(.5,.30,1.10),540)]
OPEN, FIN, LOGO = 7, 4, 5     # beats

@lru_cache(None)
def load(n): return Image.open(f"{M}/{n}").convert("RGB")
def fit(im, cx, cy, z, w=W, h=H):
    iw, ih = im.size
    if iw/ih > w/h: bh = ih/z; bw = bh*w/h
    else: bw = iw/z; bh = bw*h/w
    x = min(max(cx*iw-bw/2,0),iw-bw); y = min(max(cy*ih-bh/2,0),ih-bh)
    return im.resize((w,h), Image.LANCZOS, box=(x,y,x+bw,y+bh), reducing_gap=3.0)
def duo(e):   # two landscape photos stacked, drifting in opposite directions
    f = Image.new("RGB",(W,H))
    f.paste(fit(load("mx_chili.png"), .42+.10*e,.5,1.06,W,960),(0,0)); f.paste(fit(load("mx_bowl.png"), .50-.06*e,.5,1.06,W,960),(0,960))
    return f
CLIP = sorted(os.listdir(f"{M}/noah"))
def shot(i, t, dur):
    n,_,a,b,_,_ = S[i]; e = ease(t/dur)
    if n == "mx_duo": return duo(e)
    if n == "noah_clip": return load("noah/"+CLIP[min(int(max(t,0)*FPS),len(CLIP)-1)]).resize((W,H),Image.LANCZOS)
    return fit(load(n), *[a[k]+(b[k]-a[k])*e for k in range(3)])
def sl(im, focus, w):     # w-wide slice of a full frame, centred on focus
    w = int(round(w)); x = int(round(min(max(focus-w/2,0),W-w))); return im.crop((x,0,x+w,H))
def strips(widths, frames, foc):
    f = Image.new("RGB",(W,H)); x = 0.; tot = sum(widths)
    for w,im,c in zip(widths,frames,foc):
        x0,x1 = round(x*W/tot),round((x+w)*W/tot); x += w
        if x1>x0: f.paste(sl(im,c,x1-x0),(x0,0))
    return f
@lru_cache(None)
def strip_src(k, tall=2160):  # taller than the frame so a strip can glide vertically
    n,cam,_ = STRIPS[k]; im = duo(0) if n=="mx_duo" else fit(load(n),*cam)
    return im.resize((int(W*tall/H),tall),Image.LANCZOS)
def strip_frame(k, g):        # g 1 = displaced, 0 = settled exactly on the shot's first frame
    n,cam,_ = STRIPS[k]; base = strip_src(k); s = 1+.11*g
    bw,bh = base.width/ (2160/H) * (2160/H)/s, base.height/s
    y = (base.height-bh)*(1 if k%2 else 0); x=(base.width-bw)/2
    return base.resize((W,H),Image.LANCZOS,box=(x,y,x+bw,y+bh))
foc = [s[2] for s in STRIPS]

starts=[]; t=OPEN*BEAT
for i,s in enumerate(S):
    if s[4]=="finale": fin=t; t+=FIN*BEAT
    starts.append(t); t+=s[1]*BEAT
logo0=t; total=t+LOGO*BEAT
_l=Image.open(f"{ROOT}/brand/logo_square.png").convert("L"); bg=_l.getpixel((5,5))
LG=_l.point(lambda v:0 if v<=bg+6 else min(255,int((v-bg)*255/(255-bg)))).convert("RGB")
def logo(t):
    z=.95+.05*ease(t/(LOGO*BEAT)); s=int(1080*z); f=Image.new("RGB",(W,H)); f.paste(LG.resize((s,s),Image.LANCZOS),((W-s)//2,(H-s)//2)); return f

def base(tt):
    if tt<starts[0]:
        g=1-ease(tt/((OPEN-1)*BEAT)); o=ease((tt-(OPEN-1)*BEAT)/BEAT)
        fr=[strip_frame(k,g) for k in range(6)]
        if o>0: fr[0]=shot(0,0,1)
        return strips([180+900*o]+[180*(1-o)]*5, fr, foc)
    if tt>=logo0:
        a=(tt-logo0)/.8; lf=logo(tt-logo0)
        return lf if a>=1 else Image.blend(shot(len(S)-1,9,9),lf,ease(a))
    if fin<=tt<starts[-1]:
        lt=tt-fin; last=len(S)-2
        c=ease(lt/(1.5*BEAT)); fr=[strip_frame(k,0.6*ease(lt/(FIN*BEAT))) for k in range(6)]
        o=ease((lt-(FIN-1)*BEAT)/BEAT)
        # strips slide in from the left while the last picture folds away to the right, then the centre opens
        w=[180*c]*3+[1080*o]+[180*c]*3
        fr2=fr[:3]+[shot(len(S)-1,0,1)]+fr[3:]; f2=foc[:3]+[530]+foc[3:]
        side=1-o; w=[180*c*side]*3+[1080*o]+[180*c*side]*3
        if c<1: w.append(1080*(1-c)); fr2.append(shot(last,S[last][1]*BEAT,S[last][1]*BEAT)); f2.append(540)
        return strips(w,fr2,f2)
    i=max(k for k in range(len(S)) if starts[k]<=tt); lt=tt-starts[i]; d=S[i][1]*BEAT; f=shot(i,lt,d); tr=S[i][4]
    xd=.5 if tr=="strip" else .7
    if tr in("strip","dissolve") and lt<xd:
        pd=S[i-1][1]*BEAT; p=shot(i-1,pd,pd); e=ease(lt/xd)
        if tr=="dissolve": return Image.blend(p,f,e)
        w=max(1,round(W*e)); p.paste(sl(f,540,w),(W-w,0)); return p
    return f

F=lambda n,s:ImageFont.truetype(f"{ROOT}/brand/fonts/{n}.ttf",s)
@lru_cache(None)
def layer(script,caps,y,ss,cs,big=""):
    L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); m=Image.new("L",(W,H),0)
    def caps_line(txt,y,size,col,sp):
        f=F("Cormorant",size); 
        try: f.set_variation_by_axes([700])
        except Exception: pass
        w=sum(d.textlength(c,font=f) for c in txt)+sp*(len(txt)-1); x=(W-w)/2
        for c in txt: d.text((x,y),c,font=f,fill=col+(255,),anchor="ls",stroke_width=0 if big else 1,stroke_fill=col+(255,)); x+=d.textlength(c,font=f)+sp
    if big: caps_line(big,y,290,IVORY,10)
    if script: d.text((W/2,y+(150 if big else 0)),script,font=F("Pinyon",ss),fill=IVORY+(255,),anchor="ms",stroke_width=2,stroke_fill=IVORY+(255,))
    if caps: caps_line(caps,y+(118 if script else 0),cs,IVORY,8)
    a=L.split()[3]; sh=Image.new("RGBA",(W,H),(12,8,6,0))
    wide=a.filter(ImageFilter.GaussianBlur(60)).point(lambda v:min(255,int(v*1.9))); tight=a.filter(ImageFilter.GaussianBlur(9)).point(lambda v:int(v*.75))
    from PIL import ImageChops
    yc=y+20; band=Image.new("L",(1,H)); r=430 if big else 330; pk=120 if big else (105 if script else 85)
    band.putdata([int(pk*math.exp(-((k-yc)/(r*.55))**2)) for k in range(H)]); band=band.resize((W,H))
    sh.putalpha(ImageChops.lighter(ImageChops.lighter(wide.point(lambda v:int(v*.62)),tight),band)); return Image.alpha_composite(sh,L)
T=[(0.0,(OPEN-1.2)*BEAT,("a year in colour","",860,165,0,"2026"))]
for i,s in enumerate(S):
    if s[5]: T.append((starts[i]+(.35 if s[4]!="cut" else .1),starts[i]+s[1]*BEAT-.05,(s[5][0],s[5][1],1330,215,46)))
def frame(tt):
    f=base(tt)
    for a,b,arg in T:
        if a<=tt<b:
            k=1 if a==0 and tt<.4 else ease((tt-a)/.4)   # title is already there on frame 1 (cover + hook)
            k=min(k,1-ease((tt-(b-.3))/.3))
            if k>0:
                l=layer(*arg); l2=l.copy(); l2.putalpha(l.split()[3].point(lambda v:int(v*k))); f=Image.alpha_composite(f.convert("RGBA"),l2).convert("RGB")
    return f
def sheet(path,times,cols=9):
    th=[]
    for x in times:
        m=frame(x).resize((216,384)); ImageDraw.Draw(m).text((5,4),f"{x:.1f}s",fill="yellow",stroke_width=2,stroke_fill="black"); th.append(m)
    R=-(-len(th)//cols); sh=Image.new("RGB",(cols*220,R*388),"white")
    for k,m in enumerate(th): sh.paste(m,(k%cols*220,k//cols*388))
    sh.save(path,quality=90)
if __name__=="__main__":
    if "--still" in sys.argv: j=sys.argv.index("--still"); frame(float(sys.argv[j+1])).save(sys.argv[j+2]); sys.exit()
    if "--sheet" in sys.argv:
        ts=[0,1.5,3.8,4.0]
        for i,s in enumerate(S):
            if s[4]in("strip","dissolve"): ts.append(starts[i]+.22)
            if s[4]=="finale": ts+=[fin+.3,fin+1.2,fin+2.1]
            ts.append(starts[i]+s[1]*BEAT*.5)
            if s[1]>=4: ts.append(starts[i]+s[1]*BEAT*.95)
        sheet(sys.argv[sys.argv.index("--sheet")+1],sorted(ts)+[logo0+.4,total-.5])
        print(total,[(round(a,2),s[0]) for a,s in zip(starts,S)],"fin",fin,"logo",logo0)
        if OUT=="-": sys.exit()
    from multiprocessing import Pool
    ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","slow","-crf","17","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
    global_b=lambda k:None
    def work(k): return frame(k/FPS).tobytes()
    with Pool(4) as p:
        for b in p.imap(work,range(round(total*FPS)),chunksize=6): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print("done",total)
