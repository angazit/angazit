"""Printable storyboard (PDF, A4 landscape) of the v5 recap.   python3 make_storyboard.py <video> <out.pdf>"""
import sys, os, io, subprocess
from PIL import Image, ImageDraw, ImageFont
V, OUT = sys.argv[1:3]; ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"../.."))
W,H=2339,1654; BG=(255,248,240); INK=(28,24,20); GOLD=(150,116,55)
F=lambda n,s:ImageFont.truetype(f"{ROOT}/brand/fonts/{n}.ttf",s)
S=[ # start, end, title, place, note, frame times
 (0,3.6,"Opening","","Six pictures, 0.6 s each. No text.",[.3,.9,1.5,2.1,2.7,3.3]),
 (3.6,7.5,"The Title","","Zoom out to a wall of 16 pictures. Text: 2026, one year, all of this.",[4.4,6.6]),
 (7.5,11.1,"Wedding by the Sea","Kochav Hayam, Caesarea","Slow zoom in, soft fade.",[8.4,10.4]),
 (11.1,14.7,"Bar Mitzvah","The Peninsula, London","Moving clip, then a photo.",[12.0,14.0]),
 (14.7,18.3,"Mexican Birthday","Riverside, Tel Aviv","Two photos together, then one.",[15.6,17.6]),
 (18.3,22.8,"Corporate Gala","Cipriani 42nd Street, New York","Three photos, the last one with Elki.",[19.1,20.7,22.2]),
 (22.8,27.3,"Elki on Stage","The Savoy, London","Three photos of Elki.",[23.6,25.2,26.7]),
 (27.3,30.9,"50th Birthday","Reading 3, Tel Aviv","Photo credit on screen: Eyal Gaziel.",[28.2,30.2]),
 (30.9,34.5,"Chagall Bar Mitzvah","Kempinski, Tel Aviv","Photo, then a moving clip.",[31.8,33.8]),
 (34.5,38.1,"Corporate Event","The Jaffa Hotel, Tel Aviv","Slow zoom in, then out.",[35.4,37.4]),
 (38.1,41.7,"The Pause","","The Jaffa's blue ceiling. No text.",[39.3,41.4]),
 (41.7,45.9,"The Whole Year","","Wall of 25 pictures, then a zoom to Elki.",[42.3,43.8,45.4]),
 (45.9,48.6,"Elki","","Portrait at Cipriani. No text.",[47.2]),
 (48.6,51,"Logo","","Black screen with the logo.",[50.0]),
]
def grab(t): return Image.open(io.BytesIO(subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",V,"-frames:v","1","-vf","scale=540:-2","-f","image2pipe","-c:v","png","-"],capture_output=True,check=True).stdout)).convert("RGB")
def scene(pg,i,x,y):
    a,b,t,p,n,fr=S[i]; d=ImageDraw.Draw(pg); fh=478; fw=269
    d.text((x,y+62),f"{i+1}.  {t}",font=F("Cormorant",62),fill=INK,anchor="ls",stroke_width=1,stroke_fill=INK)
    d.text((x,y+108),f"{a:.1f} to {b:.1f} s"+(f"   |   {p}" if p else ""),font=F("Cormorant",38),fill=GOLD,anchor="ls",stroke_width=1,stroke_fill=GOLD)
    d.text((x,y+150),n,font=F("Cormorant",36),fill=INK,anchor="ls")
    for k,q in enumerate(fr): pg.paste(grab(q).resize((fw,fh),Image.LANCZOS),(x+k*(fw+22),y+172))
def page(k,items):
    pg=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(pg)
    d.text((110,122),"Elki Jacobs Design",font=F("Pinyon",84),fill=INK,anchor="ls"); d.text((W-110,118),f"2026 recap Reel, storyboard   |   51 seconds   |   {k} / 4",font=F("Cormorant",38),fill=GOLD,anchor="rs",stroke_width=1,stroke_fill=GOLD)
    d.line((110,156,W-110,156),fill=GOLD,width=2)
    for i,x,y in items: scene(pg,i,x,y)
    return pg
X1,X2,Y1,Y2=110,1240,190,915
P=[page(1,[(0,X1,Y1),(1,X1,Y2),(2,X2,Y2)]),page(2,[(3,X1,Y1),(4,X2,Y1),(5,X1,Y2),(6,X2,Y2)]),page(3,[(7,X1,Y1),(8,X2,Y1),(9,X1,Y2),(10,X2,Y2)]),page(4,[(11,X1,Y1),(12,X2,Y1),(13,X1,Y2)])]
P[0].save(OUT,save_all=True,append_images=P[1:],resolution=200,quality=92)
if len(sys.argv)>3:
    s=Image.new("RGB",(W,H)); [s.paste(p.resize((W//2,H//2)),(k%2*W//2,k//2*H//2)) for k,p in enumerate(P)]; s.save(sys.argv[3])
