# Original open-top hill 4x4. Same axes as car.py (y forward, z up, ground at z=0). Reuses its materials, lamps, steering wheel and gloves.
import sys,os; sys.path.insert(0,os.path.join(os.getcwd(),'tools'))
from bl import *
reset(); SRC=open('tools/car.py').read()
def use(a,b): exec(SRC[SRC.index(a):SRC.index(b)],globals())
use("paint=mat(","WF,WR,R=")
exec(open('tools/crew.py').read(),globals())
P=mat('jpaint',(.13,.16,.07),.3); canvas=mat('canvas',(.10,.085,.055),.95); decal=mat('decal',(1,1,1),.4,img='raw/decal_jeep.png'); suit=sleeve; jerry=mat('jerry',(.06,.07,.035),.5); helm=mat('helmet',(.85,.82,.72),.2)
WF,WR,R,TX=1.27,-1.25,.39,.80
use("def lampset","both+=[box('hbez'")
def prism(name,poly,x0,x1,m,bev=.008,seg=2):   # (y,z) outline extruded along x
    n=len(poly); vs=[(x,y,z) for x in(x0,x1) for y,z in poly]; fs=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    o=fixn(obj(name,vs,fs,m)); return bevel(o,bev,seg) if bev else o
def beam(a,b,w,t,m,bev=.006):
    a,b=V(a),V(b); d=b-a; q=d.to_track_quat('Y','Z').to_matrix(); o=box('beam',(0,0,0),(w,d.length,t),m,bev)
    for v in o.data.vertices: v.co=q@v.co+(a+b)/2
    return o
def disc(c,ax,r,u0=(.25,.5),ur=(.245,.49)):      # number roundel: ax gives (right, up)
    rt,up=V(ax[0]),V(ax[1]); n=40; a=[2*math.pi*i/n for i in range(n)]
    return obj('disc',[V(c)+rt*r*math.cos(t)+up*r*math.sin(t) for t in a],[tuple(range(n))],decal,uv=[(u0[0]+ur[0]*math.cos(t),u0[1]+ur[1]*math.sin(t)) for t in a])
