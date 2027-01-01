"""Two upbeat soundtracks for the finished recap; the pictures are copied untouched.
    python3 add_music_v2.py <silent.mp4> <music_dir> <out_dir>
1: 'Corporate Achievement 1' by Megis, 100 BPM like the edit.   2: 'Uplifting And Inspirational Corporate Music Upbeat' by TropicalMusic, 120 BPM.
Both CC-BY 3.0 (License.txt of the Jamendo album on archive.org: jamendo-621424, jamendo-432570); credit and "edited" needed in the caption.
Each track is a list of (from, to, gain dB) in seconds of the original, joined on the first beat of a phrase."""
import sys,subprocess,re,numpy as np
V,MD,OUT=sys.argv[1:4]; SR=48000; LEN=104.4; X=.03
T={"music1":("u621424.mp3",[(1.79,67.19,0),(57.59,67.19,0),(76.79,86.39,4),(86.39,109.5,0)],(102.2,2.2)),
   "music2":("u432570.mp3",[(4.09,66.09,0),(106.09,150.5,0)],(102.4,2.0))}
def load(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
for name,(f,parts,(fs,fd)) in T.items():
    y=load(f"{MD}/{f}"); o=np.zeros((int(LEN*SR),2),"f4"); pos=0
    for i,(a,b,g) in enumerate(parts):
        pre=X if i else 0; n0=int((a-pre-.012)*SR); n1=min(int((b-.012)*SR),len(y)); s=y[n0:n1]*10**(g/20)     # joins sit just before the beat
        k=int(X*SR); s=s.copy()
        if i: s[:k]*=np.sin(np.linspace(0,np.pi/2,k))[:,None]
        if i<len(parts)-1: s[-k:]*=np.cos(np.linspace(0,np.pi/2,k))[:,None]
        p=pos-(k if i else 0); m=min(len(s),len(o)-p); o[p:p+m]+=s[:m]; pos=p+len(s); print(name,"part",i+1,"ends at %.2f s"%(pos/SR))
    t=np.arange(len(o))/SR; o*=np.clip((fs+fd-t)/fd,0,1)[:,None]**1.5*np.clip(t/.02,0,1)[:,None]
    raw=o.astype("<f4").tobytes(); IN=["-f","f32le","-ar",str(SR),"-ac","2","-i","-"]
    r=subprocess.run(["ffmpeg","-hide_banner",*IN,"-af","ebur128=peak=true","-f","null","-"],input=raw,capture_output=True).stderr.decode(); I=float(re.findall(r"I:\s+(-?[\d.]+) LUFS",r)[-1])
    subprocess.run(["ffmpeg","-y","-v","error","-i",V,*IN,"-map","0:v","-map","1:a","-c:v","copy","-af",f"volume={-14-I:.2f}dB,alimiter=limit=0.82:level=false:attack=3:release=60","-c:a","aac","-b:a","256k","-movflags","+faststart",f"{OUT}/elki_2026_recap_v16_{name}.mp4"],input=raw,check=True); print(name,"gain %.1f dB"%(-14-I))
