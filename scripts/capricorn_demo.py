import bpy, math, random
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE'
s.render.resolution_x=1080
s.render.resolution_y=1920
s.render.resolution_percentage=100
s.render.fps=30
s.frame_end=1800
s.world=bpy.data.worlds.new('Night')
s.world.color=(.015,.02,.06)
def mat(name,color,metal=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=.27
 return m
gold=mat('Gold',(.8,.43,.09),.8)
bpy.ops.mesh.primitive_torus_add(major_radius=2.2,minor_radius=.07,rotation=(math.pi/2,0,0))
ring=bpy.context.object; ring.data.materials.append(gold)
bpy.ops.object.text_add(location=(0,0,0),rotation=(math.pi/2,0,0))
t=bpy.context.object;t.data.body='OGLAK';t.data.align_x='CENTER';t.data.align_y='CENTER';t.data.size=.9;t.data.extrude=.09;t.data.bevel_depth=.025;t.data.materials.append(gold)
random.seed(19)
star=mat('Stars',(.65,.8,1))
for i in range(90):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=random.uniform(.015,.045),location=(random.uniform(-5,5),random.uniform(1,4),random.uniform(-8,8)))
 bpy.context.object.data.materials.append(star)
for loc,power,col in [((3,-4,5),1800,(1,.7,.35)),((-4,-2,1),1300,(.3,.5,1)),((0,3,3),1000,(1,.8,.4))]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.color=col;o.data.shape='DISK';o.data.size=5;o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-12,0));c=bpy.context.object;s.camera=c;c.rotation_euler=(Vector((0,0,0))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=43
for f,a in [(1,-.15),(450,.15),(900,-.15),(1350,.15),(1800,-.15)]:
 t.rotation_euler=(math.pi/2,0,a);t.keyframe_insert(data_path='rotation_euler',frame=f)
s.render.image_settings.file_format='PNG'
s.render.filepath='/tmp/capricorn.png'
s.frame_set(1)
bpy.ops.render.render(write_still=True)
