"""Synthesises a score (drone, bells, sea, drum hits) with ffmpeg and mixes it under narration.wav -> mix.wav."""
import json, subprocess
m = json.load(open("lines.json")); T = m["total"]; PH = [p["start"] for p in m["phrases"]]
S2, S3, S4 = 12.2, 22.0, 31.1
def boom(t0, a):
    t0 = round(t0, 2)  # pitched-down kick with a long tail
    return f"if(gte(t,{t0}),{a}*sin(2*PI*(55-25*min(t-{t0},1))*(t-{t0}))*exp(-2.2*(t-{t0})),0)"
def bell(t0, a):
    t0 = round(t0, 2)
    return (f"if(gte(t,{t0}),{a}*(sin(2*PI*523*(t-{t0}))+0.5*sin(2*PI*1046*(t-{t0}))+0.25*sin(2*PI*1570*(t-{t0})))*exp(-1.1*(t-{t0})),0)")
drone = "0.22*(sin(2*PI*55*t)+0.6*sin(2*PI*82.41*t)+0.35*sin(2*PI*110*t)+0.2*sin(2*PI*164.8*t))*(0.75+0.25*sin(2*PI*0.12*t))"
denv = f"if(lt(t,{S3}),0.45,if(lt(t,{S4}),0.45+0.05*(t-{S3}),if(lt(t,{PH[12]}),0.95,0.95-0.06*(t-{PH[12]}))))"
hits = "+".join([boom(PH[9]-0.05, 0.7), boom(PH[11]-0.08, 1.0), boom(PH[11]+0.5, 0.45), boom(PH[13]+1.0, 0.6)])
bells = "+".join([bell(S2+0.3, 0.12), bell(S2+3.6, 0.09), bell(S2+7.0, 0.07)])
fc = (f"aevalsrc='{drone}':d={T}:s=48000,volume='{denv}':eval=frame,lowpass=f=900[dr];"
      f"aevalsrc='{hits}':d={T}:s=48000[hi];"
      f"aevalsrc='{bells}':d={T}:s=48000,aecho=0.8:0.7:180|420:0.35|0.2[be];"
      f"anoisesrc=color=brown:amplitude=0.6:d={S4-S3+1.5:.2f}:r=48000,lowpass=f=450,"
      f"volume='0.55+0.45*sin(2*PI*0.18*t)':eval=frame,afade=t=in:d=2,afade=t=out:st={S4-S3-0.5:.2f}:d=2,adelay={int(S3*1000)}:all=1[sea];"
      f"[dr][hi][be][sea]amix=inputs=4:normalize=0,volume=0.55[score];"
      f"[0:a]aresample=48000,volume=1.15,asplit=2[nar][key];"
      f"[score][key]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=400[duck];"
      f"[duck][nar]amix=inputs=2:normalize=0,alimiter=limit=0.95[out]")
subprocess.run(["ffmpeg","-loglevel","error","-y","-i","narration.wav","-filter_complex",fc,"-map","[out]","-t",str(T),"mix.wav"], check=True)
print("mix.wav", T)
