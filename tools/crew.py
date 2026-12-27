# Finer crew and seats, shared by both cars. Expects bl.py helpers and the material names from car.py in globals.
from mathutils import noise as _nz
def _smooth(o,deg=80): return sharp(o,deg)
def capsules(name,segs,m,vox=.0028,tris=5000,smooth=3):      # segs: (a,ra,b,rb) blended into one skin
    vs=[];fs=[]; n=14
    for a,ra,b,rb in segs:
        a,b=V(a),V(b); d=(b-a); L=max(d.length,1e-5); d/=L; u=d.orthogonal().normalized(); w=d.cross(u); o=len(vs); rings=[]
        for t in(90,60,30,0): rings.append((a-d*ra*math.sin(math.radians(t)),max(ra*math.cos(math.radians(t)),1e-4)))
        for t in(0,30,60,90): rings.append((b+d*rb*math.sin(math.radians(t)),max(rb*math.cos(math.radians(t)),1e-4)))
        for c,r in rings: vs+=[c+(u*math.cos(2*math.pi*i/n)+w*math.sin(2*math.pi*i/n))*r for i in range(n)]
        for j in range(len(rings)-1): fs+=[(o+j*n+i,o+j*n+(i+1)%n,o+(j+1)*n+(i+1)%n,o+(j+1)*n+i) for i in range(n)]
        fs+=[tuple(o+i for i in range(n))[::-1],tuple(o+(len(rings)-1)*n+i for i in range(n))]
    ob=fixn(obj(name,vs,fs,m)); r=ob.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; s=ob.modifiers.new('s','SMOOTH'); s.factor=.6; s.iterations=smooth; apply(ob)
    t=sum(len(p.vertices)-2 for p in ob.data.polygons)
    if t>tris: d=ob.modifiers.new('d','DECIMATE'); d.ratio=tris/t; apply(ob)
    ob.data.materials.clear(); ob.data.materials.append(m); return _smooth(ob)
def limb(name,pts,rads,m,rings=26,n=20,wr=.06,seed=0,flat=1):         # cloth tube with folds, bunched where it bends
    P=[V(p) for p in pts]; k=len(P)
    def at(t):
        x=t*(k-1); i=min(k-2,int(x)); f=x-i; a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(k-1,i+2)]
        q=.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3); r=rads[i]+(rads[i+1]-rads[i])*(f*f*(3-2*f)); return q,r
    vs=[];fs=[]; pu=None
    for j in range(rings+1):
        t=j/rings; q,r=at(t); d=(at(min(1,t+.02))[0]-at(max(0,t-.02))[0]).normalized(); u=(pu-d*pu.dot(d)).normalized() if pu else d.orthogonal().normalized(); pu=u; w=d.cross(u)
        bend=1-min(1,abs((at(min(1,t+.12))[0]-q).normalized().dot((q-at(max(0,t-.12))[0]).normalized()))) if .05<t<.95 else 0
        for i in range(n):
            a=2*math.pi*i/n; v=_nz.noise(V((math.cos(a)*1.3+seed,math.sin(a)*1.3,t*9+a*.0))); fold=math.sin(t*46+2.2*math.sin(a+seed)+v*3)
            rr=r*(1+wr*(.35+3*bend)*fold*(.6+.6*v)+.05*v); vs.append(q+(u*math.cos(a)+w*math.sin(a)*flat)*rr)
        if j: o=(j-1)*n; fs+=[(o+i,o+(i+1)%n,o+n+(i+1)%n,o+n+i) for i in range(n)]
    fs+=[tuple(range(n)),tuple(rings*n+i for i in range(n))]; return _smooth(fixn(obj(name,vs,fs,m)),75)
