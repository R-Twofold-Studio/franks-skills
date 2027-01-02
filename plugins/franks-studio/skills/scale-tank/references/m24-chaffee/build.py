import sys; K='../../scripts'; sys.path.insert(0,K); from parts import *; import solve,trimesh
S=solve.load('.'); P=S.P; reset(); p=lambda n:np.array(P[n]); SX=(1,-1)
def tm(g): f=[(q[0],q[i],q[i+1]) for q in g.f for i in range(1,len(q)-1)]; t=trimesh.Trimesh([tuple(v) for v in g.v],f); trimesh.repair.fix_normals(t); return t
def near(t,q): c,d,i=trimesh.proximity.closest_point(t,[list(map(float,q))]); return c[0],t.face_normals[i[0]]
def loop(t,q,ax,R=1.9,r=.38):   # lifting eye: half loop standing on surface t at q, loop plane contains ax
    c,n=near(t,q); ax=np.array(ax,float); ax-=n*(ax@n); ax/=np.linalg.norm(ax); return tube([c-ax*R-n*.2,c-ax*R+n*R*.8,c+n*R*1.7,c+ax*R+n*R*.8,c+ax*R-n*.2],r,8)
pair=lambda n:[(p(n)[0]*s,*p(n)[1:]) for s in SX]
# ---- hull
ns,sA,sB,sC,sD,rp,rk,rb,lp=map(p,('ns','sA','sB','sC','sD','rp','rk','rb','lp')); rp[1]=rk[1]=(rp[1]+rk[1])/2; ZF=p('fA')[2]
gt=(sB[1]+math.tan(rad(60))*(59-sB[2]))   # 60 deg glacis carried up to the roof on the centre line
up=pair('ns')+pair('sA')+pair('sB')+pair('sC')+pair('sD')+pair('rp')
for s in SX: up+=[(s*14,gt,59),(s*42.3,-62,ZF-1),(s*42.6,98,ZF-1),(s*39.2,rk[1],44.6),(s*rk[0],rk[1],rk[2]),(s*37,-62,ZF-4),(s*26.6,rp[1]-.05,rp[2]-.35)]
U=hull(up); flat(add('HULL_upper',U,.12)); TU=tm(U)
lo=pair('ns')+pair('rk')+pair('rb')
for s in SX: lo+=[(s*35,lp[1],lp[2]),(s*38,-66,ZF-3),(s*38,100,ZF-3)]
Lw=hull(lo); flat(add('HULL_lower',Lw,.12)); TL=tm(Lw); TH=trimesh.util.concatenate([TU,TL])
for n in('ns','sA','sB','sC','sD','rp','rk','rb'): lr(n,near(TH,p(n))[0])
c1('lp',near(TL,(0,lp[1],lp[2]))[0])
sp_,ip=p('spr'),p('idl')
side('HULL_finaldrive',cyl((36.5,sp_[1]+1,sp_[2]),9.5,8,'x',40)+cyl((40.3,sp_[1],sp_[2]),6.5,3,'x',32))
d45=np.array([0,1,-1])/2**.5; n45=np.array([0,-1,-1])/2**.5
for s,t in zip(SX,'LR'):   # bolted casting brackets on the nose
    a=np.array([s*32.6,ns[1],ns[2]]); g=ext(rrect(-4.4,4.4,-.3,13.5,.6),-.2,1.1); M=Matrix(((1,0,0,a[0]),(0,d45[1],n45[1],a[1]),(0,d45[2],n45[2],a[2]),(0,0,0,1)))
    add('HULL_nosebracket_'+t,g.xf(M)+join([hexb(.75,.7).t(x,y,1.1).xf(M) for x in(-2.8,0,2.8) for y in(1.5,11.8)]))
    add('HULL_toweye_'+t,ext(circ(0,0,2.2,20),-.6,.6,'x',holes=[circ(0,0,.9,12)]).t(s*21,-74.5,22.5))
