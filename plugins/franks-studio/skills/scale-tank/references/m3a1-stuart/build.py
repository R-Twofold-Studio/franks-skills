import sys; K='../../scripts'; sys.path.insert(0,K); from parts import *; import solve
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))); S=solve.load('.'); P=S.P; reset(); p=lambda n:np.array(P[n],float); SX=(1,-1); tan=lambda a:math.tan(rad(a))
def on(g,*ns):  # mirrored landmarks snapped to built geometry g
    for n in ns: lr(n,near(g,p(n))[0])
# ---------------- hull
db,dt,sf,sfb,sr,srb,dk,rl,rb,lt,lb,nt,nb=map(p,('drvplate_bot','drvplate_top','sponson_front_top','sponson_front_bot','sponson_rear_top','sponson_rear_bot','deck_break','rear_lip','rbend','lrt','lrb','nose_top','nb'))
ZR=float(np.mean([dt[2],sf[2],sr[2],dk[2]])); XF=float(min(p('fc')[0],44)); XS=min(sf[0],sr[0],XF-.5); ZF=float((sfb[2]+srb[2])/2); XH=float(lb[0]); dt[2]=ZR; dt[0]=db[0]=(dt[0]+db[0])/2; XD=dk[0]=rl[0]=rb[0]=(dk[0]+rl[0])/2
up=[(s*x,y,z) for s in SX for x,y,z in((db[0],db[1],db[2]),(dt[0],dt[1],ZR),(XS,sf[1],ZR),(XS,sf[1],ZF),(XS,sr[1],ZR),(XS,sr[1],ZF),(db[0],db[1]+.5,ZF))]
U=hull(up); flat(add('HULL_upper',U,.08)); on(U,'drvplate_bot','drvplate_top'); lr('sponson_front_top',(XS,sf[1],ZR)); lr('sponson_front_bot',(XS,sf[1],ZF)); lr('sponson_rear_top',(XS,sr[1],ZR)); lr('sponson_rear_bot',(XS,sr[1],ZF))
# lower hull side profile: cast nose (rounded) -> floor -> 20 deg rear plate
n0=(nt[1],nt[2]); nose=[n0,(nt[1]-1.3,nt[2]-3.2),(nt[1]-1.5,nt[2]-6.5),(nt[1]-.7,nt[2]-9.8),(nt[1]+1.4,nt[2]-12.4),(nt[1]+4.8,nb[2]+1.1),(nb[1]-2.5,nb[2]+.1),(nb[1]+1,nb[2])]
prof=[tuple(q) for q in smooth([(a,b,0) for a,b in nose],4)]; prof=[(q[0],q[1]) for q in prof]+[(lb[1],lb[2]),(lt[1],lt[2]),(lt[1],ZF+1),(db[1]+2,ZF+1),(db[1],db[2])]
L_=ext(prof,-XH,XH,'x'); add('HULL_lower',L_,.08); lr('nose_top',near(L_,(XH,nt[1],nt[2]))[0]); lr('lrb',near(L_,lb)[0]); lr('lrt',near(L_,lt)[0]); c1('ntc',near(L_,(0,nt[1],nt[2]))[0]); c1('nb',near(L_,(0,nb[1],nb[2]))[0])
# sloping plate lies on the nose joint; real 69 deg plate
sl=np.array([db[1]-nt[1],db[2]-nt[2]]); sl/=np.linalg.norm(sl); sn=np.array([-sl[1],sl[0]]); sn=sn if sn[1]>0 else -sn; SN=(0,sn[0],sn[1]); at=lambda x,y,h=0:(x,y+sn[0]*h,nt[2]+(y-nt[1])*sl[1]/sl[0]+sn[1]*h)
G_=ext([(nt[1]-.7,nt[2]-.27),(db[1]+.3,db[2]+.1),(db[1]+.3+sn[0]*.62,db[2]+.1+sn[1]*.62),(nt[1]-.7+sn[0]*.62,nt[2]-.27+sn[1]*.62)],-XH-.1,XH+.1,'x'); add('HULL_slopeplate',G_,.08)
# rear overhang: 59 deg plate bent over to vertical
def arc(a,b,c,r,n=7):  # round corner b
    a,b,c=map(np.array,(a,b,c)); u=(a-b)/np.linalg.norm(a-b); v=(c-b)/np.linalg.norm(c-b); A=b+u*r; C=b+v*r; return [tuple((1-t)**2*A+2*t*(1-t)*b+t*t*C) for t in np.linspace(0,1,n)]
