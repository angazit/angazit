"""FINAL soundtrack, chosen by Anna: 'Motivational Success' by AtlasAudio (Pixabay 647564; file in her Drive, not in the repo). Pictures copied untouched.
    python3 add_music_v4.py <silent.mp4> <music_dir with atlas.mp3> <out_dir>
Played 1% faster (99 -> 100 pulses/min; 3 pulses = one bar, accents within 0.08 s of the cuts). Music sits 1.8 s (one bar, 3 cuts) early so the last note can ring out: full band 6.0 s;
half of the quiet middle phrase (7.2 s) is taken out at 41.9 s; last note 99.5 s, its echo (own ring + a little added reverb) dies away by 102.0 s; the logo is silent (Anna).
Parts are (from, to, gain dB) in seconds of the sped-up track."""
import sys,subprocess,re,numpy as np
V,MD,OUT=sys.argv[1:4]; SR=48000; LEN=104.4; X=.03
T={"final":("atlas.mp3",[(11.234,53.132,0),(60.332,125,0)],(100.6,1.4))}
HIT,GATE=99.45,100.6   # last note; the song's next notes (from 101.0) are muted
FI=3.5; LUFS=-25       # seconds of fade-in; overall loudness, kept low because Anna found -16 and -21 too strong
SOFT="lowshelf=f=130:g=-5,equalizer=f=3000:t=q:w=0.9:g=-6,highshelf=f=4500:g=-8,lowpass=f=9000:p=1,acompressor=threshold=-28dB:ratio=3:attack=2:release=150:knee=6"   # gentler tone: less boom and edge
DRUMS=-9       # dB on the drum hits only
def calm(y):   # split steady notes from short hits (median filtering) and turn the hits down
    from scipy.signal import stft,istft; from scipy.ndimage import median_filter as mf; k=10**(DRUMS/20); out=[]
    for c in y.T:
        _,_,Z=stft(c,SR,nperseg=4096,noverlap=3072); A=np.abs(Z); h=mf(A,(1,19))**2; p=mf(A,(19,1))**2; m=h/(h+p+1e-12)
        out.append(istft(Z*(m+(1-m)*k),SR,nperseg=4096,noverlap=3072)[1][:len(c)])
    return np.stack(out,1).astype("f4")
def load(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-af","aresample=44100,asetrate=44100*100/99,aresample=48000,"+SOFT,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
for name,(f,parts,(fs,fd)) in T.items():
    y=calm(load(f"{MD}/{f}")); o=np.zeros((int(LEN*SR),2),"f4"); pos=0
    for i,(a,b,g) in enumerate(parts):
        pre=X if i else 0; n0=int((a-pre-.012)*SR); n1=min(int((b-.012)*SR),len(y)); s=y[n0:n1]*10**(g/20)     # joins sit just before the beat
        k=int(X*SR); s=s.copy()
        if i: s[:k]*=np.sin(np.linspace(0,np.pi/2,k))[:,None]
        if i<len(parts)-1: s[-k:]*=np.cos(np.linspace(0,np.pi/2,k))[:,None]
        p=pos-(k if i else 0); m=min(len(s),len(o)-p); o[p:p+m]+=s[:m]; pos=p+len(s); print(name,"part",i+1,"ends at %.2f s"%(pos/SR))
    from scipy.signal import fftconvolve,butter,sosfilt       # echo of the last note
    t=np.arange(len(o))/SR; o*=(np.cos(np.pi/2*np.clip((t-GATE)/.45,0,1))**2)[:,None]; a=int(HIT*SR); n=int(2.6*SR); r=np.random.default_rng(1).normal(size=(n,2))*10**(-3*np.arange(n)/SR/3.2)[:,None]*np.clip(np.arange(n)/SR/.03,0,1)[:,None]
    r=sosfilt(butter(2,[150,3500],"band",fs=SR,output="sos"),r,axis=0); w=np.stack([fftconvolve(o[a:,c],r[:,c])[:len(o)-a] for c in (0,1)],1); m=slice(int(.2*SR),int(1.2*SR)); o[a:]+=(w*.9*np.sqrt((o[a:][m]**2).mean()/(w[m]**2).mean())).astype("f4")
    t=np.arange(len(o))/SR; o*=(np.sin(np.pi/2*np.clip(t/FI,0,1))**2*np.cos(np.pi/2*np.clip((t-fs)/fd,0,1))**2)[:,None]      # smooth fade in; the echo reaches silence as the logo appears
    raw=o.astype("<f4").tobytes(); IN=["-f","f32le","-ar",str(SR),"-ac","2","-i","-"]
    r=subprocess.run(["ffmpeg","-hide_banner",*IN,"-af","ebur128=peak=true","-f","null","-"],input=raw,capture_output=True).stderr.decode(); I=float(re.findall(r"I:\s+(-?[\d.]+) LUFS",r)[-1])
    subprocess.run(["ffmpeg","-y","-v","error","-i",V,*IN,"-map","0:v","-map","1:a","-c:v","copy","-af",f"volume={LUFS-I:.2f}dB,alimiter=limit=0.82:level=false:attack=3:release=60","-c:a","aac","-b:a","256k","-movflags","+faststart",f"{OUT}/elki_2026_recap_v16_{name}.mp4"],input=raw,check=True); print(name,"gain %.1f dB"%(LUFS-I))