# cover plate on the glacis, corners from the top photo
gn=np.array([0,-.5,.8660254]); g0=near(TU,(0,ns[1]+8,ns[2]+4.6))[0]; u2=np.cross(gn,(1,0,0))
T=lambda d:S.ray('T',(60+d[0]/1.95,d[1]/1.95),g0,gn)
q=[(T(a),T(b)) for a,b in(((1308,400),(1308,545)),((1270,340),(1255,602)),((1205,340),(1205,603)),((1165,400),(1165,540)))]
h=[((abs(a[0])+abs(b[0]))/2,(a[1]+b[1])/2) for a,b in q]; h[0]=(p('ga')[0],p('ga')[1]); pl=[(x,y) for x,y in h]+[(-x,y) for x,y in h[::-1]]
cz=lambda y:g0[2]+(y-g0[1])/math.tan(rad(60)); cov=loft([(x,y-.3,cz(y)+.5) for x,y in pl],[(x,y+.1,cz(y)-.2) for x,y in pl]); add('HULL_coverplate',cov,.08); lr('ga',near(tm(cov),p('ga'))[0])
add('HULL_coverbolts',join([put(hexb(.55,.4),[np.array((a[0]*.93,a[1]+(.8 if a[1]<-75 else -.8),cz(a[1]+(.8 if a[1]<-75 else -.8))))*(1-t)+np.array((b[0]*.93,b[1]+(.8 if b[1]<-75 else -.8),cz(b[1]+(.8 if b[1]<-75 else -.8))))*t+gn*.5 for t in(0,.33,.66)],gn) for a,b in zip(pl,pl[1:]+pl[:1])]))
for s in SX: add('HULL_coverhandle_'+'LR'[s<0],handle((s*9,-76,cz(-76)+.4),(s*6,-71,cz(-71)+.4),gn))
def dome(c,n,rx,ry,hh): return orient(lathe([(1,-.5),(1,hh*.35),(.8,hh*.8),(.45,hh),(0,hh)],40).sc(rx,ry,1),c,n)
for s,t in zip(SX,'LR'):   # driver / assistant driver doors
    c,n=near(TU,(s*25,-43.5,60)); add('HULL_hatch_'+t,dome(c,n,12.5,8.2,1.5)); c2,_=near(TU,(s*23,-44.3,61)); add('HULL_periscope_'+t,orient(cyl((0,0,2),4.3,1.2,'z',32)+box(-2.6,2.6,-1,1,1.5,3.3),c2,n)); add('HULL_hatchhinge_'+t,orient(ext(rrect(-5.5,5.5,-1.3,1.3,1.2),0,1.6),near(TU,(s*27,-33,61))[0],n))
v=p('vt'); add('HULL_ventilator',lathe([(0,-3),(5.2,-3),(5.6,-1.6),(5,-.6),(3,0),(0,0)],40,'z',tuple(v))); c1('vt',(0,v[1],v[2]))
b=p('bmg'); add('HULL_bowmg',lathe([(4.3*math.sin(a),4.3*(1-math.cos(a))) for a in np.linspace(0,1.9,12)]+[(4.6,6),(6,7.5),(6.2,11),(5.6,24),(0,24)],36,'y',tuple(b)).xf(Matrix.Identity(4))+rod(b+[0,1,0],b+[0,-9.5,.3],.75)); c1('bmg',near(tm(lathe([(4.3*math.sin(a),4.3*(1-math.cos(a))) for a in np.linspace(0,1.9,12)],36,'y',tuple(b))),b)[0])
e=loop(TU,p('le'),(0,1,.5),1.7); side('HULL_lifteye',e); lr('le',near(tm(e),p('le'))[0])
for s,t in zip(SX,'LR'):   # head lamps, guards
    c,n=near(TU,(s*28,-79.5,42.7)); q=c+gn*3.6; add('FITTING_lamp_'+t,lamp(q[0],q[1]-1,q[2]+.3,2.5)+rod(c,q,.5)); add('FITTING_lampguard_'+t,join([tube([c+[x,-3,-1.7],c+[x,-3.5,6.5],c+[x,-1,8.3],c+[x,4,8],c+[x,5,2.9]],.3,8,sm=False) for x in(-4,4)])+rod(c+[-4,-3.5,6.5],c+[4,-3.5,6.5],.3))
