# Zane Documentary Factory

Free-first pipeline for title ideation, animated Blender 3D shots, narration, captions, sound mix, thumbnail and final MP4.

## Run
GitHub → Actions → **Zane Documentary Factory** → Run workflow. Keep the project path as \`projects/moon_recession/project.json\`. Download artifact **zane-finished-documentary**.

## Modules
- \`engine/title_intelligence.py\`: generates title candidates and scores clarity, relevance, curiosity, stakes, specificity, thumbnail potential and promise accuracy. Editorial heuristic only, not a view prediction.
- \`engine/blender_scene.py\`: animated Earth/Moon scenes rendered with Blender Eevee.
- \`engine/render.py\`: Edge TTS narration, Blender shot rendering, scene assembly, timed ASS captions, original synthesized ambient bed and MP4 export.
- \`engine/thumbnail.py\`: 16:9 thumbnail.
- \`engine/validate_project.py\`: validates project structure.

## Reality checks
Blender creates procedural 3D animation, not photorealistic live-action footage. Real footage requires a separate licensed-media ingestion module. Edge TTS is online and can be rate-limited. GitHub runners have finite runtime. No title formula guarantees virality; evaluate real click-through, retention and satisfaction after publishing. Verify factual claims and rights before publication.

## Outputs
\`out/final_video.mp4\`, \`out/thumbnail.png\`, \`out/captions.ass\`, \`out/production_report.json\`, \`projects/moon_recession/title_report.json\`.