dkp=(dk[1],ZR); rbp=(rl[1],rb[2]); lip=(rl[1],rl[2]); ro=[(sr[1]-.02,ZR),dkp]+arc(dkp,rbp,lip,5.5)+[lip,(rl[1]-1,rl[2]),(rl[1]-1,rl[2]+.5),(lt[1]-.3,lt[2]-.2),(lt[1]-4,ZF),(sr[1]-.02,ZF)]
R_=ext(ro,-XD,XD,'x'); add('HULL_rear',R_,.06); lr('deck_break',near(R_,(XD,dk[1],ZR))[0]); lr('rear_lip',near(R_,(XD,rl[1],rl[2]))[0]); lr('rear_slope',(XD,dk[1]+(rb[1]-dk[1])*.4,ZR+(rb[2]-ZR)*.4)); lr('rbend',near(R_,(XD,rb[1],rb[2]))[0])
# rivets along plate edges
rv=rivet(.5,.32); dv=np.array([0,-math.cos(rad(17)),math.sin(rad(17))]); dv=np.array([0,-(ZR-db[2]),dt[1]-db[1]]); dv/=np.linalg.norm(dv)
dp=lambda x,z:(x,db[1]+(z-db[2])*(dt[1]-db[1])/(ZR-db[2]),z)
add('HULL_rivets_driver',put(rv,[dp(s*(db[0]-1.1),z) for s in SX for z in np.linspace(db[2]+1.5,ZR-1.5,6)]+[dp(s*1.6,z) for s in SX for z in np.linspace(db[2]+1.5,ZR-1.5,5)],dv),0)
side('HULL_rivets_side',put(rv,[(XS,y,z) for z in(ZF+1.2,ZR-1.2) for y in np.linspace(sf[1]+1.5,sr[1]-1.5,14)]+[(XS,y,z) for y in(sf[1]+1.3,sr[1]-1.3) for z in np.linspace(ZF+3.5,ZR-3.5,4)],(1,0,0)),0)
add('HULL_rivets_roof',put(rv,[(s*(XS-1.3),y,ZR) for s in SX for y in np.linspace(sf[1]+2,sr[1]-2,12)]+[(s*27,y,ZR) for s in SX for y in np.linspace(sr[1]+2,dk[1]-3,6)]+[(x,dk[1]-1.4,ZR) for x in np.linspace(-25,25,10)],(0,0,1)),0)
side('HULL_rivets_lower',put(rv,[(XH,y,18.2) for y in np.linspace(-64,58,24)]+[(XH,y,44) for y in np.linspace(-38,68,22)]+[(XH,-12,z) for z in np.linspace(21,41,8)],(1,0,0)),0)
add('HULL_bolts_slope',put(slotb(.6,.2),[at(x,nt[1]+.3,.62) for x in np.linspace(-26,26,11)]+[at(s*27.6,y,.62) for s in SX for y in np.linspace(nt[1]+5,-38,8)]+[at(-15.5,y,.62) for y in(-72,-66,-60,-54)],SN),0)
add('HULL_ledge',ext([(-67.9,at(0,-67.9,.55)[2]),(-67.1,at(0,-67.1,.55)[2]),(-67.1,at(0,-67.1,2)[2]),(-67.9,at(0,-67.9,2)[2])],-14.7,27.5,'x')); add('HULL_slopehandle',handle(at(-3.3,-64.5,.5),at(3.4,-64.5,.5),SN,1.8,.3))
# driver entrance: two upper doors with protectoscope housings, lower door on the slope plate
doorn=lambda x0,x1,z0,z1,t=.5:orient(G(),(0,0,0),(0,0,1))+loft([tuple(np.array(dp(x,z))+dv*t) for x,z in((x0,z0),(x1,z0),(x1,z1),(x0,z1))],[tuple(np.array(dp(x,z))-dv*.2) for x,z in((x0,z0),(x1,z0),(x1,z1),(x0,z1))])
def hood(x0,x1,z0,z1,d):  # rounded protectoscope housing on the driver plate
    u=np.array([0,dt[1]-db[1],ZR-db[2]]); u/=np.linalg.norm(u); h=(z1-z0)/u[2]; q=[(-.1,0),(d,0),(d,h*.45),(d*.9,h*.7),(d*.55,h*.92),(-.1,h)]; b=np.array(dp(0,z0)); A=[tuple(b+dv*a+u*c+[x0,0,0]) for a,c in q]; B=[tuple(b+dv*a+u*c+[x1,0,0]) for a,c in q]; n=len(q); return G(A+B,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])
for s,t in zip(SX,'LR'):
    o=lambda a,b:(min(s*a,s*b),max(s*a,s*b)); add('HULL_door_'+t,doorn(*o(3.2,26),db[2]+1.0,ZR-1.6)); add('HULL_visor_'+t,hood(*o(12.8,23.4),53.1,59.3,2.3)+hood(*o(5,13),51.0,56.2,2.5),.15)
    add('HULL_visorslot_'+t,join([hood(*o(a,b),z,z+1.0,d) for a,b,z,d in((13.6,22.6,53.5,2.5),(5.8,12.2,51.4,2.7))]),0)
    add('HULL_doorhinge_'+t,join([rod(np.array(dp(x-1.9,60.9))+dv*.9,np.array(dp(x+1.9,60.9))+dv*.9,.75)+doorn(x-1,x+1,57,61,.9) for x in(s*6.3,s*24.4)])); add('HULL_doorhandle_'+t,handle(np.array(dp(s*15.5,50.3))+dv*.4,np.array(dp(s*20,50.3))+dv*.4,dv,1.4,.28))
