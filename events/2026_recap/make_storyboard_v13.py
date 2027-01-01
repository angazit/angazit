"""Printable storyboard (PDF, A4 landscape) of the v13 recap: one row per event, every picture numbered.
Times come from make_recap_v13.py.   python3 make_storyboard_v13.py <media_dir> <video> <out.pdf> [page_prefix]"""
import sys, os, io, subprocess
from PIL import Image, ImageDraw, ImageFont
MD,V,OUT=sys.argv[1:4]; PRE=sys.argv[4] if len(sys.argv)>4 else None
sys.argv=["x",MD,"-"]; import make_recap_v13 as R
ROOT=R.ROOT; W,H=2339,1654; BG=(255,248,240); INK=(28,24,20); GOLD=(150,116,55)
F=lambda n,s:ImageFont.truetype(f"{ROOT}/brand/fonts/{n}.ttf",s)
CAP=[ # one line of captions per event, in the order of CH
 ["Empty seats from above","Guests seated at sunset","Whole flower arch","Flowers with pearls"],
 ["Room plan from above","The star table, whole","Long table (moved here)","Party artwork turns into the dance floor"],
 ["Musicians (moving)","Blue vases","Chili tower and jug (glide)","Chili bowl (glide)","Frida Kahlo","Chili towers (glide)"],
 ["Tables and arches","Palms and bar","Hat tree","Cigar lady","Red flowers, candles","The band (glide)","Drums","Elki in the fabric"],
 ["Camera glides along the group","Elki on stage","Elki speaking","Elki, portrait"],
 ["The lounge (glide)","The whole library (new, glide)","The books, close","Red table","Orchids from the film (new, moving)","Photo wall (glide)"],
 ["The whole room (new, glide)","Team at work, logo T-shirt (new)","Elki in the room (new)","Flower wave (new)","Violinist wall (new)","Candles and flowers (new)","Noah's Ark table (new)","Flowers and wave (new)"],
 ["Corridor of arches","Stained glass window","Orange orchids","Blue vases on stone table","Dark red orchids","Niche with flowers"]]
MULTI=lambda k,d: (.6,2.15,4.2) if k=='ARTFLOOR' else (.35,d-.3) if 'librarywide' in k else (d*.8,) if k.startswith(('PAN:n_','PAN:o_')) else (.4,d-.4) if k.startswith('PAN') else (max(.45,d*.55),)      # shots that need more than one frame to explain
B=R.B; ROWS=[("Opening","",0,R.t0,"No text on screen.",[(i*B+.3,B,c) for i,c in enumerate(["Flower arch","Elki on stage","Mexican vases","Jaffa hall","Cipriani palms","Chagall wall"])])]
ROWS.append(("The Title","",R.t0,R.t1,"Text on screen: 2026, Imagination had a rather busy year",[(R.t0+.8,None,"Zoom out from the Chagall wall"),(R.t1-.7,None,"Wall of 16 pictures with the title")]))
i=0
for (name,line,place,sh,(p0,p1)),cap,lab in zip(R.CH,CAP,R.LAB):
    assert len(cap)==len(sh),name; s=R.SH[i:i+len(sh)]; i+=len(sh)
    n="Name on "+("the first picture." if p1==p0==0 else "the first two pictures." if p0==0 else "the 2nd and 3rd pictures.")
    if line: n+=f" Extra line: {line}."
    if name in R.CREDIT: n+=f" Credit on screen: {R.CREDIT[name]}."
    ROWS.append((name,place,s[0][0],s[-1][0]+s[-1][1],n,[(a+x,d if x==MULTI(k,d)[0] else None,c if x==MULTI(k,d)[0] else None) for (a,d,k,_),c in zip(s,cap) for x in MULTI(k,d)]))
