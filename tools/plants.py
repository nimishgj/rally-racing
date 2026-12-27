import sys,os,random; sys.path.insert(0,os.path.join(os.getcwd(),'tools'))
from bl import *
import numpy as np
job=sys.argv[-1]; reset(); R=random.Random(11); D=bpy.data
def load(n):
    b=set(D.objects); bpy.ops.import_scene.gltf(filepath=os.path.abspath(f'raw/models/{n}/{n}.gltf')); return [o for o in D.objects if o not in b]
def leafmat(name,img): 
    m=mat(name,(1,1,1),.6,img=img); nt=m.node_tree; t=next(n for n in nt.nodes if n.type=='TEX_IMAGE'); b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); nt.links.new(t.outputs['Alpha'],b.inputs['Alpha']); return m
class B:  # quad soup builder with custom normals, uv, colour (r=sway weight, g=phase, b=occlusion)
    def __init__(s): s.v=[];s.f=[];s.n=[];s.u=[];s.c=[];s.m=[]
    def quad(s,p,n,u,c,m=0):
        i=len(s.v); s.v+=p; s.n+=n; s.u+=u; s.c+=c; s.f.append(tuple(range(i,i+len(p)))); s.m.append(m)
    def tube(s,pts,rad,m,seg=8,sway=lambda t:0,vs=1.5,ph=0):
        L=0;rows=[]
        for i,p in enumerate(pts):
            d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); a=d.orthogonal().normalized() if i==0 else (a-d*a.dot(d)).normalized(); b=d.cross(a)
            if i: L+=(p-pts[i-1]).length
            rows.append([(p+(a*math.cos(q)+b*math.sin(q))*rad[i],(a*math.cos(q)+b*math.sin(q)),(k/seg*max(1,round(rad[0]*4)),L/vs),(sway(i/(len(pts)-1)),ph,1,1)) for k,q in enumerate([2*math.pi*k/seg for k in range(seg+1)])])
        for i in range(len(rows)-1):
            for k in range(seg):
                q=[rows[i][k],rows[i][k+1],rows[i+1][k+1],rows[i+1][k]]; s.quad([x[0] for x in q],[x[1] for x in q],[x[2] for x in q],[x[3] for x in q],m)
    def done(s,name,mats):
        me=D.meshes.new(name); me.from_pydata([tuple(v) for v in s.v],[],s.f); uv=me.uv_layers.new(name='UVMap'); ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER')
        for i,l in enumerate(me.loops): uv.data[i].uv=s.u[l.vertex_index]; ca.data[i].color=s.c[l.vertex_index]
        for m in mats: me.materials.append(m)
        for i,p in enumerate(me.polygons): p.material_index=s.m[i]; p.use_smooth=True
        me.normals_split_custom_set([tuple(s.n[l.vertex_index].normalized()) for l in me.loops]); me.color_attributes.active_color_index=0; me.color_attributes.render_color_index=0
        o=D.objects.new(name,me); bpy.context.scene.collection.objects.link(o); print('TRIS',name,sum(len(p.vertices)-2 for p in me.polygons)); return o
def card(b,c,up,nrm,w,h,cell,cen,sw,ph,occ,m,flat=.35):
    up=up.normalized(); r=up.cross(nrm).normalized(); n=r.cross(up); p=[c-r*w/2,c+r*w/2,c+r*w/2+up*h,c-r*w/2+up*h]
    ns=[((q-cen).normalized()*(1-flat)+V((0,0,1))*flat) for q in p]; x,y=cell; e=.004
    b.quad(p,ns,[(x+e,y+e),(x+.5-e,y+e),(x+.5-e,y+.5-e),(x+e,y+.5-e)],[(sw,ph,occ,1)]*4,m)
