#!/usr/bin/env python3
import argparse,asyncio,json,pathlib,re,shutil,subprocess,sys
import edge_tts
ROOT=pathlib.Path(__file__).resolve().parents[1]
def run(c):subprocess.run([str(x) for x in c],check=True)
def duration(p):
 return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(p)],text=True).strip())
async def speak(t,v,p):await edge_tts.Communicate(t,v).save(str(p))
def stamp(t):return f"0:{int(t//60):02d}:{t%60:05.2f}"
def main():
 ap=argparse.ArgumentParser();ap.add_argument("project",nargs="?",default="projects/moon_recession/project.json");ap.add_argument("--skip-title-engine",action="store_true");a=ap.parse_args()
 data=json.loads(pathlib.Path(a.project).read_text());out=ROOT/"out";sd=out/"scenes";ad=out/"audio";sd.mkdir(parents=True,exist_ok=True);ad.mkdir(parents=True,exist_ok=True)
 if not a.skip_title_engine:run([sys.executable,ROOT/"engine/title_intelligence.py",a.project])
 blender=shutil.which("blender")
 if not blender:raise SystemExit("Blender not found on PATH.")
 voice=data.get("voice","en-US-AndrewNeural");shots=[];audios=[];durations=[];report={"project_id":data["project_id"],"title":data["title"],"render_engine":"Blender Eevee + FFmpeg","shots":[],"limitations":["Procedural animated 3D is not photorealistic live-action footage.","Edge TTS is an online service and may be rate-limited."]}
 for i,sc in enumerate(data["scenes"]):
  au=ad/f"voice_{i:03}.mp3";vi=sd/f"shot_{i:03}.mp4";frame_dir=sd/f"frames_{i:03}";frame_dir.mkdir(parents=True,exist_ok=True);frame_prefix=frame_dir/"frame_"
  for stale in frame_dir.glob("frame_*.png"):stale.unlink()
  asyncio.run(speak(sc["narration"],voice,au));d=max(2.4,duration(au)+.35);durations.append(d);audios.append(au)
  run([blender,"-b","--python",ROOT/"engine/blender_scene.py","--","--index",i,"--duration",f"{d:.2f}","--output",frame_prefix])
  run(["ffmpeg","-y","-hide_banner","-loglevel","error","-framerate","24","-start_number","1","-i",str(frame_prefix)+"%04d.png","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",vi])
  if not vi.exists() or vi.stat().st_size<5000:raise RuntimeError(f"Missing encoded Blender clip: {vi}")
  shots.append(vi);report["shots"].append({"scene":i+1,"duration":round(d,2),"caption":sc["caption"],"visual_brief":sc["visual"],"frame_sequence":str(frame_dir.relative_to(ROOT))})
 ass=out/"captions.ass";header="""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Main,DejaVu Sans,48,&H0000DFFF,&H0000DFFF,&HCC000000,&H66000000,1,0,0,0,100,100,0,0,1,4,1,2,50,50,145,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
 cur=0;events=[]
 for sc,d in zip(data["scenes"],durations):
  words=re.sub(r"[{}]","",sc["caption"]).upper().split();lines=[];line=""
  for w in words:
   if len(line)+len(w)+1>22 and line:lines.append(line);line=w
   else:line=(line+" "+w).strip()
  if line:lines.append(line)
  caption_text=r"\N".join(lines[:2]);events.append(f"Dialogue: 0,{stamp(cur+.1)},{stamp(cur+d-.08)},Main,,0,0,0,,{caption_text}");cur+=d
 ass.write_text(header+"\n".join(events)+"\n")
 concat=out/"concat.txt";concat.write_text("".join(f"file '{x.resolve()}'\n" for x in shots));silent=out/"picture.mp4"
 run(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","concat","-safe","0","-i",concat,"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",silent])
 # Concatenate all scene narration and create a quiet original synthetic ambient bed.
 args=[]
 for f in audios:args+=["-i",f]
 filt="".join(f"[{i}:a]" for i in range(len(audios)))+f"concat=n={len(audios)}:v=0:a=1[n]"
 narr=out/"narration.wav";run(["ffmpeg","-y","-hide_banner","-loglevel","error",*args,"-filter_complex",filt,"-map","[n]","-ac","2",narr])
 music=out/"ambient.wav";total=sum(durations)
 run(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","lavfi","-i",f"sine=frequency=55:duration={total}","-f","lavfi","-i",f"sine=frequency=82:duration={total}","-filter_complex","[0:a]volume=.055[a];[1:a]volume=.025[b];[a][b]amix=inputs=2,lowpass=f=180[m]","-map","[m]","-ac","2",music])
 final=out/"final_video.mp4";run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",silent,"-i",narr,"-i",music,"-filter_complex","[1:a]volume=1[v];[2:a]volume=.30[m];[v][m]amix=inputs=2:duration=first[a]","-vf",f"ass={ass.as_posix()}","-map","0:v","-map","[a]","-c:v","libx264","-preset","medium","-crf","19","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",final])
 report.update({"final_video":"out/final_video.mp4","duration_seconds":round(duration(final),2),"captions":"Burned-in ASS subtitles","audio":"Edge TTS narration plus synthesized ambient bed","thumbnail":"out/thumbnail.png"})
 (out/"production_report.json").write_text(json.dumps(report,indent=2));print("FINAL:",final,"duration:",report["duration_seconds"])
if __name__=="__main__":main()