# rear
dn=np.array([0,sD[2]-rp[2],rp[1]-sD[1]]); dn/=np.linalg.norm(dn); dz=lambda y:sD[2]-(y-sD[1])*dn[1]/dn[2]
add('HULL_grille',join([loft([(23.7,y-.3,dz(y)+.55),(23.7,y+.3,dz(y)+.5),(-23.7,y+.3,dz(y)+.5),(-23.7,y-.3,dz(y)+.55)][::-1],[(23.7,y-.3,dz(y)-.1),(23.7,y+.3,dz(y)-.1),(-23.7,y+.3,dz(y)-.1),(-23.7,y-.3,dz(y)-.1)][::-1]) for y in np.arange(85.8,101.2,1.1)])+join([box(x-.3,x+.3,-7.9,7.9,0,.8).xf(Matrix.Translation((0,93.4,dz(93.4)))@Matrix.Rotation(-math.asin(dn[1]),4,'X')) for x in(-23.9,-8,8,23.9)]),0)
side('HULL_enginedoor',orient(door(25,20,.4),(13,73.5,dz(73.5)),dn)); side('HULL_inlet',orient(door(8,16,1.2,1.5,.6),(34,70,dz(70)-.3),near(TU,(34,70,dz(70)))[1]))
add('HULL_bulkheadcover',hull([(s*x,y,z) for s in SX for x,y,z in((26,50,60),(26,62,60),(24,51,64.2),(24,58,64.2))]))
c,n=near(TU,p('fv')); cap=dome(c,n,5.2,8.5,1.9); side('HULL_fuelcap',cap); lr('fv',near(tm(cap),p('fv'))[0])
t_=p('tl'); side('FITTING_taillamp',cyl((t_[0],(t_[1]+rk[1])/2-.3,t_[2]),3.1,t_[1]-rk[1]+.6,'y',32)+ring((t_[0],t_[1]-.2,t_[2]),3.4,2.7,.5,'y',32)); lr('tl',(t_[0],t_[1],t_[2]))
re_=p('re'); g=loft([(x+re_[0],y,re_[2]+3) for x,y in((-.7,re_[1]-2),(.7,re_[1]-2),(.7,re_[1]+2),(-.7,re_[1]+2))],[(x+re_[0],y,re_[2]-3.5) for x,y in((-.7,re_[1]-7),(.7,re_[1]-7),(.7,re_[1]-.5),(-.7,re_[1]-.5))]); side('HULL_reareye',g); lr('re',near(tm(g),p('re'))[0])
yr=lambda z:rk[1]-(rk[2]-z)*math.tan(rad(42)); add('HULL_pintle',orient(box(-5,5,-4,4,0,1.2),(0,yr(25),25),(0,.743,-.669))+cyl((0,yr(25)+3,24),1.6,5,'y',16)+tube([(0,yr(25)+5,25.5),(0,yr(25)+8,25.5),(0,yr(25)+9,23.5),(0,yr(25)+6.5,22.3)],.9,8))
add('HULL_reardoor',box(-12,8,rk[1]-.1,rk[1]+.5,37.5,48)+rod((-12,rk[1]+.5,47.6),(8,rk[1]+.5,47.6),.4)); side('HULL_rearhandle',handle((27,rk[1],44),(27,rk[1],48),(0,1,0),1.6,.35))
# ---- fenders
fA,fB,fT,rc,rt,fi,rm=map(p,('fA','fB','fT','rc','rt','fi','rm')); fx=np.mean([q[0] for q in(fA,fB,fT,rc,rt)]); pr=[(fT[1],fT[2]),(fB[1],fB[2]),(fA[1],fA[2]),(rc[1],rc[2]),(rm[1],rm[2]),(rt[1],rt[2])]
g=plate(pr,.25,39.5,fx)+plate([(y,z) for y,z in pr[1:4]],1.9,fx-.25,fx); side('FENDER_main',g,.02); tf=tm(g)
for n in('fA','fB','fT','rc','rm','rt'): q=p(n); lr(n,near(tf,(fx,q[1],q[2]))[0])
lr('fi',near(tf,p('fi'))[0])
for i,y in enumerate((-44,-22,38,62,82)): z=np.interp(y,[fA[1],rc[1]],[fA[2],rc[2]]); side(f'FENDER_gusset{i}',ext([(41,z),(53,z),(53,z+.8),(41.5,z+5.5)],y-.12,y+.12,'y'),0)
side('FENDER_mushroom',cyl((39.5,-7,62),.35,3.5)+cyl((39.5,-7,63.8),.9,1.3)); side('FENDER_box',ext(rrect(43.5,49,10,26,.8),ZF,ZF+5)); add('FENDER_spareshoes',join([box(44,55,y,y+4.6,ZF-.4,ZF+2.2) for y in(66,71.5,77)]))
# ---- turret
z0=68.4; bf,ct,tA,bt,btR,bb=map(p,('bf','ct','tA','btL','btR','bb')); bfR,ctR=bf*[-1,1,1],ct*[-1,1,1]; bR=p('brR')
bL=[(23.5,-30.8),(bf[0],bf[1]),(35.2,-16),(36.6,-5),(36.4,8),(-bR[0],bR[1])]; bRt=[(-23.5,-30.8),(bfR[0],bfR[1]),(-36.5,-17),(-39,-5),(-38.6,8),(bR[0],bR[1])]
roof=[tuple(ct),tuple(ctR)]+[(s*tA[0],tA[1],tA[2]) for s in SX]+[(28.5,18,tA[2]),(-27.5,18,tA[2]),(22,31,tA[2]-.1),(-21,31,tA[2]-.1)]+[(s*22,-31,79) for s in SX]+[(s*19,-26.5,83) for s in SX]
tv=[(x,y,z0) for x,y in bL+bRt]+roof+[tuple(bt),tuple(btR)]+pair('bb'); G1=hull(tv); flat(add('TURRET_main',G1,.25)); T1=tm(G1)
G2=hull([(x*.99,y*.99,z0+.1) for x,y in bL+bRt]+[(33*math.cos(a),1+33*math.sin(a),60.2) for a in np.linspace(0,2*math.pi,64)[:-1]]); flat(add('TURRET_skirt',G2,.15))
add('TURRET_ringlip',lathe([(20,59.8),(34.3,59.8),(34.3,61),(33,61.6),(20,61.6)],72,'z',(0,1,0)))
c1('cup',(0,0,0)); rr=P['cup']; cxy=S.ray('T',(60+660/1.95,335/1.95),(0,0,88),(0,0,1)); cx,cy=cxy[0],cxy[1]
prof=lambda zt:[(0,85),(13.7,85),(13.7,tA[2]+.7),(12.4,tA[2]+2.6),(9.6,zt-1.2),(5.2,zt-.25),(0,zt)]   # dome; its top is set so the silhouette (not the centre) meets the fit-photo marks
ring_=np.linspace(0,2*np.pi,48)
def top(k,zt): return min(S.project(k,[(cx+r*math.cos(a),cy+r*math.sin(a),z) for r,z in prof(zt)[2:] for a in ring_],'turret')[:,1])
ztop=np.mean([min(np.arange(89,97,.1),key=lambda z:abs(top(k,z)-S.sp.MARKS[k]['cup'][1])) for k in('RF','SP','M35')]); print([round(float(min(np.arange(89,97,.1),key=lambda z:abs(top(k,z)-S.sp.MARKS[k]['cup'][1]))),1) for k in('RF','SP','M35')])
add('TURRET_cupola',lathe(prof(ztop),56,'z',(cx,cy,0))); c1('cup',(cx,cy,ztop)); print('cupola',cx,cy,ztop,'solver',rr)
add('TURRET_visionblocks',join([box(-2.9,2.9,10.9,12.9,tA[2]+.5,tA[2]+2.4).r('Z',a).t(cx,cy,0) for a in(30,90,150,210,270,330)])); add('TURRET_cupolahinge',cyl((cx,cy+12.3,tA[2]+2.6),1,11,'x',16))
c,n=near(T1,p('pp')); d=orient(door(8.6,9.6,1.1,1.6,.4).r('Z',0),c,n); add('TURRET_pistolport',d); c1('pp',near(tm(d),p('pp'))[0])
k=p('smk'); add('TURRET_smokehousing',cyl((k[0],k[1],k[2]-3.5),3.6,7,'z',32)+cyl((k[0],k[1],k[2]-.1),2.6,.4,'z',24)); c1('smk',(k[0],k[1],k[2]+.1))
for s,t in zip(SX,'LR'):
    q=p('te')*[s,1,1]; e=loop(T1,q,(0,0,1),2.1,.4); add('TURRET_lifteye_'+t,e); LM['te_'+t]=[float(v) for v in near(tm(e),q)[0]]
    c,n=near(T1,p('em')*[s,1,1]); e=orient(ring((0,0,0),1,.82,.5,'z',32).sc(4,2.5,1),c,n); add('TURRET_castmark_'+t,e,0); LM['em_'+t]=[float(v) for v in c]
