import json,pathlib,sys
d=json.loads(pathlib.Path(sys.argv[1] if len(sys.argv)>1 else "projects/moon_recession/project.json").read_text())
for k in ("project_id","title","thumbnail_text","hook","scenes"):
 if not d.get(k):raise SystemExit("Missing "+k)
if len(d["scenes"])<8:raise SystemExit("At least 8 scenes required")
for i,s in enumerate(d["scenes"],1):
 for k in ("narration","caption","visual"):
  if not s.get(k):raise SystemExit(f"Scene {i} missing {k}")
print("VALID:",d["project_id"],len(d["scenes"]),"scenes")
