import sys,os; sys.path.insert(0,os.path.join(os.getcwd(),'tools'))
from bl import *
reset()
paint=mat('paint',(.9,.88,.8),.25,img='raw/livery.png'); black=mat('trim',(.02,.02,.022),.6); rubber=mat('rubber',(.018,.017,.016),.85); glass=mat('glass',(.012,.016,.018),.05)
chrome=mat('chrome',(.8,.8,.8),.12,1); alu=mat('alu',(.55,.56,.57),.35,1); rim=mat('rim',(.86,.84,.78),.35); lamp=mat('lamp',(1,.97,.9),.1,emit=(1,.95,.8)); tail=mat('tail',(.55,.01,.01),.15); amber=mat('amber',(.9,.35,.02),.15)
gap=mat('gap',(.004,.004,.004),.9); flap=mat('flap',(.6,.06,.03),.6); cage=mat('cage',(.82,.8,.74),.4); dash=mat('dash',(.022,.022,.024),.95); suede=mat('suede',(.03,.03,.034),.98); yellow=mat('yellow',(.85,.45,.02),.5); red=mat('red',(.6,.03,.02),.45); screen=mat('screen',(0,0,0),.3); belt=mat('belt',(.05,.2,.19),.8); glove=mat('glove',(.05,.13,.13),.85); glove2=mat('glove2',(.75,.72,.65),.8); sleeve=mat('sleeve',(.045,.14,.135),.9); cloth=mat('cloth',(.04,.04,.045),.95)
exec(open('tools/crew.py').read(),globals())
WF,WR,R=1.27,-1.25,.322
# ---------------- body shell: half sections, front to back
S=[
(1.90,[(0,.25),(.62,.25),(.755,.33),(.785,.50),(.775,.66),(.72,.705),(.50,.72),(.28,.728),(0,.732)]),
(1.80,[(0,.23),(.66,.23),(.79,.33),(.815,.52),(.80,.70),(.735,.745),(.50,.765),(.28,.772),(0,.777)]),
(1.27,[(0,.22),(.70,.22),(.825,.32),(.845,.56),(.83,.79),(.765,.845),(.52,.872),(.29,.882),(0,.886)]),
(.86,[(0,.22),(.71,.22),(.835,.31),(.855,.57),(.842,.83),(.775,.90),(.62,.935),(.36,.955),(0,.962)]),
(.78,[(0,.22),(.71,.22),(.835,.31),(.855,.57),(.842,.84),(.775,.915),(.72,.965),(.60,.985),(0,1.01)]),
(.10,[(0,.22),(.71,.22),(.835,.31),(.855,.57),(.842,.865),(.785,.945),(.70,1.18),(.575,1.355),(0,1.40)]),
(-.02,[(0,.22),(.71,.22),(.835,.31),(.855,.57),(.842,.868),(.785,.948),(.70,1.19),(.58,1.378),(0,1.425)]),
(-.70,[(0,.22),(.71,.22),(.835,.31),(.855,.57),(.842,.885),(.785,.96),(.70,1.19),(.585,1.38),(0,1.43)]),
(-1.38,[(0,.24),(.70,.24),(.83,.33),(.85,.58),(.835,.895),(.775,.965),(.69,1.18),(.575,1.35),(0,1.395)]),
(-1.46,[(0,.24),(.70,.24),(.825,.33),(.845,.58),(.83,.895),(.77,.965),(.685,1.16),(.57,1.325),(0,1.365)]),
(-1.78,[(0,.27),(.68,.27),(.81,.35),(.83,.58),(.815,.885),(.76,.945),(.70,.965),(.56,.975),(0,.985)]),
(-1.86,[(0,.29),(.66,.29),(.79,.36),(.81,.58),(.795,.86),(.74,.90),(.60,.915),(.40,.922),(0,.928)])]
k=len(S[0][1]); vs=[];fs=[]
def full(sec): h=sec; return [(x,z) for x,z in h]+[(-x,z) for x,z in reversed(h[1:-1])]
m2=2*(k-1)
for y,sec in S: vs+=[(x,y,z) for x,z in full(sec)]
for i in range(len(S)-1):
    for j in range(m2): fs.append((i*m2+j,i*m2+(j+1)%m2,(i+1)*m2+(j+1)%m2,(i+1)*m2+j))