lo_=lambda y0,y1,x0,x1,t:loft([at(x0,y0,t),at(x1,y0,t),at(x1,y1,t),at(x0,y1,t)],[at(x0,y0,.3),at(x1,y0,.3),at(x1,y1,.3),at(x0,y1,.3)])
add('HULL_entrance',lo_(-51.5,-36.5,1.5,24.5,1.1)); add('HULL_entrancehinge',join([rod(at(x-2,-51.8,1.1),at(x+2,-51.8,1.1),.7) for x in(5,21)])+handle(at(10,-41,1),at(16,-41,1),SN,1.5,.28)); add('HULL_entrance_R',lo_(-46,-36.5,-10.5,-2,1.0))
# bow MG: cast cone rising out of the slope plate, ball, gun
b=p('bowmg'); base=b+[0,7,1.5]; dirn=(0,-1,-.05)
add('HULL_bowmount',lathe([(6.6,-9),(6.0,-4.5),(5.0,-2),(4.1,-.9),(3.4,-.5),(0,-.5)],36).xf(Matrix.Translation(Vector(b))@Vector(dirn).to_track_quat('Z','Y').to_matrix().to_4x4())+put(hexb(.45,.3),[(b[0]+4.0*math.cos(a),b[1]+.9,b[2]+4.0*math.sin(a)) for a in np.linspace(0,2*math.pi,9)[:-1]],dirn),.05)
ball=lathe([(2.9*math.sin(a),-2.9+2.9*math.cos(a)) for a in np.linspace(math.pi*.75,0,14)],32).xf(Matrix.Translation(Vector(b))@Vector(dirn).to_track_quat('Z','Y').to_matrix().to_4x4()); add('HULL_bowball',ball,0); c1('bowmg',near(ball,b)[0]); d_=Vector(dirn).normalized(); add('HULL_bowgun',rod(Vector(b)-d_*1,Vector(b)+d_*12.5,.85)+rod(Vector(b)+d_*12,Vector(b)+d_*14.5,.5))
# nose end rings / final drives
sp=p('sprocket'); side('HULL_finaldrive',cyl(((XH+33.2)/2-.4,sp[1]+.5,sp[2]),sp[2]-16.6,33.2-XH+.8,'x',44)+cyl((32,sp[1],sp[2]),5.5,8,'x',32)); side('HULL_nosebolts',put(hexb(.8,.5),[(x_,nt[1]-1.45,z_) for x_ in(XH-2.2,) for z_ in(nt[2]-4,nt[2]-7,nt[2]-9.3)],(0,-1,0)),0)
add('HULL_step',tube([(-6,nt[1]-1,nt[2]-1.2),(-6,nt[1]-2.6,nt[2]-1.5),(-6,nt[1]-2.6,nt[2]-8.5),(6,nt[1]-2.6,nt[2]-8.5),(6,nt[1]-2.6,nt[2]-1.5),(6,nt[1]-1,nt[2]-1.2)],.4,8,sm=False))
cl=p('clevis_front'); cy=float(near(L_,(cl[0],cl[1]-5,cl[2]))[0][1]); lug=lambda y:join([box(x-.45,x+.45,y-1.9,cy+1.5,cl[2]-1.5,cl[2]+2.5) for x in(-1.3,1.3)]).t(cl[0]); side('FITTING_cleviseye_front',lug(cy)); cv=clevis(cl[0],cy-1.1,cl[2],-1,.95); side('FITTING_clevis_front',cv); lr('clevis_front',(cl[0],cy-1.3,cl[2]))
# rear plate furniture
rn=np.array([0,math.cos(rad(20)),-math.sin(rad(20))]); rp=lambda x,z,h=0:(x,lb[1]+(z-lb[2])*(lt[1]-lb[1])/(lt[2]-lb[2])+rn[1]*h,z+rn[2]*h)
def rbox(x0,x1,z0,z1,t): return loft([rp(x0,z0,t),rp(x0,z1,t),rp(x1,z1,t),rp(x1,z0,t)],[rp(x0,z0,-.2),rp(x0,z1,-.2),rp(x1,z1,-.2),rp(x1,z0,-.2)])
add('HULL_reardoors',rbox(-16.5,-.9,25.5,47,.4)+rbox(.9,16.5,25.5,47,.4)+rbox(-2.4,2.4,23.5,47,.8)); add('HULL_reardoorhandles',join([handle(rp(s*3.6,34,.3),rp(s*3.6,39,.3),rn,1.5,.3) for s in SX])); add('HULL_rearhinges',join([rod(rp(s*17,z-2,.8),rp(s*17,z+2,.8),.7)+rbox(min(s*14,s*19),max(s*14,s*19),z-.9,z+.9,.7) for s in SX for z in(29,38)]))
add('HULL_rivets_rear',put(rv,[rp(x,19,0) for x in np.linspace(-26,26,14)]+[rp(s*27,z) for s in SX for z in np.linspace(22,43,6)],rn),0)
for s,t in zip(SX,'LR'):
    q=np.array(rp(s*20.3,18.5,1.6)); add('FITTING_clevis_rear_'+t,join([box(x-.45,x+.45,q[1]-2.6,q[1]+.9,q[2]-1.3,q[2]+1.6) for x in(q[0]-1.3,q[0]+1.3)])+clevis(q[0],q[1],q[2],1,.95))
