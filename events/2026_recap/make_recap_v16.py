"""Elki 2026 recap v16 (v15 with leftover edge strips removed) - eight sharp Chagall photos, the whole library and the orchids at Reading 3, shorter wedding and Mexican chapters.
Run prep_v6.py, prep_v8.py, prep_v10.py, prep_v12.py and prep_v13.py first.
    python3 make_recap_v16.py <media_dir> <out.mp4 | -> [--sheet sheet.jpg] [--part k n]     (--part renders one of n pieces)
Camera = [cx, cy, zoom]. 100 BPM: 1 beat = 0.6 s; every cut is on a beat or half beat.
To add an event: add a chapter to CH and its pictures to BURST / WALL_A.
"""
import sys, math, os, json, subprocess
import numpy as np, cv2
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
cv2.setNumThreads(1)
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
 "violin":("violin.png",.48,.38,1.05), "menorah":("o_lion.jpg",.5,.5,1.0), "noahtable":("noah/030.png",.5,.5,1.0), "wave":("noah/030.png",.36,.36,2.0),
 "arch_full":("arch_full.png",.5,.6,1.0), "aisle":("kochav_wide.jpg",.537,.9,1.0), "aisle2":("aerial.jpg",.53,.6,1.0), "archdetail":("chuppah_empty.jpg",.36,.18,1.75),
 "sketch":("sketch_card.png",.5,.52,1.0), "artwork":("art_card.png",.5,.36,1.0), "group":("savoy_card.png",.5,.4,1.0), "starfull":("pen/10.png",.5,.55,1.0), "floor":("pen/12.png",.5,.6,1.0),
 "hall":("jf_hall_clean.png",.49,.40,1.12), "window":("jf_window.jpg",.55,.55,1.10), "jvases":("jf_vases.jpg",.52,.50,1.35), "niche":("jf_niche.jpg",.52,.5,1.05), "jlounge":("jf_lounge.jpg",.6,.6,1.1),
 "mxvases":("mxs_vases.jpg",.5,.6,1.0), "mxjar":("mx_jar/001.jpg",.5,.5,1.0),
 "r3tables":("r3_tables/001.jpg",.5,.5,1.0), "r3orchid":("r3_orchid/030.jpg",.5,.5,1.0), "wavep":("o_wave.jpg",.5,.5,1.0), "closep":("o_table.jpg",.5,.5,1.0),
 "portrait":("cip_elki.jpg",.505,.52,1.30),
 # crops below keep the Instagram buttons and the projected client name out of the picture
 "stage":("savoy_stage.jpg",.55,.5,1.04), "stageclose":("savoy_stage.jpg",.56,.36,1.75), "dress":("savoy_dress.jpg",.5,.45,1.04), "talk":("savoy_talk.jpg",.73,.52,1.36),
 "elkichagall":("o_elki.jpg",.5,.5,1.0), "goldstar":("chagall_paint.jpg",.42,.53,1.05), "violinwall":("o_violin.jpg",.3,.5,1.0), "team":("chagall_team_clean.png",.5,.57,1.163),
 "palm":("cip_palm.jpg",.56,.5,1.05), "bar":("cip_bar.jpg",.45,.62,1.30), "lounge":("cip_lounge.jpg",.45,.55,1.08), "tables":("cip_table.jpg",.5,.6,1.20), "leaves":("cip_leaves.jpg",.45,.66,1.47), "look":("cip_look.jpg",.47,.52,1.03), "fabric":("cip_fabric.jpg",.47,.5,1.03),
 "kochav":("kochav_wide.jpg",.52,.40,1.24), "kochavsky":("kochav_wide.jpg",.5,.45,1.7),
 "couple":("couple_sunset.jpg",.5,.62,1.0), "pearl":("n_pearl.jpg",.5,.5,1.0), "roses":("n_roses.jpg",.5,.5,1.0), "hats":("n_hats.jpg",.5,.5,1.0), "cigar":("n_cigar.jpg",.5,.55,1.0), "candles":("n_candle.jpg",.5,.5,1.0), "drums":("n_drums.jpg",.5,.5,1.0),
 "redtable":("n_redtable.jpg",.5,.6,1.0), "berries":("n_berries.jpg",.5,.5,1.0), "library":("n_library.jpg",.45,.3,1.06), "ark":("n_ark.jpg",.5,.5,1.0), "chcandles":("n_candles.jpg",.5,.5,1.0), "jarches":("j_arches.jpg",.4,.5,1.03), "jred":("j_red.jpg",.5,.5,1.0),
 "oworker":("o_worker.jpg",.5,.45,1.0), "oelki":("o_elki.jpg",.5,.45,1.0), "owave":("o_wave.jpg",.5,.5,1.0), "oark":("o_ark.jpg",.5,.45,1.0), "otable":("o_table.jpg",.5,.5,1.0),
 "bmlong":("bm/00020.png",.5,.35,1.12), "bmglass":("bm/01290.png",.5,.45,1.05), "bmtree":("bm/01100.png",.45,.40,1.2),
}
BURST = ["arch_full","stage","mxvases","hall","palm","violinwall"]      # one beat each
CH = [ # (event, line under it, place, [(picture, beats, end-zoom factor)], first and last shot that carry the label)
 # PAN:photo:from:to = camera glides sideways over a wide photo; ARTFLOOR = the artwork turns and lands as the dance floor; MOV:folder = moving clip
 ("Wedding by the Sea",  "", "Kochav Hayam, Caesarea",     [("aisle2",3,1.05),("aisle",3,1.03),("arch_full",3,1.03),("pearl",3,1.07)],(0,1)),
 ("Bar Mitzvah",         "", "The Peninsula, London",      [("sketch",3,1.06),("starfull",3,1.05),("bmtable",2.5,1.06),("ARTFLOOR",7.5,1.06)],(1,2)),
 ("Mexican 80th Birthday","", "Riverside, Tel Aviv",       [("MOV:mx_band",4,1),("mxvases",2.5,1.05),("PAN:n_m4:.28:.72",3.5,1),("PAN:n_bowl:.72:.30",3,1),("PAN:n_frida:.38:.50",3.5,1),("PAN:n_chili:.79:.43",3.5,1)],(0,0)),
 ("Corporate Gala",      "", "Cipriani 42nd Street, New York",[("ny2",2.5,1.05),("fabric",2.5,1.05),("palm",2.5,1.05),("hats",2.5,1.06),("cigar",2.5,1.05),("candles",2.5,1.06),("PAN:n_band:.2:.80",4,1),("drums",2,1.06)],(0,1)),
 ("Elki on Stage",       "The Art of the Unexpected", "The Savoy, London", [("PAN:savoy_group:.283:.717",6,1),("stage",2.5,1.06),("talk",2.5,1.05),("dress",2.5,1.05)],(0,0)),
 ("50th Birthday",       "", "Reading 3, Tel Aviv",        [("PAN:n_lounge:.22:.78",5,1),("PAN:n_librarywide:.26:.74",6.5,1),("library",2.5,1.06),("redtable",2.5,1.06),("MOV:r3_orchid",2.5,1),("PAN:n_wall:.58:.235",4,1)],(0,0)),
 ("Chagall Bar Mitzvah", "", "Kempinski, Tel Aviv",        [("PAN:o_room:.20:.60",6,1),("oworker",2.5,1.05),("oelki",3,1.05),("owave",3,1.06),("PAN:o_violin:.58:.42",3.5,1),("PAN:o_candles:.60:.42",3,1),("oark",3,1.05),("otable",3,1.06)],(0,0)),
 ("Corporate Event",     "", "The Jaffa Hotel, Tel Aviv",  [("jarches",3,1.06),("window",2.5,1.06),("orchid",2.5,1.06),("jvases",2.5,1.05),("jred",2.5,1.06),("niche",3,1.05)],(0,1)),
]
CREDIT = {}      # no photographer names on screen; credit in the post caption
PAUSE = 4
WALL_A = ["aisle","ny2","stage","window",  "mxvases","violinwall","orchid","hats",  "jarches","tables","starfull","redtable",  "arch_full","dress","menorah","ny3"]; FA = 5     # 4 x 4, opens out of the last burst picture
SWAP_A = [(2,"palm"),(12,"elkichagall"),(7,"jvases"),(0,"niche"),(10,"aisle2"),(9,"wavep"),(3,"closep"),(14,"pearl")]
OPENW, PORT, LOGO = 7, 4.5, 4