fs+=[tuple(range(m2)),tuple((len(S)-1)*m2+j for j in reversed(range(m2)))]
# caps as quads for clean subdivision
fs=fs[:-2]
for base in(0,(len(S)-1)*m2):
    for j in range(k-1):
        a,b=j,j+1; c,d=(m2-j-1)%m2,(m2-j)%m2
        f=[base+a,base+b,base+c,base+d]; f=list(dict.fromkeys(f)); fs.append(tuple(f if base==0 else f[::-1]))
body=fixn(obj('body',vs,fs,paint,True))
bm=bmesh.new(); bm.from_mesh(body.data); cl=bm.edges.layers.float.get('crease_edge') or bm.edges.layers.float.new('crease_edge')
rowc={1:.5,2:.35,3:.45,4:.75,5:.7,7:.72}; stc={0:.85,3:.5,4:.75,5:.7,9:.75,10:.75,11:.8}
for e in bm.edges:
    a,b=sorted(v.index for v in e.verts); sa,sb=a//m2,b//m2
    if sa!=sb: j=a%m2; j=min(j,m2-j); e[cl]=rowc.get(j,0)
    elif sa in stc: e[cl]=stc[sa]
bm.to_mesh(body.data); bm.free()
md=body.modifiers.new('s','SUBSURF'); md.levels=3; apply(body)
bv=BVHTree.FromObject(body,bpy.context.evaluated_depsgraph_get())
def cut(o,c):
    md=o.modifiers.new('x','BOOLEAN'); md.object=c; md.operation='DIFFERENCE'; md.solver='EXACT'; apply(o); bpy.data.objects.remove(c)
for y in(WF,WR):
    for s in(1,-1): cut(body,cyl('c',(s*.50,y,R+.03),(s*1.1,y,R+.03),.385,gap,40))
sharp(body,32)
# projection helpers onto the shell
def hit(p,d):
    r=bv.ray_cast(V(p),V(d)); return (r[0],r[1]) if r[0] else (None,None)
def side(y,z,off=.003):
    h,n=hit((2,y,z),(-1,0,0)); return h+n*off if h else V((.8,y,z))
def fwd(x,z,off=.003,s=1):
    h,n=hit((x,3*s,z),(0,-s,0)); return h+n*off
def top(x,y,off=.003):
    h,n=hit((x,y,3),(0,0,-1)); return h+n*off
def lineon(fn,pts,w=.006,name='gap'):   # panel gap strip
    P=[]
    for a,b in zip(pts,pts[1:]):
        n=max(1,int(math.dist(a,b)/.03)); P+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    P.append(pts[-1]); vs=[];fs=[]
    for i,p in enumerate(P):
        q=P[min(i+1,len(P)-1)]; r=P[max(i-1,0)]; dx,dy=q[0]-r[0],q[1]-r[1]; l=math.hypot(dx,dy) or 1; ox,oy=-dy/l*w/2,dx/l*w/2
        vs+=[fn(p[0]+ox,p[1]+oy,.0015),fn(p[0]-ox,p[1]-oy,.0015)]
        if i: fs.append((2*i-2,2*i-1,2*i+1,2*i))
    return fixn(obj(name,vs,fs,gap,True))
def patch(fn,quad,m,nu=12,nv=8,off=.004,name='glass'):  # bilinear patch on the shell
    vs=[];fs=[]
    for j in range(nv+1):
        for i in range(nu+1):
            u,v=i/nu,j/nv; p=[(quad[0][c]*(1-u)+quad[1][c]*u)*(1-v)+(quad[3][c]*(1-u)+quad[2][c]*u)*v for c in(0,1)]; vs.append(fn(p[0],p[1],off))
    for j in range(nv):
        for i in range(nu): a=j*(nu+1)+i; fs.append((a,a+1,a+nu+2,a+nu+1))
    return fixn(obj(name,vs,fs,m,True))
