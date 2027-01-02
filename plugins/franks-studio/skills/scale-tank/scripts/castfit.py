"""castfit.py DIR : fit ONE implicit surface to an organic casting (mantlet, cast turret, nose) from marks in several photos.
Reads DIR/cast.py (+ solve.json), writes DIR/cast.json and DIR/cast.npz (V inches in tank axes, F). Local frame: x, z, f = -y (forward).
Solid = dome + blocks/bosses blended with radius k, minus scoops, clipped by a curved rim, hollowed to THICK.
Marks: 'out' silhouette points, 'rim' points on the rim edge, 'crease:<prim>' valley where <prim> meets what is under it, 'edge:<prim>' rounded front edge of a block / mouth of a tube / ridge of a loaf, 'low:<prim>' lower front edge of a loaf, 'pt:<prim>' centre of a boss/scoop mouth.
CREASE AND EDGE MARKS ARE WHAT MAKE THE SHAPE RIGHT; an outline-only fit leaves the relief a guess."""
import sys,os,json,importlib.util,numpy as np,cv2
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h**3*k/6
def smax(a,b,k): return -smin(-a,-b,k)
def rnd(a,b,r): u,v=np.maximum(a+r,0),np.maximum(b+r,0); return np.minimum(np.maximum(a+r,b+r),0)+np.hypot(u,v)-r
DEF=dict(
 dome=dict(a=(11,.6),bu=(9,.6),bd=(9,.6),zc=(76,.6),f0=(30,.8),d=(5,1),lean=(.1,.08),n=(2.2,.2),m=(2.2,.3),t=(0,.0)),      # half-width, up, down, centre z, base plane forward, bulge depth, lean (f gained per inch down), outline / profile exponents
 loaf=dict(a=(21,.6),bu=(14,.6),bd=(8,.6),zc=(73,.4),f0=(28,1),d=(16,1),sl=(.3,.15),m=(2,.3),r=(2.5,.8),rb=(.6,.3),cu=(.1,.1),cd=(.1,.1),lean=0),      # WIDE mantlet with one constant side profile (use as first prim instead of dome): half width, height above / below the ridge, ridge z, back plane, ridge depth, lean-back of the lower face, top curve exponent, end-corner radius, lower-edge radius, crown: share of height / depth lost at the ends
 tube=dict(xc=(0,.1),zc=(73,.3),rad=(3.5,.3),f=(54,.8),r=(.2,.1),k=(1,.5)),   # cylinder along f ending at f: gun snout, sight port barrel
 block=dict(w=(4.5,.5),zt=(76,.8),zb=(67,.5),f=(38,1),s=(.2,.1),fl=(0,.05),dr=(.05,.05),r=(1.2,.5),rb=(1.5,.5),k=(1,.4),xc=(0,.1)),   # half-width, arch centre z (top is a round arch of radius w), flat bottom z, front face f at zt, slope, flare, draft, edge radius, bottom radius, fillet
 boss=dict(xc=(5,.3),zc=(76,.3),rad=(1.3,.15),h=(.3,.15),r=(.2,.1),k=(.5,.2)),      # round boss standing h proud of the surface under it
 scoop=dict(xc=(-5,.4),zc=(76,.4),rad=(1.6,.3),k=(.5,.2)))    # cylinder along f removed from the prim BEFORE it in the list
