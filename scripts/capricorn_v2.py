import bpy, math, random, os
from mathutils import Vector
from math import sin, cos, pi
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE'
s.render.resolution_x=540
s.render.resolution_y=960
s.render.resolution_percentage=100
s.render.fps=24
s.frame_end=240
s.world=bpy.data.worlds.new('Cosmos')
s.world.color=(.025,.035,.09)
def material(name,c,m=0,e=0):
 a=bpy.data.materials.new(name);a.use_nodes=True
 p=a.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1)
 p.inputs['Metallic'].default_value=m
 p.inputs['Roughness'].default_value=.25
 p.inputs['Emission Color'].default_value=(*c,1)
 p.inputs['Emission Strength'].default_value=e
 return a
gold=material('Gold',(.83,.48,.12),.8)
blue=material('Sapphire',(.025,.12,.35),.65)
star=material('Starlight',(.55,.75,1),0,3)
def sphere(loc,scale,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc)
 o=bpy.context.object;o.scale=scale;o.data.materials.append(mat)
 for p in o.data.polygons:p.use_smooth=True
 return o
planet=sphere((0,0,0),(1.2,1.2,1.2),blue)
rings=[]
for i in range(3):
 bpy.ops.mesh.primitive_torus_add(major_radius=1.65+i*.24,minor_radius=.035,major_segments=64,minor_segments=8)
 o=bpy.context.object;o.data.materials.append(gold);rings.append(o)
 for f in (1,120,240):
  o.rotation_euler=(.5+i*.35+f*.004,i*.7+f*.005,f*.013)
  o.keyframe_insert(data_path='rotation_euler',frame=f)
for i in range(12):
 a=i*pi/6
 sphere((2.4*cos(a),0,2.4*sin(a)),(.065,.065,.065),gold)
random.seed(42)
for i in range(65):
 r=random.uniform(.015,.035)
 sphere((random.uniform(-6,6),random.uniform(2,7),random.uniform(-9,9)),(r,r,r),star)
for loc,power,col in [((4,-4,5),1700,(1,.7,.3)),((-4,-3,1),1300,(.2,.5,1)),((0,4,3),2000,(1,.8,.5))]:
 bpy.ops.object.light_add(type='AREA',location=loc)
 o=bpy.context.object;o.data.energy=power;o.data.color=col;o.data.size=4
 o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add()
c=bpy.context.object;s.camera=c;c.data.lens=42
for f in (1,60,120,180,240):
 a=(f-1)/239*2*pi
 c.location=(1.8*sin(a),-10,1.2*cos(a))
 c.rotation_euler=(-c.location).to_track_quat('-Z','Y').to_euler()
 c.keyframe_insert(data_path='location',frame=f)
 c.keyframe_insert(data_path='rotation_euler',frame=f)
s.render.image_settings.file_format='PNG'
s.render.filepath=os.path.abspath('frames/')+'/'
bpy.ops.render.render(animation=True)
