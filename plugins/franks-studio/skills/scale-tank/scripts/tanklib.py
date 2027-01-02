"""Geometry helpers. All inputs in INCHES; meshes are written in metres (x 0.0254).
Axes: -Y = front of tank, +X = tank's left, Z = up, ground at Z=0, turret axis at X=Y=0."""
import bpy, bmesh, math, numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
IN=0.0254; rad=math.radians
def V(*a): return Vector(a)

class G:
    """Plain vertex/face soup with transforms."""
    def __init__(s,v=(),f=()): s.v=[Vector(p) for p in v]; s.f=[tuple(q) for q in f]
    def __add__(s,o): n=len(s.v); return G(s.v+o.v, s.f+[tuple(i+n for i in q) for q in o.f])
    def xf(s,m): return G([m@p for p in s.v], s.f if m.to_3x3().determinant()>0 else [q[::-1] for q in s.f])
    def t(s,x=0,y=0,z=0): return s.xf(Matrix.Translation((x,y,z)))
    def r(s,ax,deg): return s.xf(Matrix.Rotation(rad(deg),4,ax))
    def sc(s,x=1,y=1,z=1): return s.xf(Matrix.Diagonal((x,y,z,1)))
    def mx(s): return s.sc(-1)
def join(gs):
    out=G()
    for g in gs: out=out+g
    return out
def both(g): return g+g.mx()

def box(x0,x1,y0,y1,z0,z1):
    x0,x1=sorted((x0,x1)); y0,y1=sorted((y0,y1)); z0,z1=sorted((z0,z1))
    return G([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],
             [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def cbox(c,s): return box(c[0]-s[0]/2,c[0]+s[0]/2,c[1]-s[1]/2,c[1]+s[1]/2,c[2]-s[2]/2,c[2]+s[2]/2)

def _area(p): return sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))
def ext(poly,a,b,axis='z',holes=()):
    """Extrude 2D polygon (with holes) between a and b. axis x: poly=(y,z); y: poly=(x,z); z: poly=(x,y)."""
    loops=[list(poly) if _area(poly)>0 else list(poly)[::-1]]+[list(h) if _area(h)<0 else list(h)[::-1] for h in holes]
    a,b=min(a,b),max(a,b)
    flat=[p for l in loops for p in l]; n=len(flat)
    v=[(p[0],p[1],a) for p in flat]+[(p[0],p[1],b) for p in flat]; f=[]
    if len(loops)==1: f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    else:
        for t in tessellate_polygon([[Vector((p[0],p[1],0)) for p in l] for l in loops]):
            A=_area([flat[i] for i in t])
            if abs(A)<1e-9: continue
            t=tuple(t) if A>0 else tuple(t)[::-1]
            f+= [t[::-1],tuple(i+n for i in t)]
    k=0
    for l in loops:
        m=len(l)
        for i in range(m): j=(i+1)%m; f.append((k+i,k+j,k+j+n,k+i+n))
        k+=m
    M={'z':Matrix.Identity(4),'x':Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))),
       'y':Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))}[axis]
    g=G(v,f)
    if axis=='y': g=g.sc(1,1,-1).xf(M)
    else: g=g.xf(M)
    return g
def circ(cx,cy,r,n=48,a0=0,a1=360):
    full=abs(a1-a0)>=360; k=n if full else n+1
    return [(cx+r*math.cos(rad(a0+(a1-a0)*i/n)),cy+r*math.sin(rad(a0+(a1-a0)*i/n))) for i in range(k)]
def rrect(x0,x1,y0,y1,r,n=5):
    return circ(x1-r,y1-r,r,n,0,90)+circ(x0+r,y1-r,r,n,90,180)+circ(x0+r,y0+r,r,n,180,270)+circ(x1-r,y0+r,r,n,270,360)
def thick(path,t):
    """Offset an open 2D polyline to a closed strip of thickness t (to the right of travel)."""
    P=[Vector(p) for p in path]; off=[]
    for i,p in enumerate(P):
        d=[]
        if i: d.append((P[i]-P[i-1]).normalized())
        if i<len(P)-1: d.append((P[i+1]-P[i]).normalized())
        ns=[Vector((q.y,-q.x)) for q in d]; n=sum(ns,Vector((0,0))).normalized()
        off.append(p+n*t/max(.3,n.dot(ns[0])))
    return [tuple(p) for p in P]+[tuple(p) for p in off[::-1]]
