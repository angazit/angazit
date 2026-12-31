"""Clips and photos for v8: cut shots out of the event films and sharpen them (Real-ESRGAN general x4, official release weights).
    python3 prep_v8.py <media_dir> <src_dir> <weights.pth>     (needs onnx, onnxruntime, numpy, pillow, ffmpeg)
"""
import sys, os, zipfile, pickle, subprocess, collections, numpy as np, onnx, onnxruntime as ort
from onnx import helper as h, numpy_helper as nh, TensorProto as T
from PIL import Image
M,S,W=sys.argv[1:4]
def weights(p):                    # reads the tensors only, runs no code from the file
    z=zipfile.ZipFile(p); root=z.namelist()[0].split("/")[0]
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if n=="_rebuild_tensor_v2": return lambda st,off,size,stride,*a: st[off:off+int(np.prod(size))].reshape(size)
            if n=="OrderedDict": return collections.OrderedDict
            if n=="FloatStorage": return "f4"
            if n=="HalfStorage": return "f2"
            raise ValueError(n)
        def persistent_load(s,i): return np.frombuffer(z.read(f"{root}/data/{i[2]}"),i[1]).astype("f4")
    d=U(z.open(f"{root}/data.pkl")).load(); return d.get("params_ema",d.get("params",d))
def build():
    w=weights(W); ids=sorted({int(k.split(".")[1]) for k in w}); N=[]; I=[]; x="x"
    for i in ids:
        a=w[f"body.{i}.weight"]; o=f"o{i}"
        if a.ndim==4: I+=[nh.from_array(a.copy(),f"w{i}"),nh.from_array(w[f"body.{i}.bias"].copy(),f"b{i}")]; N.append(h.make_node("Conv",[x,f"w{i}",f"b{i}"],[o],kernel_shape=[3,3],pads=[1]*4))
        else: I.append(nh.from_array(a.reshape(-1,1,1).copy(),f"w{i}")); N.append(h.make_node("PRelu",[x,f"w{i}"],[o]))
        x=o
    I.append(nh.from_array(np.array([1,1,4,4],"f4"),"sc"))
    N+=[h.make_node("DepthToSpace",[x],["up"],blocksize=4,mode="CRD"),h.make_node("Resize",["x","","sc"],["nn"],mode="nearest",coordinate_transformation_mode="asymmetric",nearest_mode="floor"),h.make_node("Add",["up","nn"],["y"])]
    g=h.make_graph(N,"sr",[h.make_tensor_value_info("x",T.FLOAT,[1,3,None,None])],[h.make_tensor_value_info("y",T.FLOAT,[1,3,None,None])],I)
    m=h.make_model(g,opset_imports=[h.make_opsetid("",17)]); m.ir_version=9; return ort.InferenceSession(m.SerializeToString(),providers=["CPUExecutionProvider"])
R=build()
def up(im):
    a=np.asarray(im.convert("RGB"),"f4").transpose(2,0,1)[None]/255; y=R.run(None,{"x":a})[0][0]
    return Image.fromarray((y.clip(0,1)*255+.5).astype("u1").transpose(1,2,0))
def clip(name,film,start,n,crop,sr=True):       # crop = x, y, w, h in the film
    d=f"{M}/{name}"; os.makedirs(d,exist_ok=True); x,y,w,hh=crop
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"{S}/{film}.mp4","-ss",str(start),"-frames:v",str(n),"-vf",f"crop={w}:{hh}:{x}:{y}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout
    f=np.frombuffer(raw,"u1").reshape(-1,hh,w,3)
    for i,a in enumerate(f): im=Image.fromarray(a); (up(im) if sr else im).resize((1080,1920),Image.LANCZOS).save(f"{d}/{i+1:03d}.jpg",quality=95,subsampling=0)
    print(name,len(f),flush=True)
if __name__=="__main__":
    for k in ("lake","chili","bowl","table","row","vases"): im=up(Image.open(f"{M}/mx_{k}.png")); im.resize((1440,round(1440*im.height/im.width)),Image.LANCZOS).save(f"{M}/mxs_{k}.jpg",quality=95)
    Image.open(f"{M}/savoy_talk.jpg").convert("RGB").crop((0,250,1230,1185)).save(f"{M}/savoy_low.jpg",quality=95)      # Elki speaking, for under the group photo (v9)
    # Reading 3: 848x478 film, 25 fps; a 9:16 window that leaves out the corner logos
    for n,s,c,x in (("r3_tables",25.6,60,310),("r3_orchid",1.72,40,420),("r3_candle",10.3,37,350),("r3_green",8.16,22,165),("r3_red",30.4,42,118)): clip(n,"reading3",s,c,(x,0,268,476))
    clip("r3_room","reading3",12.6,42,(350,0,268,476))
    f=sorted(os.listdir(f"{M}/noah"))[30:]; os.makedirs(f"{M}/noah_close",exist_ok=True)      # Chagall table: moving close-up of the flowers
    for i,x in enumerate(f): im=Image.open(f"{M}/noah/{x}"); up(im.crop((230,440,590,1080))).resize((1080,1920),Image.LANCZOS).save(f"{M}/noah_close/{i+1:03d}.jpg",quality=95,subsampling=0)
    clip("mx_band","mexican",10.2,40,(0,0,720,1280),False)
    clip("mx_jar","mexican",25.75,4,(0,0,720,1280))
