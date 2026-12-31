"""v10: sharpen the artwork, dance floor and Chagall wall, and find where the artwork lies on the real floor.
    python3 prep_v10.py <media_dir> <src_dir> <weights.pth>"""
import json, numpy as np, cv2
from PIL import Image
from prep_v8 import up, M
for s,o,w in (("pen/08.png","art_hi",1920),("pen/12.png","floor_hi",1440),("chagall_wide.jpg","mural_hi",3300)):
    im=up(Image.open(f"{M}/{s}")); im.resize((w,round(w*im.height/im.width)),Image.LANCZOS).save(f"{M}/{o}.jpg",quality=95)
a=cv2.imread(f"{M}/art_hi.jpg",0); f=cv2.imread(f"{M}/floor_hi.jpg",0)
# first guess from points read off both pictures, then refined by matching details
k=1920/985; q=1440/641; A=np.float32([(263,543),(735,543),(505,310),(298,432),(712,432)])*k; F=(np.float32([(1525,752),(1145,752),(1340,908),(1525,815),(1155,815)])-[996,0]).astype("f4")*q
H0,_=cv2.findHomography(A,F); w=cv2.warpPerspective(a,H0,(f.shape[1],f.shape[0]))
s=cv2.SIFT_create(6000); k1,d1=s.detectAndCompute(w,None); k2,d2=s.detectAndCompute(f,None)
g=[m for m,n in cv2.BFMatcher().knnMatch(d1,d2,k=2) if m.distance<.8*n.distance and np.hypot(*np.subtract(k1[m.queryIdx].pt,k2[m.trainIdx].pt))<90]
R,ok=cv2.findHomography(np.float32([k1[m.queryIdx].pt for m in g]),np.float32([k2[m.trainIdx].pt for m in g]),cv2.RANSAC,5); print(len(g),"matches,",int(ok.sum()),"agree")
json.dump({"H":(R@H0).tolist()},open(f"{M}/art_floor.json","w"))