class Cast:
    def __init__(s,sp):
        s.sp=sp; s.prims=sp.PRIMS; s.names=[];x0=[];sd=[]
        for n,t,o in s.prims:
            for k,v in {**DEF[t],**o}.items(): v=v if isinstance(v,tuple) else (v,1e-6); s.names.append((n,k)); x0.append(v[0]); sd.append(max(v[1],1e-6))
        for k,v in {**dict(r0=(30,.6),rt=(.1,.08),rx=(0,.006),rz=(0,.006),c4=(0,.5),lo=(-99,0)),**getattr(sp,'RIM',{})}.items(): v=v if isinstance(v,tuple) else (v,1e-6); s.names.append(('rim',k)); x0.append(v[0]); sd.append(max(v[1],1e-6))
        s.x0=np.array(x0,float); s.sd=np.array(sd); s.free=s.sd>1e-5
    def P(s,x): d={}; [d.setdefault(n,{}).__setitem__(k,v) for (n,k),v in zip(s.names,x)]; return d
    def rimf(s,p,x,z): r=p['rim']; zc=p[s.prims[0][0]]['zc']; return np.maximum(r['r0']+r['rt']*(zc-z)+r['rx']*x*x+r['rz']*(z-zc)**2+r['c4']*2*np.abs(x*(z-zc))/(x*x+(z-zc)**2+.5),r['lo'])  # lo = straight rear cut: the rim never goes behind this f
    def dome(s,q,x,f,z,o=0):
        if 'sl' in q:  # loaf
            dz=z-q['zc']; ff=f-q['f0']; g=np.maximum(ff,0); u=np.maximum(dz,0); e=np.minimum(np.abs(x/q['a']),1)**2.5; d=q['d']*(1-q['cd']*e)-o; F=((g/d)**q['m']+(u/(q['bu']*(1-q['cu']*e)-o))**q['m'])**(1/q['m']); top=(np.hypot(g,u)+1e-3)*(1-1/np.maximum(F,1e-6))
            return rnd(np.where(dz>0,top,rnd((ff-d-q['sl']*dz)/np.hypot(1,q['sl']),-dz-(q['bd']-o),abs(q['rb'])+.01)),np.abs(x)-(q['a']-o),abs(q['r'])+.01)
        dz=z-q['zc']; ff=f-q['f0']-q['lean']*(-dz); b=np.where(dz>0,q['bu'],q['bd'])-o; a=q['a']-o; d=q['d']-o; g=np.maximum(ff,0)
        F=((np.abs(x/a)**q['n']+np.abs(dz/b)**q['n'])**(q['m']/q['n'])+np.abs(g/d)**q['m'])**(1/q['m']); return np.sqrt(x*x+dz*dz+g*g)*(1-1/np.maximum(F,1e-6))
    def sdf(s,p,x,f,z,parts=False,solid=False):
        D=None; rec={}
        for i,(n,t,_) in enumerate(s.prims):
            q=p[n]
            if t in('dome','loaf'):
                d=s.dome(q,x,f,z)
                if t=='loaf': rec['edge:'+n]=z-q['zc']; rec['low:'+n]=(f-q['f0']-q['d']*(1-q['cd']*np.minimum(np.abs(x/q['a']),1)**2.5)-q['sl']*(z-q['zc']))/np.hypot(1,q['sl'])+(z-q['zc'])+q['bd']
            elif t=='tube': sd=np.hypot(x-q['xc'],z-q['zc'])-q['rad']; d=rnd(sd,f-q['f'],abs(q['r'])+.01); rec['edge:'+n]=sd-(f-q['f'])
            elif t=='block':
                X=x-q['xc']; w=q['w']+q['fl']*np.maximum(q['zt']-z,0)-q['dr']*np.maximum(f-q['f']+2,0); side=np.hypot(X,np.maximum(z-q['zt'],0))-w; fr=(f-(q['f']-q['s']*(z-q['zt'])))/np.hypot(1,q['s'])
                d=rnd(rnd(side,fr,abs(q['r'])+.01),q['zb']-z,abs(q['rb'])+.01); rec['edge:'+n]=side-fr
            elif t=='boss': d=rnd(np.hypot(x-q['xc'],z-q['zc'])-q['rad'],D-q['h'],abs(q['r'])+.01)
            if t=='scoop': nD=smax(D,q['rad']-np.hypot(x-q['xc'],z-q['zc']),max(q['k'],.05)); rec['crease:'+n]=q['rad']-np.hypot(x-q['xc'],z-q['zc'])-D; D=nD; continue
            if D is None: D=d
            else: rec['crease:'+n]=d-D; D=smin(D,d,3*max(q['k'],.03))
        clip=s.rimf(p,x,z)-f; rec['_pre'],rec['_clip']=D,clip   # the two surfaces that meet at the rim edge (used by jac)
        D=rnd(D,clip,.3)
        if not solid:  # hollow back
            th=getattr(s.sp,'THICK',2.0); D=smax(D,-s.dome(p[s.prims[0][0]],x,f,z,th),.15)
        return (D,rec) if parts else D
    def mesh(s,x,h,solid=True,shift=0.):
        p=s.P(x); q=p[s.prims[0][0]]; fm=max([p[n]['f']+abs(p[n].get('s',0))*8 for n,t,_ in s.prims if t in('block','tube')]+[q['f0']+q['d']+abs(q['lean'])*q['bd']])+1.5
        lo=np.array([-q['a']-1.5,min([q['f0'],p['rim']['r0']]+[p['rim']['lo']]*int(p['rim']['lo']>-50))-5,q['zc']-q['bd']-2]); hi=np.array([q['a']+1.5,fm,q['zc']+q['bu']+2]); lo=lo-shift*h; g=[np.arange(a,b+h,h) for a,b in zip(lo,hi)]
        D=s.grid(p,g,h,solid); D=np.where(np.abs(D)<h*1e-3,h*1e-3,D); V,F,N,_=marching_cubes(D,0,spacing=(h,)*3); return V+lo,F,N,p
    def grid(s,p,g,h,solid,k=4):   # signed distance on a grid, worked out only in the cells near the surface; far cells just keep the sign
        c=[np.append(a[::k],a[-1]+k*h)[:len(a)//k+2] for a in g]; C=s.sdf(p,*np.meshgrid(*c,indexing='ij'),solid=solid); near=np.abs(C)<k*h*1.8
        lo=np.sign(C); m=lo.copy(); M=lo.copy()
        N=near.copy()
        for a in range(3):   # a coarse cell is needed if any corner is near the surface, or its corners disagree
            f=lambda A,op:op(A,np.concatenate([np.take(A,range(1,A.shape[a]),a),np.take(A,[-1],a)],a)); N=f(N,np.logical_or); m=f(m,np.minimum); M=f(M,np.maximum)
        N|=m!=M; i=[np.minimum(np.arange(len(a))//k,C.shape[j]-1) for j,a in enumerate(g)]; ix=np.ix_(*i); D=C[ix].astype(float); q=np.nonzero(N[ix]); D[q]=s.sdf(p,g[0][q[0]],g[1][q[1]],g[2][q[2]],solid=solid); return D
    def rimpts(s,p,n=96):
        q=p[s.prims[0][0]]; a=np.linspace(0,2*np.pi,n,endpoint=False); c,sn=np.cos(a),np.sin(a); lo=np.zeros(n); hi=np.full(n,max(q['a'],q['bu'],q['bd'])*1.2)
        for _ in range(24): m=(lo+hi)/2; X,Z=m*c,q['zc']+m*sn; i=s.dome(q,X,s.rimf(p,X,Z),Z)<0; lo=np.where(i,m,lo); hi=np.where(i,hi,m)
        X,Z=lo*c,q['zc']+lo*sn; return np.c_[X,s.rimf(p,X,Z),Z]
def segat(M,A,B): w=B-A; t=np.clip(((M[:,None]-A)*w).sum(-1)/((w**2).sum(-1)+1e-9),0,1); i=np.linalg.norm(M[:,None]-A-w*t[...,None],axis=-1).argmin(1); return i,t[np.arange(len(M)),i]
def seg(M,A,B): w=B-A; t=np.clip(((M[:,None]-A)*w).sum(-1)/((w**2).sum(-1)+1e-9),0,1); return np.linalg.norm(M[:,None]-A-w*t[...,None],axis=-1).min(1)
def view(c,V,C):  # local (x,f,z) -> px ; c = yaw pitch roll tx ty scale(px/in) dist(in/100)
    X=V-C; cy,sy,cp,sp_,cr,sr=np.cos(c[0]),np.sin(c[0]),np.cos(c[1]),np.sin(c[1]),np.cos(c[2]),np.sin(c[2])
    x=X[:,0]*cy-X[:,1]*sy; d=X[:,0]*sy+X[:,1]*cy; y=X[:,2]*cp-d*sp_; w=X[:,2]*sp_+d*cp; k=c[5]/(1-w/(c[6]*100)); u,v=x*k,y*k
    return np.c_[c[3]+u*cr-v*sr,c[4]-(u*sr+v*cr)],w
def _call(a): return _F(a)
def main(d):
    s_=importlib.util.spec_from_file_location('cast',os.path.join(d,'cast.py')); sp=importlib.util.module_from_spec(s_); s_.loader.exec_module(sp); C=Cast(sp); q=C.P(C.x0)[sp.PRIMS[0][0]]; cen=np.array([0,q['f0'],q['zc']]); part=getattr(sp,'PART','gun')
    S=None
    if os.path.exists(os.path.join(d,'solve.json')): import solve; S=solve.load(d)
    keys=list(sp.MARKS); c0=[];cs=[]; YS={k:abs(S.draw[k][1]/S.draw[k][3]) for k in keys if S is not None and k in S.draw}  # stretched drawing: make its pixels square
    for k,q_ in YS.items(): sp.MARKS[k]={n:((v[0],v[1]*q_) if n.startswith('pt:') else [(a,b*q_) for a,b in v]) for n,v in sp.MARKS[k].items()}
    for k in keys:
        al=np.array([m for n,v in sp.MARKS[k].items() for m in ([v] if n.startswith('pt:') else v)],float)
        if S is not None and (k in S.cams or k in S.draw):   # start from the whole-tank camera
            g=np.array([[a,b,c] for a in(-8,0,8) for b in(0,6) for c in(-8,0,8)],float)+cen; T=np.c_[g[:,0],-g[:,1],g[:,2]]; U=S.project(k,T,part)*[1,YS.get(k,1)]; best=None
            for yw in np.radians([0,-60,60,90,-90,30,-30,180]):
                o=least_squares(lambda c:(view(c,g,cen)[0]-U).ravel(),[yw,0,0,*U.mean(0),5*np.ptp(U)/90,5 if k in S.cams else 90],x_scale=[.1,.1,.1,50,50,2,2],max_nfev=200,bounds=([-9]*3+[-1e5,-1e5,.1,.6],[9]*3+[1e5,1e5,999,100]))
                if best is None or o.cost<best.cost: best=o
            c=best.x; sg=[.06,.06,.04,1.0*c[5],1.0*c[5],.015*c[5],.05*c[6]]  # solved camera: its scale is what gives the casting its true size
        else:   # close-up not in the solve: give CAM={'key':(yaw_deg,pitch_deg)}; yaw + = seen from tank's left, pitch + = from above
            y,p=sp.CAM[k]; w=np.ptp(al[:,0]); c=np.array([np.radians(y),np.radians(p),0,*al.mean(0),w/(q['a']*1.9),2.5]); sg=[.3,.25,.12,w/3,w/3,c[5]*.35,1.2]
        c0.append(c); cs.append(sg)
    c0=np.array(c0); cs=np.array(cs); n=len(C.x0); fr=np.where(C.free)[0]
    def geo(x,h=.6):
        V,F,N,p=C.mesh(x,h); D,rec=C.sdf(p,V[:,0],V[:,1],V[:,2],True,True); L={m:np.where(np.abs(r)<h*.9)[0] for m,r in rec.items() if m[0]!='_'}; return V,N,L,C.rimpts(p),p,F
    def resid(G,c,detail=None,match=None):   # match: also record which surface points each mark was compared with, for jac()
        V,N,L,R,p,F=G; out=[]
        for vi,(k,ci) in enumerate(zip(keys,c)):
            q_,w=view(ci,V,cen); ppi=ci[5]; cam=np.array([np.sin(ci[0])*np.cos(ci[1]),np.cos(ci[0])*np.cos(ci[1]),np.sin(ci[1])]); vis=(N@cam)*np.sign(SG)>.05
            for m,pts in sp.MARKS[k].items():
                if m.startswith('pt:'):
                    b=p[m[3:]]; i=np.argmin(np.hypot(V[:,0]-b['xc'],V[:,2]-b['zc'])-V[:,1]*.15*1.0); r=(view(ci,np.array([[b['xc'],V[i,1],b['zc']]]),cen)[0][0]-np.array(pts,float))/ppi
                    if match is not None: match.append((vi,m,np.array([pts],float),np.array([[b['xc'],V[i,1],b['zc']]]),None))
                else:
                    M=np.array(pts,float)
                    if m=='out':  # true contour: segments where the surface turns away from the camera
                        g=(N@cam)*np.sign(SG); gf=g[F]; A=[];B=[]
                        ii=[(0,1),(1,2),(2,0)]; cr=np.stack([gf[:,i]*gf[:,j]<0 for i,j in ii],1); two=cr.sum(1)==2; fx=F[two]; gx=gf[two]; cx=cr[two]; pq=[]
                        for i,j in ii: t=gx[:,i]/(gx[:,i]-gx[:,j]+1e-12); t=np.clip(t,0,1)[:,None]; pq.append(q_[fx[:,i]]*(1-t)+q_[fx[:,j]]*t)
                        pq=np.stack(pq,1); o1=np.argmax(cx,1); o2=2-np.argmax(cx[:,::-1],1); A=pq[np.arange(len(pq)),o1]; B=pq[np.arange(len(pq)),o2]
                        r=seg(M,A,B)/ppi
                        if match is not None:   # silhouette point = blend of two mesh edges = blend of 4 vertices
                            e1,t1=segat(M,A,B); ed=np.array(ii); a_,b_=F[two][e1],gf[two][e1]; I=[];Wt=[]
                            for o,w0 in((o1,1-t1),(o2,t1)): i0,j0=ed[o[e1]].T; n_=np.arange(len(M)); gi,gj=b_[n_,i0],b_[n_,j0]; t=np.clip(gi/(gi-gj+1e-12),0,1); I+=[a_[n_,i0],a_[n_,j0]]; Wt+=[w0*(1-t),w0*t]
                            match.append((vi,m,M,np.stack(I,1),np.stack(Wt,1)))
                    else:
                        Q=view(ci,R,cen)[0] if m=='rim' else q_[L[m]][vis[L[m]]] if len(L.get(m,[])) else np.zeros((0,2))
                        if len(Q)<2:
                            r=np.full(len(M),2.)
                            if match is not None: match.append((vi,'skip',M,np.zeros((len(M),1),int),np.ones((len(M),1))))   # nothing to compare with yet: constant miss, zero slope
                        elif m=='rim':
                            r=seg(M,Q,np.roll(Q,-1,0))/ppi
                            if match is not None: e1,t1=segat(M,Q,np.roll(Q,-1,0)); match.append((vi,m,M,np.stack([e1,(e1+1)%len(Q)],1),np.stack([1-t1,t1],1)))
                        else:
                            dd,ii=cKDTree(Q).query(M,k=min(4,len(Q))); dd=dd.reshape(len(M),-1); wt=1/(dd+1); ce=(Q[ii.reshape(len(M),-1)]*wt[...,None]).sum(1)/wt.sum(1)[:,None]; r=np.linalg.norm(M-ce,axis=1)/ppi
                            if match is not None: match.append((vi,m,M,L[m][vis[L[m]]][ii.reshape(len(M),-1)],wt/wt.sum(1)[:,None]))
                r=np.clip(np.atleast_1d(r),-3,3)
                if detail is not None: detail.append((k,m,r))
                out.append(r)
        return np.concatenate(out)
    for v in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ.setdefault(v,'1')
    G0=geo(C.x0); SG=1. if (G0[1]*(G0[0]-G0[0].mean(0))).sum()>0 else -1.
    sig=getattr(sp,'SIG',.25); full=lambda G,x,c:np.r_[resid(G,c)/sig,((x-C.x0)/C.sd)[fr],((c-c0)/cs).ravel()]
    def jac(G,x,c,r):
        """Slope of every residual WITHOUT re-meshing. When a parameter changes the signed distance by dD, a surface point moves by the smallest step that keeps D=0
        (and, on a crease or edge, keeps its second condition rec=0 too). Only the few hundred points that marks were matched to are evaluated."""
        V,N,L,R,p,F=G; mt=[]; r0=resid(G,c,match=mt); nx=len(fr); Jr=np.zeros((len(r0),nx+c.size)); use=np.unique(np.concatenate([m[3].ravel() for m in mt if m[4] is not None and m[1] not in('rim','skip')]+[np.zeros(0,int)])).astype(int)
        pt=[m for m in mt if m[4] is None]; P=np.vstack([V[use]]+[m[3] for m in pt]); nu=len(use); e=.02
        ev=lambda p_,Q:C.sdf(p_,Q[:,0],Q[:,1],Q[:,2],True,True)
        D0,K0=ev(p,P); gD=np.zeros((len(P),3)); gK={k:np.zeros((len(P),3)) for k in K0}
        for a in range(3):
            o=np.eye(3)[a]*e; A,KA=ev(p,P+o); B,KB=ev(p,P-o); gD[:,a]=(A-B)/(2*e)
            for k in K0: gK[k][:,a]=(KA[k]-KB[k])/(2*e)
        g2=(gD**2).sum(1)+1e-6; rows=[];q0=0
        for m in mt: n_=2 if m[4] is None else len(m[2]); rows.append(slice(q0,q0+n_)); q0+=n_
        assert q0==len(r0)
        f=lambda ci,Q,m,u:((view(ci,Q,cen)[0]-m)*u).sum(1)/ci[5]
        base=[]; ip=0
        for m in mt:   # matched 3D point, and the image direction its miss is measured along
            vi,nm,M,I,Wt=m; ci=c[vi]
            if Wt is None: base.append((I,np.stack([(view(ci,I+o,cen)[0]-view(ci,I,cen)[0])[0] for o in np.eye(3)*1e-3],1)/1e-3/ci[5],nu+ip,None)); ip+=1; continue
            if nm=='skip': base.append((None,)*4); continue
            S_=R if nm=='rim' else V; X=(S_[I]*Wt[...,None]).sum(1)
            q_=view(ci,S_[I].reshape(-1,3),cen)[0].reshape(*I.shape,2); d=(q_*Wt[...,None]).sum(1)-M; u=d/(np.linalg.norm(d,axis=1)[:,None]+1e-9); base.append((X,u,None if nm=='rim' else np.searchsorted(use,I),np.stack([f(ci,X+o,M,u)-f(ci,X,M,u) for o in np.eye(3)*1e-3],1)/1e-3))
        def two(a,k,dA,dK):   # smallest step that stays on both surfaces: 2x2 solve per point
            aa=(a**2).sum(1)+1e-6; kk=(k**2).sum(1)+1e-6; ak=(a*k).sum(1); det_=aa*kk-ak**2; ok=det_>.05*aa*kk; q=np.where(ok,det_,1); la=np.where(ok,(kk*dA-ak*dK)/q,dA/aa); lb=np.where(ok,(aa*dK-ak*dA)/q,0); return np.clip(-(a*la[:,None]+k*lb[:,None]),-5,5)
        atrim=(np.abs(K0['_pre'])<.5)&(np.abs(K0['_clip'])<.5)
        for j,i in enumerate(fr):
            h=C.sd[i]*.05; x2=x.copy(); x2[i]+=h; p2=C.P(x2); D1,K1=ev(p2,P); dD=(D1-D0)/h; dR=(C.rimpts(p2)-R)/h; mv=-gD*(dD/g2)[:,None]; mv=np.clip(mv,-5,5); cr={}
            for m,(X,u,ix_,sX),sl in zip(mt,base,rows):
                vi,nm,M,I,Wt=m; ci=c[vi]
                if nm=='skip': continue
                if Wt is None:
                    b0,b1=p[nm[3:]],p2[nm[3:]]; dx,dz=(b1['xc']-b0['xc'])/h,(b1['zc']-b0['zc'])/h; gg=gD[ix_]; df=np.clip(-(dD[ix_]+gg[0]*dx+gg[2]*dz)/gg[1],-5,5) if abs(gg[1])>.3 else 0; Jr[sl,j]=u@[dx,df,dz]; continue
                if nm=='rim': dX=(dR[I]*Wt[...,None]).sum(1)
                else:
                    if nm not in cr:
                        if nm=='out': cr[nm]=np.where(atrim[:,None],two(gK['_pre'],gK['_clip'],(K1['_pre']-K0['_pre'])/h,(K1['_clip']-K0['_clip'])/h),mv)
                        else: cr[nm]=two(gD,gK[nm],dD,(K1[nm]-K0[nm])/h)
                    Mv=cr[nm]
                    dX=(Mv[ix_]*Wt[...,None]).sum(1)
                Jr[sl,j]=(sX*dX).sum(1)
        for m,(X,u,_,_),sl in zip(mt,base,rows):
            vi,nm,M,I,Wt=m; ci=c[vi]
            if nm=='skip': continue
            for a in range(7):
                h=cs[vi,a]*.01; c2=ci.copy(); c2[a]+=h
                Jr[sl,nx+7*vi+a]=((view(c2,X,cen)[0]-M)/c2[5]-(view(ci,X,cen)[0]-M)/ci[5])[0]/h if Wt is None else (f(c2,X,M,u)-f(ci,X,M,u))/h
        Jr[np.abs(r0)>=3]=0; J=np.zeros((len(r),nx+c.size)); J[:len(r0)]=Jr/sig; k=len(r0); J[k:k+nx,:nx]=np.diag(1/C.sd[fr]); J[k+nx:,nx:]=np.diag(1/cs.ravel()); return J
    def solve_(x,c,its,h):
        lam=1e-2; G=geo(x,h); r=full(G,x,c); rob=lambda r:2*(np.sqrt(1+r*r/4)-1).sum()*2; cost=rob(r); flat=0
        for it in range(its):
            J=jac(G,x,c,r); w=1/np.sqrt(1+r*r/4); A=J.T@(J*w[:,None]); g=J.T@(r*w); ok=False
            for _ in range(7):
                st=-np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-9),g); x2=x.copy(); x2[fr]+=st[:len(fr)]; c2=c+st[len(fr):].reshape(c.shape); G2=geo(x2,h); r2=full(G2,x2,c2)
                if rob(r2)<cost: ok=True; break
                lam*=8
            if not ok: break
            dc=cost-rob(r2); x,c,G,r,cost=x2,c2,G2,r2,rob(r2); lam=max(lam/3,1e-5); flat=flat+1 if dc<cost*2e-3 else 0
            if flat>1: break
        return x,c,G,cost
    def start(a): x1,c1,its,seed,am,h=a; x1=x1.copy(); x1[fr]+=np.random.default_rng(seed).normal(size=len(fr))*C.sd[fr]*am; x1,c1,_,q=solve_(x1,c1,its,h); return q,x1,c1
    def many(J):   # fork: the children share this process's data, and marks are read-only
        global _F; _F=start
        if not hasattr(os,'fork'): return [start(j) for j in J]
        import multiprocessing as mp
        with mp.get_context('fork').Pool(min(len(J),os.cpu_count() or 1)) as P: return P.map(_call,J,chunksize=1)
    # the fit can settle in a worse spot: 4 quick starts on a coarse surface, then the best one and 3 nudges of it finished on a fine surface (coarse creases cost 1 mm of accuracy on the M3A1)
    FINE=.25; A=sorted(many([(C.x0,c0,40,k,.5*(k>0),.6) for k in range(4)]),key=lambda q:q[0]); B=sorted(many([(A[0][1],A[0][2],20,10+k,.3*(k>0),FINE) for k in range(4)]),key=lambda q:q[0])
    print('starts',*[round(float(a[0]),1) for a in A],'-> finished',*[round(float(a[0]),1) for a in B],'-> nudged',round(float(B[0][0]),1)); best=(B[0][1],B[0][2],geo(B[0][1],FINE),B[0][0])
    x,c,G,_=best; det=[]; resid(G,c,det); by={}
    for k,m,r in det: by.setdefault(m.split(':')[0],[]).append(r); print(f'{k:10s} {m:16s} rms {np.sqrt((r**2).mean()):.2f} in  max {abs(r).max():.2f}'+('   <- check these marks' if abs(r).max()>.8 else ''))
    print('SUMMARY in:',{k:round(float(np.sqrt(np.mean(np.concatenate(v)**2))),2) for k,v in by.items()}); p=C.P(x); print({a:{k:round(float(v),2) for k,v in q.items()} for a,q in p.items()})
    for (a,b),v,o,e in zip(C.names,x,C.x0,C.sd):
        if abs(v-o)>4*e and e>1e-5: print('FAR FROM START',a,b,'start',o,'now',round(float(v),2),'(fix the start value or a bad mark)')
    # The close-up cameras float freely, so they cannot prove size or place. Photos and drawings in solve.json can: find the one size, height and front-to-back shift
    # that puts the casting, seen through the SOLVED cameras, where each fitted view put it.
    sv=[i for i,k in enumerate(keys) if S is not None and (k in S.cams or k in S.draw)]; fix=np.array([0.,0.,0.])
    if sv:
        Q=G[0][::max(1,len(G[0])//150)]; seen=[view(c[i],Q,cen)[0] for i in sv]
        def off(t):
            W=(Q-cen)*np.exp(t[0])+cen+[0,t[1],t[2]]; W=np.c_[W[:,0],-W[:,1],W[:,2]]; r=[]
            for i,u in zip(sv,seen): r.append(((S.project(keys[i],W,part)*[1,YS.get(keys[i],1)]-u).mean(0)/c[i,5]))   # mean miss per view, inches
            return np.array(r)
        sz=lambda t:np.array([np.log(np.ptp(S.project(keys[i],((Q-cen)*np.exp(t[0])+cen+[0,t[1],t[2]])*[1,-1,1],part)*[1,YS.get(keys[i],1)],axis=0).max()/np.ptp(u,axis=0).max()) for i,u in zip(sv,seen)])
        o=least_squares(lambda t:np.r_[(off(t)/.4).ravel(),sz(t)/.02,t[0]/.03,t[1]/1.5,t[2]/1.5],fix,loss='soft_l1'); before=np.abs(off(fix)).mean(); after=np.abs(off(o.x)).mean(); use=len(sv)>1
        side=any(45<abs(np.degrees((c[i,0]+np.pi)%(2*np.pi)-np.pi))<135 for i in sv); t_=o.x*[1,side,1]
        print(f'PLACE against {len(sv)} solved views: scale {np.exp(t_[0]):.3f}, forward {t_[1]:+.2f} in, up {t_[2]:+.2f} in; mean miss {before:.2f} -> {after:.2f} in',('applied to the mesh' if use else 'NOT applied, only one solved view')+('' if side else '; front-to-back NOT corrected, no solved side view'))
        if use: fix=np.clip(t_,[-.06,-2,-1.5],[.06,2,1.5])
    import trimesh
    for sh in(0,.37,.71,.13,.53):   # a surface lying exactly on grid points can tear the mesh: shift the grid and try again
        V,F,N,_=C.mesh(x,getattr(sp,'RES',.2),solid=False,shift=sh)
        V=(V-cen)*np.exp(fix[0])+cen+[0,fix[1],fix[2]]
        t=trimesh.Trimesh(np.c_[V[:,0],-V[:,1],V[:,2]],F,process=True); cc=trimesh.graph.connected_component_labels(t.face_adjacency,len(t.faces)); t.update_faces(cc==np.bincount(cc).argmax()); t.remove_unreferenced_vertices()
        if t.is_watertight: break
    trimesh.smoothing.filter_taubin(t,iterations=6); t.fix_normals()
    if t.volume<0: t.invert()
    print('mesh closed',t.is_watertight,len(t.faces),'tris, size in',np.ptp(t.vertices,axis=0).round(1)); np.savez(os.path.join(d,'cast.npz'),V=t.vertices,F=t.faces)
    yw=[abs(np.degrees((a+np.pi)%(2*np.pi)-np.pi)) for a in c[:,0]]; cr=sum(any(m.startswith('crease') for m in sp.MARKS[k]) for k in keys); ed=sum(any(m.startswith(('edge','low')) for m in sp.MARKS[k]) for k in keys); weak=[]
    if len(keys)<4: weak.append(f'only {len(keys)} views, need 4')
    if not any(60<a<120 for a in yw): weak.append('no side profile (yaw 60-120): DEPTH AND LEAN ARE GUESSED')
    if not any(a<45 for a in yw) or not any(25<a<65 for a in yw): weak.append('need one near-front and one quarter view')
    if cr<2 and ed<2: weak.append('crease or edge marks in under 2 views: RELIEF IS GUESSED')
    for n,t,_ in sp.PRIMS[1:]:   # a shape nobody marked is invented by the start values
        h=sum(any(m.split(':')[-1]==n for m in sp.MARKS[k] if ':' in m) for k in keys)
        if h<2: weak.append(f"'{n}' is marked in {h} views, need 2: ITS SHAPE IS GUESSED")
    if not any(25<a<70 and any(m.startswith(('crease','edge')) for m in sp.MARKS[k]) for k,a in zip(keys,yw)): weak.append('no crease marks in a quarter view (yaw 25-70): how far the relief sticks out is guessed')
    nm=sum(1 if m.startswith('pt:') else len(v) for k in keys for m,v in sp.MARKS[k].items())
    if nm<125: weak.append(f'only {nm} casting marks, need 125 (150+ is better)')
    bad=sorted({m for k,m,r in det if np.sqrt((r**2).mean())>.6})
    if bad: weak.append('lists above 0.6 in rms: '+' '.join(bad))
    print('CAST COVERAGE',weak or 'ok','| view yaws',[round(float(a)) for a in yw])
    json.dump(dict(weak=weak,x=x.tolist(),names=C.names,cams=dict(zip(keys,c.tolist())),cen=cen.tolist()),open(os.path.join(d,'cast.json'),'w'))
    # overlay sheet: crease(red) edge(yellow) rim(magenta) loci over the photos, marks in green
    T=[]; V,N,L,R,p,_=geo(x,.3)
    for k,ci in zip(keys,c):
        if S is None and k not in getattr(sp,'IMAGES',{}): continue
        path=sp.IMAGES.get(k) if hasattr(sp,'IMAGES') and k in getattr(sp,'IMAGES',{}) else (S.sp.IMAGES.get(k) or S.sp.DRAWINGS[k][0]); im=cv2.imread(os.path.join(d,path)); im=cv2.resize(im,None,fx=1,fy=YS.get(k,1)); q_,_=view(ci,V,cen); a0=np.maximum(q_.min(0)-15,0).astype(int); b0=np.minimum(q_.max(0)+15,im.shape[1::-1]).astype(int); z=520/max(b0[0]-a0[0],1); im=cv2.resize(im[a0[1]:b0[1],a0[0]:b0[0]],None,fx=z,fy=z,interpolation=3)
        cam=np.array([np.sin(ci[0])*np.cos(ci[1]),np.cos(ci[0])*np.cos(ci[1]),np.sin(ci[1])]); vis=(N@cam)*SG>.05; to=lambda Q:((Q-a0)*z).astype(int)
        for m,i in L.items():
            for u in to(q_[i[vis[i]]]): cv2.circle(im,tuple(int(e) for e in u),1,(0,0,255) if m.startswith('cr') else (0,255,255),-1)
        cv2.polylines(im,[to(view(ci,R,cen)[0]).astype(np.int32)],True,(255,0,255),1)
        for m,pts in sp.MARKS[k].items():
            for u in ([pts] if m.startswith('pt:') else pts): cv2.circle(im,tuple(int(e) for e in to(np.array(u,float))),4,(0,255,0),1)
        cv2.putText(im,k,(5,20),0,.7,(255,255,255),2); T.append(cv2.copyMakeBorder(im[:480],0,max(0,480-im.shape[0]),0,0,cv2.BORDER_CONSTANT))
    if not T: return
    while len(T)%3: T.append(np.zeros_like(T[0]))
    W=max(t.shape[1] for t in T); T=[cv2.copyMakeBorder(t,0,0,0,W-t.shape[1],cv2.BORDER_CONSTANT) for t in T]; cv2.imwrite(os.path.join(d,'cast_overlay.png'),np.vstack([np.hstack(T[i:i+3]) for i in range(0,len(T),3)]))
if __name__=='__main__': sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); main(sys.argv[1] if len(sys.argv)>1 else '.')
