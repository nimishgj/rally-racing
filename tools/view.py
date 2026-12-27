import sys,os; sys.path.insert(0,os.path.join(os.getcwd(),'tools'))
from bl import *
out,f,eye,tgt,lens,sp=sys.argv[-6:]; reset(); P=lambda s:tuple(map(float,s.split(',')))
for x in f.split(','): bpy.ops.import_scene.gltf(filepath=os.path.abspath(f'raw/v_{x}.glb'))
L=[o for o in bpy.data.objects if o.type=='MESH']; x=0
for o in L: 
    o.location=(x,0,0); w=max(o.dimensions.x,1.2)+float(sp); x+=w
for m in bpy.data.materials: m.use_backface_culling=False
obj('g',[(-90,-90,0),(190,-90,0),(190,90,0),(-90,90,0)],[(0,1,2,3)],mat('gg',(.08,.1,.05),.9)); render(out,P(eye),P(tgt),float(lens),(1100,420),20,1.3); print([o.name for o in L],x)
