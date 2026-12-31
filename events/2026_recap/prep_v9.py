"""v9: take the plastic bottle out of the Chagall team photo (LaMa).   python3 prep_v9.py <media_dir> <lama.onnx>"""
import sys, numpy as np, onnxruntime as ort
from PIL import Image, ImageFilter
M,L=sys.argv[1:3]; im=Image.open(f"{M}/chagall_team.jpg").convert("RGB"); X,Y=394,806
w=im.crop((X,Y,X+512,Y+512)); m=Image.new("L",(512,512)); m.paste(255,(620-X,972-Y,682-X,1146-Y))
s=ort.InferenceSession(L,providers=["CPUExecutionProvider"]); n=[i.name for i in s.get_inputs()]
y=s.run(None,{n[0]:np.asarray(w,"f4").transpose(2,0,1)[None]/255,n[1]:(np.asarray(m,"f4")[None,None]>127).astype("f4")})[0][0]
if y.max()<=2: y=y*255
im.paste(Image.composite(Image.fromarray(y.clip(0,255).astype("u1").transpose(1,2,0)),w,m.filter(ImageFilter.GaussianBlur(3))),(X,Y)); im.save(f"{M}/chagall_team_clean.png")
