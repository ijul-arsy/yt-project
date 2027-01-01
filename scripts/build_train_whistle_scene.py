import bpy, math, os
from mathutils import Vector
from math import sin, cos, pi
OUT=os.environ.get("OUT_DIR","out")
os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for d in bpy.data.materials: bpy.data.materials.remove(d)
def mat(n,c,rough=0.8,metal=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 bs=m.node_tree.nodes.get("Principled BSDF"); bs.inputs["Base Color"].default_value=(*c,1); bs.inputs["Roughness"].default_value=rough; bs.inputs["Metallic"].default_value=metal
 return m
brick=mat("Warm station brick",(0.38,.12,.075)); cream=mat("Ivory plaster",(.78,.67,.48)); roof=mat("Slate blue roof",(.045,.09,.15)); navy=mat("Locomotive enamel",(.018,.065,.12),.3,.35); gold=mat("Brass trim",(.72,.43,.12),.28,.7); iron=mat("Rail iron",(.08,.09,.1),.35,.8); wood=mat("Weathered timber",(.28,.14,.065)); grass=mat("Meadow",(.12,.27,.09)); leaf=mat("Tree foliage",(.07,.2,.08)); stone=mat("Mountain rock",(.24,.29,.31)); sky=mat("Sky",(.34,.55,.72)); glass=mat("Window glass",(.07,.19,.25),.2,.2); smoke=mat("Steam",(.8,.84,.86),1)
def cube(n,loc,scale,ma,bev=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(ma)
 if bev: mod=o.modifiers.new("Soft crafted edges","BEVEL"); mod.width=bev; mod.segments=2; o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
 return o
def cyl(n,loc,r,depth,ma,rot=(0,0,0),verts=24):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc,rotation=rot); o=bpy.context.object; o.name=n; o.data.materials.append(ma); return o
def uv(n,loc,scale,ma):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1,location=loc); o=bpy.context.object; o.name=n; o.scale=scale; o.data.materials.append(ma); return o
def beam(n,a,b,r,ma):
 mid=(Vector(a)+Vector(b))/2; v=Vector(b)-Vector(a); o=cyl(n,mid,r,v.length,ma); o.rotation_mode='QUATERNION'; o.rotation_quaternion=v.to_track_quat('Z','Y'); return o
# landscape
cube("Valley meadow",(0,0,-.55),(44,48,.7),grass)
for i in range(11):
 x=-22+i*4.4
 uv("Layered distant valley hill",(x,19+sin(i)*2,1.8+sin(i*1.7)*1.4),(5.8,4.2,3.5),stone if i%3 else leaf)
# rocky ridge silhouettes
for i in range(9):
 x=-22+i*5.5
 uv("Far mountain ridge",(x,24,5+sin(i*1.2)*2),(6,3.5,5+((i%3)*1.2)),stone)
# trees, varied trunks/canopies
for i in range(34):
 x=-19+(i*7.31)%38; y=7+(i*3.17)%18
 if abs(x)<7 and y<15: continue
 h=2.5+(i%4)*.45
 cyl("Tree trunk",(x,y,h*.45),.18,h*.9,wood)
 for j in range(3):
  uv("Layered pine canopy",(x+(j-1)*.18,y,h*.75+j*.52),(1.0-j*.12,.9-j*.1,1.15-j*.13),leaf)
# tracks
for y in [-1.05,1.05]:
 cube("Steel rail",(0,y,-.05),(38,.16,.22),iron,.035)
for x in range(-19,20):
 cube("Wooden sleeper",(x,0,-.2),(1.05,2.9,.18),wood,.035)
# ballast stones
for i in range(180):
 x=-19+(i*1.618)%38; y=-1.8+(i*2.37)%3.6
 uv("Track ballast",(x,y,-.31),(.16,.12,.09),stone)
# station building behind platform
cube("Station main masonry",(0,7,2.3),(13,4.8,4.6),brick,.12)
cube("Station plaster band",(0,4.54,3.75),(13.1,.12,.28),cream,.025)
# pitched roof
for side in [-1,1]:
 beam("Station roof slope",(-6.8,7,4.5),(0,7+side*3.1,6.0),.22,roof)
 beam("Station roof slope",(0,7+side*3.1,6),(6.8,7,4.5),.22,roof)
# windows and door
for x in [-4.6,-2.3,2.3,4.6]:
 cube("Window recess",(x,4.48,2.55),(1.35,.12,1.65),cream,.04)
 cube("Blue window",(x,4.39,2.55),(1.08,.06,1.38),glass,.02)
 cube("Window mullion",(x,4.34,2.55),(.07,.04,1.4),gold)
 cube("Window crossbar",(x,4.34,2.55),(1.1,.04,.07),gold)
cube("Station entrance",(0,4.45,1.45),(1.5,.18,2.7),wood,.04)
cube("Platform",(0,1.9,-.18),(18,3.4,.38),cream,.06)
for x in range(-8,9):
 cube("Platform paving joint",(x,1.9,.02),(.025,3.25,.015),wood)