def _to(axis):
    return {'z':Matrix.Identity(4),'x':Matrix.Rotation(rad(90),4,'Y'),'y':Matrix.Rotation(rad(-90),4,'X')}[axis]
def lathe(prof,n=48,axis='z',c=(0,0,0),closed=False,a=360):
    """Revolve [(r,h)...]. closed=True joins last profile point to first (ring section)."""
    v=[];f=[];m=len(prof);full=a>=360;k=n if full else n+1
    for i in range(k):
        t=rad(a*i/n)
        for r,h in prof: v.append((r*math.cos(t),r*math.sin(t),h))
    for i in range(n):
        j=(i+1)%k
        for q in range(m if closed else m-1):
            w=(q+1)%m; f.append((i*m+q,j*m+q,j*m+w,i*m+w))
    g=G(v,f)
    if not full and closed: g.f+=[tuple(range(m)),tuple((k-1)*m+q for q in range(m-1,-1,-1))]
    return g.xf(Matrix.Translation(c)@_to(axis))
def cyl(c,r,h,axis='z',n=32,r2=None):
    r2=r if r2 is None else r2
    return lathe([(0,-h/2),(r,-h/2),(r2,h/2),(0,h/2)],n,axis,c)
def ring(c,ro,ri,h,axis='z',n=48): return lathe([(ri,-h/2),(ro,-h/2),(ro,h/2),(ri,h/2)],n,axis,c,True)
def rod(p,q,r,n=12,r2=None):
    p,q=Vector(p),Vector(q); d=q-p
    return cyl((0,0,0),r,d.length,'z',n,r2).xf(Matrix.Translation((p+q)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4())
def smooth(pts,k=6):
    P=[Vector(p) for p in pts]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]
        for j in range(k):
            t=j/k; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-2]]
def tube(pts,r,n=10,k=6,sm=True,loop=False,sec=None):
    """Sweep a circle (or 2D section) along a path with parallel transport."""
    P=smooth(pts,k) if sm else [Vector(p) for p in pts]; L=len(P); v=[];f=[]
    sec=sec or circ(0,0,r,n); n=len(sec); up=None
    for i,p in enumerate(P):
        d=((P[(i+1)%L]-P[i-1]) if loop else (P[min(i+1,L-1)]-P[max(i-1,0)])).normalized()
        if up is None: up=d.orthogonal().normalized()
        up=(up-d*up.dot(d)).normalized(); s=d.cross(up)
        v+=[p+up*a+s*b for a,b in sec]
    for i in range(L if loop else L-1):
        j=(i+1)%L
        for q in range(n): w=(q+1)%n; f.append((i*n+q,i*n+w,j*n+w,j*n+q))
    if not loop: f+=[tuple(range(n-1,-1,-1)),tuple((L-1)*n+q for q in range(n))]
    return G(v,f)
def helix(p,q,r,w,turns,n=14):
    """Coil of wire radius w around the axis p->q."""
    p,q=Vector(p),Vector(q); M=Matrix.Translation(p)@(q-p).to_track_quat('Z','Y').to_matrix().to_4x4(); L=(q-p).length
    return tube([M@Vector((r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),L*i/(n*turns))) for i in range(int(n*turns)+1)],w,6,sm=False)
def orient(g,p,nrm):
    """Move geometry authored on the z=0 plane (+z outward) to point p with outward normal nrm."""
    return g.xf(Matrix.Translation(Vector(p))@Vector(nrm).to_track_quat('Z','Y').to_matrix().to_4x4())
def rivet(r=.5,h=.34): return lathe([(r,-.06),(r,0),(r*.86,h*.55),(r*.5,h*.9),(0,h)],12)
def hexb(r=.5,h=.35,w=True):
    g=cyl((0,0,h/2),r,h,'z',6)
    return g+cyl((0,0,.03),r*1.15,.1,'z',16) if w else g
def slotb(r=.42,h=.16): return ext(circ(0,0,r,20),-.05,h*.55)+ext(circ(0,0,r,20,10,170),h*.55,h)+ext(circ(0,0,r,20,190,350),h*.55,h)
def line(p,q,n):
    p,q=Vector(p),Vector(q); return [p+(q-p)*(i/(n-1) if n>1 else .5) for i in range(n)]
def put(g,pts,nrm): return join([orient(g,p,nrm) for p in pts])
def handle(p,q,nrm,h=1.4,r=.25):
    p,q,n=Vector(p),Vector(q),Vector(nrm).normalized(); d=(q-p).normalized(); e=min(h*.45,(q-p).length*.3)
    return tube([p-n*.05,p+n*(h-e),p+n*h+d*e,q+n*h-d*e,q+n*(h-e),q-n*.05],r,8,sm=False)