# thin strips left from the edge of the original files: (share of height at the top, at the bottom, cut it off or only cover it with the rows beside it)
EDGE = {"n_library.jpg":(.0095,.003,"cut"), "pen/10.png":(.0032,.0032,"cover"), "pen/12.png":(.0032,.0032,"cover"), "floor_hi.jpg":(.0032,.0032,"cover")}
@lru_cache(70)
def load(n):
    m=Image.open(f"{M}/{n}").convert("RGB")
    if n not in EDGE: return m
    a,b,how=EDGE[n]; t,u=math.ceil(a*m.height),math.ceil(b*m.height)
    if how=="cut": return m.crop((0,t,m.width,m.height-u))
    x=np.asarray(m).copy(); x[:t]=x[t:2*t][::-1]; x[-u:]=x[-2*u:-u][::-1]; return Image.fromarray(x)
def fit(im,cx,cy,z,w=W,h=H):
    iw,ih=im.size; z=max(z,1)
    if iw/ih>w/h: bh=ih/z; bw=bh*w/h
    else: bw=iw/z; bh=bw*h/w
    x=min(max(cx*iw-bw/2,0),iw-bw); y=min(max(cy*ih-bh/2,0),ih-bh)
    return im.resize((w,h),Image.LANCZOS,box=(x,y,x+bw,y+bh),reducing_gap=3.)