# sign
cube("Station signboard",(0,4.25,4.05),(4.2,.16,.65),wood,.05)
# sign lettering
def text_obj(body,loc,size,ma):
 cu=bpy.data.curves.new(body,'FONT'); cu.body=body; cu.size=size; cu.extrude=.006; ob=bpy.data.objects.new(body,cu); bpy.context.collection.objects.link(ob); ob.location=loc; ob.rotation_euler=(pi/2,0,0); ob.data.materials.append(ma)
text_obj("VALLEY   STATION",(-1.8,4.14,3.9),.34,cream)
# platform furniture
for x in [-6,6]:
 cube("Bench seat",(x,1.5,.62),(2,.48,.16),wood,.06)
 for dx in [-.75,.75]: cube("Bench leg",(x+dx,1.5,.3),(.13,.4,.6),iron)
 cyl("Platform lamp post",(x,2.7,1.75),.07,3.3,iron)
 uv("Warm lantern",(x,2.7,3.45),(.25,.25,.32),gold)
# train locomotive along x axis
cube("Locomotive boiler",(0,-.1,1.55),(5.8,1.55,1.5),navy,.22)
cyl("Boiler front",(3,-.1,1.55),.76,.55,navy,(0,pi/2,0),32)
cyl("Smokebox rim",(3.3,-.1,1.55),.82,.16,gold,(0,pi/2,0),32)
cube("Cab body",(-2.55,-.1,2.1),(1.75,1.6,2.4),navy,.12)
cube("Cab window",(-2.55,-.93,2.55),(.9,.04,.85),glass,.02)
cyl("Funnel",(1.6,-.1,2.65),.28,.95,iron)
cyl("Funnel lip",(1.6,-.1,3.12),.39,.14,gold)
cube("Cowcatcher",(3.35,-.1,.55),(.8,1.55,.45),iron,.05)
for x in [-2.4,-.7,1.1,2.3]:
 cyl("Driving wheel",(x,-.93,.68),.62,.2,iron,(pi/2,0,0),32)
 cyl("Brass wheel hub",(x,-1.06,.68),.18,.08,gold,(pi/2,0,0))
 beam("Connecting rod",( -2.4,-1.08,.68),(2.3,-1.08,.68),.07,gold)
# carriage
cube("Passenger carriage",( -7,-.1,1.65),(7,1.8,2.5),navy,.16)
for x in [-9.7,-8.2,-6.7,-5.2,-3.7]:
 cube("Carriage window",(x,-1.03,2.0),(.85,.05,.8),glass,.03)
 cube("Carriage gold window frame",(x,-1.07,2.0),(.96,.035,.9),gold,.035)
for x in [-9,-5]:
 cyl("Carriage wheel",(x,-.95,.55),.48,.2,iron,(pi/2,0,0),24)
# cargo crate
cube("Aged wooden crate",(4.3,1.6,.55),(1.2,1.1,1.1),wood,.06)
for z in [.12,.45,.78]:
 cube("Crate plank seam",(4.3,1.03,z),(1.1,.025,.035),gold)
# trees foreground tufts and rocks
for i in range(60):
 x=-18+(i*3.91)%36; y=-5-(i*1.37)%8
 uv("Meadow flower and grass clump",(x,y,-.12),(.22,.18,.25),leaf)
# 2D illustrated cutout characters: flat graphic silhouettes facing the camera.
# Character art is intentionally separate from the 3D environment.
outline=mat("Ink outline - near black",(.035,.025,.04),.95)
skin=mat("Warm illustrated skin",(.92,.68,.48)); coat=mat("Driver midnight coat",(.025,.055,.14)); red=mat("Station master wine coat",(.48,.055,.045))
white=mat("Warm ivory shirt",(.96,.9,.72)); eye=mat("Ink facial features",(.025,.018,.025))
def flat_disc(name,x,y,z,rx,rz,ma,depth=.025):
    o=uv(name,(x,y,z),(rx,depth,rz),ma); return o
def flat_poly(name,pts,y,ma):
    verts=[(x,y,z) for x,z in pts]; mesh=bpy.data.meshes.new(name+" mesh"); mesh.from_pydata(verts,[],[list(range(len(verts)))]); mesh.materials.append(ma)
    ob=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(ob)
    # Turn the illustrated plane toward the camera while preserving vertical.
    ob.rotation_euler[2]=math.radians(153.435); return ob
def stroke(name,pts,y,ma,width=.055):
    cu=bpy.data.curves.new(name,"CURVE"); cu.dimensions="3D"; cu.bevel_depth=width; cu.bevel_resolution=3
    sp=cu.splines.new("POLY"); sp.points.add(len(pts)-1)
    for p,(x,z) in zip(sp.points,pts): p.co=(x,y,z,1)
    ob=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(ma)