ext=[];both=[]   # `both` get mirrored
# glass
both+=[patch(side,[(.50,.972),(-.52,.985),(-.52,1.335),(.13,1.335)],glass),patch(side,[(-.60,.985),(-1.24,.985),(-1.10,1.325),(-.60,1.335)],glass)]
ext+=[patch(top,[(-.60,.70),(.60,.70),(.515,.155),(-.515,.155)],glass,20,10),patch(lambda x,z,o:fwd(x,z,o,-1),[(-.56,1.02),(.56,1.02),(.50,1.31),(-.50,1.31)],glass,16,8)]
both+=[patch(side,[(-.515,.95),(-.605,.95),(-.605,1.345),(-.515,1.345)],black,2,8,.0035,'pillar')]
# panel gaps
both+=[lineon(side,[(.62,.93),(.66,.80),(.66,.36),(.58,.30),(-.48,.30),(-.56,.36),(-.56,1.35)]),lineon(side,[(.62,.93),(.13,1.352),(-.56,1.352)],.008),lineon(side,[(.66,.62),(.86,.62)],.004),lineon(side,[(-.62,.80),(-.62,.62),(-.78,.62),(-.78,.80),(-.62,.80)],.004)]
ext+=[lineon(top,[(-.69,1.84),(-.70,1.27),(-.71,.89),(.71,.89),(.70,1.27),(.69,1.84)]),lineon(lambda x,z,o:fwd(x,z,o,-1),[(-.66,.97),(-.64,.55),(.64,.55),(.66,.97)])]
# box flares
def flare(y,top,wide=.905):
    prof=[(.372,.66),(.372,wide-.004),(.380,wide+.004),(.400,wide),(.475,wide-.022),(.50,wide-.04),(.53,.835),(.56,.79)]; vs=[];fs=[];n=36
    for i in range(n+1):
        a=math.radians(-14+208*i/n)
        for r,x in prof:
            c,q=math.cos(a),math.sin(a); f=1/max(abs(c)**8+abs(q)**8,1e-9)**(1/8) if r>.41 else 1; f=1+(f-1)*.28   # squarer outer edge
            z=R+.03+r*f*q; z=z if z<top-.03 else top-.03+.03*math.tanh((z-top+.03)/.03)*min(1,(r-.37)/.1+.35); vs.append((x,y+r*f*c,z))
    m=len(prof)
    for i in range(n):
        for j in range(m-1): fs.append((i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j))
    fs+=[tuple(range(m)),tuple(n*m+j for j in reversed(range(m)))]
    return sharp(fixn(obj('flare',vs,fs,paint)),30)
fl=[flare(WF,.80),flare(WR,.875)]; both+=fl
for y in(WF,WR): both.append(lathe('well',[(.384,.45),(.384,.80)],gap,'X',(0,y,R+.03),32)); both.append(cyl('wellc',(.44,y,R+.03),(.46,y,R+.03),.384,gap,32))
# front end
ext+=[box('bumper',(0,1.90,.375),(1.52,.20,.21),paint,.035,seg=3),box('intake',(0,1.997,.37),(.98,.02,.115),gap,.004),box('splitter',(0,1.93,.258),(1.46,.20,.022),black,.006),box('skid',(0,1.62,.225),(.85,.70,.012),alu,.004,(-7,0,0)),box('grille',(0,1.902,.585),(.80,.03,.135),gap,.004)]
for i in range(5): ext.append(box('slat',(0,1.922,.535+i*.025),(.78,.012,.006),black,.002))
for i in range(9): ext.append(box('mesh',(-.44+i*.11,2.008,.37),(.007,.006,.11),black,.001))
def lampset(c,r,d,ring=black,lens=lamp,axis=1):
    x,y,z=c; o=[lathe('bowl',[(0,-d),(r*.55,-d*.85),(r*.92,-.006),(r,.004),(r*1.06,.0),(r*1.06,-d),(0,-d*1.1)],chrome,'Y',c,28),lathe('lens',[(0,.014),(r*.5,.011),(r*.9,.002),(r*.93,-.004)],lens,'Y',c,28)]
    o.append(lathe('ring',[(r*.93,.0),(r*.97,.010),(r*1.09,.006),(r*1.11,-d*.8)],ring,'Y',c,28)); return o
both+=[box('hbez',(.59,1.898,.585),(.36,.05,.155),black,.012)]; both+=lampset((.67,1.925,.587),.064,.05); both+=lampset((.505,1.925,.587),.055,.05)
both+=[box('ind',(.735,1.99,.375),(.09,.03,.05),amber,.008)]
# lamp pod on the bonnet nose
ext.append(tube('podbar',[(-.52,1.93,.70),(-.50,1.96,.80),(0,1.97,.81),(.50,1.96,.80),(.52,1.93,.70)],.013,black))
for x in(-.42,-.145,.145,.42):
    ext+=[lathe('pod',[(0,-.12),(.06,-.115),(.098,-.05),(.104,.0),(.108,.012),(.101,.016)],black,'Y',(x,1.985,.835),28),lathe('podlens',[(0,.022),(.055,.018),(.098,.006)],mat('podlamp',(1,.97,.88),.1,emit=(1,.93,.75)),'Y',(x,1.985,.835),28)]
