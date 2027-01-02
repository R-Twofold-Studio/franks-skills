"""Clay renders of a .blend. All camera numbers in INCHES, tank axes (-Y front, +X tank's left, Z up).
view.py tank.blend out.png [--views side,front,rear,top,q1,q2,qr,low] [--res 800] [--only SHIELD_,GUN_] [--crop cx,cy,cz,size]
side = looking at tank's LEFT side (front faces image left); top = front faces left, image-up is tank's RIGHT. Orthographic views print px_per_in and the image-centre world point."""
import sys,argparse,math,tempfile,os
ap=argparse.ArgumentParser(); ap.add_argument('blend'); ap.add_argument('out'); ap.add_argument('--views',default='side,front,q1,qr'); ap.add_argument('--res',type=int,default=800); ap.add_argument('--only'); ap.add_argument('--crop'); ap.add_argument('--spp',type=int,default=4)
a=ap.parse_args(); import bpy; from mathutils import Vector; from PIL import Image
I=.0254; bpy.ops.wm.open_mainfile(filepath=a.blend); s=bpy.context.scene; bpy.context.view_layer.update()
for o in list(s.objects):
    if o.type in('CAMERA','LIGHT'): bpy.data.objects.remove(o)
    elif a.only and o.type=='MESH' and not o.name.startswith(tuple(a.only.split(','))): o.hide_render=True
m=bpy.data.materials.new('clay'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.42,.43,.38,1); b.inputs['Roughness'].default_value=.55
s.view_layers[0].material_override=m; s.render.engine='CYCLES'; s.cycles.samples=a.spp; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.render.use_persistent_data=True; s.render.threads_mode='FIXED'; s.render.threads=2
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
l=bpy.data.objects.new('L',bpy.data.lights.new('L','SUN')); l.data.energy=3; l.data.angle=.1; s.collection.objects.link(l)
s.view_settings.view_transform='Standard'
c=bpy.data.objects.new('C',bpy.data.cameras.new('C')); s.collection.objects.link(c); s.camera=c; c.data.clip_end=500
D=dict(side=(1,0,0),right=(-1,0,0),front=(0,-1,0),rear=(0,1,0),top=(0,0,1),q1=(.75,-1,.35),q2=(-.75,-1,.35),qr=(.8,1,.55),low=(.5,-1,-.05))
if a.crop: cx,cy,cz,sz=map(float,a.crop.split(',')); ct=Vector((cx,cy,cz))
else:
    import numpy as _n; B=_n.array([o.matrix_world@Vector(c) for o in s.objects if o.type=='MESH' and not o.hide_render and 'antenna' not in o.name for c in o.bound_box])/I; lo,hi=B.min(0),B.max(0); ct,sz=Vector(((lo+hi)/2).tolist()),max((hi-lo)[:2].max()*1.12,(hi-lo)[2]*1.9)
T=[]; s.render.resolution_x=a.res; s.render.resolution_y=int(a.res*(.62 if not a.crop else .9))
for v in a.views.split(','):
    d=Vector(D[v]).normalized(); c.location=(ct+d*(sz*3))*I; q=d.to_track_quat('Z','X' if v=='top' else 'Y')
    c.rotation_euler=q.to_euler(); 
    if v=='top': c.rotation_euler=(0,0,math.pi/2)
    if v in('q1','q2','qr','low'): c.data.type='PERSP'; c.data.lens=36*3/1.05
    else: c.data.type='ORTHO'; c.data.ortho_scale=sz*I; print(v,'px_per_in',a.res/sz,'centre',tuple(ct))
    l.rotation_euler=(d+c.matrix_world.to_3x3()@Vector((0,0,0))+Vector((.35,-.25,.9))).to_track_quat('Z','Y').to_euler()
    f=tempfile.mktemp('.png'); s.render.filepath=f; bpy.ops.render.render(write_still=True); T.append(Image.open(f).convert('RGB')); os.remove(f)
W,H=T[0].size; n=1 if len(T)==1 else 2; S=Image.new('RGB',(W*n,H*-(-len(T)//n)))
for i,t in enumerate(T): S.paste(t,(i%n*W,i//n*H))
S.save(a.out)
