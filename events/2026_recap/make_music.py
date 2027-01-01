# original music with ACE-Step 1.5 XL turbo (MIT; commercial use allowed):  gen.py out_prefix seconds style seed [seed...]
import torch,sys,time,soundfile as sf
from diffusers import AceStepPipeline
STY={"anthem":("exciting victorious feel-good anthem, instrumental, big bright piano riff, punchy live drums, stomps and claps, driving bass, soaring strings, bright triumphant brass, catchy memorable melody, high energy, forward-moving, joyful, uplifting, polished modern pop production","G major"),
     "pop":("energetic uplifting cinematic pop instrumental, euphoric rhythmic piano, plucky electric guitars, four-on-the-floor kick, claps, driving bass, shimmering synths, orchestral strings and horns hook, inspiring, triumphant, confident, exciting build-ups and drops, radio-quality mix","D major")}
LY="[Intro - energetic piano riff, claps]\n\n[Chorus - full band, big hook]\n\n[Verse - driving groove]\n\n[Build-up]\n\n[Chorus - bigger, brass and strings]\n\n[Break - drums and claps]\n\n[Final Chorus - biggest, triumphant]\n\n[Outro - final hit]"
pre,sec,style=sys.argv[1],float(sys.argv[2]),sys.argv[3]; torch.set_num_threads(4); t=time.time()
p=AceStepPipeline.from_pretrained("../ace",torch_dtype=torch.bfloat16,low_cpu_mem_usage=True); p.vae.to(torch.float32); p.vae.enable_tiling(); print("loaded",round(time.time()-t),flush=True)
for s in map(int,sys.argv[4:]):
    t=time.time()
    with torch.inference_mode():
        l=p(prompt=STY[style][0],lyrics="[Instrumental]\n"+LY,audio_duration=sec,bpm=100,keyscale=STY[style][1],timesignature="4",generator=torch.Generator().manual_seed(s),output_type="latent",
            callback_on_step_end=lambda P,i,tt,k:(print(" step",i,round(time.time()-t),flush=True),k)[1]).audios
        torch.save(l,f"{pre}_{style}_{s}.pt"); print("latent",l.shape,round(time.time()-t),flush=True)
        if l.shape[1]!=64: l=l.transpose(1,2)
        a=p.vae.decode(l.float()).sample[0]
    sf.write(f"{pre}_{style}_{s}.wav",(a/a.abs().max()*.95).T.numpy(),p.sample_rate); print("wrote",s,round(time.time()-t),flush=True)