add('FITTING_muffler',cyl((0,80.5,46.2),2.2,46,'x',28)); add('FITTING_exhaustscreen',join([rod((-26,y,np.interp(y,[lt[1],rl[1]-1],[lt[2]-.5,rl[2]+.2])),(26,y,np.interp(y,[lt[1],rl[1]-1],[lt[2]-.5,rl[2]+.2])),.14,6) for y in np.arange(lt[1]+1.5,rl[1]-1.5,1.3)]),0)
add('FITTING_rearguard',join([box(-16.6,-12.6,rl[1]-.1,rl[1]+.3,z,z+2) for z in(53.5,44)])+ext(thick([(rl[1],55),(rl[1]+2.2,53.3),(rl[1]+3.1,50),(rl[1]+2.2,46.7),(rl[1],45)],.25),-16,-13.2,'x')); add('HULL_rearslots',join([rod((1,rl[1]+.15,z),(6.5,rl[1]+.15,z),.35) for z in(49.5,46.5)])+ext([(15.6,46.8)]+[(15.6+2.3*math.sin(a),49.4-2.6*math.cos(a)) for a in np.linspace(.01,math.pi-.01,12)]+[(15.6,52)],rl[1]-.1,rl[1]+.45,'y'))
dn=np.array([0,ZR-rb[2],rl[1]-dk[1]]); dn/=np.linalg.norm(dn); ds=lambda x,y,h=0:(x,y+dn[1]*h,ZR-(y-dk[1])*dn[1]/dn[2]+dn[2]*h)
side('HULL_rearhooks',eye(R_,ds(25.2,dk[1]+5),(0,1,-.6),1.7,.42)); add('FITTING_axe',rod(ds(-12,dk[1]+3.5,1.2),ds(14,dk[1]+3.5,1.2),.65)+orient(ext([(-3,-1.2),(2,-1.6),(2.6,0),(2,1.6),(-3,1.2)],-.4,.4),ds(-14,dk[1]+3.5,1.2),dn)+join([orient(box(-1,1,-1,1,-.2,1.6),ds(x,dk[1]+3.5),dn) for x in(-8,10)]))
add('HULL_rivets_overhang',put(slotb(.75,.25),[(s*27.2,rl[1],z) for s in SX for z in(45,48.5,52)],(0,1,0))+put(slotb(.75,.25),[ds(s*27.2,dk[1]+y) for s in SX for y in(1.5,8)]+[ds(x,dk[1]+1) for x in np.linspace(-22,22,9)],dn),0)
# engine deck
add('HULL_grille',box(-17.4,17.4,26.8,27.5,ZR-.2,ZR+.8)+box(-17.4,17.4,35.3,36,ZR-.2,ZR+.8)+box(-17.35,-16.65,26.9,35.9,ZR-.1,ZR+.75)+box(16.65,17.35,26.9,35.9,ZR-.1,ZR+.75)+join([rod((x,27,ZR+.5),(x,35.6,ZR+.5),.14,6) for x in np.arange(-16,16.5,1.15)]+[rod((-17,y,ZR+.45),(17,y,ZR+.45),.14,6) for y in np.arange(28.2,35.2,1.15)]),0); add('HULL_grillebed',box(-16.9,16.9,27,35.6,ZR-.2,ZR+.15),0)
side('HULL_fuelcap',cyl((23.3,38,ZR+1),3.9,2.2,'z',36)+cyl((23.3,38,ZR+2.3),3.3,.6,'z',36)+box(17.9,19.9,37.2,38.8,ZR-.1,ZR+1.2)+box(26.8,28.6,37.2,38.8,ZR-.1,ZR+1.2)); add('HULL_deckdoors',box(-16,-.3,42,dk[1]-4,ZR-.1,ZR+.4)+box(.3,16,42,dk[1]-4,ZR-.1,ZR+.4)); side('HULL_deckhandle',handle((9,50,ZR+.3),(9,56,ZR+.3),(0,0,1),1.5,.3))
add('FITTING_antennabase',cyl((21,61,ZR+.9),3.1,2,'z',32)+cyl((21,61,ZR+2.3),2.3,1.2,'z',28)+lathe([(1.5,0),(1.7,.5),(1.5,1),(1.7,1.5),(1.5,2),(1.7,2.5),(1.5,3),(1.6,6.5),(.5,7),(0,7)],20,'z',(21,61,ZR+2.8))); add('FITTING_antenna',rod((21,61,ZR+9.5),(21,61,ZR+55),.16,8),0)
# air cleaners + rear boxes
ck=p('cleaner'); cz=ck[2]; rc=4.6; cx_=min(ck[0],XF-rc+.2); can=cyl((cx_,ck[1],(cz+ZF+.6)/2),rc,cz-ZF-1.4,'z',36)+cyl((cx_,ck[1],cz-.55),rc+.25,1.1,'z',36)+cyl((cx_,ck[1],ZF+.6),rc-.5,1.4,'z',36)+ring((cx_,ck[1],ZF+5),rc+.15,rc-.2,.6,'z',36); side('FITTING_cleaner',can); lr('cleaner',(cx_,ck[1],cz))
side('FITTING_cleanerpipe',tube([(cx_-rc+.6,ck[1],cz-2.6),(cx_-rc-1.5,ck[1],cz-2.6),(cx_-rc-4,ck[1],cz-2.7),(cx_-rc-5.8,ck[1],cz-4),(cx_-rc-6.1,ck[1],ZR-.5)],1.9,16)+cyl((cx_-rc-1.9,ck[1],cz-2.6),2.2,2.2,'x',24))
bx=p('box_rear_top'); x1,x0=XF-.1,XD; y1=bx[1]; y0=ck[1]+rc+1.2; zb=bx[2]; zf=zb+2.8; B_=ext([(y0,ZF+2.2),(y1-1.6,ZF+.1),(y1-.5,ZF+4),(y1-.3,zb-.9),(y0,zf-.8)],x0,x1-.3,'x')+box(x0,x1-.5,y0+.1,y1-1.8,ZF-.1,ZF+3); ld=ext([(y0-.1,zf-1.1),(y1,zb-1.1),(y1,zb),(y0-.1,zf)],x0-.05,x1,'x'); side('FITTING_box',B_); side('FITTING_boxlid',ld); lr('box_rear_top',(x1,y1,zb))
side('FITTING_boxfit',box(34.8,36.4,y1-.5,y1+.5,zb-4.5,zb+.3)+handle((33,y1-3,zb+.4),(38,y1-3,zb+.4),(0,0,1),.9,.22)+rod((31,y1+.1,ZF+5.2),(40,y1+.1,ZF+5.2),.22)); side('FITTING_taillamp',cyl((33,y1+.3,51.5),2.7,2.6,'y',32)+cyl((33,y1+1.7,51.5),2.2,.4,'y',32))
# ---------------- fenders
fc,ft=p('fc'),p('ft'); XI=XH-.3; fy,fz=fc[1],fc[2]; fbk=(sf[1]-1,ZF); ry=float(min(p('fr')[1],rl[1]-1)); pr=[(fy,fz),fbk,(ry,ZF)]
F_=ext(thick(pr,-.22) if thick(pr,-.22)[-1][1]<fz else thick(pr,.22),XI,XF-.06,'x'); add('FENDER_top_L',F_,0); add('FENDER_top_R',F_.mx(),0)
zt=lambda y:float(np.interp(y,[fy,fbk[0],ry],[fz,ZF,ZF]))
val=[(fy,fz+.03),(fbk[0],ZF+.03),(ry,ZF+.03),(ry,ZF-1.0),(ry-3,ZF-2.8),(fbk[0],ZF-2.8),(-60,zt(-60)-2.6),(fy+3,zt(fy+3)-1.2)]; side('FENDER_valance',ext(val,XF-.22,XF,'x'),0)
# curved front sheet, bottom edge sweeps up to the outer corner
nx,ns=16,8; v=[];f=[]
for k_ in(0,.22):
    for i in range(nx+1):
        x=XI+(XF-XI)*i/nx; u=max(0,(x-XI-4)/(XF-XI-4)); dz=(fz-ft[2])*math.sqrt(max(0,1-u**2.4)) if u<1 else 0; dz=max(dz,1.0)
        for j in range(ns+1): w=j/ns*dz/(fz-ft[2]); v.append((x,fy+(ft[1]-fy)*math.sin(math.pi/2*min(1,w*1.15))+k_,fz-w*(fz-ft[2])+k_*(1-w)*.0))
m_=ns+1; o_=(nx+1)*m_; I=lambda i,j,k:k*o_+i*m_+j
for i in range(nx):
    for j in range(ns): f+=[(I(i,j,0),I(i,j+1,0),I(i+1,j+1,0),I(i+1,j,0)),(I(i,j,1),I(i+1,j,1),I(i+1,j+1,1),I(i,j+1,1))]
    f+=[(I(i,0,0),I(i+1,0,0),I(i+1,0,1),I(i,0,1)),(I(i,ns,0),I(i,ns,1),I(i+1,ns,1),I(i+1,ns,0))]