for n_ in('btL','btR'): c1(n_,near(T1,p(n_))[0])
for n_ in('bf','ct','tA','bb'): lr(n_,near(T1,p(n_))[0]); LM[n_+'_R']=[float(v) for v in near(T1,p(n_)*[-1,1,1])[0]]
c1('brR',near(T1,bR)[0])
c,n=near(T1,(-10.5,0,88)); add('TURRET_ventilator',orient(cyl((0,0,.5),4.9,1.2,'z',36),c,n)); c,n=near(T1,(12,-22,88)); add('TURRET_gunnerperiscope',orient(door(8,5,1,1.5,.5),c,n))
add('TURRET_loaderdoor',box(-25,-1,7,29,tA[2]-.1,tA[2]+.45)); add('TURRET_doorhinges',join([cyl((x,6.5,tA[2]+.6),.6,4,'x',12) for x in(-24,-12,-3)]))
a=np.array([-4,38,tA[2]+11.5]); add('TURRET_mgtripod',join([rod(a-[0,0,1],near(T1,q)[0],.9) for q in((-14,44,85),(4,46,85),(-5,29,88))])+cyl(a,1.6,6,'z',20))
m=np.array([a[0],a[1]-4,106.8]); add('TURRET_cal50',box(m[0]-1.4,m[0]+1.4,m[1]-10,m[1]+18,m[2]-2.2,m[2]+2.2)+rod(m+[0,-10,0],m+[0,-20,0],1.5)+rod(m+[0,-20,0],m+[0,-46,0],.65)+rod(a,m,1.2)); add('TURRET_stowplate',box(-38.5,-30,14,26,78,88.5))
# ---- gun + shield
mz=p('muzzle'); add('GUN_barrel',barrel(mz[1],mz[2],[(0,2.3),(.3,2.5),(6.8,2.5),(7.1,2.35),(29,2.42),(29.2,2.65),(30.5,2.65),(30.7,2.5),(62,2.8),(75,2.8)],bore=1.48)); c1('muzzle',(0,mz[1],mz[2]))
C=casting('cast.npz'); add('SHIELD_main',C,0); TC=tm(C); J=json.load(open('cast.json')); cv=dict(zip(map(tuple,J['names']),J['x']))
c1('sl',near(TC,(0,-cv['snout','f'],cv['snout','zc']))[0]); q=near(TC,(cv['sight','xc'],-cv['sight','f'],cv['sight','zc']))[0]; c1('sp',q); add('SHIELD_sightring',ring((q[0],q[1]-.1,q[2]),1.2,.8,.4,'y',24))
q=(-9.5,-1,71.5); d=TC.vertices[np.hypot(TC.vertices[:,0]+9.5,TC.vertices[:,2]-71.5)<.5]; y=d[:,1].min(); add('GUN_coaxmg',cyl((-9.5,y-.5,71.5),.9,7,'y',16))
for s,t in zip(SX,'LR'):
    q=p('me')*[s,1,1]; c=near(TC,q)[0]; e=ring((0,0,0),1.25,.42,.7,'x',24).t(c[0],c[1],c[2]+1.0); add('SHIELD_lifteye_'+t,e); LM['me_'+t]=[float(v) for v in near(tm(e),q)[0]]