ROWS.append(("The Ending","",R.tp,R.total,"No text, then the logo.",[(R.tp+1.5,R.tq-R.tp,"The Jaffa hall"),(R.tq+1.4,R.tl-R.tq,"Elki, portrait"),(R.total-.8,R.total-R.tl,"Logo")]))
def grab(t): return Image.open(io.BytesIO(subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.2f}","-i",V,"-frames:v","1","-vf","scale=540:-2","-f","image2pipe","-c:v","png","-"],capture_output=True,check=True).stdout)).convert("RGB")
def wrap(d,s,f,w):
    o=[""]
    for q in s.split():
        if d.textlength((o[-1]+" "+q).strip(),font=f)>w: o.append(q)
        else: o[-1]=(o[-1]+" "+q).strip()
    return o
from concurrent.futures import ThreadPoolExecutor
ts=[x[0] for r in ROWS for x in r[5]]
with ThreadPoolExecutor(4) as ex: IM=list(ex.map(grab,ts))
X0=560; num=0; box=0; P=[]; N=-(-len(ROWS)//2)
for k in range(N):
    pg=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(pg)
    d.text((110,122),"Elki Jacobs Design",font=F("Pinyon",84),fill=INK,anchor="ls"); d.text((W-110,118),f"2026 recap Reel, storyboard, version 13   |   {int(R.total//60)}:{round(R.total%60):02d}   |   {k+1} / {N}",font=F("Cormorant",38),fill=GOLD,anchor="rs",stroke_width=1,stroke_fill=GOLD)
    d.line((110,156,W-110,156),fill=GOLD,width=2)
    for j,(t,p,a,b,n,sh) in enumerate(ROWS[2*k:2*k+2]):
        y=200+j*715; yy=y+50
        for q in wrap(d,t,F("Cormorant",60),410): d.text((110,yy),q,font=F("Cormorant",60),fill=INK,anchor="ls",stroke_width=1,stroke_fill=INK); yy+=62
        for q in wrap(d,p,F("Cormorant",38),410): d.text((110,yy),q,font=F("Cormorant",38),fill=GOLD,anchor="ls",stroke_width=1,stroke_fill=GOLD); yy+=44
        d.text((110,yy+8),f"{a:.1f} to {b:.1f} s",font=F("Cormorant",38),fill=INK,anchor="ls"); yy+=66
        for q in wrap(d,n,F("Cormorant",34),410): d.text((110,yy),q,font=F("Cormorant",34),fill=INK,anchor="ls"); yy+=40
        fw=min(268,(1669-16*(len(sh)-1))//len(sh)); fh=fw*16//9
        for m,(_,dur,c) in enumerate(sh):
            x=X0+m*(fw+16); pg.paste(IM[box].resize((fw,fh),Image.LANCZOS),(x,y)); box+=1
            if c is None: d.text((x,y+fh+44),f"{num}, later",font=F("Cormorant",36),fill=GOLD,anchor="ls"); continue
            num+=1
            d.text((x,y+fh+44),str(num),font=F("Cormorant",46),fill=INK,anchor="ls",stroke_width=1,stroke_fill=INK)
            if dur: d.text((x+fw,y+fh+42),f"{dur:.1f} s",font=F("Cormorant",34),fill=GOLD,anchor="rs",stroke_width=1,stroke_fill=GOLD)
            for z,q in enumerate(wrap(d,c,F("Cormorant",32),fw)): d.text((x,y+fh+82+z*34),q,font=F("Cormorant",32),fill=INK,anchor="ls")
    if k==N-1 and len(ROWS)%2:
        y=915; d.text((110,y+50),"Your notes",font=F("Cormorant",60),fill=INK,anchor="ls",stroke_width=1,stroke_fill=INK)
        for z in range(8): d.line((X0,y+40+z*75,W-110,y+40+z*75),fill=(214,196,160),width=2)
    P.append(pg)
P[0].save(OUT,save_all=True,append_images=P[1:],resolution=200,quality=92); print(num,"pictures",N,"pages")
if PRE: [p.resize((W*2//3,H*2//3)).save(f"{PRE}{k+1}.jpg") for k,p in enumerate(P)]
