import bpy, math, random, datetime, os
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE'
s.render.resolution_x=540
s.render.resolution_y=960
s.render.resolution_percentage=100
s.render.fps=24
s.frame_start=1
s.frame_end=1440
s.world=bpy.data.worlds.new('Space')
s.world.color=(0.025,0.025,0.06)
def mat(name,c,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.28
 return m
gold=mat('Gold',(0.85,.42,.07),.75)
blue=mat('Planet',(.08,.13,.45),.3)
bpy.ops.object.camera_add(location=(0,0,15))
s.camera=bpy.context.object
s.camera.rotation_euler=(0,0,0)
s.camera.data.type='ORTHO';s.camera.data.ortho_scale=12
for loc,power,color in [((3,4,7),1600,(1,.72,.35)),((-4,-2,5),1100,(.3,.5,1))]:
 bpy.ops.object.light_add(type='AREA',location=loc)
 l=bpy.context.object;l.data.energy=power;l.data.color=color;l.data.shape='DISK';l.data.size=5;l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.35)
planet=bpy.context.object;planet.data.materials.append(blue)
bpy.ops.mesh.primitive_torus_add(major_radius=2.15,minor_radius=.09)
ring=bpy.context.object;ring.data.materials.append(gold)
for f,a in [(1,0),(1440,math.tau*2)]:
 ring.rotation_euler=(.65,.3,a);ring.keyframe_insert(data_path='rotation_euler',frame=f)
rng=random.Random(42)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.025)
star=bpy.context.object
star_mat=mat('Stars',(1,1,1))
p=star_mat.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color' if 'Emission Color' in p.inputs else 'Emission'].default_value=(.7,.8,1,1);p.inputs['Emission Strength'].default_value=3
star.data.materials.append(star_mat)
for i in range(150):
 o=star.copy();o.data=star.data;s.collection.objects.link(o);o.location=(rng.uniform(-4,4),rng.uniform(-7,7),-3)
bpy.data.objects.remove(star,do_unlink=True)
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
font=bpy.data.fonts.load(fontpath)
def label(body,y,size):
 bpy.ops.object.text_add(location=(0,y,3))
 o=bpy.context.object;o.data.body=body;o.data.font=font;o.data.align_x='CENTER';o.data.size=size;o.data.extrude=.008;o.data.materials.append(gold);return o
label('GÜNLÜK BURÇLAR',4.5,.43)
label(datetime.date.today().strftime('%d.%m.%Y'),3.85,.35)
label('Eğlence amaçlıdır',-4.8,.24)
names=['Koç','Boğa','İkizler','Yengeç','Aslan','Başak','Terazi','Akrep','Yay','Oğlak','Kova','Balık']
phrases=['Yeni fikirlere açık ol.','Kendine zaman ayır.','Merakını takip et.','Dostlarınla sohbet et.','Yaratıcılığını keşfet.','Küçük adımlarla ilerle.']
rng=random.Random(datetime.date.today().toordinal())
for i,name in enumerate(names):
 for o in [label(chr(0x2648+i),-.4,1.2),label(name,-3,.65),label(rng.choice(phrases),-3.8,.31)]:
  start=i*120+1;end=start+120
  for f,hidden in [(1,True),(start,False),(end,True)]:
   o.hide_render=hidden;o.keyframe_insert(data_path='hide_render',frame=f)
s.render.image_settings.file_format='PNG'
s.render.filepath=os.path.abspath('frames/')+'/'
bpy.ops.render.render(animation=True)
