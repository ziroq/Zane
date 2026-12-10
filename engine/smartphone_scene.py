"""Procedural cinematic smartphone teardown. Run with Blender: blender -b --python engine/smartphone_scene.py."""
import bpy, math, os
from mathutils import Vector
from math import radians

OUT = os.environ.get("ZANE_FRAME_DIR", "out/frames")
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 288
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = os.path.join(OUT, "frame_")
scene.render.film_transparent = False
scene.world.color = (0.008, 0.012, 0.022)
scene.view_settings.view_transform = "AgX"
scene.render.image_settings.color_depth = "8"

def mat(name, color, metallic=0.0, rough=.35, transmission=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Metallic"].default_value=metallic
    bs.inputs["Roughness"].default_value=rough
    if "Transmission" in bs.inputs: bs.inputs["Transmission"].default_value=transmission
    return m

titanium=mat("Brushed titanium",(.30,.34,.39),.88,.23)
blackglass=mat("Obsidian display glass",(.008,.014,.023),.32,.12)
rear=mat("Satin graphite rear glass",(.035,.045,.060),.38,.20)
battery=mat("Battery graphite foil",(.10,.12,.15),.55,.30)
copper=mat("Copper flex circuits",(.60,.22,.075),.72,.28)
board=mat("Logic board green",(.025,.12,.09),.35,.32)
silver=mat("Machined aluminium",(.48,.53,.58),.82,.22)
lens=mat("Camera lens",(.005,.025,.05),.35,.08)
gold=mat("Contact gold",(.82,.53,.13),.8,.2)
rubber=mat("Dark polymer",(.018,.022,.028),.05,.48)
white=mat("Studio white",(.75,.82,.9),.1,.32)

def rounded_box(name, loc, scale, material, bevel=.06):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    mod=o.modifiers.new("Precision radiused edges","BEVEL"); mod.width=bevel; mod.segments=5
    o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return o

def cyl(name, loc, radius, depth, material, vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(material)
    bevel=o.modifiers.new("Edge glint","BEVEL"); bevel.width=.018; bevel.segments=3
    o.modifiers.new("Normals","WEIGHTED_NORMAL")
    return o

def animate_z(obj, z0, z1, start=1, peak=150, finish=288):
    obj.location.z=z0; obj.keyframe_insert(data_path="location",frame=start)
    obj.location.z=z1; obj.keyframe_insert(data_path="location",frame=peak)
    obj.location.z=z0; obj.keyframe_insert(data_path="location",frame=finish)

# Phone is modelled as a clean generic flagship-style device, not a manufacturer-specific CAD replica.
chassis=rounded_box("01 | Structural titanium mid-frame",(0,0,0),(2.25,4.55,.22),titanium,.20)
inner=rounded_box("Internal support plate",(0,0,.13),(2.05,4.30,.08),silver,.15)
back=rounded_box("02 | Rear glass panel",(0,0,-.18),(2.20,4.50,.075),rear,.19)
screen=rounded_box("03 | OLED display assembly",(0,0,.27),(2.12,4.42,.055),blackglass,.17)
# Screen highlight strip
rounded_box("Display reflection",(0,1.2,.302),(1.35,.025,.006),white,.01)
# Battery
bat=rounded_box("04 | Lithium-ion battery pack",(0,-.05,.25),(1.12,2.35,.13),battery,.12)
# Foil bands and connector
for y in (-.75,-.35,.05,.45,.85):
    rounded_box("Battery foil seam",(0,y,.322),(1.00,.012,.006),silver,.003)
rounded_box("Battery flex connector",(.40,1.18,.26),(.32,.16,.045),copper,.025)
# Logic board, shielding and chips
logic=rounded_box("05 | Main logic board",(.43,.75,.34),(.82,1.42,.10),board,.09)
for x,y,w,h in [(.20,.35,.32,.25),(.60,.90,.34,.42),(.25,1.18,.24,.20),(.68,.35,.22,.18)]:
    rounded_box("Shielded silicon package",(x,y,.405),(w,h,.055),silver,.025)
for i in range(8):
    cyl("Gold board contact",(.10+i*.085,1.50,.40),.025,.012,gold,16)
# Wireless charging coil: concentric rings
for r in (.48,.57,.66,.75):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.018,major_segments=96,minor_segments=10,location=(0,-.10,.37))
    bpy.context.object.name="06 | Wireless charging coil"; bpy.context.object.data.materials.append(copper)
# Camera cluster at upper left
for x,y,r in [(-.68,1.62,.19),(-.25,1.62,.19),(-.68,1.20,.19)]:
    cyl("Camera metal bezel",(x,y,.37),r,.09,silver)
    cyl("Optical lens",(x,y,.425),r*.76,.035,lens)
    cyl("Lens inner glass",(x,y,.447),r*.43,.012,blackglass)
# Speaker and haptic motor
speaker=rounded_box("07 | Loudspeaker module",(-.72,-1.72,.33),(.65,.36,.13),silver,.07)
for i in range(7):
    cyl("Speaker perforation",(-.94+i*.073,-1.72,.405),.018,.012,rubber,16)
motor=cyl("08 | Haptic vibration motor",(.72,-1.45,.37),.25,.12,silver)
# Charging port and flex cables
port=rounded_box("USB-C port",(0,-2.18,.02),(.52,.18,.16),rubber,.05)
flex=rounded_box("Interconnect flex cable",(-.58,.05,.40),(.13,1.25,.035),copper,.035)
# Screws and side buttons
for x in (-.91,.91):
    for y in (-1.85,1.85):
        cyl("Pentalobe fastener",(x,y,.18),.055,.035,gold,6)
for y in (-.8,.4,1.1):
    rounded_box("Side control",(1.14,y,.02),(.08,.34,.10),silver,.025)
# All detachable parts separate in a staged vertical exploded view and then return.
animate_z(back,-.18,-1.05,1,150,288)
animate_z(screen,.27,1.08,1,150,288)
animate_z(bat,.25,.62,1,150,288)
animate_z(logic,.34,.86,1,150,288)
animate_z(speaker,.33,.62,1,150,288)
animate_z(motor,.37,.65,1,150,288)
animate_z(flex,.40,.77,1,150,288)
animate_z(port,.02,-.35,1,150,288)
# Charging coil rings and lens modules lift with their own components.
for o in list(bpy.context.scene.objects):
    if o.name.startswith("06 | Wireless"): animate_z(o,o.location.z,.72,1,150,288)
    if o.name.startswith("Camera metal") or o.name.startswith("Optical lens") or o.name.startswith("Lens inner"):
        animate_z(o,o.location.z,.88,1,150,288)
# Small screw fasteners rise during the exploded reveal.
for o in list(bpy.context.scene.objects):
    if o.name.startswith("Pentalobe"): animate_z(o,o.location.z,1.25,1,150,288)

# Dark seamless studio floor and floating phone stage.
floor=rounded_box("Infinite studio plinth",(0,0,-1.55),(200,200,.12),rubber,.02)
def aim(obj, point):
    obj.rotation_euler=(Vector(point)-obj.location).to_track_quat("-Z","Y").to_euler()

bpy.ops.object.camera_add(location=(6,-8,7))
cam=bpy.context.object; cam.data.lens=55; scene.camera=cam
for frame,loc,target in [
    (1,(6,-8,7),(0,0,0)),
    (72,(4,-7,5),(0,0,.10)),
    (150,(5,-7,6),(0,0,.25)),
    (220,(3.4,-6,4.8),(0,0,.10)),
    (288,(6,-8,7),(0,0,0))]:
    cam.location=loc; aim(cam,target); cam.keyframe_insert(data_path="location",frame=frame); cam.keyframe_insert(data_path="rotation_euler",frame=frame)
# Smooth keyframes
for ob in [cam]+[o for o in scene.objects if o.animation_data]:
    if ob.animation_data:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation="BEZIER"
# Large softboxes, rim and top strip
def area(name, loc, power, size, color, target=(0,0,0)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l=bpy.context.object; l.name=name; l.data.energy=power; l.data.shape="DISK"; l.data.size=size; l.data.color=color; aim(l,target)
area("Key softbox",(-4,-4,7),1100,5,(.78,.86,1))
area("Warm rim",(4,2,5),1500,4,(1,.68,.42))
area("Top strip",(0,4,7),900,3,(.55,.72,1))
area("Front fill",(1,-6,2),500,4,(.8,.9,1))
scene.render.image_settings.file_format="PNG"
scene.frame_set(1)
bpy.ops.render.render(animation=True)