if job.startswith('cluster'):
    # 4-cell atlas of branch sprays rendered from CC0 scans: colour+alpha, then normals
    src,names,h,out={'cluster1':('tree_small_02',None,1.15,'oak'),'cluster2':('searsia_lucida',['e','f','g','d'],None,'shola'),'cluster3':('pachira_aquatica_01',['a','b','c','d'],None,'jungle')}[job]
    ob=load(src); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=12; S.cycles.use_denoising=False; S.render.film_transparent=True; S.render.resolution_x=S.render.resolution_y=512; S.view_settings.view_transform='Standard'; S.render.image_settings.color_mode='RGBA'; S.cycles.transparent_max_bounces=32
    cam=D.objects.new('c',D.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam; cam.data.type='ORTHO'; cam.rotation_euler=(math.pi/2,0,0); cam.data.clip_end=100
    views=[]
    if src=='tree_small_02':
        o=ob[0] if ob[0].type=='MESH' else [x for x in ob if x.type=='MESH'][0]; co=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); print('bbox',co.min(0),co.max(0))
        mi=np.empty(len(o.data.polygons),int); o.data.polygons.foreach_get('material_index',mi); ctr=np.empty(len(mi)*3); o.data.polygons.foreach_get('center',ctr); ctr=ctr.reshape(-1,3); lm=[i for i,m in enumerate(o.data.materials) if 'leaves' in m.name][0]; lf=ctr[mi==lm]
        # keep four spherical chunks of canopy near the crown surface
        top=lf[:,2].max(); 
        for k,(fx,fz) in enumerate(((-.55,.62),(.5,.66),(-.1,.86),(.15,.5))):
            half=(lf[:,0].max()-lf[:,0].min())/2; cx=(lf[:,0].max()+lf[:,0].min())/2+fx*half; cz=lf[:,2].min()+fz*(top-lf[:,2].min()); near=lf[(abs(lf[:,0]-cx)<.4)&(abs(lf[:,2]-cz)<.4)]
            cy=np.percentile(near[:,1],25) if len(near) else 0; views.append((o,V((cx,cy,cz)),h))
    else:
        for k in names:
            L=[o for o in ob if o.type=='MESH' and (o.name.startswith(f'{src}_{k}') or o.name.endswith('_'+k))]; bb=[o.matrix_world@V(q) for o in L for q in o.bound_box]; lo=V([min(q[i] for q in bb) for i in range(3)]); hi=V([max(q[i] for q in bb) for i in range(3)])
            hh=(hi.z-lo.z); hh=min(hh,1.05) if src!='pachira_aquatica_01' else hh*.62; views.append((L,V(((lo.x+hi.x)/2,(lo.y+hi.y)/2,hi.z-hh/2)),hh*1.02))
    mats={m for o in ob if o.type=='MESH' for m in o.data.materials}
    def emis(kind):
        for m in mats:
            nt=m.node_tree; b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None); out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); al=b.inputs['Alpha']; col=b.inputs['Base Color']
            e=nt.nodes.get('EM') or nt.nodes.new('ShaderNodeEmission'); e.name='EM'; mx=nt.nodes.get('MX') or nt.nodes.new('ShaderNodeMixShader'); mx.name='MX'; tr=nt.nodes.get('TR') or nt.nodes.new('ShaderNodeBsdfTransparent'); tr.name='TR'
            if kind=='col':
                if col.links: nt.links.new(col.links[0].from_socket,e.inputs[0])
                else: e.inputs[0].default_value=col.default_value
            src=al.links[0].from_socket if al.links else None
            if src: nt.links.new(src,mx.inputs[0])
            else: mx.inputs[0].default_value=1
            nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
    emis('col')
    for k,(o,c,h) in enumerate(views):
        L=o if isinstance(o,list) else [o]
        for x in ob: x.hide_render=x not in L
        cam.location=c+V((0,-6,0)); cam.data.ortho_scale=h; cam.data.clip_start=5.4 if not isinstance(o,list) else .1; cam.data.clip_end=6.6 if not isinstance(o,list) else 20
        S.render.filepath=os.path.abspath(f'raw/cl_{out}_{k}.png'); bpy.ops.render.render(write_still=True)
