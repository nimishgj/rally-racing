import sys,os; sys.path.insert(0,os.path.join(os.getcwd(),'tools'))
from bl import *
J=os.environ.get('CAR')=='jeep'; PRE='jeep' if J else 'car'; job=sys.argv[-1]; D=bpy.data.objects; WF,WR,R,DX,TX=1.27,-1.25,(.39 if J else .322),.36,(.80 if J else .77)
G={'ext':['shell','hood'],'cock':['cockpit','steer','hands','display'],'wheel':['wheel','brake']}
if job in G:
    for o in D: o.hide_render=o.name not in G[job]
    L=[D[n] for n in G[job]]; ao([o for o in L if o.name!='display'],40,{'ext':.45,'cock':.35,'wheel':.12}[job]); export('raw/'+PRE+'_'+job+'.glb',L)
else:
    for y in(WF,WR):
        for s in(1,-1):
            for n in('wheel','brake'):
                o=D[n]; d=bpy.data.objects.new(n+'d',o.data); bpy.context.scene.collection.objects.link(d); d.location=(s*(TX if n=='wheel' else TX-.05),y,R); d.rotation_euler=(0,0,0 if s>0 else math.pi)
    D['wheel'].hide_render=D['brake'].hide_render=True
    obj('ground',[(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[(0,1,2,3)],mat('gr',(.12,.07,.05),.4))
    inside=job=='4'
    for n in G['cock']: D[n].hide_render=not inside
    D['shell'].hide_render=inside
    e,t,l={'1':((3.2,4.6,1.5),(0,.1,.6),50),'2':((-3.4,-4.4,1.7),(0,-.1,.6),50),'3':((6.5,0,.9),(0,0,.65),58),'4':((DX,-.28,1.43),(DX-.05,1.5,1.18),19) if J else ((DX,-.32,1.165),(DX-.05,1.5,.95),19)}[job]
    render('raw/'+PRE+job+'.png',e,t,l,(760,440),24)
