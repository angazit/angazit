"""Photos for v13: the sharp Chagall photos and the whole library at Reading 3, cropped and sharpened.
    python3 prep_v13.py <media_dir> <src_dir> <weights.pth> <new_dir> <chagall_dir> <lama.onnx> [part of 4]
"""
import sys
chagall=sys.argv[5]; part=int(sys.argv[7]) if len(sys.argv)>7 else None; new=sys.argv[4]
sys.argv=sys.argv[:7]
import prep_v12 as p
from PIL import Image
M=sys.argv[1]
# name: photo, x, y, width, height (wide ones are glided across)
C={"o_room":("500",0,0,1600,1067),"o_worker":("101",165,40,790,1404),"o_elki":("57",167,0,900,1600),"o_wave":("558",90,0,900,1600),"o_ark":("566",0,0,900,1600),
 "o_violin":("310",0,0,1067,1600),"o_candles":("508",0,0,1067,1600),"o_table":("552",207,120,690,1227),"o_lion":("134",120,120,800,1422),"n_librarywide":("n21",60,0,1200,800)}
for n,(k,(f,x,y,w,h)) in enumerate(C.items()):
    if part is not None and n%4!=part: continue
    m=Image.open(f"{new}/{f[1:]}.jpg" if f[0]=="n" else f"{chagall}/{f}.jpg").convert("RGB")
    if f=="101": m=p.erase(m,(645,905,683,1025))      # plastic bottle
    m=m.crop((x,y,x+w,y+h)); u=p.v8.up(m); u.resize((round(u.width*2100/u.height),2100),Image.LANCZOS).save(f"{M}/{k}.jpg",quality=95,subsampling=0); print(k,flush=True)
