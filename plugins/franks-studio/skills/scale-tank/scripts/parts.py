"""Ready parts for any tank (inches, -Y front, +X = tank's left, Z up). from parts import *  (includes tanklib). Shapes return G geometry; add()/side() make objects."""
import os,sys,json,math,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh; from tanklib import *; from scipy.spatial import ConvexHull,HalfspaceIntersection
LM={}
def lr(n,p): LM[n+'_L']=[float(q) for q in p]; LM[n+'_R']=[-float(p[0]),float(p[1]),float(p[2])]
def c1(n,p): LM[n]=[float(q) for q in p]
def add(n,g,bev=.05,**k): return mk(n,g,'olive',n.split('_')[0],bevel=bev,**k)
def side(n,g,bev=.05): add(n+'_L',g,bev); add(n+'_R',g.mx(),bev)
def loft(top,bot): n=len(top); return G(list(bot)+list(top),[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])  # two matching polygons (CCW seen from top side)
def hull(P):  # convex solid from points: best for any armour box with odd angles
    P=np.array(P,float); h=ConvexHull(P); f=[]
    for t,e in zip(h.simplices,h.equations): a,b,d=P[t]; f.append(tuple(t) if np.dot(np.cross(b-a,d-a),e[:3])>0 else tuple(t[::-1]))
    return G([tuple(p) for p in P],f)
def planes(H,inside): V=HalfspaceIntersection(np.array(H,float),np.array(inside,float)).intersections; return hull(np.unique(V.round(4),axis=0))  # rows a,b,c,d : ax+by+cz+d<=0
def flat(o):  # merge coplanar triangles after hull()/planes()
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_limit(bm,angle_limit=rad(.5),verts=bm.verts,edges=bm.edges)
    for e in bm.edges: e.smooth=len(e.link_faces)==2 and e.calc_face_angle(3.2)<rad(25)
    bm.to_mesh(o.data); bm.free(); return o
def horseshoe(R,zt,zb,y_front,ang,half_top=None,roof_break=None,roof_ang=0,n=64):
    """Vertical round wall radius R on the axis, flat front plate y=y_front(z)=y_front+tan(ang)*(z-zb), cheeks tangent to the circle through half-width half_top of the plate, optional forward roof slope."""
    t=math.tan(rad(ang)); ym=y_front+t*(zt-zb)/2; d=math.hypot(half_top,ym); ph=math.atan2(ym,half_top)+math.acos(min(1,R/d)); H=[[0,0,1,-zt],[0,0,-1,zb],[0,-1,t,y_front-t*zb],[math.cos(ph),math.sin(ph),0,-R],[-math.cos(ph),math.sin(ph),0,-R]]
    if roof_break is not None: s=math.tan(rad(roof_ang)); H.append([0,-s,1,-(zt-s*roof_break)])
    a0=math.degrees(ph); H+=[[math.cos(rad(a)),math.sin(rad(a)),0,-R] for a in np.linspace(a0,180-a0,n)[1:-1]]; return planes(H,(0,0,(zt+zb)/2))
def plate(prof,t,x0,x1): return ext(thick(prof,t),x0,x1,'x')   # bent plate from a side-profile polyline (y,z), thickness to the right of travel
def wheel(x,y,z,R,w,tire=1.5,spokes=6,hub_r=2.3,hub_out=None,dish=0):  # x = centre plane; spokes=0 -> disc
    rt=R-tire; g=ring((x,y,z),R,rt,w,'x',56)+ring((x,y,z),rt+.05,rt-.9,w*.85,'x',56); ho=(hub_out if hub_out is not None else x+w/2+.3); g=g+cyl(((ho+x-w*.45)/2,y,z),hub_r,ho-(x-w*.45),'x',28)
    if not spokes: return g+lathe([(hub_r-.2,-.3+dish),(rt-.5,-.3),(rt-.5,.3),(hub_r-.2,.3+dish)],56,'x',(x,y,z),True)
    for k in range(spokes): g=g+(ext([(-1.5,rt-.5),(1.5,rt-.5),(.75,(hub_r+rt)/2),(1,hub_r-.3),(-1,hub_r-.3),(-.75,(hub_r+rt)/2)],-w*.25,w*.25,'x')+box(-w*.34,w*.34,-.28,.28,hub_r-.3,rt-.5)).r('X',360/spokes*k+15).t(x,y,z)
    return g