# bonnet: vents, pins, scoop
for s in(1,-1):
    for i in range(4):
        y=1.30-i*.055; p=top(s*.36,y,.004); ext.append(box('vent',p,(.27,.034,.012),gap,.003,(-18,0,0)))
        ext.append(box('louv',p+V((0,.018,.008)),(.27,.02,.005),paint,.002,(12,0,0)))
    p=top(s*.55,1.74,.006); ext.append(cyl('pin',p,p+V((0,0,.018)),.012,alu,10)); ext.append(cyl('pinb',p-V((0,0,.004)),p+V((0,0,.003)),.03,black,14))
sc=box('scoop',(0,-.06,1.458),(.40,.36,.085),paint,.022,(3,0,0),(.86,.8),3); ext+=[sc,box('scoopin',(0,.105,1.458),(.32,.03,.045),gap,.006)]
# mirrors, handles, wipers, aerials
both+=[box('mirror',(.93,.50,1.02),(.19,.095,.115),paint,.03,(0,0,8),seg=3),box('mirg',(.925,.452,1.02),(.155,.008,.085),chrome,.01,(0,0,8)),tube('mirs',[(.80,.52,.965),(.85,.51,.985),(.90,.50,1.0)],.013,black),box('handle',side(-.38,.80,.008),(.02,.15,.028),black,.007)]
for x0,x1 in((-.10,.42),(-.62,-.10)):
    a,b=top(x0,.70,.012),top(x1,.665,.012); ext.append(tube('wiper',[a,(a+b)/2+V((0,0,.012)),b],.006,black))
ext+=[cyl('aerial',(.18,-.95,1.41),(.18,-1.12,1.80),.004,black,6),cyl('ab',(.18,-.95,1.405),(.18,-.955,1.43),.014,black,8),box('puck',(-.2,-1.0,1.425),(.07,.09,.03),black,.012)]
# rear
ext+=[box('rbumper',(0,-1.86,.40),(1.54,.17,.22),paint,.035,seg=3),box('diff',(0,-1.93,.30),(1.0,.07,.09),black,.012),box('spoil',(0,-1.56,1.41),(1.18,.27,.028),paint,.012,(9,0,0)),box('gurney',(0,-1.685,1.41),(1.16,.012,.05),black,.004),box('rplate',(0,-1.90,.72),(.52,.012,.12),cage,.006),lathe('exh',[(.034,.05),(.044,.05),(.044,-.12),(.036,-.12),(.034,.05)],alu,'Y',(-.48,-1.93,.265),20),cyl('exhi',(-.48,-1.90,.265),(-.48,-1.905,.265),.036,gap,16)]
both+=[box('spm',(.54,-1.47,1.375),(.03,.17,.07),paint,.008),box('spend',(.60,-1.57,1.40),(.016,.25,.11),black,.006,(9,0,0)),box('tbez',(.655,-1.875,.735),(.27,.03,.22),black,.012),box('tl1',(.655,-1.892,.785),(.235,.02,.085),tail,.01),box('tl2',(.71,-1.892,.685),(.125,.02,.075),amber,.01),box('tl3',(.585,-1.892,.685),(.105,.02,.075),mat('white',(.8,.8,.78),.2),.01)]
both+=[box('flapf',(.80,WF-.43,.255),(.24,.012,.30),flap,.004,(-6,0,0)),box('flapr',(.80,WR-.44,.255),(.24,.012,.32),flap,.004,(-6,0,0)),box('sill',(.80,0,.245),(.08,1.62,.06),black,.015)]
ext.append(box('floor',(0,-.05,.235),(1.36,3.3,.05),gap,.01))
for s in(-1,1): ext.append(tube('tow',[(s*.36,1.99,.30),(s*.36,2.05,.30),(s*.36,2.05,.34),(s*.36,1.99,.34)],.009,red))
ext+=both+[mirror(o) for o in both]
# livery UVs
def livery(o):
    me=o.data; uv=me.uv_layers.active or me.uv_layers.new(name='UVMap'); mw=o.matrix_world
    for p in me.polygons:
        n=p.normal
        for li in p.loop_indices:
            c=me.vertices[me.loops[li].vertex_index].co; u=(c.y+2.05)/4.1; sx=2048/4.1
            if abs(n.z)>.8 and c.z>.6: v=1360+344+c.x*sx*.68
            else: v=(0 if n.x>=0 else 680)+680-(c.z-.1)*sx*.96
            if abs(n.y)>.75: u=.985 if c.y>0 else .02
            uv.data[li].uv=(u,1-v/2048)