def person(name,x,y,uniform,scale=1,hat=False):
    # Thick ink contour, flat filled body, oversized expressive face and separate limbs.
    stroke(name+" legs ink",[(x-.16*scale,.95*scale),(x-.23*scale,.18),(x-.28*scale,.10),(x-.38*scale,.12)],y,outline,.075*scale)
    stroke(name+" legs ink",[(x+.16*scale,.95*scale),(x+.23*scale,.18),(x+.32*scale,.12)],y,outline,.075*scale)
    stroke(name+" arms ink",[(x-.30*scale,1.82*scale),(x-.52*scale,1.48*scale),(x-.56*scale,1.22*scale)],y,outline,.075*scale)
    stroke(name+" arms ink",[(x+.30*scale,1.82*scale),(x+.53*scale,1.48*scale),(x+.58*scale,1.35*scale)],y,outline,.075*scale)
    flat_poly(name+" torso ink",[(x-.34*scale,.98*scale),(x+.34*scale,.98*scale),(x+.39*scale,1.78*scale),(x+.25*scale,1.95*scale),(x-.25*scale,1.95*scale),(x-.39*scale,1.78*scale)],y-.04,outline)
    flat_poly(name+" uniform fill",[(x-.29*scale,1.02*scale),(x+.29*scale,1.02*scale),(x+.33*scale,1.76*scale),(x+.22*scale,1.88*scale),(x-.22*scale,1.88*scale),(x-.33*scale,1.76*scale)],y-.075,uniform)
    flat_disc(name+" head ink",x,y-.09,2.27*scale,.43*scale,.45*scale,outline)
    flat_disc(name+" face",x,y-.13,2.29*scale,.365*scale,.385*scale,skin)
    # eyes and brows are intentionally graphic, not realistic 3D features
    for dx in [-.14,.14]:
        flat_disc(name+" eye",x+dx*scale,y-.19,2.34*scale,.045*scale,.075*scale,eye,.018)
        stroke(name+" brow",[(x+(dx-.06)*scale,2.48*scale),(x+(dx+.045)*scale,2.50*scale)],y-.21,outline,.025*scale)
    stroke(name+" smile",[(x-.10*scale,2.13*scale),(x,2.09*scale),(x+.10*scale,2.13*scale)],y-.22,outline,.018*scale)
    if hat:
        flat_poly(name+" cap ink",[(x-.43*scale,2.55*scale),(x-.28*scale,2.83*scale),(x+.22*scale,2.84*scale),(x+.43*scale,2.58*scale)],y-.16,outline)
        flat_poly(name+" cap fill",[(x-.37*scale,2.58*scale),(x-.25*scale,2.78*scale),(x+.20*scale,2.79*scale),(x+.37*scale,2.60*scale)],y-.19,gold)
person("Young train driver",-5,-3.1,coat,1.05,True)
person("Station master",5,-3.1,red,1.0,False)
# whistle prop: bright blue, deliberately readable against the illustrated hand.
beam("Bright blue conductor whistle",(-4.45,-3.25,1.55),(-4.05,-3.25,1.62),.075,mat("Whistle vivid blue",(.02,.28,.9),.25,.5))
# clouds
for i in range(12):
 x=-18+i*3.3; z=10+sin(i*2)*1.2
 uv("Soft valley cloud",(x,20,z),(2.4,1.2,.65),smoke)
# lighting/world
world=bpy.data.worlds.new("Soft cloudy valley daylight") if not bpy.data.worlds else bpy.data.worlds[0]
bpy.context.scene.world=world; world.use_nodes=True; world.node_tree.nodes["Background"].inputs[0].default_value=(.32,.48,.62,1); world.node_tree.nodes["Background"].inputs[1].default_value=.7
ld=bpy.data.lights.new("Large soft sun","AREA"); lo=bpy.data.objects.new("Large soft sun",ld); bpy.context.collection.objects.link(lo); lo.location=(-8,-10,16); ld.energy=1900; ld.shape='DISK'; ld.size=12
# camera
camd=bpy.data.cameras.new("Vertical cinematic camera"); cam=bpy.data.objects.new("Vertical cinematic camera",camd); bpy.context.collection.objects.link(cam)
cam.location=(12,-24,12); target=Vector((0,3,2.4)); cam.rotation_euler=(target-Vector(cam.location)).to_track_quat('-Z','Y').to_euler(); camd.lens=48; bpy.context.scene.camera=cam
scene=bpy.context.scene; scene.render.engine='BLENDER_EEVEE'; scene.eevee.taa_render_samples=32
scene.render.resolution_x=720; scene.render.resolution_y=1280; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.filepath=os.path.join(OUT,"train-whistle-scene-preview.png")
scene.view_settings.view_transform='AgX'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"train-whistle-scene-v1.blend"))
bpy.ops.render.render(write_still=True)