for j in range(ns): f+=[(I(0,j,0),I(0,j,1),I(0,j+1,1),I(0,j+1,0)),(I(nx,j,0),I(nx,j+1,0),I(nx,j+1,1),I(nx,j,1))]
N_=G(v,f); side('FENDER_front',N_,0); al=F_+N_; lr('ft',near(N_,ft)[0]); lr('fc',near(al,(XF,fy,fz))[0]); lr('fi',near(al,p('fi'))[0]); lr('fb',near(al,(XF,fbk[0],ZF))[0]); lr('fr',near(al,(XF,ry,ZF))[0])
side('FENDER_lip',box(XI+.2,XF,fy-.25,fy+.3,fz-.3,fz+1.1)+box(XI+1,XF-.3,fy-1.3,fy-.2,fz-1,fz-.1))
g1=hull([(XI,fy,fz),(XI+.3,fy,fz),(XI,ft[1]+.4,ft[2]+.3),(XI+.3,ft[1]+.4,ft[2]+.3),(XI-5.5,nt[1]-.6,nt[2]+.2),(XI+.2,nt[1]+.5,nt[2]-.1),(XI,-50,zt(-50)),(XI+.3,-50,zt(-50)),(XI-.6,-50,at(0,-50,.2)[2]),(XI-4.5,-71,at(0,-71,.3)[2]),(XI+.3,-60,at(0,-60,0)[2])]); flat(add('FENDER_gusset_L',g1,0)); flat(add('FENDER_gusset_R',g1.mx(),0))
side('FENDER_bracket',join([hull([(XH,y-.2,zt(y)-.2),(XH,y+.2,zt(y)-.2),(XF-1,y-.2,zt(y)-.2),(XF-1,y+.2,zt(y)-.2),(XH,y-.2,zt(y)-5),(XH,y+.2,zt(y)-5)]) for y in(-40,0,40,70)]),0)
side('FENDER_flap',ext(thick([(ry-.4,ZF-.1),(ry+3.2,ZF-3.2),(ry+5,ZF-8)],.25),XI+2,XF-.4,'x')+join([box(x,x+3,ry-1.5,ry+.3,ZF-.1,ZF+.3) for x in(31,39)]),0)
h=p('headlight'); hl=lamp(h[0],h[1],h[2],2.95); hz=zt(h[1]); side('FITTING_headlight',hl+rod((h[0],h[1]+2,hz-.2),(h[0],h[1]+2,h[2]-2),.7)+cyl((h[0],h[1]+2,hz+.3),1.9,1,'z',20)+lamp(h[0]-.2,h[1]-.2,h[2]-4.3,1.1)); lr('headlight',near(hl,h)[0])
side('FITTING_headlightguard',tube([(h[0]-5,h[1]-3,zt(h[1]-3)),(h[0]-5,h[1]-3,h[2]+1),(h[0]-3.3,h[1]-3,h[2]+4.3),(h[0],h[1]-3,h[2]+5.6),(h[0]+3.3,h[1]-3,h[2]+4.3),(h[0]+5,h[1]-3,h[2]+1),(h[0]+5,h[1]-3,zt(h[1]-3))],.35,8)+tube([(h[0],h[1]-3,h[2]+5.5),(h[0],h[1]+2.5,h[2]+4.6),(h[0],h[1]+6,h[2]-1),(h[0],h[1]+7.5,zt(h[1]+7.5))],.35,8))
q=at(-24.5,-58,0); add('FITTING_siren',lathe([(0,0),(2.6,0),(2.8,.5),(2.6,3),(1.4,4.5),(0,4.8)],28,'y').t(q[0],q[1]-3,q[2]+4.2)+rod((q[0],q[1]-1.5,q[2]),(q[0],q[1]-1.5,q[2]+3),.8)+join([box(q[0]-2.2,q[0]+2.2,q[1]-3.15,q[1]-2.9,q[2]+4.2+z-.12,q[2]+4.2+z+.12) for z in(-1.5,-.75,0,.75,1.5)]))
# ---------------- turret
R=float(p('tw')[0]+p('turret_roof_rear')[1])/2; fT,fB,rk,kz,Rs,zB=p('turret_front_top'),p('turret_front_bot'),p('rbk'),p('tkr')[2],float(p('tsk')[0]),p('turret_base_rear')[2]; fB[2]=zB; zT=rk[2]; zR2=min(p('turret_roof_rear')[2],zT-.01); slp=(zT-fT[2])/(rk[1]-fT[1])
YB=6.; cz_=lambda y:min(zT,zT-(rk[1]-y)*slp,zT-(y-YB)*(zT-zR2)/(R-YB)); A=np.linspace(0,2*math.pi,97)[:-1]; C_=[(R*math.cos(a),R*math.sin(a)) for a in A]; fk=fB+(fT-fB)*(kz-zB)/(fT[2]-zB)
W_=hull([(x,y,kz) for x,y in C_]+[(x,y,cz_(y)) for x,y in C_ if y>-R*.93]+[(s*q[0],q[1],q[2]) for s in SX for q in(fT,fB)]+[(x,rk[1],zT) for x in(-math.sqrt(R*R-rk[1]**2),math.sqrt(R*R-rk[1]**2))]+[(s*math.sqrt(R*R-YB*YB),YB,zT) for s in SX]); W_=W_+G(); flat(add('TURRET_main',W_,.1))
K_=hull([(x,y,kz+.05) for x,y in C_ if y>-R*.6]+[(Rs*math.cos(a),Rs*math.sin(a),zB) for a in A]+[(s*q[0],q[1]+.02,q[2]) for s in SX for q in(fB,fk)]); flat(add('TURRET_skirt',K_,.06)); T_=W_+K_
for n in('turret_front_top','turret_front_bot','rbk'): on(T_,n)
lr('tw',(R,0,p('tw')[2])); lr('tsk',near(K_,(Rs,0,zB))[0]); c1('turret_roof_rear',near(W_,(0,R,zR2))[0]); c1('tkr',near(K_,(0,R,kz))[0]); c1('turret_base_rear',near(K_,(0,Rs,zB))[0])
add('TURRET_ring',cyl((0,0,(ZR+zB)/2),25.6,zB-ZR+.3,'z',72)); add('HULL_ringguards',join([box(-2.6,2.6,26.0,29.4,ZR-.2,ZR+2.3).r('Z',a) for a in(68,112,20,160,-25,205)])+box(-15.5,-9,-30,-27.5,ZR-.3,zB-.3)+box(9,15.5,-30,-27.5,ZR-.3,zB-.3)+box(-9.2,9.2,-29.3,-27.9,ZR-.3,zB-.5),.12)
side('TURRET_weld',weld(fT*[.99,1,1]-[0,.05,0],fB*[.99,1,1]-[0,.05,0],.3),0)
for n in('port_L','port_R','port_B'):
    q=p(n); c,nn=near(W_,(q[0],q[1],q[2])); nn=np.array([nn[0],nn[1],0]); nn/=np.linalg.norm(nn); g=(port(11,9.8)+box(-3.9,3.9,1.1,3.2,2.0,2.75)).xf(wall(c-nn*.1,nn)); add('TURRET_'+n,g,.08); g2=box(-3.1,3.1,1.6,2.7,2.5,2.8).xf(wall(c-nn*.1,nn)); add('TURRET_slit_'+n,g2,0); c1(n,near(g,c+nn*2.2)[0])