for o in [body]+ext:
    if o.data.materials and o.data.materials[0]==paint: livery(o)
# split bonnet so that it stays visible from the cockpit
fr=bpy.data.objects.new('hood',body.data.copy()); bpy.context.scene.collection.objects.link(fr)
for o,keep in((body,lambda c:c.y<.86),(fr,lambda c:c.y>=.86)):
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[f for f in b.faces if not keep(f.calc_center_median())],context='FACES'); b.to_mesh(o.data); b.free()
front=[o for o in ext if min((v.co.y for v in o.data.vertices))>.88]; rest=[o for o in ext if o not in front]
hood=join('hood',[fr]+front); shell=join('shell',[body]+rest)
# ---------------- wheel
w=[lathe('tyre',[(.205,-.092),(.225,-.108),(.27,-.115),(.302,-.108),(.314,-.092),(.314,.092),(.302,.108),(.27,.115),(.225,.108),(.205,.092)],rubber,'X',n=56,deg=50)]
vs=[];fs=[]
for i in range(34):
    for x,l,da,ww in((-.078,.040,0,.050),(-.026,.034,.5,.042),(.026,.034,0,.042),(.078,.040,.5,.050)):
        M=Matrix.Rotation(2*math.pi*(i+da)/34,3,'X')@Matrix.Translation((0,0,0)).to_3x3(); Z=Matrix.Rotation(math.radians(18 if x>0 else -18),3,'Z'); b=len(vs)
        for kz in(-1,1):
            for jy in(-1,1):
                for ix in(-1,1): q=Z@V((ix*ww/2*(.88 if kz>0 else 1),jy*l/2*(.85 if kz>0 else 1),0)); vs.append(M@V((x+q.x,q.y,.317+kz*.009)))
        fs+=[tuple(b+t for t in f) for f in((4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5))]
w.append(obj('tread',vs,fs,rubber))
w.append(lathe('barrel',[(.205,-.092),(.212,-.098),(.200,-.098),(.186,-.07),(.180,.03),(.190,.080),(.200,.099),(.213,.099),(.205,.092)],rim,'X',n=56))
for i in range(8):
    a=2*math.pi*i/8; vs=[];q=[(.045,.034,.050,.085),(.12,.021,.058,.088),(.192,.027,.050,.082)]
    for r,hw,x0,x1 in q:
        for x,h in((x0,hw),(x1,hw*.72),(x1,-hw*.72),(x0,-hw)): vs.append(Matrix.Rotation(a,3,'X')@V((x,h,r)))
    f=[(4*j+m,4*j+(m+1)%4,4*j+4+(m+1)%4,4*j+4+m) for j in(0,1) for m in range(4)]; w.append(bevel(fixn(obj('sp',vs,f,rim)),.004,2))
w+=[lathe('hub',[(0,.092),(.03,.092),(.036,.086),(.062,.084),(.066,.05),(0,.05)],rim,'X',n=28),lathe('cap',[(0,.104),(.020,.102),(.024,.09)],yellow,'X',n=20)]
for i in range(5):
    a=2*math.pi*i/5; w.append(cyl('nut',(.08,.047*math.cos(a),.047*math.sin(a)),(.097,.047*math.cos(a),.047*math.sin(a)),.008,alu,6))
wheel=join('wheel',w)
brake=join('brake',[lathe('disc',[(.05,-.01),(.05,.0),(.155,.0),(.155,-.022),(.05,-.022)],alu,'X',(.02,0,0),36),box('cal',(.01,-.11,.06),(.07,.07,.13),yellow,.012,(32,0,0)),cyl('axle',(-.45,0,0),(.05,0,0),.022,black,10)])
# ---------------- cockpit (right-hand drive)
c=[];DX=.36
# dash: lofted cowl
P=[(.80,.925),(.60,.955),(.47,.955),(.415,.93),(.40,.86),(.43,.70),(.50,.60)]; vs=[];fs=[];nx=20
for i in range(nx+1):
    x=-.74+1.48*i/nx; b=.012*math.cos(x*2.1)
    for y,z in P: vs.append((x,y-.03*(1-(x/.74)**2),z+b))