def seat(x,y0=-.545,z0=.80,rake=.17,H=.80,scale=1):                     # one-piece bucket with bolsters, ribbed cloth and belt slots
    out=[]; nu,nv=28,44
    def W(t): return (.215+.045*math.exp(-((t-.55)/.16)**2)-.105*max(0,min(1,(t-.70)/.10))**2*(3-2*max(0,min(1,(t-.70)/.10))))
    def bol(t): return .105*math.exp(-((t-.10)/.20)**2)+.115*math.exp(-((t-.56)/.15)**2)+.075*max(0,min(1,(t-.80)/.08))
    def grid(fn,rib):
        for part in('mid','edge'):
            vs=[];fs=[]
            for j in range(nv+1):
                for i in range(nu+1):
                    u=i/nu*2-1; vs.append(fn(u,j/nv,rib))
            for j in range(nv):
                for i in range(nu):
                    um=abs((i+.5)/nu*2-1)
                    if (um<.60)==(part=='mid'): a=j*(nu+1)+i; fs.append((a,a+1,a+nu+2,a+nu+1))
            o=obj('seat',vs,fs,cloth if part=='mid' else suede); b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS'); b.to_mesh(o.data); b.free()
            md=o.modifiers.new('t','SOLIDIFY'); md.thickness=.026; md.offset=-1 if fn is back else 1; apply(o); out.append(_smooth(fixn(o),60))
    def back(u,t,rib):
        a=abs(u); g=.006*max(0,math.cos(t*2*math.pi*11))**6 if a<.6 and t<.74 else 0; seam=.008*math.exp(-((a-.6)/.035)**2); return V((x+u*W(t),y0-rake*t*H+bol(t)*a**3.2-g-seam-.015*(1-a*a)*0,z0+t*H))
    def base(u,t,rib):
        a=abs(u); g=.006*max(0,math.cos(t*2*math.pi*8))**6 if a<.6 else 0; seam=.008*math.exp(-((a-.6)/.035)**2); return V((x+u*.235,y0-.01+t*.47,z0-.005+.085*a**3.2+.045*t-.05*max(0,t-.9)*10*.3-g-seam))
    grid(back,1); grid(base,0)
    for s in(1,-1):
        out.append(box('slot',(x+s*.075,y0-rake*.70*H+.004,z0+.70*H),(.060,.020,.022),alu,.006,(10,0,0)))
        ps=[(z0+.70*H,.012),(z0+.60*H,.018),(z0+.45*H,.026),(z0+.30*H,.034),(z0+.17*H,.060),(z0+.10*H,.11)]; vs=[];fs=[]
        for k,(z,dy) in enumerate(ps):
            y=y0-rake*(z-z0)+dy; xx=x+s*(.075-.055*(k/(len(ps)-1))**1.5)
            vs+=[V((xx-.024,y,z)),V((xx+.024,y,z))]
            if k: o=2*k-2; fs.append((o,o+1,o+3,o+2))
        o=obj('belt',vs,fs,belt); md=o.modifiers.new('t','SOLIDIFY'); md.thickness=.004; md.offset=0; apply(o); out.append(_smooth(fixn(o),50))
        out.append(box('adj',(x+s*.062,y0-rake*.45*H+.034,z0+.45*H),(.058,.010,.030),alu,.003,(9,0,0)))
    out.append(cyl('buckle',(x,y0-rake*.10*H+.112,z0+.10*H),(x,y0-rake*.10*H+.130,z0+.105*H),.030,alu,20)); return out