e=eye(W_,p('lel'),(0,0,1),1.7,.42); side('TURRET_lifteye',e); lr('lel',near(e,p('lel'))[0]); e=eye(W_,(R*.42,R*.9,85),(0,0,1),1.7,.42); add('TURRET_lifteye_rear',e)
rn2=np.array([0,-slp,1]); rn2/=np.linalg.norm(rn2)
add('TURRET_periscope_commander',cyl((-13.5,-4,zT+.2),4.6,.6,'z',40)+lathe([(0,2.6),(1.6,2.4),(3.0,1.5),(3.6,.3),(3.6,-.2),(0,-.2)],32,'z',(-13.5,-4,zT+.3))+box(-15.9,-11.1,-8.3,-5,zT+.3,zT+2.6)); add('TURRET_periscope_gunner',cyl((12.5,-6,zT+.2),4.6,.6,'z',40)+lathe([(0,3.0),(1.8,2.7),(3.2,1.7),(3.8,.3),(3.8,-.2),(0,-.2)],32,'z',(12.5,-6,zT+.3))+box(10.2,14.8,-10.3,-7,zT+.0,zT+2.9)); add('TURRET_flagport',cyl((-3.5,-6.5,zT+.15),1.5,.5,'z',20))
hp=[(-1.5,.35),(-1.5,21.5),(YB,21.0)]; rz=lambda y:cz_(y)
for s,t in zip(SX,'LR'):
    o1=[(s*.35,-1.5),(s*21.5,-1.5),(s*20.7,YB),(s*.35,YB)]; o2=[(s*.35,YB)]+[((R-3)*math.cos(a)*s,(R-3)*math.sin(a)) for a in np.linspace(math.asin(YB/(R-3)),math.pi/2-.02,14)]
    o2=o2 if s>0 else o2[::-1]; o1=o1 if s>0 else o1[::-1]; mkp=lambda o:loft([(x,y,rz(y)+.55) for x,y in o],[(x,y,rz(y)-.15) for x,y in o])
    add('TURRET_hatch_'+t,mkp(o1)+mkp(o2),0); add('TURRET_hatchhinge_'+t,join([cyl((s*x,-1.7,zT+.7),.65,3.2,'x',14) for x in(6,18)])+handle((s*3,10,rz(10)+.45),(s*3,15,rz(15)+.45),(0,0,1),1.4,.28))