for i in range(nx):
    for j in range(len(P)-1): a=i*len(P)+j; fs.append((a,a+1,a+len(P)+1,a+len(P)))
c.append(sharp(fixn(obj('dash',vs,fs,dash)),50))
c+=[box('binn',(DX,.40,.955),(.34,.14,.075),dash,.022,(-10,0,0),seg=3)]
scr=obj('display',[(DX-.115,.322,.905),(DX+.115,.322,.905),(DX+.115,.340,1.003),(DX-.115,.340,1.003)],[(0,1,2,3)],screen,uv=[(0,0),(1,0),(1,1),(0,1)])
c.append(box('dbez',(DX,.340,.954),(.262,.02,.128),black,.010,(-10.5,0,0)))
c+=[box('panel',(0,.385,.80),(.30,.04,.22),mat('carbon',(.03,.03,.033),.3),.012,(-14,0,0))]
for r in range(3):
    for i in range(5):
        x=-.11+i*.055; z=.86-r*.055; y=.362-(.86-z)*-.24; c.append(box('sw',(x,y-.012,z),(.022,.02,.030),[black,red,yellow,black,alu][(i+r*2)%5],.004,(-14+(r*17+i*31)%2*18,0,0)))
c+=[box('trip',(-.40,.37,.965),(.17,.05,.085),black,.012,(-12,0,0)),box('tripg',(-.40,.343,.967),(.135,.004,.05),mat('lcd',(.35,.42,.25),.3),.002,(-12,0,0))]
for x in(-.66,.66,-.12,.12): c.append(lathe('airv',[(0,-.01),(.036,-.01),(.040,.012),(.046,.008),(.048,-.02)],black,'Y',(x,.405,.895),20)) if abs(x)>.5 else None
c=[o for o in c if o]
c.append(tube('ext',[(-.18,.47,.40),(-.20,.36,.48),(-.17,.33,.55),(-.12,.36,.62)],.012,red)); c.append(cyl('fire',(-.55,.25,.30),(-.12,.25,.30),.065,red,20))
# floor tunnel, shifter, handbrake
c+=[box('tunnel',(0,-.2,.36),(.24,1.5,.20),dash,.03),box('floor2',(0,-.1,.26),(1.4,1.9,.03),dash,0),cyl('shift',(.10,.18,.44),(.13,.14,.80),.011,alu,12),lathe('knob',[(0,.05),(.018,.046),(.024,.02),(.018,-.02),(0,-.024)],yellow,'Z',(.132,.138,.81),18),cyl('hbs',(.185,.16,.44),(.205,.10,.76),.012,alu,12),cyl('hb',(.196,.127,.62),(.207,.095,.79),.017,suede,14)]
# door cards, pillars, roof and cage
def quad(name,p,m,t=.02):
    o=fixn(obj(name,p,[(0,1,2,3)],m)); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=t; md.offset=0; apply(o); return bevel(o,.006,2)
hb=[quad('card',[(.755,.86,.26),(.755,-.75,.26),(.745,-.75,.955),(.745,.80,.935)],dash,.04),box('pull',(.715,.05,.76),(.02,.18,.025),yellow,.006),box('pocket',(.72,.15,.42),(.05,.55,.16),black,.02)]
hb+=[quad('apil',[(.765,.72,.935),(.70,.70,.955),(.515,.145,1.355),(.585,.10,1.33)],dash,.03),quad('rail',[(.59,.14,1.335),(.50,.14,1.365),(.50,-1.3,1.37),(.60,-1.3,1.33)],dash,.03),quad('bpil',[(.755,-.50,.94),(.755,-.62,.94),(.59,-.62,1.36),(.59,-.50,1.36)],dash,.03)]
hb+=[tube('cageA',[(.70,.46,.28),(.70,.50,.90),(.68,.52,.95),(.52,.10,1.315),(.50,.04,1.33),(.50,-.60,1.34),(.50,-.68,1.335)],.0195,cage,16),tube('cageB',[(.70,-.60,.28),(.71,-.60,.90),(.70,-.60,.97),(.52,-.60,1.315),(.47,-.60,1.34),(0,-.60,1.35)],.0195,cage,16),cyl('x1',(.70,.45,.36),(.70,-.58,.74),.018,cage,14),cyl('x2',(.70,.45,.72),(.70,-.58,.36),.018,cage,14)]
hb+=[cyl('gus',(.695,.46,.84),(.60,.33,1.10),.012,cage,12)]
c+=hb+[mirror(o) for o in hb]
c+=[quad('roof',[(-.52,.13,1.375),(.52,.13,1.375),(.52,-1.35,1.39),(-.52,-1.35,1.39)],mat('liner',(.10,.10,.10),.95),.02),cyl('cross',(-.50,.065,1.322),(.50,.065,1.322),.018,cage,14),cyl('dg',(-.49,.05,1.33),(.49,-.60,1.34),.018,cage,14),cyl('dg2',(.49,.05,1.33),(-.49,-.60,1.34),.018,cage,14)]
c+=[box('mir',(0,.13,1.285),(.26,.03,.065),black,.014),box('mirg',(0,.113,1.285),(.24,.004,.05),chrome,.002)]
c.append(quad('strip',[(-.575,.235,1.305),(.575,.235,1.305),(.535,.155,1.36),(-.535,.155,1.36)],mat('sunstrip',(.05,.23,.22),.5),.004))
for s in(-1,1):
    x=s*DX
    c+=seat(x,-.555,.44,.20,.78)