def helmet(x,y,z,m,stripe):                                          # full-face shell, recessed eyeport, peak, vents, neck device
    nu,nv=64,40; vs=[];fs=[];mt=[]
    def pt(u,v):
        az=2*math.pi*u; el=-.95+v*(math.pi/2+.95); ce,se=math.cos(el),math.sin(el); f=max(0,math.sin(az))                 # az 90deg = forward
        X=.127*ce*math.cos(az); Y=(.150 if math.sin(az)<0 else .146)*ce*math.sin(az)+.030*f**2*math.exp(-((el+.62)/.34)**2); Z=.143*se
        if el<-.55: X*=1+.10*(el+.55); 
        fw=abs((math.degrees(az)-90+180)%360-180); e=math.degrees(el); port=fw<66 and -20<e<19; k=.93 if port else 1
        return V((x+X*k,y+Y*k-.010*se,z+Z*(1 if not port else .985))),fw,e
    for j in range(nv+1):
        for i in range(nu): vs.append(pt(i/nu,j/nv)[0])
    ms=[m,glass,black,stripe]
    for j in range(nv):
        for i in range(nu):
            _,fw,e=pt((i+.5)/nu,(j+.5)/nv); fs.append((j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i))
            az=2*math.pi*(i+.5)/nu; el=math.radians(e); X=abs(.127*math.cos(el)*math.cos(az))
            mt.append(1 if fw<66 and -20<e<19 else 2 if (fw<73 and -26<e<25) or e<-50 else 3 if (.022<X<.050 and e>26) else 0)
    o=fixn(obj('helm',vs,fs,m)); [o.data.materials.append(q) for q in ms[1:]]
    for p,q in zip(o.data.polygons,mt): p.material_index=q
    out=[_smooth(o,38)]
    pk=[];pf=[]                                                       # curved peak
    for j in range(5):
        for i in range(17): a=math.radians(-58+i*116/16); t=j/4; r=.140+t*.078*math.cos(a*.8); pk.append(V((x+r*math.sin(a)*.92,y+r*math.cos(a),z+.066+.020*t-.026*(math.sin(a)**2))))
    for j in range(4):
        for i in range(16): a=j*17+i; pf.append((a,a+1,a+18,a+17))
    o=obj('peak',pk,pf,black); md=o.modifiers.new('t','SOLIDIFY'); md.thickness=.006; apply(o); out.append(_smooth(fixn(o),45))
    for s in(1,-1): out+=[cyl('piv',(x+s*.118,y+.030,z+.020),(x+s*.134,y+.030,z+.020),.017,black,16),box('vent',(x+s*.045,y+.085,z+.118),(.030,.044,.010),black,.004,(-34,0,0)),box('rv',(x+s*.040,y-.134,z+.055),(.030,.012,.030),black,.004,(24,0,0)),
        tube('hs',[(x+s*.122,y-.02,z-.055),(x+s*.120,y-.09,z-.085),(x+s*.075,y-.135,z-.105)],.007,black,8),cyl('com',(x+s*.105,y+.070,z-.062),(x+s*.060,y+.150,z-.075),.004,black,6)]
    out+=[box('hans',(x,y-.118,z-.125),(.190,.028,.085),black,.014,(12,0,0),seg=3)]
    for s in(1,-1): out.append(limb('hy',[(x+s*.085,y-.115,z-.16),(x+s*.095,y-.03,z-.170),(x+s*.085,y+.070,z-.225)],[.026,.024,.020],black,8,10,0,0,.5))
    return out
def grip(s,tris=5200,vox=.0026,long=1.5):                          # gloved hand closed round the wheel rim (wheel plane XZ, driver at -Y)
    a0=math.radians(4 if s>0 else 176); C=V((.168*math.cos(a0),0,.168*math.sin(a0))); T=V((-math.sin(a0),0,math.cos(a0)))*(1 if s>0 else -1); Rr=V((math.cos(a0),0,math.sin(a0))); Y=V((0,1,0)); S=[]
    pol=lambda c,q,r: c+Rr*(r*math.cos(math.radians(q)))+Y*(r*math.sin(math.radians(q))); kn=[]
    for i,(sp,ln,r) in enumerate(((.037,1.0,.0108),(.0145,1.06,.0112),(-.008,1.0,.0108),(-.029,.90,.0096))):
        c=C+T*sp; m=pol(C+T*(sp*.92),-38,.052); p=pol(c,28,.043*ln); d=pol(c,98,.0325); e=pol(c,165,.0285); kn.append((m,p))
        S+=[(m,r*1.16,m.lerp(p,.5),r*.98),(m.lerp(p,.5),r*.98,p,r*1.10),(p,r*1.10,p.lerp(d,.5),r*.93),(p.lerp(d,.5),r*.93,d,r*1.02),(d,r*1.0,e,r*.86)]
    w=C+Rr*.062+V((0,-.098,-.036)); th0=C+Rr*.024+Y*-.052+T*.012; th1=C+Rr*.004+Y*-.036+T*.050; th2=C-Rr*.012+Y*-.027+T*.078
    for m,p in kn: S.append((m,.0150,w.lerp(m,.12),.0195))
    S+=[(kn[0][0]-Y*.006,.0165,w,.024),(kn[3][0]-Y*.004,.0155,w-T*.006,.024),(w.lerp(th0,.25),.021,th0,.0165),(th0,.0165,th1,.0132),(th1,.0136,th2,.0108)]
    e=w+(w-C-Rr*.052).normalized()*0+V((s*.045,-.27,-.115)); dr=(e-w).normalized(); S.append((w,.0245,w+dr*.045,.0255)); o=[capsules('hand',S,glove,vox,tris)]
    # leather palm / knuckle panels follow the skin, picked by position
    o[0].data.materials.append(glove2)
    for p in o[0].data.polygons:
        c=V(p.center); q=min((c-m).length for m,_ in kn[:4]); k2=min((c-k).length for _,k in kn)
        if (q<.0165 and p.normal.dot(Rr)>.35) or (k2<.0135 and p.normal.dot(Rr)>.2): p.material_index=1
    ax=lambda t:w+dr*t
    o+=[limb('cuff',[ax(.030),ax(.055),ax(.085),ax(.100)],[.031,.034,.041,.043],glove,10,24,.012,s),limb('strap',[ax(.046),ax(.056),ax(.066)],[.0345,.0362,.0365],glove2,3,24,0,s),box('tab',ax(.056)+Rr*.034,(.012,.022,.018),black,.004)]
    L=(e-w).length*long; o.append(limb('fore',[ax(.078),ax(.13),ax(L*.62),ax(L)],[.036,.043,.053,.062],sleeve,44,28,.075,s*3))
    return o,ax(L)
