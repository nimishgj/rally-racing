# Leafy branch sprays modelled leaf by leaf, rendered to transparent atlas cells. job: oak_K or shola_K
import sys,os,random; sys.path.insert(0,os.path.join(os.getcwd(),'tools'))
from bl import *
kind,k=sys.argv[-1].split('_'); k=int(k); reset(); R=random.Random(40+k*7+(kind=='oak')*100); D=bpy.data; S=bpy.context.scene
vs=[];fs=[];cs=[]
OAK=kind=='oak'; LL,LW,STEP,DROOP=(.092,.0105,.034,.50) if OAK else (.056,.0170,.031,.12)
PAL=[(.050,.082,.030),(.070,.105,.036),(.040,.070,.028),(.095,.125,.045)] if OAK else [(.030,.066,.014),(.046,.092,.018),(.022,.050,.012),(.085,.130,.026)]
def leaf(p,d,q):
    d=(d+V((0,0,-DROOP*R.uniform(.2,1)))).normalized(); s=d.cross(V((R.uniform(-.6,.6),-1,R.uniform(-.6,.6)))).normalized(); n=s.cross(d).normalized(); n=n if n.y<0 else -n
    L=LL*R.uniform(.65,1.15); W=LW*R.uniform(.8,1.15); sag=V((0,0,-L*R.uniform(.02,.22)*(1.4 if OAK else .7))); c=PAL[R.choice((0,0,1,1,2,3))]; g=R.uniform(.78,1.2)
    if R.random()<.03: c=(.16,.11,.03)
    lit=(.62+.55*max(0,n.z)+.12*max(0,-n.y))*(.45+.55*min(1,max(0,(.32-p.y)/.55)))*(.72+.28*q)*g; b=len(vs)
    for t,w in((0,.12),(.22,.8),(.5,1),(.78,.62),(1,.0)):
        m=p+d*L*t+sag*t*t
        for e,cu,h in((-1,.0,.86),(0,.22,1.28),(1,.0,1.04)): vs.append(m+s*W*w*e-n*W*w*cu); cs.append(tuple(x*lit*h*(1.0+.12*t) for x in c)+(1,))
    for i in range(4):
        for j in range(2): a=b+i*3+j; fs.append((a,a+1,a+4,a+3))
def twig(a,b,r0,r1,c=(.055,.036,.024)):
    d=(b-a).normalized(); s=d.cross(V((0,-1,0))).normalized(); o=len(vs)
    for p,r in((a,r0),(b,r1)):
        for e,l in((-1,.5),(0,1.3),(1,.8)): vs.append(p+s*r*e+V((0,-.003*(e==0),0))); cs.append(tuple(x*l for x in c)+(1,))
    fs.extend([(o,o+1,o+4,o+3),(o+1,o+2,o+5,o+4)])
def shoot(p,d,L,r,lev):
    n=max(3,int(L/.045)); q=p
    for i in range(n):
        t=(i+1)/n; d=(d+V((R.gauss(0,.10),R.gauss(0,.10),R.gauss(0,.08)-(.05 if OAK else -.02)*lev))).normalized(); e=q+d*L/n; twig(q,e,r*(1-.75*(i/n)),r*(1-.75*t))
        if lev<2 and t>.12:
            for sd in(1,-1):
                if R.random()<(.80 if lev==0 else .55): ax=V((d.z*sd,R.uniform(-.55,.55),-d.x*sd)); shoot(e,(d*R.uniform(.5,.9)+ax*R.uniform(.7,1.0)).normalized(),L*R.uniform(.34,.66)*(1.15-.6*t),r*.5,lev+1)
        if lev>0:
            for u in range(max(1,int(L/n/STEP))): m=q+(e-q)*(u/max(1,int(L/n/STEP))); a=R.uniform(0,6.28); side=V((d.z*math.cos(a),math.sin(a)*.9,-d.x*math.cos(a))); leaf(m,(d*.55+side*.85).normalized(),t)
        q=e
    for a in(-.5,0,.5): leaf(q,(d+V((a,R.uniform(-.4,.4),0))).normalized(),1)
shoot(V((0,0,.02)),V((R.uniform(-.12,.12),0,1)),.80,.0085,0)
me=D.meshes.new('s'); me.from_pydata([tuple(v) for v in vs],[],fs); ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',[x for c in cs for x in c]); o=D.objects.new('s',me); S.collection.objects.link(o)
m=D.materials.new('m'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='Col'; e=nt.nodes.new('ShaderNodeEmission'); u=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs['Color'],e.inputs[0]); nt.links.new(e.outputs[0],u.inputs[0]); me.materials.append(m)
xs=[v.x for v in vs]; zs=[v.z for v in vs]; c=D.cameras.new('c'); co=D.objects.new('c',c); S.collection.objects.link(co); S.camera=co; c.type='ORTHO'; h=max(max(zs)-min(zs),2*max(abs(min(xs)),abs(max(xs))))*1.02; c.ortho_scale=h; co.rotation_euler=(math.pi/2,0,0); co.location=(0,-4,min(zs)+h/2-.005); c.clip_end=20
S.render.engine='CYCLES'; S.cycles.samples=16; S.cycles.use_denoising=False; S.render.film_transparent=True; S.render.resolution_x=S.render.resolution_y=1024; S.view_settings.view_transform='Standard'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=os.path.abspath(f'raw/cl_{kind}_{k}.png'); bpy.ops.render.render(write_still=True); print('SPRAY',kind,k,len(fs))