# AA machine gun on its post, right rear of the turret (rear photo)
a_=math.radians(128); u=np.array([math.cos(a_),math.sin(a_)]); px,py=u*(R+2.6); zM=94.0
add('TURRET_mgmount',cyl((px,py,(74+zM)/2),1.35,zM-74,'z',24)+join([hull([(px+v[0]*1.3*k+u[0]*w,py+v[1]*1.3*k+u[1]*w,z) for v in((-u[1],u[0]),) for k in(-1.6,1.6) for w in(-2.8,.3) for z in(zq-.4,zq+.4)]) for zq in(77,83,88.5)])); g=np.array([0,0,0.])
mg=box(-1.2,1.2,-9,2,-.3,4.7)+cyl((0,-20,2.6),.95,22,'y',20)+rod((0,-31,2.6),(0,-34.5,2.6),.5)+join([ring((0,y,2.6),1.05,.9,.5,'y',20) for y in np.arange(-29,-10,3)])+rod((0,2,2),(0,4.5,1.2),.6)+rod((0,4,1.2),(0,4.2,-2),.5)+rod((0,-3.5,-3.2),(0,-3.5,.2),.9)+ext([(-7,-.2),(0,-.2),(-1,-3),(-3.5,-4),(-6,-3)],-.9,-.5,'x')+ext([(-7,-.2),(0,-.2),(-1,-3),(-3.5,-4),(-6,-3)],.5,.9,'x')
add('TURRET_aagun',mg.t(px,py+3.5,zM+3.4)); add('TURRET_aaammo',box(px+1.3,px+4.5,py-3.5,py+3.5,zM+1.7,zM+7))
# ---------------- gun + shield
mz,slv=p('muzzle'),p('slv'); GZ=float(mz[2]); SD=(0,-.35,-.5); C=casting('cast.npz').t(*SD); add('SHIELD_main',C,0)
add('GUN_barrel',barrel(mz[1],GZ,[(0,1.0),(.25,1.08),(.9,1.08),(1.0,1.0),(slv[1]-mz[1]+3,1.45)],bore=.73)); add('GUN_sleeve',lathe([(0,0),(1.95,0),(1.95,1.6),(2.2,1.7),(2.3,-31-slv[1]),(0,-31-slv[1])],36,'y',(0,slv[1],GZ))); c1('muzzle',(0,mz[1]+.3,GZ)); LM['muzzle']=[0,float(mz[1])+.3,GZ]; c1('slv',(0,slv[1],GZ))
V_=np.array([tuple(v) for v in C.v]); cj=json.load(open('cast.json')); cv_=dict(zip(map(tuple,cj['names']),cj['x'])); dz_=float(V_[:,2].mean()-76.0)*0
def face(x,z,r): d=V_[np.hypot(V_[:,0]-x,V_[:,2]-z)<r]; f_=V_[(np.abs(np.hypot(V_[:,0]-x,V_[:,2]-z)-r)<.45)]; return float(np.percentile(f_[:,1],12))
for nm,sc in(('sight',1),('coax',-1)):
    x,z,r=cv_[nm,'xc'],cv_[nm,'zc']+SD[2],cv_[nm,'rad']; y=face(x,z,r+.35); plug=cyl((x,y+1.1+.25,z),r+.25,2.2,'y',32); add('GUN_plug_'+nm,plug,0); c1(nm,(x,y+.25,z)); ho=2.6 if nm=='sight' else 1.3
    n_=14; t_=[math.radians(a) for a in np.linspace(-20,200,n_)]; vv=[];ff=[]   # hood: eyebrow over the port, longest at the top
    for q_ in t_:
        k=max(.12,(math.sin(q_)+.34)/1.34)
        for rr,yy in((r+.55,y+1.6),(r+.45,y-ho*k),(r+.1,y-ho*k),(r+.05,y+1.6)): vv.append((x+rr*math.cos(q_),yy,z+rr*math.sin(q_)))
    for i in range(n_-1): ff+=[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for j in range(4)]
    add('GUN_hood_'+nm,G(vv,ff+[(0,3,2,1),tuple((n_-1)*4+j for j in range(4))]),0)
    if nm=='sight': add('GUN_sightglass',ring((x,y+.15,z),r*.8,r*.5,.5,'y',28),0)
    else: add('GUN_coax',cyl((x,(y+.25-46.5)/2,z),.85,(y+.25+46.5),'y',20)+cyl((x,-47.2,z),.5,1.8,'y',14)+join([ring((x,yy,z),.98,.8,.45,'y',20) for yy in np.arange(-45.8,y,1.5)]))
for n,w in(('shield_L','L'),('shield_R','R'),('shield_top','top'),('shield_bot','bot')): c1(n,snap('cast.npz',w)+np.array(SD))
add('GUN_bolt',hexb(.9,.6).xf(Matrix.Translation(Vector(snap('cast.npz',(0,71.8))+np.array(SD)))@Vector((0,-1,0)).to_track_quat('Z','Y').to_matrix().to_4x4()))
gy=lambda z:fB[1]+(fT[1]-fB[1])*(z-zB)/(fT[2]-zB); el=[(9.9*math.cos(a),76.2+8.2*math.sin(a)) for a in np.linspace(0,2*math.pi,49)[:-1]]; n=len(el); lp=lambda k,y:[(x*k,y(z) if callable(y) else y,76.0+(z-76.2)*k) for x,z in el]; rs=[lp(.86,-34.2),lp(.99,-31.4),[(x,gy(z)+.3,z) for x,_,z in lp(1.06,0)]]; add('TURRET_mountring',G([q for l in rs for q in l],[tuple(range(n)),tuple(range(3*n-1,2*n-1,-1))]+[(k*n+i,k*n+i+n,k*n+(i+1)%n+n,k*n+(i+1)%n) for k in(0,1) for i in range(n)]),0)
add('GUN_lifteye',ring((0,0,0),1.1,.6,.6,'x',20).t(-4.5,near(C,(-4.5,-35,85))[0][1]-.1,near(C,(-4.5,-35,85))[0][2]+.5))
# ---------------- running gear
WP=[p(f'wheel{i}') for i in(1,2,3,4)]; zw=float(np.mean([w[2] for w in WP])); TH=2*(zw-10)/2; TH=min(max(TH,1.9),2.4); zw=10+TH; xc=36.5; xn=float(WP[0][0])
for i,w in enumerate(WP): side(f'WHEEL_{i+1}',wheel(xc,w[1],zw,10,5.4,tire=1.3,spokes=5,hub_r=2.0,hub_out=40.2)); lr(f'wheel{i+1}',(xn,w[1],zw))
bz=float((p('b1')[2]+p('b2')[2])/2)
for k_,(i,j) in enumerate(((0,1),(2,3))):
    y=float((WP[i][1]+WP[j][1])/2); h_=float(WP[j][1]-WP[i][1])/2; zt_=bz+17
    pl=circ(y,bz,3.7,20,180,360)+[(y+3.7,zt_),(y-3.7,zt_)]; br=ext(pl,41,42.3,'x',holes=[rrect(y-1.6,y+1.6,bz+4.2,bz+10.3,.4,3)[::-1]])+ext(pl,29.5,30.8,'x')+box(29,41.9,y-3.6,y+3.6,zt_-2.6,zt_-.08)
    br=br+put(hexb(.75,.55),[(42.3,y+a*2.6,zt_-c) for a in SX for c in(1.5,4.3)]+[(42.3,y+a*2.7,bz+c) for a in SX for c in(4.8,9.6)],(1,0,0))+box(42.3,42.8,y-2.6,y-1.7,bz+4,bz+10.5)+box(42.3,42.8,y+1.7,y+2.6,bz+4,bz+10.5)+cyl((40.9,y,bz+6.2),1.3,2.6,'x',20)
    br=br+hexb(1.9,1.0).r('Y',90).t(42.3,y,bz)+cyl((36,y,bz),2.0,12.6,'x',24); side(f'BOGIE_bracket{k_+1}',br); lr(f'b{k_+1}',(43.3,y,bz))
    arms=G()
    for s in SX:
        e_=[(y+s*h_,zw)]; arms=arms+join([hull([(x,y+s*h_+1.5*math.cos(a),zw+1.5*math.sin(a)) for x in X for a in np.linspace(0,2*math.pi,13)[:-1]]+[(x,y+s*6,zw+z) for x in X for z in(1.4,6.6)]+[(x,y,bz+z) for x in X for z in(-2.5,2.5)]) for X in((39.7,40.9),(31.8,32.8))])+cyl(((39+xn-.6)/2,y+s*h_,zw),1.25,xn-.6-39,'x',20)+hexb(1.0,.6,False).r('Y',90).t(xn-.6,y+s*h_,zw)+cyl((36.5,y+s*h_,zw),1.1,9.4,'x',16)
        arms=arms+join([ext(rrect(y+s*7.6-1.25,y+s*7.6+1.25,bz-2.5,bz+5.6,.9),X0,X1,'x') for X0,X1 in((40.9,41.9),(32.8,33.6))])+put(hexb(.6,.4),[(41.9,y+s*7.6,bz+z) for z in(-1.3,1.6,4.4)],(1,0,0))
        arms=arms+rod((32.5,y+s*7.6,bz+4.4),(41.4,y+s*7.6,bz+4.4),.9)+hull([(x,y+s*7.6,bz+4.4+z) for x in(34,38) for z in(-.8,.8)]+[(x,y,bz+z) for x in(34,38) for z in(4.2,6)])
    side(f'BOGIE_arms{k_+1}',arms+box(31.5,40.5,y-3,y+3,bz+4.4,bz+6))
    side(f'BOGIE_spring{k_+1}',join([lathe([(0,0)]+[q for m in range(6) for q in((2.9-.12*(5-m),m*1.45+.1),(2.9-.12*(5-m),m*1.45+1.15),(2.5-.12*(5-m),m*1.45+1.3))]+[(2.9,8.7),(0,8.7)],28,'z',(x,y,bz+5.9)) for x in(33.3,38.1)])); side(f'BOGIE_skid{k_+1}',tube([(40,y-2.6,zt_-.3),(40,y-3.4,zt_+.9),(40,y-2,zt_+2),(40,y+2,zt_+2),(40,y+3.4,zt_+.9),(40,y+2.6,zt_-.3)],.45,8))