def plate(p,uv,m=decal): return obj('plate',p,[(0,1,2,3)],m,uv=[(uv[0],uv[1]),(uv[2],uv[1]),(uv[2],uv[3]),(uv[0],uv[3])])
def arc(c,r,a0,a1,n): return [(c[0]+r*math.cos(math.radians(a0+(a1-a0)*i/n)),c[1]+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
F=[];Fb=[];B=[];Bb=[]     # front (seen from the cockpit) / rest, with b = mirrored
# ---- bonnet and engine bay
S=[(.60,.625,1.125),(.90,.605,1.120),(1.35,.560,1.100),(1.70,.520,1.075),(1.755,.510,1.045)]; vs=[];fs=[]
for y,h,z in S:
    s=[(h,.52),(h,z-.085),(h-.018,z-.035),(h-.07,z-.006),(h*.5,z+.012),(0,z+.018)]; vs+=[(x,y,q) for x,q in s]+[(-x,y,q) for x,q in s[-2::-1]]
k=11
for i in range(len(S)-1): fs+=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for j in range(k-1)]
fs+=[tuple(range(k)),tuple((len(S)-1)*k+j for j in range(k))]; F.append(sharp(fixn(obj('bon',vs,fs,P)),32))
for a,b in zip(S,S[1:]): Fb.append(cyl('gap',(a[1]+.0005,a[0],a[2]-.105),(b[1]+.0005,b[0],b[2]-.105),.0045,gap,6))
for y in(.82,1.52): Fb+=[box('latch',(.615-.075*(y-.60),y,1.005),(.022,.035,.085),black,.005)]
F+=[box('bulge',(0,1.10,1.128),(.44,.62,.045),P,.018,(-2.2,0,0),seg=3),box('bulin',(0,1.415,1.113),(.34,.012,.022),gap,.002)]
for i in range(5): Fb.append(box('vent',(.40,1.02-i*.05,1.123-.001*i),(.16,.024,.012),gap,.003,(-16,0,0)))
# ---- grille: body-colour surround, horizontal bars, round lamps
F+=[box('nose',(0,1.765,.80),(1.06,.05,.53),P,.022,seg=3),box('gr',(0,1.782,.84),(.50,.03,.27),gap,.006)]
for i in range(4): F.append(box('bar',(0,1.797,.745+i*.063),(.50,.022,.022),P,.006))
for x in(-.125,.125): F.append(box('barv',(x,1.790,.84),(.012,.012,.27),black,.002))
Fb+=lampset((.385,1.812,.855),.098,.05); Fb.append(box('ind',(.385,1.795,.665),(.11,.02,.045),amber,.008))
F.append(box('badge',(0,1.794,1.012),(.20,.01,.030),alu,.004))
# ---- front wings with angled drop, inner liner
Fb+=[prism('wing',[(1.90,.80),(1.76,.975),(.94,.975),(.63,.60),(.63,.55),(.665,.55),(.965,.925),(1.735,.925),(1.862,.78)],.515,.905,P,.010),
     prism('lip',[(1.905,.775),(1.905,.808),(1.768,.982),(.934,.982),(.622,.605),(.622,.572),(.95,.945),(1.755,.945)],.900,.932,black,.007),
     box('winglamp',(.80,1.80,.918),(.09,.05,.05),amber,.014,(-50,0,0)),box('inner',(.50,1.25,.64),(.05,.95,.28),gap,0)]
# ---- bumper, winch, guard hoop, skid plate
F+=[box('bump',(0,1.965,.60),(1.58,.13,.155),black,.022,seg=3),box('wplate',(0,2.032,.60),(.36,.012,.12),alu,.004),box('wslot',(0,2.040,.60),(.20,.008,.035),gap,.003),cyl('winch',(-.17,1.93,.73),(.17,1.93,.73),.048,alu,20),box('wm',(-.215,1.93,.73),(.10,.13,.12),black,.02),box('wm2',(.215,1.93,.73),(.10,.13,.12),black,.02),
    tube('hoop',[(-.47,1.96,.67),(-.45,1.99,.90),(-.36,2.0,.985),(0,2.0,.99),(.36,2.0,.985),(.45,1.99,.90),(.47,1.96,.67)],.022,black,14),box('skid',(0,1.70,.455),(.80,.50,.014),alu,.004,(20,0,0)),]
Fb+=[tube('tow',[(.60,2.02,.57),(.60,2.09,.57),(.60,2.09,.62),(.60,2.02,.62)],.013,red),box('bend',(.82,1.93,.63),(.12,.12,.12),black,.02,(0,0,-18))]
for x in(-.235,.235): F+=[lathe('pod',[(0,-.10),(.06,-.095),(.092,-.04),(.098,.0),(.102,.012),(.095,.016)],black,'Y',(x,2.025,.845),26),lathe('podlens',[(0,.022),(.052,.018),(.092,.006)],mat('podlamp',(1,.97,.88),.1,emit=(1,.93,.75)),'Y',(x,2.025,.845),26)]
# ---- snorkel and mirrors stay in view from the cockpit
sn=[(-.66,1.02,1.035),(-.72,.90,1.05),(-.735,.70,1.10),(-.735,.60,1.24),(-.725,.50,1.62),(-.725,.49,1.72)]
F+=[tube('snork',sn,.034,black,16),box('snhead',(-.725,.50,1.79),(.10,.13,.13),black,.025,seg=3),box('sngr',(-.725,.567,1.79),(.075,.01,.09),gap,.003)]
Fb+=[lathe('mirb',[(0,.03),(.05,.028),(.082,.008),(.085,-.004)],black,'Y',(.86,.555,1.30),24),lathe('mirg',[(0,.0),(.080,.0)],chrome,'Y',(.86,.552,1.30),24),tube('mirs',[(.70,.60,1.15),(.76,.585,1.24),(.82,.57,1.29)],.010,black)]
# ---- tub
tub=[(.62,.50),(.62,1.125),(.44,1.125),(.40,.62),(-.40,.62),(-.44,1.125),(-1.86,1.125),(-1.86,.60)]+arc((WR,R),.52,157,17,18)+[(-.72,.50)]
Bb+=[prism('side',tub,.690,.728,P,.007),prism('door',[(.392,.60),(.392,1.04),(.30,1.075),(-.30,1.075),(-.392,1.04),(-.392,.60)],.700,.738,P,.012),box('hinge',(.742,.36,.95),(.014,.07,.035),black,.004),box('hinge',(.742,.36,.70),(.014,.07,.035),black,.004),box('handle',(.750,-.30,.98),(.022,.12,.024),black,.007)]
fl=arc((WR,R),.525,170,2,18); flo=arc((WR,R),.565,170,2,18)
Bb+=[prism('flare',fl+flo[::-1],.70,.925,black,.008)]
Bb+=[disc((.7395,0,.835),((0,1,0),(0,0,1)),.185)]
B+=[plate([(.7295,-1.56,.985),(.7295,-.62,.985),(.7295,-.62,1.098),(.7295,-1.56,1.098)],(.5,.76,1,1)),plate([(-.7295,-.62,.985),(-.7295,-1.56,.985),(-.7295,-1.56,1.098),(-.7295,-.62,1.098)],(.5,.76,1,1))]
Bb+=[cyl('step',(.80,.50,.44),(.80,-.62,.44),.030,black,14),cyl('st1',(.80,.42,.44),(.55,.42,.52),.020,black,10),cyl('st2',(.80,-.54,.44),(.55,-.54,.52),.020,black,10),box('flapr',(.80,WR-.60,.42),(.25,.012,.32),flap,.004,(-6,0,0)),box('flapf',(.79,.60,.40),(.23,.012,.24),flap,.004,(-6,0,0)),box('rail',(.71,-1.15,1.130),(.052,1.42,.022),black,.006)]
B+=[box('floor',(0,-.62,.55),(1.38,2.46,.05),gap,.004),box('tail',(0,-1.865,.86),(1.44,.04,.54),P,.012),box('cowl',(0,.60,.86),(1.40,.06,.52),P,.008),box('bed',(0,-1.40,.80),(1.20,.80,.05),black,.006)]
Bb+=[box('arch',(.58,WR,.86),(.22,1.05,.06),black,.02),box('frame',(.38,0,.47),(.09,3.5,.11),black,.008)]
for y in(WF,WR): B+=[cyl('axle',(-.62,y,R),(.62,y,R),.042,black,14),lathe('diff',[(0,-.12),(.08,-.10),(.125,-.02),(.125,.03),(.07,.11),(0,.12)],black,'Y',(.16,y,R),20)]
# ---- rear: spare wheel is added after the wheel is built
B+=[box('rbump',(0,-1.95,.60),(1.50,.12,.14),black,.02,seg=3),cyl('hitch',(0,-2.0,.60),(0,-2.06,.60),.024,alu,12),lathe('exh',[(.026,.05),(.034,.05),(.034,-.12),(.028,-.12),(.026,.05)],alu,'Y',(-.52,-1.96,.47),18),box('rplate',(-.45,-1.892,.70),(.36,.010,.10),cage,.005)]
Bb+=[lathe('tl',[(0,.022),(.04,.018),(.052,.004),(.052,-.012)],tail,'Y',(.63,-1.905,.98),22),lathe('tr',[(0,.02),(.03,.016),(.040,.004),(.040,-.012)],amber,'Y',(.63,-1.903,.87),20)]
for o in[o for o in Bb if o.name.startswith(('tl','tr'))]:
    c=-1.905
    for v in o.data.vertices: v.co.y=2*c-v.co.y
    o.data.flip_normals()
# jerry can and lashed crates
B+=[box('jerry',(-.48,-1.98,.95),(.30,.14,.40),jerry,.03,seg=3),box('jstrap',(-.48,-1.98,.95),(.312,.150,.03),black,.004),cyl('jcap',(-.40,-1.98,1.14),(-.40,-1.98,1.185),.025,black,12),box('crate',(.26,-1.42,.98),(.52,.56,.32),canvas,.03,seg=3),box('crate2',(-.32,-1.38,.94),(.46,.50,.24),black,.03,seg=3)]
for y in(-1.56,-1.28): B.append(box('strap',(.26,y,.98),(.535,.035,.334),belt,.004))
# shovel on the left
B+=[cyl('shaft',(-.752,-.52,1.165),(-.752,-1.30,1.165),.014,mat('wood',(.25,.13,.05),.7),10),box('blade',(-.752,-1.43,1.165),(.012,.27,.17),alu,.005)]
# ---- windscreen frame, cage, canvas top (shared by both views)
def frame():
    b,t=((.665,.615,1.13),(.600,.455,1.63)); o=[]
    for s in(1,-1): o.append(beam((s*b[0],b[1],b[2]),(s*t[0],t[1],t[2]),.050,.042,P))
    o+=[beam((-.69,b[1],b[2]+.01),(.69,b[1],b[2]+.01),.05,.045,P),beam((-.62,t[1],t[2]),(.62,t[1],t[2]),.05,.05,P)]
    for s in(1,-1):
        o+=[tube('cA',[(s*.625,.40,.60),(s*.635,.44,1.05),(s*.60,.40,1.58),(s*.575,.33,1.68),(s*.56,.10,1.705),(s*.56,-.45,1.72)],.024,black,16),
            tube('cR',[(s*.56,-.50,1.72),(s*.58,-.62,1.66),(s*.61,-1.10,1.36),(s*.62,-1.52,1.10)],.024,black,16)]
    o+=[tube('hoop',[(-.63,-.50,.58),(-.64,-.50,1.30),(-.61,-.50,1.64),(-.52,-.50,1.72),(0,-.50,1.725),(.52,-.50,1.72),(.61,-.50,1.64),(.64,-.50,1.30),(.63,-.50,.58)],.026,black,16),cyl('hx',(-.60,-.50,1.60),(.63,-.50,.95),.020,black,12),cyl('xf',(-.575,.33,1.68),(.575,.33,1.68),.022,black,14)]
    return o
def seats(): return seat(.36)+seat(-.36)
B+=frame()+seats()
B.append(plate([(-.64,.612,1.155),(.64,.612,1.155),(.58,.462,1.605),(-.58,.462,1.605)],(0,0,1,1),glass)); gi=B[-1]
# roof lamp bar
B+=[cyl('lbar',(-.52,.50,1.70),(.52,.50,1.70),.016,black,10)]
for x in(-.39,-.13,.13,.39): B+=[lathe('pod',[(0,-.09),(.06,-.085),(.088,-.03),(.094,.0),(.098,.012),(.091,.016)],black,'Y',(x,.52,1.79),24),lathe('podlens',[(0,.022),(.05,.018),(.088,.006)],mat('podlamp'),'Y',(x,.52,1.79),24),cyl('ps',(x,.50,1.70),(x,.50,1.74),.010,black,8)]
B+=[cyl('aer',(.60,-1.80,1.12),(.60,-1.98,1.95),.004,black,6)]
B+=[box('dashx',(0,.49,.98),(1.36,.24,.26),P,.03)]
# ---- wheel: chunky mud tyre on a plain steel rim
w=[lathe('tyre',[(.205,-.098),(.225,-.118),(.29,-.128),(.352,-.122),(.374,-.104),(.374,.104),(.352,.122),(.29,.128),(.225,.118),(.205,.098)],rubber,'X',n=56,deg=50)]; vs=[];fs=[]
for i in range(22):
    for x,l,da,ww,rz in((-.092,.062,0,.062,14),(-.030,.050,.5,.052,-22),(.030,.050,0,.052,22),(.092,.062,.5,.062,-14)):
        M=Matrix.Rotation(2*math.pi*(i+da)/22,3,'X'); Z=Matrix.Rotation(math.radians(rz),3,'Z'); b=len(vs)
        for kz in(-1,1):
            for jy in(-1,1):
                for ix in(-1,1): q=Z@V((ix*ww/2*(.86 if kz>0 else 1),jy*l/2*(.82 if kz>0 else 1),0)); vs.append(M@V((x+q.x,q.y,.381+kz*.011-(.006 if abs(x+q.x)>.10 else 0))))
        fs+=[tuple(b+t for t in f) for f in((4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5))]
    for sd in(-1,1):                                        # sidewall lugs
        a=2*math.pi*(i+.25)/22; o=box('lug',(0,0,0),(.018,.040,.055),rubber,0); M=Matrix.Rotation(a,3,'X')
        b=len(vs); vs+=[M@(v.co+V((sd*.122,0,.335))) for v in o.data.vertices]; fs+=[tuple(b+t for t in p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o)
w.append(obj('tread',vs,fs,rubber))
w+=[lathe('barrel',[(.205,-.098),(.214,-.106),(.200,-.106),(.184,-.07),(.178,.01),(.186,.080),(.200,.104),(.216,.104),(.206,.094)],rim,'X',n=56),lathe('face',[(.186,.035),(.165,.058),(.135,.064),(.105,.050),(.075,.050),(.070,.072),(.045,.076),(.040,.104),(0,.108)],rim,'X',n=56,deg=28)]
for i in range(8):
    a=2*math.pi*(i+.5)/8; w.append(cyl('hole',(.050,.137*math.cos(a),.137*math.sin(a)),(.0665,.137*math.cos(a),.137*math.sin(a)),.020,gap,14))
for i in range(6): a=2*math.pi*i/6; w.append(cyl('nut',(.05,.088*math.cos(a),.088*math.sin(a)),(.068,.088*math.cos(a),.088*math.sin(a)),.009,alu,6))
wheel=join('wheel',w)
brake=join('brake',[lathe('disc',[(.05,-.01),(.05,.0),(.155,.0),(.155,-.022),(.05,-.022)],alu,'X',(.02,0,0),36),box('cal',(.01,-.11,.06),(.07,.07,.13),black,.012,(32,0,0)),cyl('axle',(-.30,0,0),(.05,0,0),.03,black,10)])
sp=bpy.data.objects.new('spare',wheel.data.copy()); bpy.context.scene.collection.objects.link(sp); T=Matrix.Rotation(-math.pi/2,3,'Z')
for v in sp.data.vertices: v.co=T@v.co+V((.16,-2.03,1.00))
B.append(sp)
# ---- cockpit
def crew_lap():      # what the driver sees looking down: own legs, and the co-driver with notes
    o=[limb('leg',[(.36+d*.09,-.36,.93),(.36+d*.125,-.05,.965),(.36+d*.12,.12,.92),(.36+d*.10,.34,.66)],[.092,.080,.072,.058],suit,34,20,.07,d*2) for d in(1,-1)]
    return o+crew(-.36,False,1.475,suit=suit,helm=helm,stripe=belt)
DX=.36; OFF=V((0,.025,.225)); c=frame()+seats()
c+=[box('dash',(0,.485,.985),(1.38,.23,.25),P,.03,seg=3),box('pad',(0,.475,1.112),(1.38,.25,.035),dash,.015,seg=3),box('grab',(-.36,.355,1.07),(.34,.022,.022),black,.009)]
for x in(-.44,-.28): c.append(cyl('gs',(x,.355,1.07),(x,.40,1.07),.009,black,8))
c+=[box('pod',(DX,.425,1.185),(.32,.13,.165),black,.024,(-10,0,0),seg=3),box('dbez',(DX,.367,1.179),(.262,.02,.128),black,.010,(-10.5,0,0))]
scr=obj('display',[V(p)+OFF for p in((DX-.115,.322,.905),(DX+.115,.322,.905),(DX+.115,.340,1.003),(DX-.115,.340,1.003))],[(0,1,2,3)],screen,uv=[(0,0),(1,0),(1,1),(0,1)])
c.append(box('panel',(0,.365,.985),(.24,.014,.19),mat('carbon',(.03,.03,.033),.3),.006))
for r in range(2):
    for i in range(4): c.append(cyl('tog',(-.078+i*.052,.360,1.035-r*.055),(-.078+i*.052,.335,1.045-r*.055),.007,[alu,red,alu,yellow][(i+r)%4],8))
for x in(-.055,.055): c+=[lathe('gaug',[(0,.004),(.032,.004),(.038,-.008),(.040,.01)],black,'Y',(x,.352,.925),22)]
# instruments, screws, vents, stitching, loom, extinguisher, handbrake
for x in(-.055,.055):
    c+=[lathe('gring',[(.034,.006),(.040,-.012),(.043,-.012),(.045,.004)],alu,'Y',(x,.352,.925),28),cyl('gface',(x,.351,.925),(x,.349,.925),.033,mat('carbon'),24),box('needle',(x+.006,.3475,.932),(.0030,.0015,.030),red,0,(0,38,0)),cyl('ghub',(x,.349,.925),(x,.3455,.925),.004,black,10)]
    for k in range(9): a=math.radians(-130+k*32.5); c.append(box('tick',(x+.0275*math.sin(a),.3482,.925+.0275*math.cos(a)),(.0018,.001,.006),cage,0,(0,math.degrees(a),0)))
for x in(-.110,.110):
    for z in(.900,1.070): c+=[cyl('scr',(x,.359,z),(x,.355,z),.0058,alu,12),box('slot',(x,.3546,z),(.008,.0008,.0014),gap,0,(0,35*x*9,0))]
for r in range(2):
    for i in range(4): c+=[cyl('tb',(-.078+i*.052,.360,1.035-r*.055),(-.078+i*.052,.353,1.036-r*.055),.0125,black,12),box('lbl',(-.078+i*.052,.3565,1.012-r*.055),(.026,.001,.0055),cage,0)]
for x in(-.62,.62):
    c.append(lathe('ventr',[(.030,.004),(.036,-.012),(.043,-.012),(.046,.004)],black,'Y',(x,.374,1.035),26))
    for k in range(-2,3): c.append(box('ventb',(x,.372,1.035+k*.012),(.058-.006*abs(k),.012,.0022),black,0,(-22,0,0)))
for k in range(92): c.append(cyl('sti',(-.682+k*.015,.3535,1.1275),(-.674+k*.015,.3535,1.1275),.0011,glove2,5))
for k,(x0,x1,z) in enumerate(((.10,.30,.90),(-.12,-.40,.905),(.12,.22,.88))): c.append(tube('loom',[(x0,.366,z+.03),((x0+x1)/2,.345,z-.035-.01*k),(x1,.375,z-.02)],.0055,rubber,8))
c+=[lathe('ext',[(0,-.17),(.040,-.165),(.045,-.14),(.045,.10),(.035,.135),(.014,.150),(.014,.175),(0,.175)],red,'X',(-.30,.12,.63),26),box('exb',(-.30,.12,.63),(.030,.094,.094),alu,.004),box('exl',(-.33,.075,.63),(.10,.004,.050),cage,.001),
    beam((.165,-.02,.74),(.175,.10,1.02),.022,.030,alu,.004),capsules('hbg',[((.174,.085,.985),.0165,(.181,.122,1.085),.0175)],suede,.004,500),cyl('hbb',(.170,.03,.86),(.200,.03,.86),.012,black,12)]
c+=crew_lap()
c+=[box('trip',(-.12,.44,1.160),(.17,.06,.075),black,.012,(-12,0,0)),box('tripg',(-.12,.409,1.162),(.135,.004,.045),mat('lcd',(.35,.42,.25),.3),.002,(-12,0,0))]
c+=[box('tun',(0,-.05,.68),(.24,1.0,.18),dash,.04,seg=3),tube('shift',[(.07,.16,.75),(.08,.17,.90),(.10,.12,1.0)],.011,alu,12),lathe('knob',[(0,.05),(.02,.044),(.027,.018),(.02,-.02),(0,-.024)],yellow,'Z',(.10,.118,1.005),18),cyl('tr',(-.05,.10,.75),(-.05,.07,.90),.010,alu,10),lathe('trk',[(0,.03),(.017,.024),(.017,-.01),(0,-.014)],red,'Z',(-.05,.068,.91),14),box('flo',(0,-.3,.575),(1.38,1.9,.03),dash,0),box('fw',(0,.60,.80),(1.38,.03,.50),dash,0)]
cb=[prism('side',tub,.690,.728,P,.007),prism('door',[(.392,.60),(.392,1.04),(.30,1.075),(-.30,1.075),(-.392,1.04),(-.392,.60)],.700,.738,P,.012),box('dcard',(.690,0,.82),(.018,.70,.36),dash,.008),box('dpull',(.672,.05,.98),(.022,.18,.024),yellow,.007),box('ledge',(.71,-1.15,1.130),(.052,1.42,.022),black,.006)]
c+=cb+[mirror(o) for o in cb]
c+=[box('mir',(0,.405,1.575),(.24,.03,.062),black,.014),box('mirg',(0,.388,1.575),(.22,.004,.048),chrome,.002),cyl('mst',(0,.41,1.60),(0,.45,1.63),.008,black,8)]
for s in(1,-1): c.append(tube('wip',[(s*.30-.12,.632,1.155),(s*.30+.06,.628,1.168),(s*.30+.24,.622,1.180)],.005,black))
cock=join('cockpit',c)
use("# steering wheel, built","for o in(steer,hands)")
for o in(steer,hands): o.location=V((DX,.235,.885))+OFF; o.rotation_euler=(math.radians(-19),0,0)
# the crew seen from outside grips the same wheel with the same gloves
PM=Matrix.Translation(V((DX,.235,.885))+OFF)@Matrix.Rotation(math.radians(-19),4,'X')
for src,q in((steer,.45),(hands,.30)):
    o=bpy.data.objects.new('x',src.data.copy()); bpy.context.scene.collection.objects.link(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=q; apply(o)
    for v in o.data.vertices: v.co=PM@v.co
    B.append(o)
ey={1:PM@HG[0][1],-1:PM@HG[1][1]}
B+=crew(.36,True,1.475,hands=ey,suit=suit,helm=helm,stripe=red)+crew(-.36,False,1.475,suit=suit,helm=helm,stripe=belt)
# ---- assemble
F=F+Fb+[mirror(o) for o in Fb]
F.insert(0,disc((0,1.10,1.1525),((1,0,0),(0,.999,-.038)),.185))  # first, so the joined mesh keeps its UVs
md=[]
for o in Bb:
    m=mirror(o); md.append(m)
    if o.name.startswith('disc'):
        for l in m.data.uv_layers[0].data: l.uv.x=.5-l.uv.x   # keep the number readable on the left side
hood=join('hood',F); shell=join('shell',B+Bb+md)
wheel.location=(TX,WF,R); brake.location=(TX-.05,WF,R)
objs=[shell,hood,wheel,brake,cock,steer,hands,scr]; bpy.context.view_layer.update()
print('TRIS',{o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in objs},'size',[round(max((o.matrix_world@v.co)[i] for o in(shell,hood) for v in o.data.vertices)-min((o.matrix_world@v.co)[i] for o in(shell,hood) for v in o.data.vertices),2) for i in range(3)])
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('raw/jeep.blend'))