elif job.startswith('tree'):
    kind=job[4:]
    def tree(name,atlas,bark,H,crown,ncard,size,lod,seed,trunk=.22,low=.35,nb=14,droop=.2):
        R=random.Random(seed); b=B(); bend=V((R.uniform(-.6,.6),R.uniform(-.6,.6),0)); T=lambda t:bend*(t*t)*H*.06+V((math.sin(t*5+seed)*.12*t,math.cos(t*4+seed)*.12*t,t*H*.94)); n=7 if lod==0 else 4
        b.tube([T(i/n) for i in range(n+1)],[trunk*(1.35 if i==0 else 1)*(1-.88*i/n) for i in range(n+1)],0,9 if lod==0 else 5,lambda t:t*t*.35)
        per=max(2,ncard//nb); cen=V((T(.7).x,T(.7).y,H*(low+1)/2))
        for i in range(nb):
            t=low+(1-low)*((i+.5)/nb)**.9; a=i*2.39996+R.uniform(-.3,.3); u=(t-low)/(1-low); r=crown(u)*R.uniform(.8,1.12); p0=T(max(low*.8,t-.09)); d=V((math.cos(a),math.sin(a),0)); tip=T(t)+d*r+V((0,0,r*(.35-droop*1.2))); mid=(p0+tip)/2+V((0,0,r*.12)); ph=R.random()
            if lod==0: b.tube([p0,mid,tip],[trunk*.32*(1-u*.6),trunk*.2*(1-u*.6),.012],0,5,lambda q:t*t*.35+q*.25,ph=ph)
            for k in range(per):
                q=.28+.8*(k+R.random()*.6)/per; c=p0+(tip-p0)*q+V((R.gauss(0,.22),R.gauss(0,.22),R.gauss(0,.16)))*r*.62; s=size*R.uniform(.75,1.25)*(1.5 if lod else 1); up=(d*R.uniform(.1,.9)+V((R.uniform(-.5,.5),R.uniform(-.5,.5),R.uniform(.35,1.1)-droop))); nr=V((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-.2,.6)))
                e=min(1,((c-cen).length)/(max(crown(.4),H*(1-low)/2)*.95)); card(b,c-up.normalized()*s*.4,up,nr,s,s,((k%2)*.5,((k//2+i)%2)*.5),cen,t*t*.35+.35*q,ph,.16+.84*e*e*(.62+.38*u),1)
        return b.done(name,[mat('bark_'+bark),leafmat(atlas,f'raw/atlas_{atlas}.png')])
    def pair(nm,*a,n=360,**k): return [tree(f'{nm}_0',*a,n,k.pop('size'),0,**k)] if False else None
    out=[]
    spec={'oak':[('oak0','oak','eucalyptus_bark',19,lambda u:.6+2.3*math.sin(math.pi*min(1,u*.75+.2))**.8*(1-u*.55),600,1.5,dict(seed=3,trunk=.24,low=.26,nb=26,droop=.05)),('oak1','oak','eucalyptus_bark',15,lambda u:.5+2.1*math.sin(math.pi*min(1,u*.75+.2))*(1-u*.5),420,1.45,dict(seed=8,trunk=.2,low=.3,nb=22,droop=.1))],
      'shola':[('shola0','shola','bark_brown_02',13,lambda u:5.2*math.sqrt(max(.05,1-(u*1.0)**2.2))*(.55+.45*min(1,u*3)),860,1.9,dict(seed=5,trunk=.42,low=.34,nb=24)),('shola1','shola','bark_brown_02',10,lambda u:4.2*math.sqrt(max(.05,1-u**2.4))*(.5+.5*min(1,u*3)),600,1.75,dict(seed=21,trunk=.33,low=.3,nb=20))],
      'jungle':[('jungle0','jungle','bark_brown_02',7.5,lambda u:2.7*math.sqrt(max(.05,1-u**2.2)),230,1.7,dict(seed=6,trunk=.17,low=.28,nb=15))]}[kind]
    for nm,at,bk,H,cr,n,s,k in spec:
        out+=[tree(nm+'_0',at,bk,H,cr,n,s,0,**k),tree(nm+'_1',at,bk,H,cr,n//3,s*1.12,1,**k)]
    if kind=='shola':
        for l in(0,1):   # understorey bush
            b=B(); R.seed(4); cen=V((0,0,.2))
            for i in range(26 if l==0 else 9):
                a=i*2.4; r=.75*math.sqrt((i+.5)/(26 if l==0 else 9)); d=V((math.cos(a),math.sin(a),0)); s=R.uniform(.9,1.3)*(1 if l==0 else 1.5); card(b,d*r*.6+V((0,0,-.12)),d*r*.8+V((0,0,1)),V((R.uniform(-1,1),R.uniform(-1,1),.2)),s,s,((i%2)*.5,((i//2)%2)*.5),cen,.5,R.random(),.6+.4*r,0)
            out.append(b.done(f'bush0_{l}',[leafmat('shola','raw/atlas_shola.png')]))
    export(f'raw/v_{job}.glb',out)
elif job=='misc':
    out=[]
    def strip(b,p0,yaw,L,W,rise,fall,m,seg,ph,fold=.18,occ=1,tilt=0):
        d=V((math.cos(yaw),math.sin(yaw),0)); s=V((-d.y,d.x,0)); pr=None
        for i in range(seg+1):
            t=i/seg; c=p0+d*(L*(t*.92))+V((0,0,rise*math.sin(t*1.9)-fall*t*t)); row=[(c-s*W/2+V((0,0,fold*W*(1 if fold>0 else 1)))),c,(c+s*W/2+V((0,0,fold*W)))]
            nn=[(V((0,0,1))-d*(rise-2*fall*t)/L*.6-s*.35),V((0,0,1)),(V((0,0,1))-d*(rise-2*fall*t)/L*.6+s*.35)]
            cur=[(row[k],nn[k],(k/2,t),(.25+.6*t,ph,occ*(.55+.45*t),1)) for k in range(3)]
            if pr:
                for k in(0,1): q=[pr[k],pr[k+1],cur[k+1],cur[k]]; b.quad(*[[x[j] for x in q] for j in range(4)],m)
            pr=cur
    bm=leafmat('banana','raw/leaf_banana.png'); pm=leafmat('palm','raw/leaf_palm.png'); pb=mat('bark_palm_bark')
    for l in(0,1):
        R.seed(2); b=B(); b.tube([V((0,0,-.1)),V((.03,0,1)),V((.05,.03,2.0))],[.15,.12,.08],0,8 if l==0 else 5,lambda t:t*.2)
        for i in range(9 if l==0 else 6): a=i*2.4*(1 if l==0 else 1.5); strip(b,V((.05,.03,1.75+.03*i)),a,R.uniform(1.9,2.5),.62,R.uniform(1.0,2.0)-.02*i,R.uniform(.5,1.9),1,6 if l==0 else 3,R.random())
        out.append(b.done(f'banana0_{l}',[pb,bm]))
        for v,H in((0,11),(1,8)):
            R.seed(7+v); b=B(); lean=V((.6-v,.3,0)); T=lambda t:lean*t*t+V((0,0,t*H)); n=6 if l==0 else 3; b.tube([T(i/n) for i in range(n+1)],[.15,.12]+[.10]*(n-1),0,8 if l==0 else 5,lambda t:t*t*.5,1)
            for i in range(13 if l==0 else 9): strip(b,T(.99),i*2.4*(1 if l==0 else 1.2),R.uniform(2.3,3.0),.95,R.uniform(.5,2.1),R.uniform(1.0,2.9),1,6 if l==0 else 3,R.random(),-.12)
            out.append(b.done(f'palm{v}_{l}',[pb,pm]))
    # tea hedge: 3 m of flat-plucked row. hull + sprigs
    tm=leafmat('tea','raw/leaf_tea.png'); hm=mat('teahull',(.02,.045,.012),.9)
    for l,(ns,nx) in enumerate(((210,8),(46,5),(0,3))):
        R.seed(9); b=B(); P=[(-.50,0,.15),(-.56,.32,.3),(-.47,.62,.7),(-.22,.72,1),(.22,.72,1),(.47,.62,.7),(.56,.32,.3),(.50,0,.15)]
        if l==2: P=[P[i] for i in(0,1,2,3,4,5,6,7)]
        sh=.10 if l<2 else 0
        def pt(x,k):
            y,z,o=P[k]; return V((x,y*(1-sh)+.05*math.sin(x*4+k),max(0,z-sh*.6)+(.045*math.sin(x*5.1+k*2) if 0<k<7 else -.1)))
        nm=[V((0,-1,.1)),V((0,-1,.2)),V((0,-.7,.8)),V((0,-.15,1)),V((0,.15,1)),V((0,.7,.8)),V((0,1,.2)),V((0,1,.1))]
        for i in range(nx):
            x0,x1=-1.5+3*i/nx,-1.5+3*(i+1)/nx
            for k in range(7): b.quad([pt(x0,k),pt(x1,k),pt(x1,k+1),pt(x0,k+1)],[nm[k],nm[k],nm[k+1],nm[k+1]],[(x0/1.2,k*.2),(x1/1.2,k*.2),(x1/1.2,k*.2+.2),(x0/1.2,k*.2+.2)],[(.05,0,P[k][2],1),(.05,0,P[k][2],1),(.05,0,P[k+1][2],1),(.05,0,P[k+1][2],1)],0)
        for i in range(ns):
            x=R.uniform(-1.5,1.5); s=R.uniform(-1,1); s=math.copysign(abs(s)**.8,s); y=.55*s; z=.74-.42*max(0,abs(s)-.5)**1.3*2.2+R.uniform(-.05,.03); n=V((R.gauss(0,.35),s*1.1*max(0,abs(s)-.35)*1.6+R.gauss(0,.3),1)).normalized(); up=V((R.uniform(-1,1),R.uniform(-1,1),0)); up=(up-n*up.dot(n)).normalized(); w=R.uniform(.2,.3)*(1 if l==0 else 1.9); r=up.cross(n); c=V((x,y,z)); q=[c-r*w/2-up*w/2,c+r*w/2-up*w/2,c+r*w/2+up*w/2,c-r*w/2+up*w/2]; k=R.randrange(4); X,Y=(k%2)*.5,(k//2)*.5
            b.quad(q,[(n+V((0,0,.8)))]*4,[(X,Y),(X+.5,Y),(X+.5,Y+.5),(X,Y+.5)],[(.12,R.random(),max(.45,1-.6*max(0,.7-z)),1)]*4,1)
        out.append(b.done(f'tea0_{l}',[hm,tm]))
    export('raw/v_misc.glb',out)
elif job=='scan':
    out=[]
    def dec(o,name,tris,scale=1):
        me=o.data.copy(); n=D.objects.new(name,me); bpy.context.scene.collection.objects.link(n); n.scale=(scale,)*3; t=sum(len(p.vertices)-2 for p in me.polygons)
        if t>tris: md=n.modifiers.new('d','DECIMATE'); md.ratio=tris/t; apply(n)
        q=o.matrix_world.to_quaternion().to_matrix().to_4x4()
        for v in n.data.vertices: v.co=q@v.co*scale
        n.scale=(1,1,1); 
        if hasattr(n.data,'normals_split_custom_set') and 'rock' in name: sharp(n,60)
        out.append(n); print('TRIS',name,sum(len(p.vertices)-2 for p in n.data.polygons)); return n
    def flat(o):
        lo=min(v.co.z for v in o.data.vertices); [setattr(v.co,'z',v.co.z-lo) for v in o.data.vertices]
    F={o.name:o for o in load('fern_02')}
    for i,k in enumerate(('fern_02_b','fern_02_c')): dec(F[k],f'fern{i}_0',2000,1.7); dec(F[k],f'fern{i}_1',420,1.8)
    G={o.name:o for o in load('rock_moss_set_01')}
    for i,k in enumerate(('01','04','06')):
        for l,t in((0,2200),(1,260)): flat(dec(G[f'rock_moss_set_01_rock{k}'],f'rock{i}_{l}',t))
    W={o.name:o for o in load('weed_plant_02')}; dec(W['weed_plant_02_a_LOD0'],'weed0_0',900,2.4); dec(W['weed_plant_02_a_LOD0'],'weed0_1',240,2.5)
    C={o.name:o for o in load('calathea_orbifolia_01')}; dec(C['calathea_orbifolia_01_a'],'calathea0_0',1500,1.9); dec(C['calathea_orbifolia_01_a'],'calathea0_1',380,2.0)
    def clump(name,src,parts,tris,sc):       # several scanned plants grouped into one patch
        R.seed(len(name)); L=[]
        for n,x,y,s,r in parts:
            o=src[n]; me=o.data.copy(); q=Matrix.Rotation(r,4,'Z')@o.matrix_world.to_quaternion().to_matrix().to_4x4()
            for v in me.vertices: v.co=q@v.co*s*sc+V((x*sc,y*sc,0))
            c=D.objects.new('c',me); bpy.context.scene.collection.objects.link(c); L.append(c)
        j=join('cl',L); j.matrix_world=Matrix.Identity(4)
        for l,t in enumerate(tris): dec(j,f'{name}_{l}',t)
    H={o.name:o for o in load('grass_medium_01')}; g=lambda k:f'grass_medium_01_{k}_LOD0'
    clump('gclump0',H,[(g('tall_a'),0,0,1.1,0),(g('tall_b'),.10,.05,1,2),(g('tall_c'),-.09,.07,1.1,4),(g('mid_b'),.05,-.12,1,1),(g('small_b'),-.12,-.07,1.1,3),(g('tall_b'),-.02,.15,.9,5)],(1500,330),1.75)
    clump('gclump1',H,[(g('mid_c'),0,0,1.1,0),(g('small_b'),.16,.03,1.2,2),(g('small_a'),-.14,.08,1.2,4),(g('tall_c'),.03,.14,.8,1)],(1400,300),1.9)
    N_={o.name:o for o in load('nettle_plant')}; nn=lambda k:f'nettle_plant_{k}_LOD0'
    clump('nettle0',N_,[(nn('tall_a'),0,0,1,0),(nn('tall_b'),.09,.03,.9,2),(nn('medium_a'),-.07,.06,1,4)],(1800,420),2.7)
    So={o.name:o for o in load('shrub_sorrel_01')}; ss=lambda k:'shrub_sorrel_01_'+k
    clump('sorrel0',So,[(ss(k),.075*math.cos(i*2.4)*math.sqrt(i),.075*math.sin(i*2.4)*math.sqrt(i),1.1,i*1.7) for i,k in enumerate('abcefabeca')],(1300,300),2.6)
    for i,k in enumerate(('01','04','06')): flat(dec(G[f'rock_moss_set_01_rock{k}'],f'pebble{i}_0',44))
    export('raw/v_scan.glb',out,False)
elif job=='props':
    out=[]; pl=mat('p_plaster'); pl2=mat('p_plaster2'); tile=mat('p_tiles'); cor=mat('p_corrugated'); wood=mat('p_wood',(.09,.05,.03),.7); win=mat('p_window',(.02,.025,.03),.1); stone=mat('p_stone'); white=mat('p_white',(.72,.70,.64),.75); yel=mat('p_yellow',(.75,.48,.03),.6); blk=mat('p_black',(.02,.02,.02),.6); teal=mat('p_teal',(.05,.25,.25),.7); conc=mat('p_concrete',(.32,.31,.29),.9); redm=mat('p_red',(.6,.05,.03),.55)
    def uvbox(o):
        me=o.data; uv=me.uv_layers.active or me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            n=p.normal
            for li in p.loop_indices:
                c=me.vertices[me.loops[li].vertex_index].co
                if abs(n.x)>max(abs(n.y),abs(n.z)): q=(c.y,c.z)
                elif abs(n.y)>=abs(n.z)*1.6: q=(c.x,c.z)
                else: q=(c.x if abs(n.x)<abs(n.y) or abs(n.x)<.05 else c.y, math.hypot(c.y if abs(n.x)<abs(n.y) or abs(n.x)<.05 else c.x,c.z))
                uv.data[li].uv=(q[0]/2,q[1]/2)
    def bx(c,s,m,b=.012,r=(0,0,0)): return box('b',c,s,m,b,r,seg=1)
    def gable(w,d,z,h,ov,m,t=.09):   # ridge along x
        a=math.atan2(h,d/2); L=math.hypot(h,d/2)+ov; o=[]
        for s in(1,-1): o.append(bx((0,s*(math.cos(a)*(L/2)),z+h-math.sin(a)*L/2),(w+2*ov,L,t),m,.01,(-s*math.degrees(a),0,0)))
        return o
    def tri(w,d,z,h,m): return [fixn(obj('t',[(s*w/2,-d/2,z),(s*w/2,d/2,z),(s*w/2,0,z+h),(s*(w/2-.15),-d/2,z),(s*(w/2-.15),d/2,z),(s*(w/2-.15),0,z+h)],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2),(0,3,4,1)],m)) for s in(1,-1)]
    def window(x,y,z,w=.9,h=1.1,fr=wood): return [bx((x,y,z),(w,.06,h),win,.004),bx((x,y+.02,z+h/2),(w+.16,.1,.09),fr),bx((x,y+.02,z-h/2),(w+.2,.14,.08),fr)]+[bx((x+q*w/2,y+.02,z),(.07,.1,h),fr) for q in(-1,0,1)]
    def house(name,wall):
        W,Dp,H=7.2,5.4,2.7; o=[bx((0,-.6,-.2),(W+1.2,Dp+2.4,.9),stone,.02),bx((0,-1.0,H/2+.25),(W,Dp-.6,H),wall)]+tri(W,Dp-.6,H+.25,1.75,wall)
        for q in o[2:]: q.data.transform(Matrix.Translation((0,-1.0,0)))
        g=gable(W,Dp+.1,H+.2,1.95,.55,tile); [q.data.transform(Matrix.Translation((0,-1.0,0))) for q in g]; o+=g+[bx((0,-1.0,H+2.2),(W+1.1,.22,.12),tile)]
        o+=[bx((0,2.35,2.42),(W+.8,2.1,.07),tile,.01,(-17,0,0))]+[bx((x,2.9,1.2),(.14,.14,2.1),wood) for x in(-3.5,-1.2,1.2,3.5)]+[bx((0,2.9,2.2),(W+.3,.1,.14),wood),bx((0,1.42,1.25),(1.0,.08,2.05),wood),bx((-2.3,2.9,.62),(2.2,.06,.07),wood),bx((2.3,2.9,.62),(2.2,.06,.07),wood)]
        for x in(-2.2,2.2): o+=window(x,1.42,1.55)
        for x in(-2,2): o+=[q for q in window(x,-3.42,1.55)]
        return join(name,o)
    def shop():
        o=[bx((0,-.4,-.15),(6.4,6,.7),conc),bx((0,-1.2,1.6),(5.6,3.6,2.9),pl2),bx((0,.2,3.05),(6.6,6.4,.06),cor,.004,(-7,0,0)),bx((0,2.98,2.62),(5.9,.07,.62),teal),bx((0,.75,.75),(4.6,.6,.95),wood),bx((-1.2,.62,1.95),(3.0,.05,1.3),win,.004)]+[bx((x,2.9,1.35),(.1,.1,2.6),wood) for x in(-2.8,2.8)]+[bx((-1.9+i*.35,.8,1.33),(.18,.18,.24),[yel,redm,white,teal][i%4],.03) for i in range(9)]
        o+=[bx((1.8,2.2,.45),(1.5,.35,.07),wood),bx((1.2,2.2,.3),(.07,.3,.3),wood),bx((2.4,2.2,.3),(.07,.3,.3),wood)]; return join('shop',o)
    def factory():
        W,Dp,H=26,10,8.4; o=[bx((0,0,-.3),(W+1,Dp+1,1.2),stone),bx((0,0,H/2),(W,Dp,H),white)]+tri(W,Dp,H,2.6,white)+gable(W,Dp,H,2.75,.6,cor)
        for f in range(3):
            for i in range(12):
                x=-W/2+1.6+i*2.07
                for y in(Dp/2,-Dp/2): o.append(bx((x,y,1.7+f*2.6),(1.5,.12,1.35),win,.004)); o.append(bx((x,y,1.7+f*2.6),(.06,.18,1.35),teal,0)); o.append(bx((x,y,1.02+f*2.6),(1.7,.22,.09),teal,0))
        o+=[bx((0,y,H-.35-f*2.6),(W+.1,.1,.18),teal) for y in(Dp/2+.03,-Dp/2-.03) for f in range(3)]+[bx((5,Dp/2+1.6,1.6),(5,3.2,3.2),white),bx((5,Dp/2+1.7,3.3),(5.6,3.8,.08),cor,0,(-6,0,0)),bx((5,Dp/2+3.22,1.4),(2.6,.06,2.6),wood)]
        o+=[cyl('ch',(-9,-2,H),(-9,-2,H+6.5),.42,conc,14,.34),bx((-W/2-.05,0,H+1.2),(.1,1.6,1.6),win)]; return join('factory',o)
    def arch():
        o=[tube('a',[(-5.4,0,0),(-5.4,0,3.6),(-5.1,0,4.6),(-4.1,0,5.0),(4.1,0,5.0),(5.1,0,4.6),(5.4,0,3.6),(5.4,0,0)],.42,teal,20)]; a=join('arch',o)
        for y,n in((-.44,'banner_f'),(.44,'banner_b')): s=1 if y<0 else -1; q=obj(n,[(-3.6*s,y,4.6),(3.6*s,y,4.6),(3.6*s,y,5.42),(-3.6*s,y,5.42)],[(0,1,2,3)],mat('p_banner'),uv=[(0,0),(1,0),(1,1),(0,1)]); out.append(q)
        return a
    def km():
        pr=[(-.24,0),(-.24,.52),(-.21,.64),(-.12,.73),(0,.76),(.12,.73),(.21,.64),(.24,.52),(.24,0)]; n=len(pr); vs=[(x,y,z) for y in(-.09,.09) for x,z in pr]; a=bevel(fixn(obj('k',vs,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+1,n+i+1,n+i) for i in range(n-1)],white)),.015); b=obj('k2',[(x,y*1.02,max(.5,z)+.002) for x,y,z in vs],[tuple(range(1,n-1)),tuple(range(2*n-2,n,-1))]+[(i,i+1,n+i+1,n+i) for i in range(1,n-2)],yel); return join('kmstone',[a,fixn(b)])
    def pole():
        o=[cyl('p',(0,0,-.5),(0,0,7.4),.11,conc,10,.08),bx((0,0,6.9),(1.7,.09,.1),wood),bx((0,0,6.2),(1.2,.08,.09),wood)]
        for x,z in((-.75,6.9),(.75,6.9),(-.5,6.2),(.5,6.2)): o.append(lathe('i',[(0,.2),(.045,.19),(.03,.13),(.055,.10),(.03,.05),(.02,0)],white,'Z',(x,0,z+.05),8))
        return join('pole',o)
    def stake(): return join('stake',[cyl('s',(0,0,-.2),(0,0,1.05),.025,wood,6),bx((0,0,.98),(.055,.055,.14),redm,0)])
    def wall(): return join('wallseg',[bx((0,0,.35),(4,.45,1.1),stone,.03),bx((0,0,.93),(4.04,.55,.09),conc,.02)])
    def board(): return join('board',[cyl('s',(0,0,-.2),(0,0,1.5),.03,conc,8),bx((0,-.04,1.55),(.9,.04,.9),mat('p_board'),0)])
    out+=[house('house',pl),shop(),factory(),arch(),km(),pole(),stake(),wall(),board()]
    for o in out:
        if not o.name.startswith('banner'): uvbox(o)
    print('TRIS',{o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in out})
    export('raw/v_props.glb',out)