def fist(h,d,tris=900):                                             # simple closed hand for the co-driver
    h=V(h); S=[(h+V((i*.018-.027,.030,.004)),.0105,h+V((i*.018-.027,.050,-.020)),.0095) for i in range(4)]+[(h+V((-.022,-.02,0)),.021,h+V((.022,-.02,0)),.021),(h+V((-.024,.02,.002)),.016,h+V((.024,.02,.002)),.016),(h+V((d*-.034,-.01,.004)),.012,h+V((d*-.030,.034,.016)),.010),(h,.022,h+V((0,-.06,0)),.024)]
    return capsules('fist',S,glove,.005,tris)
def crew(x,driver,zh,ys=0,hands=None,grp_=None,suit=None,helm=None,stripe=None,seat_y=-.40):
    o=[]; dy=seat_y+.40; dz=zh-1.475
    tor=[(.88,-.40,.165,.125),(.96,-.425,.160,.120),(1.05,-.445,.168,.118),(1.14,-.465,.186,.118),(1.21,-.475,.196,.112),(1.265,-.480,.175,.098),(1.30,-.478,.110,.080),(1.34,-.462,.064,.062)]; vs=[];fs=[];n=36
    for z,y,a,b in tor:
        for i in range(n): t=2*math.pi*i/n; v=_nz.noise(V((math.cos(t)*2+x*9,math.sin(t)*2,z*11))); q=1+.045*v+.018*math.sin(z*70+3*math.sin(t)+4*v); ex=abs(math.cos(t))**.85*(1 if math.cos(t)>0 else -1); vs.append((x+a*ex*q,y+dy+b*math.sin(t)*q,z+dz))
    for j in range(len(tor)-1): fs+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
    ob=fixn(obj('torso',vs,fs,suit)); md=ob.modifiers.new('s','SUBSURF'); md.levels=1; o.append(_smooth(apply(ob)))
    for s in(1,-1):
        P=[(1.29,-.385),(1.22,-.350),(1.12,-.330),(1.02,-.312),(.94,-.292)]; vs=[];fs=[]
        for k,(z,y) in enumerate(P):
            xx=x+s*(.082-.062*(k/4)**1.4); vs+=[(xx-.023,y+dy,z+dz),(xx+.023,y+dy,z+dz)]
            if k: q=2*k-2; fs.append((q,q+1,q+3,q+2))
        ob=obj('hb',vs,fs,belt); md=ob.modifiers.new('t','SOLIDIFY'); md.thickness=.005; md.offset=0; apply(ob); o.append(_smooth(fixn(ob),50))
    o+=helmet(x,-.42+dy,zh,helm,stripe)
    for d in(1,-1):
        sh=(x+d*.168,-.47+dy,1.235+dz)
        if driver: E_=V(hands[d]); mid=V(sh).lerp(E_,.5)+V((d*.035,-.02,-.02)); o.append(limb('arm',[sh,mid,E_],[.066,.058,.058],suit,18,18,.08,d+x))
        else: h=V((x+d*.095,.00+dy,1.03+dz)); o+=[limb('arm',[sh,(x+d*.235,-.33+dy,1.06+dz),(x+d*.19,-.16+dy,1.01+dz),h+V((0,-.05,0))],[.066,.056,.048,.036],suit,30,18,.08,d+x),fist(h,d)]
        o.append(limb('leg',[(x+d*.09,-.36+dy,.93+dz),(x+d*.115,-.05+dy,.985+dz),(x+d*.11,.10+dy,.95+dz),(x+d*.09,.28+dy,.70+dz)],[.092,.082,.074,.058],suit,30,18,.07,d*2+x))
    if not driver: o+=[box('notes',(x,.035+dy,1.055+dz),(.22,.16,.010),cage,.003,(28,0,0)),box('clip',(x,.10+dy,1.093+dz),(.08,.016,.012),alu,.003,(28,0,0))]
    return o
