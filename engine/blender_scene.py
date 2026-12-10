"""Animated Earth/Moon 3D shot renderer. CLI args follow --."""
import bpy,sys,math,argparse
from mathutils import Vector
def args():
 p=argparse.ArgumentParser();p.add_argument("--index",type=int,default=0);p.add_argument("--duration",type=float,default=4);p.add_argument("--output",required=True);return p.parse_args(sys.argv[sys.argv.index("--")+1:])
def material(n,c,em=0):
 # Workbench uses material diffuse_color directly; no shader nodes or GPU renderer required.
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);return m
def sphere(n,loc,r,ma):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=r,location=loc);o=bpy.context.object;o.name=n;o.data.materials.append(ma)
 for f in o.data.polygons:f.use_smooth=True
 return o
def main():
 a=args();bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False);s=bpy.context.scene
 # Workbench is a CPU-friendly renderer for these procedural geometry scenes.
 s.render.engine="BLENDER_WORKBENCH"
 s.display.shading.light="STUDIO"
 s.display.shading.color_type="MATERIAL"
 s.display.shading.show_shadows=True
 s.display.shading.show_cavity=True
 s.display.shading.cavity_type="BOTH"
 s.display.shading.cavity_ridge_factor=1.25
 s.display.shading.cavity_valley_factor=1.0
 s.display.shading.background_type="WORLD"
 s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100;s.render.fps=24;s.frame_start=1;s.frame_end=max(24,int(a.duration*24))
 s.world.color=(.001,.003,.012)
 earth=sphere("Earth",(0,0,0),2.2,material("Ocean",(.015,.10,.34)))
 moon=sphere("Moon",(3.7,0,0),.62,material("Lunar surface",(.35,.35,.33)))
 moon.location=(3.5,0,0);moon.keyframe_insert(data_path="location",frame=1);moon.location=(4.1,.3,0);moon.keyframe_insert(data_path="location",frame=s.frame_end)
 earth.rotation_euler[2]=0;earth.keyframe_insert(data_path="rotation_euler",frame=1);earth.rotation_euler[2]=.25;earth.keyframe_insert(data_path="rotation_euler",frame=s.frame_end)
 cyan=material("Laser cyan",(.02,.55,1),3);gold=material("Signal gold",(1,.38,.025),2)
 bpy.ops.mesh.primitive_torus_add(major_radius=3.3,minor_radius=.018,major_segments=128,location=(0,0,-.2),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(cyan)
 bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.025,depth=3.1,location=(1.6,-.1,.6),rotation=(0,math.pi/2,0));beam=bpy.context.object;beam.data.materials.append(gold if a.index%3==1 else cyan);beam.scale.x=1;beam.keyframe_insert(data_path="scale",frame=1);beam.scale.x=.1;beam.keyframe_insert(data_path="scale",frame=s.frame_end)
 if a.index%3==2:
  bpy.ops.mesh.primitive_torus_add(major_radius=.95,minor_radius=.035,location=(3.6,0,.7));bpy.context.object.data.materials.append(gold)
 star=material("Star light",(.5,.7,1),2)
 for i in range(90):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=6,radius=.018+(i%3)*.008,location=(((i*37)%19-9)*.9,((i*61)%23-11)*.8,-3.5-(i%5)*.3));bpy.context.object.data.materials.append(star)
 # Give every shot a different visual emphasis instead of repeating one static composition.
 mode=a.index%5
 if mode==0:
  # Close lunar terrain: crater bowls around the visible near-side edge.
  for j in range(7):
   x=3.55+math.cos(j*math.tau/7)*.43; z=math.sin(j*math.tau/7)*.43
   bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.09+(j%3)*.025,location=(x,-.56,z))
   bpy.context.object.data.materials.append(material("Crater shadow",(.10,.10,.105)))
 elif mode==1:
  # Retroreflector array: gold corner-cube style panel on the lunar surface.
  for j in range(4):
   bpy.ops.mesh.primitive_cube_add(size=.22,location=(3.6+j*.17,-.62,.08))
   ob=bpy.context.object;ob.scale=(.08,.035,.08);ob.data.materials.append(gold)
 elif mode==2:
  # Measurement ticks along the Earth-Moon baseline.
  for j in range(9):
   bpy.ops.mesh.primitive_cube_add(size=1,location=(-1.7+j*.62,-.18,-.25))
   ob=bpy.context.object;ob.scale=(.018,.018,.10 if j%2 else .22);ob.data.materials.append(gold)
 elif mode==3:
  # A rising data-bar sequence to visualize repeated ranging measurements.
  for j in range(7):
   bpy.ops.mesh.primitive_cube_add(size=1,location=(-2.0+j*.32,-.1,-1.15+j*.035))
   ob=bpy.context.object;ob.scale=(.11,.08,.20+j*.12);ob.data.materials.append(cyan)
 elif mode==4:
  # Tidal bulge markers on the Earth-facing side.
  for x in (-1.75,1.75):
   sphere("Tidal bulge",(x,-.35,.0),.48,material("Tidal highlight",(.025,.22,.48),.35))
 bpy.ops.object.camera_add(location=(0,-9,4.4));cam=bpy.context.object;cam.data.lens=42+(a.index%4)*5;cam.rotation_euler=(Vector((.5,0,0))-cam.location).to_track_quat("-Z","Y").to_euler();cam.location=(-.35,-9,4.4);cam.keyframe_insert(data_path="location",frame=1);cam.location=(.6,-8.2,3.8);cam.keyframe_insert(data_path="location",frame=s.frame_end);s.camera=cam
 bpy.ops.object.light_add(type="AREA",location=(-4,-4,6));bpy.context.object.data.energy=1600;bpy.context.object.data.shape="DISK";bpy.context.object.data.size=6
 bpy.ops.object.light_add(type="POINT",location=(4,2,1));bpy.context.object.data.energy=100
 # Blender 5.x outputs numbered PNG frames; FFmpeg encodes the movie outside Blender.
 s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGB";s.render.filepath=a.output;s.frame_set(1);bpy.ops.render.render(animation=True)
if __name__=="__main__":main()