def sprocket(x,y,z,teeth,pr,gap,hub_out,plate_t=.9,hub_r=7.5,tooth=1.6,drum=3):  # two toothed rings 'gap' apart, pitch radius pr
    p=360/teeth; T=[]
    for k in range(teeth):
        for da,r in((-.5,-tooth),(-.35,-tooth*.75),(-.25,0),(-.13,tooth),(.13,tooth),(.25,0),(.35,-tooth*.75)): a=rad((k+da)*p); T.append(((pr+r)*math.cos(a),(pr+r)*math.sin(a)))
    rg=ext(T,-plate_t/2,plate_t/2,'x',holes=[circ(0,0,pr*.45,40)]); g=rg.t(x+gap/2,y,z)+rg.t(x-gap/2,y,z)+cyl((x,y,z),pr-drum,gap,'x',40)
    return g+lathe([(0,0),(hub_r*.3,0),(hub_r*.3,-.4),(hub_r,-.5),(hub_r,-1.2),(0,-1.2)],44,'x',(hub_out,y,z))+cyl(((x+gap/2+hub_out-1)/2,y,z),hub_r*.95,max(.2,hub_out-1-x-gap/2+.4),'x',40)
def belt(circles,sag=0):  # convex track path round [(y,z,r_including_half_shoe)...]; returns at(s)->(y,z), total length. r = tyre radius + half shoe thickness (sprocket: pitch radius). Compare length with links*pitch: free proof of the layout
    P=np.array([(y+r*math.cos(t),z+r*math.sin(t)) for y,z,r in circles for t in np.linspace(0,2*math.pi,241)]); P=P[ConvexHull(P).vertices]; P=np.vstack([P,P[:1]]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    return (lambda s:np.array([np.interp(s%L[-1],L,P[:,i]) for i in(0,1)])),L[-1]
def track(circles,n,x,width,shoe_t=1.7,guide=3.4,style='rubber',guides='outer'):
    """n links; style rubber|steel|single ; guides 'outer' (both edges) or 'centre'. Each link drawn in local frame: y along track, z inward."""
    at,L=belt(circles); p=L/n; h=shoe_t/2; w=width/2; hl=p/2*.9
    shoe=ext([(-hl,-h*.8),(-hl*.9,-h),(hl*.9,-h),(hl,-h*.8),(hl,h*.6),(hl*.9,h*.8),(-hl*.9,h*.8),(-hl,h*.6)],x-w*.82,x+w*.82,'x')+cyl((x,hl*.78,0),.42,width,'x',8)+cyl((x,-hl*.78,0),.42,width,'x',8)
    if style=='steel': shoe=shoe+box(x-w*.8,x+w*.8,-.35,.35,-h-.7,-h+.1)
    tooth=lambda X:loft([(X+a*.3,b*.35,h+guide) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(X+a*.5,b*1.1,h*.3) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])
    con=join([ext(rrect(-1.5,1.5,-.62,.62,.6,4),X-.5,X+.5,'x') for X in(x-w*.91,x+w*.91)])+(join([tooth(x-w*.91),tooth(x+w*.91)]) if guides=='outer' else tooth(x)); g=[]
    for k in range(n):
        for part,s in((shoe,k*p),(con,(k+.5)*p)):
            a,b=at(s-1.2),at(s+1.2); m=at(s); t=(b-a)/np.linalg.norm(b-a); q=(-t[1],t[0]); g.append(part.xf(Matrix(((1,0,0,0),(0,t[0],q[0],m[0]),(0,t[1],q[1],m[1]),(0,0,0,1)))))
    print(f'track path {L:.1f} in = {n} x {p:.3f} pitch'); return join(g)
def barrel(muzzle_y,z,prof,bore=.73,x=0): return lathe([(0,.3),(bore,.3),(bore,0)]+[(r,d) for d,r in prof]+[(0,prof[-1][0])],36,'y').t(x,muzzle_y,z)   # prof=[(distance behind muzzle, radius)...]
def casting(npz): z=np.load(npz); return G([tuple(map(float,p)) for p in z['V']],[tuple(int(i) for i in f) for f in z['F']])   # castfit.py result
def snap(npz,which):  # 'top','bot','L','R' extreme point of a casting, or (x,z): foremost surface point there
    V=np.load(npz)['V']
    if isinstance(which,str): a,s=dict(top=(2,1),bot=(2,-1),L=(0,1),R=(0,-1))[which]; return V[np.argmax(s*V[:,a])]
    d=np.hypot(V[:,0]-which[0],V[:,2]-which[1]); i=np.where(d<.45)[0]; i=i if len(i) else [np.argmin(d)]; return V[i[np.argmin(V[i,1])]]
def lamp(x,y,z,r=3.1): return lathe([(0,0),(r*.84,-.2),(r,0),(r,.5),(r*.84,r*.9),(r*.55,r*1.35),(0,r*1.58)],32,'y').t(x,y,z)
def clevis(x,y,z,d=-1,s=1): return (tube([(-1.9,0,0),(-2,d*.5,-2.6),(-1.3,d*.8,-4.6),(0,d*.9,-5.2),(1.3,d*.8,-4.6),(2,d*.5,-2.6),(1.9,0,0)],.5,8)+cyl((0,0,0),.55,5,'x',12)).sc(s,s,s).t(x,y,z)
def door(w,h,t=.9,r=1.0,dome=.0): g=ext(rrect(-w/2,w/2,-h/2,h/2,r),-.3,t); return g+ext(rrect(-w*.4,w*.4,-h*.4,h*.4,r),t,t+dome) if dome else g   # drawn flat; place with orient(g,p,normal)
def near(g,q):  # snap a solved point to built geometry g (a G, before add): returns (point on it, outward normal). Use for everything bolted to a plate
    import trimesh; t=trimesh.Trimesh(*_tri(g),process=False); c,_,i=trimesh.proximity.closest_point(t,[[float(v) for v in q]]); return c[0],t.face_normals[i[0]]
def _tri(g): return np.array([tuple(v) for v in g.v]),np.array([(f[0],f[i],f[i+1]) for f in g.f for i in range(1,len(f)-1)])
def eye(g,q,axis,R=1.9,r=.38): c,n=near(g,q); a=np.array(axis,float); a-=n*(a@n); a/=np.linalg.norm(a); return tube([c-a*R-n*.2,c-a*R+n*R*.8,c+n*R*1.7,c+a*R+n*R*.8,c+a*R-n*.2],r,8)   # lifting eye
def skirt(R0,z0,R1,z1,t=.5,n=72): return lathe([(R0-t,z0),(R0,z0),(R1,z1),(R1-t,z1)],n,'z',closed=True)   # flared ring under or on a turret
def periscope(w=5.5,d=3,h=1.6): return cyl((0,0,.2),w*.62,.5,'z',32)+box(-w/2,w/2,-d/2,d/2,.4,h)   # drawn on z=0, place with orient()
def port(w=10,h=10): return ext(rrect(-w/2-.9,w/2+.9,-h/2-.7,h/2+.7,1.3),-1.2,.7)+loft([(x*.8,y*.8,2.3) for x,y in rrect(-w/2,w/2,-h/2,h/2,1,4)],[(x,y,.7) for x,y in rrect(-w/2,w/2,-h/2,h/2,1,4)])+join([rod((x-1.5,h/2+.9,1.1),(x+1.5,h/2+.9,1.1),.75,12) for x in(-w*.28,w*.28)])   # pistol-port door
def wall(p,nrm):  # matrix: local x = horizontal along a vertical wall, y = up, z = outward. use port().xf(wall(point,normal))
    n=Vector(nrm).normalized(); x=Vector((0,0,1)).cross(n).normalized(); y=n.cross(x); return Matrix(((x.x,y.x,n.x,p[0]),(x.y,y.y,n.y,p[1]),(x.z,y.z,n.z,p[2]),(0,0,0,1)))
# ---- whole assemblies: one line each. They take solved points, build the part and record its landmarks.
sprocket_=sprocket   # gear() has an argument with the same name
def gear(P,wheels,R,w,links,track_w,xc,sprocket=None,idler=None,rollers=None,shoe=2.0,guide=3.4,style='rubber',guides='outer',sp='sprocket',idl='idler'):
    """Complete running gear and track. P = S.P, wheels = solved names front to back, R/w = tyre radius/width, xc = track centre line.
    sprocket=dict(teeth,pr,gap,..) idler=dict(R,w,ground=False,..) rollers=dict(names=[..],r,w,..) wheel look: wheels=dict(names=[..],tire=,spokes=..). Extra keys go to wheel()/sprocket().
    Hubs sit at tyre radius + shoe (a wheel on the ground cannot be anywhere else). Prints how far that is from the solve."""
    q=lambda n:np.array(P[n],float); W=dict(wheels) if isinstance(wheels,dict) else dict(names=wheels); N=W.pop('names'); zw=R+shoe; C=[]; hs=shoe/2
    print('wheel hub height',round(zw,2),'solved',round(float(np.mean([q(n)[2] for n in N])),2)); xo=float(np.mean([q(n)[0] for n in N]))
    sk=dict(sprocket); pr=sk['pr']; s_=q(sp); side('SPROCKET_main',sprocket_(xc,s_[1],s_[2],hub_out=float(s_[0]),**sk)); lr(sp,(s_[0],s_[1],s_[2])); C.append((s_[1],s_[2],pr))
    for i,n in enumerate(N): side(f'WHEEL_{i+1}',wheel(xc,q(n)[1],zw,R,w,**{'hub_out':xo,**W})); lr(n,(xo,q(n)[1],zw)); C.append((q(n)[1],zw,R+hs))
    ik=dict(idler); Ri,wi=ik.pop('R'),ik.pop('w'); g=ik.pop('ground',False); i_=q(idl); zi=Ri+shoe if g else i_[2]; side('IDLER_main',wheel(xc,i_[1],zi,Ri,wi,**{'hub_out':float(i_[0]),**ik})); lr(idl,(i_[0],i_[1],zi)); C.append((i_[1],zi,Ri+hs))
    if rollers:
        rk=dict(rollers); M=rk.pop('names'); rr,rw=rk.pop('r'),rk.pop('w'); xr=float(np.mean([q(n)[0] for n in M]))
        for i,n in enumerate(M): side(f'ROLLER_{i+1}',wheel(xc,q(n)[1],q(n)[2],rr,rw,**{'tire':.7,'spokes':0,'hub_r':1.2,'hub_out':xr,**rk})+cyl((xc-rw,q(n)[1],q(n)[2]),1.1,rw*1.6,'x',16)); lr(n,(xr,q(n)[1],q(n)[2])); C.append((q(n)[1],q(n)[2],rr+hs))
    side('TRACK_main',track(C,links,xc,track_w,shoe,guide,style,guides),0); return zw
def bogie(i,ya,yb,zw,bz,xc=36.5,xo=42.3,xi=29.5,top=17):
    """Two-wheel volute-spring bogie (Stuart, early Sherman). ya,yb = wheel y, zw = hub height, bz = pivot height, xo/xi = outer/inner bracket face, top = pivot to bracket top."""
    y=(ya+yb)/2; h=abs(yb-ya)/2; z=bz+top; X=(1,-1); br=ext(circ(y,bz,3.7,20,180,360)+[(y+3.7,z),(y-3.7,z)],xo-1.3,xo,'x',holes=[rrect(y-1.6,y+1.6,bz+4.2,bz+top-6.7,.4,3)[::-1]])+ext(circ(y,bz,3.7,20,180,360)+[(y+3.7,z),(y-3.7,z)],xi,xi+1.3,'x')+box(xi-.5,xo-.4,y-3.6,y+3.6,z-2.6,z-.08)
    br=br+put(hexb(.75,.55),[(xo,y+a*2.6,z-c) for a in X for c in(1.5,4.3)]+[(xo,y+a*2.7,bz+c) for a in X for c in(4.8,top-7.4)],(1,0,0))+hexb(1.9,1.0).r('Y',90).t(xo,y,bz)+cyl((xc-.5,y,bz),2.0,xo-xi-.2,'x',24); side(f'BOGIE_bracket{i}',br); A=G()
    for s in X:
        A=A+join([hull([(x,y+s*h+1.5*math.cos(a),zw+1.5*math.sin(a)) for x in E for a in np.linspace(0,2*math.pi,13)[:-1]]+[(x,y+s*6,zw+c) for x in E for c in(1.4,6.6)]+[(x,y,bz+c) for x in E for c in(-2.5,2.5)]) for E in((xc+3.2,xc+4.4),(xc-4.7,xc-3.7))])+cyl((xc,y+s*h,zw),1.1,9.4,'x',16)
        A=A+join([ext(rrect(y+s*7.6-1.25,y+s*7.6+1.25,bz-2.5,bz+5.6,.9),a,b,'x') for a,b in((xc+4.4,xc+5.4),(xc-3.7,xc-2.9))])+rod((xc-4,y+s*7.6,bz+4.4),(xc+4.9,y+s*7.6,bz+4.4),.9)
    side(f'BOGIE_arms{i}',A+box(xc-5,xc+4,y-3,y+3,bz+4.4,bz+6)); side(f'BOGIE_spring{i}',join([lathe([(0,0)]+[q for m in range(6) for q in((2.9-.12*(5-m),m*1.45+.1),(2.9-.12*(5-m),m*1.45+1.15),(2.5-.12*(5-m),m*1.45+1.3))]+[(2.9,8.7),(0,8.7)],28,'z',(x,y,bz+5.9)) for x in(xc-3.2,xc+1.6)]))
    return float(xo+1.0),y,bz   # centre of the outer pivot nut
def aagun(x,y,z,yaw=0,cal=30,post=0):
    """Roof machine gun pointing forward, pivot at x,y,z. cal 30 (M1919) or 50 (M2). post = height of its stand."""
    k=1 if cal==30 else 1.45; g=box(-1.2,1.2,-9,2,-.3,4.7)+(cyl((0,-20,2.6),.95,22,'y',20)+join([ring((0,a,2.6),1.05,.9,.5,'y',20) for a in np.arange(-29,-10,3)])+rod((0,-31,2.6),(0,-34.5,2.6),.5) if cal==30 else cyl((0,-13,2.6),1.1,8,'y',20)+rod((0,-9,2.6),(0,-42,2.6),.5)+rod((0,-42,2.6),(0,-44,2.6),.62))+rod((0,2,2),(0,4.5,1.2),.6)+rod((0,4,1.2),(0,4.2,-2),.5)+rod((0,-3.5,-3.2),(0,-3.5,.2),.9)+box(1.3,4.5,-7,0,-1.7,3.6)
    g=g.t(0,3.5,3.2).sc(k,k,k).r('Z',yaw); return (g+(cyl((0,0,-post/2),1.35,post,'z',24) if post else G())).t(x,y,z)
def lampguard(x,y,z,zf,r=5): return tube([(x-r,y-3,zf),(x-r,y-3,z+1),(x-r*.66,y-3,z+r*.86),(x,y-3,z+r*1.1),(x+r*.66,y-3,z+r*.86),(x+r,y-3,z+1),(x+r,y-3,zf)],.35,8)+tube([(x,y-3,z+r*1.1),(x,y+2.5,z+r*.9),(x,y+6,z-1),(x,y+7.5,zf)],.35,8)   # brush guard round a headlight, zf = surface it stands on
def grille(x0,x1,y0,y1,z,step=1.2): return box(x0,x1,y0,y0+.7,z-.2,z+.8)+box(x0,x1,y1-.7,y1,z-.2,z+.8)+box(x0+.05,x0+.7,y0+.1,y1-.1,z-.1,z+.75)+box(x1-.7,x1-.05,y0+.1,y1-.1,z-.1,z+.75)+box(x0+.3,x1-.3,y0+.3,y1-.3,z-.2,z+.1)+join([rod((x,y0+.3,z+.5),(x,y1-.3,z+.5),.14,6) for x in np.arange(x0+1.2,x1-.8,step)])
def antenna(x,y,z,h=45): return cyl((x,y,z+.9),3.1,2,'z',32)+lathe([(1.5,0),(1.7,.5),(1.5,1),(1.7,1.5),(1.5,2),(1.7,2.5),(1.5,3),(1.6,6.5),(.5,7),(0,7)],20,'z',(x,y,z+1.9)),rod((x,y,z+8.7),(x,y,z+h),.16,8)   # (base, whip): name the whip ..._antenna
def can(x,y,z0,z1,r=4.6): return cyl((x,y,(z0+z1)/2-.15),r,z1-z0-.3,'z',36)+cyl((x,y,z1-.55),r+.25,1.1,'z',36)+ring((x,y,z0+5),r+.15,r-.2,.6,'z',36)   # air cleaner, smoke pot, fuel can; top centre = (x,y,z1)
def rivets(a,b,n,nrm,head=.5): return put(rivet(head,head*.64),[tuple(q) for q in np.linspace(a,b,n)],nrm)   # a straight row
def weld(p,q,r=.22): return rod(p,q,r,6)   # cheap weld bead between two corners
def finish(out='tank.blend'):
    """Fix shading (triangulate n-gons, outward normals), check landmarks sit on the mesh, save tank.blend + landmarks.json."""
    for o in bpy.context.scene.objects:
        if o.type!='MESH': continue
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    bpy.context.view_layer.update(); obs=[o for o in bpy.context.scene.objects if o.type=='MESH']; bad=[]
    for k,v in LM.items():
        p=Vector(v)*IN; d=min((o.matrix_world@o.closest_point_on_mesh(o.matrix_world.inverted()@p)[1]-p).length for o in obs)/IN
        if d>.5: bad.append((k,round(d,2)))
    json.dump({k:[round(q,3) for q in v] for k,v in LM.items()},open(os.path.join(os.path.dirname(os.path.abspath(out)),'landmarks.json'),'w'),indent=0); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out)); print(len(obs),'objects,',len(LM),'landmarks, off the mesh:',bad or 'none')