cock=join('cockpit',c)
# steering wheel, built at origin in its own plane (axis = Y toward driver -Y) then placed
sw=[tube('rimw',[(.168*math.cos(a),0,.168*math.sin(a)*(.93 if math.sin(a)<0 else 1)) for a in[2*math.pi*i/24 for i in range(24)]],.0155,suede,16,True)]
for a in(180,0,270): t=math.radians(a); sw.append(box('spk',(.088*math.cos(t),.014,.088*math.sin(t)),(.15 if a!=270 else .040,.007,.040 if a!=270 else .14),alu,.003))
sw+=[lathe('boss',[(0,-.010),(.034,-.010),(.040,.0),(.042,.05),(0,.05)],black,'Y',n=28),box('mark',(0,0,.169),(.030,.036,.0355),yellow,.008),cyl('col',(0,.04,0),(0,.26,0),.022,black,14)]
for x,m in((-.058,red),(.058,yellow),(-.058,belt),(.058,alu)): sw.append(cyl('btn',(x,.012,.012 if m in(red,yellow) else -.012),(x,.002,.012 if m in(red,yellow) else -.012),.008,m,12))
# thicker moulded grips, stitching, bezels and shift paddles
for c0 in(0,180): sw.append(tube('grp',[(.168*math.cos(math.radians(c0+a)),0,.168*math.sin(math.radians(c0+a))) for a in range(-34,35,8)],.0182,suede,16))
for k in range(72):
    a=2*math.pi*k/72; c0=V((.1535*math.cos(a),-.0035,.1535*math.sin(a)*(.93 if math.sin(a)<0 else 1))); t=V((-math.sin(a),0,math.cos(a))); sw.append(cyl('st',c0-t*.0022+V((0,-.003,0)),c0+t*.0022+V((0,.003,0)),.0009,glove2,5))
for x,z in((-.058,.012),(.058,.012),(-.058,-.012),(.058,-.012)): sw.append(lathe('bz',[(.0085,.012),(.0085,.004),(.0112,.004),(.0112,.012)],black,'Y',(x,0,z),16))
for k in range(6): a=math.radians(60*k); sw.append(cyl('bolt',(.030*math.cos(a),-.006,.030*math.sin(a)),(.030*math.cos(a),-.0125,.030*math.sin(a)),.0036,alu,6))
for s_ in(1,-1): sw+=[box('pad',(s_*.096,.034,-.004),(.050,.004,.034),mat('carbon',(.03,.03,.033),.3),.0018,(0,s_*8,0)),box('arm',(s_*.055,.036,.012),(.060,.006,.014),alu,.002)]
exec(open('tools/crew.py').read(),globals()); HG=[grip(1),grip(-1)]
hands=join('hands',HG[0][0]+HG[1][0]); steer=join('steer',sw)
for o in(steer,hands): o.location=(DX,.235,.885); o.rotation_euler=(math.radians(-19),0,0)
wheel.location=(.77,WF,R); brake.location=(.72,WF,R)
objs=[shell,hood,wheel,brake,cock,steer,hands,scr]
bpy.context.view_layer.update()
print('TRIS',{o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in objs})
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('raw/car.blend'))
