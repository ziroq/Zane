# Zane Documentary Factory

Free-first automated animation and video production using Blender, FFmpeg and Edge TTS.

## Existing documentary workflow
GitHub → Actions → **Zane Documentary Factory** → Run workflow.

## First product-animation prototype
GitHub → Actions → **Zane Smartphone Teardown Render** → Run workflow.
Download artifact **zane-smartphone-teardown**.

The first product scene is a procedural, generic flagship-style smartphone. It uses a continuous Blender 3D animation with a moving camera, physically based materials, a staged exploded view, and reassembly. It is not an exact iPhone CAD model and must not be described as one. Component placement is illustrative rather than a verified teardown of a specific model.

## Outputs
- `out/final_video.mp4`
- `out/thumbnail.png`
- `out/captions.srt`
- `out/production_report.json`

## Important limits
This prototype renders 3D animation, not live-action footage. The procedural geometry is a visual explainer, not engineering-accurate device documentation. GitHub-hosted runners have finite CPU time; Cycles rendering may take time. Verify the finished artifact visually before publishing.