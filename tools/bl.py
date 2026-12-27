# Small modelling helpers for Blender scripts
import bpy, bmesh, math, os, sys
from mathutils import Vector as V, Matrix, Euler
from mathutils.bvhtree import BVHTree
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
MATS={}
def mat(name,color=(.5,.5,.5),rough=.5,metal=0,emit=None,img=None):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=1
    if img:
        t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(img)); m.node_tree.links.new(t.outputs['Color'],b.inputs['Base Color'])
    MATS[name]=m; return m
def obj(name,verts,faces,m=None,smooth=False,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts],[],faces); me.validate()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    for p in me.polygons: p.use_smooth=smooth
    if uv:
        l=me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            for li in p.loop_indices: l.data[li].uv=uv[me.loops[li].vertex_index]
    return o
def fixn(o):
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free(); return o
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; return o
def bevel(o,w=.01,seg=2,ang=35):
    m=o.modifiers.new('b','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(ang); apply(o)
    for p in o.data.polygons: p.use_smooth=True
    return sharp(o,40)
def sharp(o,deg=35):
    for p in o.data.polygons: p.use_smooth=True
    o.data.set_sharp_from_angle(angle=math.radians(deg)); return o
def box(name,c,s,m,bev=.01,rot=(0,0,0),taper=None,seg=2):
    x,y,z=[a/2 for a in s]; vs=[V((i*x,j*y,k*z)) for k in(-1,1) for j in(-1,1) for i in(-1,1)]
    if taper:
        for v in vs:
            if v.z>0: v.x*=taper[0]; v.y*=taper[1]
    R=Euler([math.radians(a) for a in rot]).to_matrix(); vs=[R@v+V(c) for v in vs]
    o=obj(name,vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],m)
    return bevel(o,bev,seg) if bev else o
def lathe(name,prof,m,axis='X',c=(0,0,0),n=32,deg=40,closed=False):
    vs=[];fs=[];k=len(prof)
    for i in range(n):
        a=2*math.pi*i/n
        for r,h in prof:
            p={'X':(h,r*math.cos(a),r*math.sin(a)),'Y':(r*math.cos(a),h,r*math.sin(a)),'Z':(r*math.cos(a),r*math.sin(a),h)}[axis]; vs.append(V(p)+V(c))
    for i in range(n):
        j=(i+1)%n
        for q in range(k if closed else k-1): w=(q+1)%k; fs.append((i*k+q,i*k+w,j*k+w,j*k+q))
    o=obj(name,vs,fs,m)
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(o.data); b.free()
    return sharp(o,deg)
def cyl(name,a,b,r,m,n=16,r2=None,cap=True):
    a,b=V(a),V(b); d=(b-a); L=d.length; q=d.to_track_quat('Z','Y').to_matrix(); r2=r if r2 is None else r2
    prof=([(0,0)] if cap else [])+[(r,0),(r2,L)]+([(0,L)] if cap else []); o=lathe(name,prof,m,'Z',n=n)
    for v in o.data.vertices: v.co=q@v.co+a
    return o
def tube(name,pts,r,m,n=10,closed=False,cyc=0):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=max(1,n//4); cu.use_fill_caps=True; cu.resolution_u=5
    s=cu.splines.new('NURBS' if cyc>=0 and len(pts)>3 else 'POLY'); s.points.add(len(pts)-1)
    for i,p in enumerate(pts): s.points[i].co=(*p,1)
    s.use_cyclic_u=closed
    if s.type=='NURBS': s.order_u=3; s.use_endpoint_u=not closed
    o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o)
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.clear(); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    return o
def mirror(o):
    me=o.data.copy(); n=bpy.data.objects.new(o.name+'_m',me); bpy.context.scene.collection.objects.link(n); n.matrix_world=o.matrix_world.copy()
    for v in me.vertices: v.co.x=-v.co.x
    me.flip_normals(); return n
def join(name,objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=name; o.data.name=name; return o
def origin(o,c):
    c=V(c)
    for v in o.data.vertices: v.co-=c
    o.location=c; return o
def ao(objs,samples=48,dist=.6):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=samples; s.cycles.device='CPU'
    if not s.world: s.world=bpy.data.worlds.new('w')
    s.world.light_settings.distance=dist
    for o in objs:
        me=o.data
        for a in list(me.color_attributes): me.color_attributes.remove(a)
        me.color_attributes.new('AO','BYTE_COLOR','CORNER'); me.color_attributes.active_color_index=0; me.color_attributes.render_color_index=0
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
def export(path,objs=None,colors=True):
    if objs:
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(path),export_format='GLB',use_selection=bool(objs),export_apply=True,export_yup=True,export_animations=False,**({'export_vertex_color':'ACTIVE','export_all_vertex_colors':False} if colors else {}))
def render(path,eye,target,lens=45,res=(1100,650),samples=40,sky=.9,engine='CYCLES'):
    s=bpy.context.scene; s.render.engine=engine; s.cycles.samples=samples; s.cycles.use_denoising=True; s.render.resolution_x,s.render.resolution_y=res
    try:
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
        for d in p.devices: d.use=True
        s.cycles.device='GPU'
    except Exception as e: print(e)
    if not s.world: s.world=bpy.data.worlds.new('w')
    s.world.use_nodes=True; nt=s.world.node_tree
    if 'env' not in nt.nodes:
        e=nt.nodes.new('ShaderNodeTexEnvironment'); e.name='env'; e.image=bpy.data.images.load(os.path.abspath('raw/sky.hdr')); bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); nt.links.new(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=sky
    c=bpy.data.cameras.get('cam') or bpy.data.cameras.new('cam'); c.lens=lens; c.clip_start=.01
    o=bpy.data.objects.get('cam')
    if not o: o=bpy.data.objects.new('cam',c); s.collection.objects.link(o)
    o.location=eye; o.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler(); s.camera=o
    s.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True)