gap=10.5; hx=42.9; side('SPROCKET_main',sprocket(xc,sp[1],sp[2],14,12.28,gap,hx,plate_t=1.0,hub_r=5.0,tooth=1.5)); hb=join([box(-.25,.25,1.8,8.6,0,1).sc(1,1,1) for _ in(0,)]); side('SPROCKET_ribs',join([box(-.3,.3,1.8,8.4,-.9,.5).r('Z',a).r('Y',90).t(42.1,sp[1],sp[2]) for a in range(0,360,45)]+[hexb(.7,.5).r('Y',90).t(hx-.5,sp[1]+3.2*math.cos(a),sp[2]+3.2*math.sin(a)) for a in np.linspace(.39,2*math.pi+.39,9)[:-1]])); lr('sprocket',(hx-.4,sp[1],sp[2]))
ip=p('idler'); zi=zw+5; side('IDLER_main',wheel(xc,ip[1],zi,15,5.4,tire=1.1,spokes=6,hub_r=2.6,hub_out=40.3)); xi=float(min(ip[0],43.4))
yp=ip[1]-21.8; side('BOGIE_idlerarm',hull([(x,y,zi+z) for x in(40.3,42.4) for y,z in((ip[1]+3.4,2.1),(ip[1]+3.4,-2.1),(ip[1]+6.5,1.3),(ip[1]+6.5,-1.3),(yp,1.9),(yp,-1.9))])+join([box(42.3,42.9,yp+2.5,ip[1]-3,zi+z-.35,zi+z+.35) for z in(-1.5,1.5)])+box(42.3,xi-.5,ip[1]-2.2,ip[1]+2.2,zi-2.3,zi+2.3)+hexb(1.9,.5,False).r('Y',90).t(xi-.5,ip[1],zi)+cyl((xi-.6,ip[1]+5.5,zi),.7,1,'x',14)+rod((42.6,ip[1]+2,zi),(42.6,ip[1]+8.3,zi),.6)+cyl((42.6,ip[1]+6.9,zi),1.1,1.0,'y',6)+cyl((36,ip[1],zi),1.3,10,'x',16)); lr('idler',(xi,ip[1],zi))
side('BOGIE_idlerhousing',ext([(yp+3.2,zi+14),(yp-5.5,zi+14.3),(yp-8.6,zi+9),(yp-6.2,zi+2),(yp-3,zi-2.6),(yp+2,zi-2.6),(yp+3.2,zi)],XH-.3,40.2,'x')+cyl((36.5,yp,zi),2.9,12.6,'x',28)+cyl((42.9,yp,zi),1.9,.4,'x',20)+cyl((34.8,yp+4,zi+8),3.3,3.2,'y',28),.25); side('BOGIE_idlerlever',hull([(x,yp+2+a*1.2,zi+z) for x in(33,36.5) for a in SX for z in(-1.5,10)]))
RP=[p(f'roller{i}') for i in(1,2,3)]; rr=3.3; xr=float(np.mean([r[0] for r in RP]))
for i,r in enumerate(RP): side(f'ROLLER_{i+1}',wheel(xc,r[1],r[2],rr,5.2,tire=.7,spokes=0,hub_r=1.2,hub_out=xr)+cyl((33,r[1],r[2]),1.1,9,'x',16)+ring((xc+2.5,r[1],r[2]),2.0,1.6,.5,'x',24)); lr(f'roller{i+1}',(xr,r[1],r[2]))
hs=TH/2; side('TRACK_main',track([(sp[1],sp[2],12.28)]+[(w[1],zw,10+hs) for w in WP]+[(ip[1],zi,15+hs)]+[(r[1],r[2],rr+hs) for r in RP],66,xc,11.6,TH,3.6,'rubber','outer'),0)
add('HULL_floorhatch',box(-22,-8,-20,-4,lb[2]-.15,lb[2]+.3))
finish('tank.blend')