def pic(k,mul=1.,w=W,h=H): n,cx,cy,z=P[k]; return fit(load(n),cx,cy,z*mul,w,h)
@lru_cache(None)
def files(d): return [f"{d}/{x}" for x in sorted(os.listdir(f"{M}/{d}"))]
SOFT={"PAN:n_lounge:.22:.78":.5}                                    # longer dissolve into this shot, seconds (others .3)
@lru_cache(4)
def flow(a,b):    # motion between two film frames, at quarter size
    g=[cv2.cvtColor(np.asarray(load(n).resize((270,480),Image.BILINEAR)),cv2.COLOR_RGB2GRAY) for n in (a,b)]
    return [cv2.resize(cv2.DISOpticalFlow_create(1).calc(x,y,None),(W,H))*4 for x,y in (g,g[::-1])]
GX,GY=np.meshgrid(np.arange(W,dtype="f4"),np.arange(H,dtype="f4"))
def mov(d,t,dur):  # plays a clip smoothly at its own speed, or slower when it is shorter than the shot
    fs=files(d); rate=min(30 if d in("wave","noah","noah_close","mx_band") else 25,(len(fs)-1)/dur); x=min(t*rate,len(fs)-1); i=int(x); q=x-i
    a=load(fs[i]).resize((W,H),Image.LANCZOS)
    if q<.04 or i+1>=len(fs): return a
    b=load(fs[i+1]).resize((W,H),Image.LANCZOS); f,g=flow(fs[i],fs[i+1])
    w=lambda im,v,k: cv2.remap(np.asarray(im),GX-v[...,0]*k,GY-v[...,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype("f4")
    return Image.fromarray((w(a,f,q)*(1-q)+w(b,g,1-q)*q+.5).astype("u1"))
@lru_cache(None)
def art():
    a=np.asarray(load("art_hi.jpg")); h,w=a.shape[:2]; Hm=np.array(json.load(open(f"{M}/art_floor.json"))["H"]); k=W/load("floor_hi.jpg").width
    S=np.float32([[0,0],[w,0],[w,h],[0,h],[w*.512,h*.476]]); q=cv2.perspectiveTransform(S[None],Hm)[0]*k     # last point: middle of the star
    return a,S,q,np.asarray(load("floor_hi.jpg").resize((W,H),Image.LANCZOS))
def artfloor(t,d,zf,t1=1.5,t2=1.25):   # t1 s full screen with the records playing, t2 s turning onto the floor, then the room
    a,S,q,room=art(); h,w=a.shape[:2]; a=a.copy(); k=w/985
    for cx,cy in ((263,543),(738,543)):   # the two records spin; their grooves are round, so the edge does not show
        c=(cx*k,cy*k); R=int(74*k); x,y=int(c[0])-R,int(c[1])-R; p=a[y:y+2*R,x:x+2*R].copy(); m=np.zeros((2*R,2*R),"f4"); cv2.circle(m,(R,R),R-4,1,-1,cv2.LINE_AA)
        v=cv2.warpAffine(p,cv2.getRotationMatrix2D((c[0]-x,c[1]-y),-t*150,1),(2*R,2*R),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); a[y:y+2*R,x:x+2*R]=(p*(1-m[...,None])+v*m[...,None]).astype("u1")
    def at(t):
        z=1.24-.2*ease(t/(t1+.4)); s=H/h*z; c0=np.array([W/2,H*.476]); r0=(S[:4]-S[4])*s; e=ease((t-t1)/t2); th=math.pi*e
        r1=-(q[:4]-q[4]); r=r0*(1-e)+r1*e; c=c0*(1-e)+q[4]*e; co,si=math.cos(th),math.sin(th)
        return np.float32(np.stack([c[0]+r[:,0]*co-r[:,1]*si,c[1]+r[:,0]*si+r[:,1]*co],1))
    o=room.astype("f4"); vis=1-ease((t-t1-t2)/.45)
    if vis>0:
        sub=[t] if t<=t1 or t>=t1+t2 else [t+(j-4)/250 for j in range(9)]; A=0; K=0      # a little motion blur while it turns
        for u in sub:
            Hq=cv2.getPerspectiveTransform(S[:4],at(u)); A=A+cv2.warpPerspective(a,Hq,(W,H),flags=cv2.INTER_AREA).astype("f4"); K=K+cv2.warpPerspective(np.full((h,w),255,"u1"),Hq,(W,H)).astype("f4")[...,None]/255
        o=o*(1-K/len(sub)*vis)+A/len(sub)*vis
    f=Image.fromarray(o.clip(0,255).astype("u1")); b=t1+t2-.2; z=1+(zf-1)*ease((t-b)/(d-b)) if t>b else 1
    return f if z==1 else fit(f,.5,.62,z)
def shot(k,zf,t,d):
    e=ease(t/d) if d>1.5 else t/d
    if k.startswith("MOV"): return mov(k[4:],t,d)
    if k=="ARTFLOOR": return artfloor(t,d,zf)
    if k.startswith("PAN"):
        _,n,a,b=k.split(":"); return fit(load(n+".jpg"),float(a)+(float(b)-float(a))*(.35*t/d+.65*e),.5,1)
    a,b=(1/zf,1) if zf<1 else (1,zf)
    return pic(k,a+(b-a)*e)
# --- wall: tiles at half size, 9:16, thin black gutters
TW,TH,G=540,960,14
@lru_cache(None)
def tile(k): return pic(k,1.,TW,TH)
@lru_cache(12)
def wall(which,state):
    names=list(WALL_A); n=int(len(names)**.5)
    for i,k in SWAP_A[:state]: names[i]=k
    f=Image.new("RGB",(n*TW+(n+1)*G,n*TH+(n+1)*G))
    for i,k in enumerate(names): f.paste(tile(k),(G+i%n*(TW+G),G+i//n*(TH+G)))
    return f
def tbox(which,i): n=4; x=G+i%n*(TW+G); y=G+i//n*(TH+G); return (x,y,TW)
def full(which,z=1.):
    n=4; ww=n*TW+(n+1)*G; hh=n*TH+(n+1)*G; w=ww/z; w=min(w,hh*W/H); h=w*H/W; return ((ww-w)/2,(hh-h)/2,w)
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
t0=len(BURST)*B; t1=t0+OPENW*B; SH=[]; LAB=[]; t=t1
for name,line,place,sh,(p0,p1) in CH:
    a=t
    for j,(k,b,z) in enumerate(sh):
        if j==p0: a=t
        SH.append((t,b*B,k,z)); t+=b*B
        if j==p1: z0=t
    LAB.append((a,z0,f"{name}|{line}|{place}"))
tp=t; tq=tp+PAUSE*B; tl=tq+PORT*B; total=tl+LOGO*B
_l=Image.open(f"{ROOT}/brand/logo_square.png").convert("L"); bg=_l.getpixel((5,5))
LG=_l.point(lambda v:0 if v<=bg+6 else min(255,int((v-bg)*255/(255-bg)))).convert("RGB")
def logo(t):
    s=int(1080*(.95+.05*ease(t/(LOGO*B)))); f=Image.new("RGB",(W,H)); f.paste(LG.resize((s,s),Image.LANCZOS),((W-s)//2,(H-s)//2)); return f
def pause(t): e=ease(t/(PAUSE*B)); return fit(load("jf_hall_clean.png"),.49,.27+.13*e,1.42-.36*e)
def base(t):
    if t<t0: i=int(t/B+1e-6); return pic(BURST[i],1.0+.05*(t-i*B)/B if i<len(BURST)-1 else 1.0)
    if t<t1:
        l=t-t0; e=ease(l/(2.5*B)); st=max(0,min(5,int((l-2.5*B)/(B*.75))+1)) if l>2.5*B else 0
        return draw("A",st,view(tbox("A",FA),full("A",1+.05*(1-l/(OPENW*B))),e),(BURST[-1],FA))
    if t<tp:
        q=[x for x in SH if x[0]<=t+1e-6]; s=q[-1]; l=t-s[0]; f=shot(s[2],s[3],l,s[1])
        x=SOFT.get(s[2],.3)
        if len(q)==1 and l<.5: f=Image.blend(draw("A",5,full("A"),(BURST[-1],FA)),f,ease((l+1/FPS)/.5))     # wall melts into the first event
        if l<x and len(q)>1: r=q[-2]; f=Image.blend(shot(r[2],r[3],r[1],r[1]),f,ease((l+1/FPS)/x))
        return f
    if t<tq:
        l=t-tp; f=pause(l)
        if l<.6: q=SH[-1]; f=Image.blend(shot(q[2],q[3],q[1],q[1]),f,ease(l/.6))
        return f
    if t<tl:
        l=t-tq; f=pic("portrait",1+.05*ease(l/(PORT*B))); return f if l>=.6 else Image.blend(pause(PAUSE*B),f,ease(l/.6))
    l=t-tl; f=logo(l); return f if l>=.7 else Image.blend(pic("portrait",1.05),f,ease(l/.7))
F=lambda n,s:ImageFont.truetype(f"{ROOT}/brand/fonts/{n}.ttf",s)
def J(s,w=400): f=F("Jost",s); f.set_variation_by_axes([w]); return f
@lru_cache(None)
def layer(kind,txt):   # plain letters, small, low on the left, with a soft shadow only behind the words
    L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); c=IVORY+(255,); pk,r=.75,26
    def line(x,y,q,f,sp=0,fill=c):
        for h in q: d.text((x,y),h,font=f,fill=fill,anchor="ls"); x+=d.textlength(h,font=f)+sp
        return x
    if kind=="title":
        f=J(150,300); w=sum(d.textlength(h,font=f)+10 for h in "2026")-10; line((W-w)/2,960,"2026",f,10); d.text((W/2,1040),txt,font=J(54,500),fill=c,anchor="ms"); pk,r=.8,60
    else:
        n,l,p=txt.split("|"); y=1478
        if n in CREDIT: line(70,y,CREDIT[n],J(27),.5); y-=40
        line(70,y,p,J(34,500),.8); y-=46
        if l: line(70,y,l,J(36),.5); y-=50
        line(70,y,n,J(50,500),.5)
    a=L.split()[3]; s=a.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*pk*1.5))) if kind=="title" else ImageChops.add(a.filter(ImageFilter.GaussianBlur(4)).point(lambda v:int(v*.7)),a.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(r)).point(lambda v:int(v*pk)))
    sh=Image.new("RGBA",(W,H),(12,8,6,0)); sh.putalpha(s); return Image.alpha_composite(sh,L)
TX=[(t0+1.6*B,t1,("title","Imagination had a rather busy year"),.35)]+[(a+.35,b,("lab",n),.4) if n.startswith("50th") else (a,b,("lab",n),.15) for a,b,n in LAB]
def frame(t):
    f=base(t)
    for a,b,arg,fd in TX:
        if a<=t<b:
            o=.3 if arg[0]=='lab' else .15; k=min(ease((t-a+1/FPS)/fd),1-ease((t-(b-o))/o)); l=layer(*arg).copy(); l.putalpha(l.split()[3].point(lambda v:int(v*k))); f=Image.alpha_composite(f.convert("RGBA"),l).convert("RGB")
    return f
def work(k): return frame(k/FPS).tobytes()
def thumb(x):
    m=frame(x).resize((216,384)); ImageDraw.Draw(m).text((5,4),f"{x:.1f}s",fill="yellow",stroke_width=2,stroke_fill="black"); return m
if __name__=="__main__":
    from multiprocessing import Pool
    print(f"total {total:.1f}s, {len(BURST)+len(SH)+4} shots, {len(CH)} chapters; wall {t0:.1f}, chapters {t1:.1f}, pause {tp:.1f}, portrait {tq:.1f}, logo {tl:.1f}")
    n=round(total*FPS); FR=range(n)
    if "--part" in sys.argv: k,m=map(int,sys.argv[sys.argv.index("--part")+1:][:2]); FR=range(n*k//m,n*(k+1)//m)
    with Pool(4) as p:
        if "--sheet" in sys.argv:
            ts=[i*B+.1 for i in range(len(BURST))]+[t0+x for x in(.25,.5,.8,1.4,2.7)]+[a+d*.5 for a,d,_,_ in SH]+[tp+.3,tp+1.5,tq-.1,tq+.3]+[tq+1,total-1]
            th=p.map(thumb,ts); R=-(-len(th)//11); sh=Image.new("RGB",(11*220,R*388),"white")
            for k,m in enumerate(th): sh.paste(m,(k%11*220,k//11*388))
            sh.save(sys.argv[sys.argv.index("--sheet")+1],quality=90)
        if OUT!="-":
            ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","fast","-crf","17","-vf","scale=out_color_matrix=bt709","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
            for b in p.imap(work,FR,chunksize=6): ff.stdin.write(b)
            ff.stdin.close(); assert ff.wait()==0; print("done")
