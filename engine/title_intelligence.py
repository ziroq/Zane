#!/usr/bin/env python3
import argparse,json,pathlib,re
RULES=[("curiosity",r"\b(why|how|what happens|what if|can |mystery|truth|proof|really)\b",8),("stakes",r"\b(escape|disappear|collapse|survive|destroy|change|lose|save|impossible)\b",7),("specificity",r"\b\d[\d,.]*\s?(%|km|miles?|years?|days?|hours?|cm|meters?)?\b",7),("contrast",r"\b(vs|but|instead|actually|never|only|yet)\b",6),("visual",r"\b(earth|moon|sun|ocean|space|black hole|planet|volcano|ice|mountain|deep|giant)\b",6),("action",r"\b(moving|escaping|falling|building|testing|measuring|finding|breaking|changing)\b",6)]
def score(t,topic):
 w=re.findall(r"[A-Za-z0-9']+",t); low=t.lower(); d={k:(v if re.search(p,low) else 0) for k,p,v in RULES}
 clarity=15 if 5<=len(w)<=11 else 9
 clarity+=3 if len(t)<=62 else (-4 if len(t)>75 else 0)
 terms=[x.lower() for x in re.findall(r"\w+",topic) if len(x)>3]
 relevance=min(10,3*sum(x in low for x in terms))
 thumb=min(15,d["visual"]+d["action"]+(4 if len(w)<=9 else 0))
 accuracy=10
 if any(x in low for x in ["scientists finally discovered","they don't want you to know","will destroy earth"]): accuracy-=5
 total=min(100,clarity+relevance+sum(d.values())+thumb+accuracy)
 return {"title":t,"score":total,"breakdown":{"clarity":clarity,"topic_relevance":relevance,**d,"thumbnail_potential":thumb,"promise_accuracy":accuracy}}
def main():
 p=argparse.ArgumentParser();p.add_argument("project",nargs="?",default="projects/moon_recession/project.json");p.add_argument("--count",type=int,default=30);a=p.parse_args()
 path=pathlib.Path(a.project);data=json.loads(path.read_text());topic=data.get("topic",data.get("title","Untitled topic"));s=data.get("subject","the subject")
 candidates=[data.get("title","")]
 candidates += [f"{s} Is Not What You Think",f"Why {s} Is Slowly Changing",f"What Happens When {s} Changes?",f"The Hidden Force Behind {s}",f"How Do We Really Know {s}?",f"The Strange Thing Happening To {s}",f"{s}: The Evidence",f"What If {s} Suddenly Changed?",f"The Mystery Behind {s}",f"The Real Reason {s} Keeps Changing",f"Scientists Can Measure {s} — Here's How",f"{s} Is Moving. Here's The Proof",f"One Small Change Is Reshaping {s}",f"The Biggest Misunderstanding About {s}",f"Could {s} Change Our Future?",f"What {s} Is Doing Right Now",f"The Surprising Science Of {s}",f"Why {s} Doesn't Behave As Expected",f"{s}: What The Measurements Reveal",f"How {s} Could Change Everything"]
 unique=list(dict.fromkeys(x.strip() for x in candidates if x.strip()))
 ranked=sorted((score(x,topic) for x in unique),key=lambda x:x["score"],reverse=True)
 report={"topic":topic,"scoring_note":"Editorial heuristic only; not a prediction of views or a YouTube ranking factor.","recommended_title":ranked[0]["title"],"candidates":ranked[:a.count]}
 out=path.parent/"title_report.json";out.write_text(json.dumps(report,indent=2))
 print("TOP TITLE:",report["recommended_title"])
 for i,x in enumerate(ranked[:a.count],1):print(f"{i:02d}. {x['score']}/100 {x['title']}")
 print("REPORT:",out)
if __name__=="__main__":main()