COL={}; ALL={}
def coll(name,parent=None):
    if name in COL: return COL[name]
    c=bpy.data.collections.new(name); (COL[parent] if parent else bpy.context.scene.collection).children.link(c); COL[name]=c; return c
def _reg(o,c,parent):
    coll(c).objects.link(o)
    if parent is not None:
        o.parent=parent; o.matrix_parent_inverse=parent['_mw_inv_'] if False else MW[parent.name].inverted()
MW={}
def empty(name,p,c,parent=None,axis=None,size=3):
    """Pivot empty. axis: direction that the empty's local X points along (hinge line)."""
    o=bpy.data.objects.new(name,None); o.empty_display_size=size*IN; M=Matrix.Translation(Vector(p)*IN)
    if axis is not None: M=M@Vector(axis).to_track_quat('X','Z').to_matrix().to_4x4()
    o.matrix_world=M; MW[name]=M.copy(); _reg(o,c,parent)
    if parent is not None: o.matrix_basis=M
    ALL[name]=o; return o
def mk(name,g,mat,c,parent=None,pivot=None,bevel=.05,seg=2,ang=32,data=None):
    """Create a named object from a G (or reuse mesh data)."""
    if pivot is None:
        if g is not None and g.v: lo=[min(p[i] for p in g.v) for i in range(3)]; hi=[max(p[i] for p in g.v) for i in range(3)]; pivot=[(a+b)/2 for a,b in zip(lo,hi)]
        else: pivot=(0,0,0)
    pv=Vector(pivot)
    if data is None:
        me=bpy.data.meshes.new(name); me.from_pydata([(p-pv)*IN for p in g.v],[],g.f)
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-6)
        bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-6)
        for e in bm.edges: e.smooth = len(e.link_faces)==2 and e.calc_face_angle(3.2)<rad(ang)
        for q in bm.faces: q.smooth=True
        bm.to_mesh(me); bm.free()
        for m in (mat if isinstance(mat,(list,tuple)) else [mat]): me.materials.append(MAT(m))
    else: me=data
    o=bpy.data.objects.new(name,me); M=Matrix.Translation(pv*IN); MW[o.name]=M.copy(); o.matrix_basis=M; _reg(o,c,parent)
    if bevel:
        b=o.modifiers.new('Bevel','BEVEL'); b.width=bevel*IN; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=rad(max(ang,32)); b.harden_normals=True; b.use_clamp_overlap=True
    ALL[o.name]=o; return o
def cut(o,*gs,solver='EXACT'):
    """Boolean-subtract closed geometry from object o (world inches)."""
    pv=MW[o.name].translation/IN
    for i,g in enumerate(gs):
        t=bpy.data.meshes.new('cut'); t.from_pydata([(p-pv)*IN for p in g.v],[],g.f)
        bm=bmesh.new(); bm.from_mesh(t); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(t); bm.free()
        co=bpy.data.objects.new('cut',t); bpy.context.scene.collection.objects.link(co); co.matrix_basis=MW[o.name]
        old=[m for m in o.modifiers]; 
        m=o.modifiers.new('b','BOOLEAN'); m.object=co; m.solver=solver; m.operation='DIFFERENCE'
        for q in old: q.show_viewport=False
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.remove(m); 
        for q in old: q.show_viewport=True
        nm=o.data.name; om=o.data; o.data=me; bpy.data.meshes.remove(om); me.name=nm
        bpy.data.objects.remove(co); bpy.data.meshes.remove(t)
    bm=bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm,angle_limit=rad(.4),verts=bm.verts,edges=bm.edges,delimit={'MATERIAL'})
    for e in bm.edges: e.smooth = len(e.link_faces)==2 and e.calc_face_angle(3.2)<rad(32)
    for q in bm.faces: q.smooth=True
    bm.to_mesh(o.data); bm.free(); return o

def MAT(name):
    m=bpy.data.materials.get(name)
    if m is None: m=bpy.data.materials.new(name); m.diffuse_color=(.3,.3,.2,1)
    return m
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); COL.clear(); ALL.clear(); MW.clear()
    s=bpy.context.scene; s.unit_settings.system='METRIC'; s.unit_settings.scale_length=1; s.render.engine='CYCLES'
#=====