# ---- running gear
hx=p('w1')[0]; W=[p(f'w{i}') for i in range(1,6)]; zw=np.mean([w[2] for w in W]); pc=hx-.1-2.25
for i,w in enumerate(W): 
    g=wheel(pc,w[1],zw,12.75,4.5,tire=1.6,spokes=0,hub_r=2.4,hub_out=hx)+wheel(96-pc,w[1],zw,12.75,4.5,tire=1.6,spokes=0,hub_r=2.4); g=g+join([hexb(.55,.5).r('Y',90).t(pc+.4,w[1]+4*math.cos(a),zw+4*math.sin(a)) for a in np.linspace(0,2*math.pi,11)[:-1]]); side(f'WHEEL_{i+1}',g); lr(f'w{i+1}',(hx,w[1],zw))
    sg=1 if i<4 else -1; side(f'BOGIE_arm{i+1}',hull([(x,w[1]+y,zw+z) for x in(40.5,42.5) for y,z in((-2,0),(0,-2),(2,0),(0,2),(-sg*13,5),(-sg*13-2,7),(-sg*13,9),(-sg*13+2,7))])+cyl((39.5,w[1]-sg*13,zw+7),2.6,7,'x',24))
for a,i in((1,0),(5,4)): lr(f'w{a}t',(pc+2.2,W[i][1],zw+12.72)); lr(f'w{a}b',(pc+2.2,W[i][1],zw-12.72))
for i,y in enumerate((W[0][1],W[1][1],W[3][1],W[4][1])): side(f'BOGIE_shock{i}',rod((40.5,y+5,zw+9),(40.5,y+(12 if i<2 else -12),zw+24),1.5))
side('SPROCKET_main',sprocket(48,sp_[1],sp_[2],13,11.49,14.6,min(sp_[0],55.3),hub_r=6.5)); lr('spr',(min(sp_[0],55.3)-.4,sp_[1],sp_[2]))
ig=wheel(pc,ip[1],ip[2],11.25,4.5,tire=1.2,spokes=0,hub_r=2.4,hub_out=ip[0]+.1)+wheel(96-pc,ip[1],ip[2],11.25,4.5,tire=1.2,spokes=0,hub_r=2.4); side('IDLER',ig); lr('idl',(ip[0]+.1,ip[1],ip[2]))
side('BOGIE_idlerarm',rod((41.5,ip[1],ip[2]),(41.5,W[4][1]+6,zw+4),1.5)+cyl((41,ip[1],ip[2]),2.6,4,'x',20))
R=[p(f'r{i}') for i in(1,2,3)]; zr=np.mean([r[2] for r in R])
for i,r in enumerate(R): g=wheel(50.2,r[1],zr,5,3.6,tire=.8,spokes=0,hub_r=1.5,hub_out=r[0])+wheel(45.8,r[1],zr,5,3.6,tire=.8,spokes=0,hub_r=1.5)+cyl((40,r[1],zr),1.5,8,'x',16); side(f'ROLLER_{i+1}',g); lr(f'r{i+1}',(r[0],r[1],zr))
ci=[(sp_[1],sp_[2],11.49)]+[(w[1],zw,13.6) for w in W]+[(ip[1],ip[2],12.1)]+[(r[1],zr,5.85) for r in R]; side('TRACK',track(ci,75,48,16.5,1.7,3.2,'rubber','centre'),0)
add('HULL_escape',box(-24,-10,-30,-14,lp[2]-.2,lp[2]+.2))
finish('tank.blend')
