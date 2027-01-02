"""solve.py DIR : joint camera solve. Reads DIR/spec.py, writes DIR/solve.json, prints residuals in INCHES.
Every photo and drawing is a camera; every named point is one 3D point; published sizes are priors. HOLDOUT images are never used in the fit,
only measured afterwards, so their residual is an honest accuracy number. Import: S=solve.load(DIR); S.P['w1'] ; S.project(img,V,part) ; S.ray(img,px,plane_pt,normal)"""
import sys,os,json,importlib.util,types,numpy as np,cv2; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scipy.optimize import least_squares
def read_spec(d):
    s=importlib.util.spec_from_file_location('spec',os.path.join(d,'spec.py')); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
    for k,v in dict(DRAWINGS={},HOLDOUT=[],TURRET=[],GUN=[],PRIORS=[],PIVOT=(-25,76),SIGMA={},CENTER={},OUTLINES={},PUBLISHED=[],VOTES=[],VOTE_SIGMA=.7).items():
        if not hasattr(m,k): setattr(m,k,v)
    FULL.clear(); FULL.update(m.CENTER)
    return m
FULL=set()   # CENTER names are one-off points even if they end in _L/_R (ports that are not mirrored)
def base(n): return n if n in FULL else n[:-2] if n[-2:] in('_L','_R') else n
def pose(V,part,yaw,el,piv):  # part: 'hull' | 'turret' | 'gun'; +el lifts muzzle (-Y), yaw about Z
    V=np.array(V,float)
    if part=='gun': c,s=np.cos(el),np.sin(el); y,z=V[:,1]-piv[0],V[:,2]-piv[1]; V=np.c_[V[:,0],y*c+z*s+piv[0],-y*s+z*c+piv[1]]
    if part in('gun','turret'): c,s=np.cos(yaw),np.sin(yaw); V=np.c_[V[:,0]*c-V[:,1]*s,V[:,0]*s+V[:,1]*c,V[:,2]]
    return V
def persp(c,sz,V):  # c = rvec3 t3 logf ppx ppy k1 yaw el
    q=V@cv2.Rodrigues(c[:3])[0].T+c[3:6]; z=np.maximum(q[:,2],1); f=np.exp(c[6])*sz[0]; a,b=q[:,0]/z,q[:,1]/z; d=1+c[9]*(a*a+b*b)
    return np.c_[f*a*d+sz[0]*(.5+c[7]),f*b*d+sz[1]/2+sz[0]*c[8]],f/z
AX=dict(side=(1,2),right=(1,2),front=(0,2),rear=(0,2),top=(1,0))
def ortho(c,view,V): a,b=AX[view]; return np.c_[c[0]+c[1]*V[:,a],c[2]+c[3]*V[:,b]]
class Solve:
    def __init__(s,d,J): s.sp=read_spec(d); s.J=J; s.P={k:np.array(v) for k,v in J['points'].items()}; s.sd=J['sd']; s.cams={k:np.array(v) for k,v in J['cams'].items()}; s.size=J['size']; s.draw=J['draw']; s.d=d
    def pt(s,n): p=s.P[base(n)].copy(); p[0]*=-1 if n.endswith('_R') and base(n)!=n else 1; return p
    def part(s,n): return 'gun' if base(n) in s.sp.GUN else 'turret' if base(n) in s.sp.TURRET else 'hull'
    def project(s,k,V,part='hull',scale=False):
        V=np.atleast_2d(np.array(V,float))
        if k in s.draw: c=s.draw[k]; r=ortho(c,s.sp.DRAWINGS[k][1],V),np.full(len(V),(abs(c[1])+abs(c[3]))/2)
        else: c=s.cams[k]; r=persp(c,s.size[k],pose(V,part,c[10],c[11],s.sp.PIVOT))
        return r if scale else r[0]
    def ray(s,k,px,p0,n):  # pixel -> 3D on a known plane (point p0, normal n), hull frame
        c=s.cams[k]; w,h=s.size[k]; f=np.exp(c[6])*w; a0,b0=(px[0]-w*(.5+c[7]))/f,(px[1]-h/2-w*c[8])/f; a,b=a0,b0
        for _ in range(6): d=1+c[9]*(a*a+b*b); a,b=a0/d,b0/d
        R=cv2.Rodrigues(c[:3])[0]; o=-R.T@c[3:6]; d=R.T@np.array([a,b,1]); return o+d*((np.array(p0,float)-o)@np.array(n,float))/(d@np.array(n,float))
def load(d): return Solve(d,json.load(open(os.path.join(d,'solve.json'))))
class NS: pass
def ns_of(names,X):
    e={'tan':lambda a:np.tan(np.radians(a)),'hyp':np.hypot,'abs':abs}
    for n,p in zip(names,X): o=NS(); o.x,o.y,o.z=p; e[n]=o
    return e
def init_cam(W,U,sz):
    best=None
    for f in(.8,1.1,1.5,2.2,3.2,5):
        K=np.array([[f*sz[0],0,sz[0]/2],[0,f*sz[0],sz[1]/2],[0,0,1]],float)
        for fl in(cv2.SOLVEPNP_EPNP,cv2.SOLVEPNP_SQPNP):
            try: ok,r,t=cv2.solvePnP(W,U,K,None,flags=fl); ok,r,t=cv2.solvePnP(W,U,K,None,r,t,True)
            except cv2.error: continue
            if not ok or t[2]<0: continue
            c=np.r_[r.ravel(),t.ravel(),np.log(f),0,0,0,0,0]; e=np.median(np.linalg.norm(persp(c,sz,W)[0]-U,axis=1))
            if best is None or e<best[0]: best=(e,c)
    if best is None: raise SystemExit('camera init failed: need 6+ marks that are not all on one plane')
    return best[1]
CS=np.array([.06,.06,.1,2.5,3.5])  # sigma: ppx ppy k1, yaw deg, elevation deg
def cam_prior(c): return np.r_[c[7:9]/.05,c[9]/.06,np.degrees(c[10])/CS[3],np.degrees(c[11])/CS[4],(c[6]-.4)/.8]
def steps(x): h=1.4901161193847656e-08*np.where(x>=0,1.,-1.)*np.maximum(1,np.abs(x)); return (x+h)-x
def grouped_jac(f,x0):
    """Forward-difference Jacobian that nudges many unknowns per call: unknowns that never touch the same residual share a call. Same numbers as scipy's '2-point'."""
    rng=np.random.default_rng(0); x=x0+rng.normal(size=len(x0))*1e-3*np.maximum(1,np.abs(x0)); b=f(x); P=np.zeros((len(b),len(x)),bool)   # who touches what: found once, at a random point so nothing is zero by luck
    for j in range(len(x)): y=x.copy(); y[j]+=1e-3*max(1,abs(x[j])); P[:,j]=f(y)!=b
    G=[]   # greedy: each group holds columns with no shared row
    for j in np.argsort(-P.sum(0)):
        for g in G:
            if not (g[0]&P[:,j]).any(): g[0]|=P[:,j]; g[1].append(j); break
        else: G.append([P[:,j].copy(),[j]])
    G=[np.array(g[1]) for g in G]
    def jac(x):
        b=f(x); h=steps(x); J=np.zeros(P.shape)
        for g in G: y=x.copy(); y[g]+=h[g]; d=f(y)-b; i,j=np.nonzero(P[:,g]); J[i,g[j]]=d[i]/h[g[j]]
        return J
    return jac
def fit_cam(W0,parts,U,sz,piv,sig=2.):
    W0=np.array(W0,float); ok=~np.isnan(U).any(1); c0=init_cam(W0[ok],U[ok],sz); parts=np.array(parts); ms=[(p,parts==p) for p in('turret','gun') if (parts==p).any()]
    def r(c):
        V=W0.copy()
        for p,m in ms: V[m]=pose(W0[m],p,c[10],c[11],piv)
        return np.r_[np.nan_to_num((persp(c,sz,V)[0]-U)/sig).ravel(),cam_prior(c)]
    return least_squares(r,c0,x_scale='jac',loss='soft_l1',max_nfev=200).x
def suspects(d,sp,sus,once,X,ix,cams,size,part,A,fit):
    """suspects.png: every doubtful mark enlarged. GREEN = your mark, RED = where the other photos say it is. Points marked once: RED = where to look for them in another photo."""
    from grid import grid; from PIL import Image,ImageDraw; T=[]
    def tile(k,txt,c,z,pts):
        h=min(max(14*z,25),400); im=grid(os.path.join(d,sp.IMAGES[k] if k in sp.IMAGES else sp.DRAWINGS[k][0]),None,tuple(int(v) for v in(c[0]-h,c[1]-h,c[0]+h,c[1]+h)),400,pts); t=Image.new('RGB',(404,404)); t.paste(im.crop((0,0,400,400)),(0,0)); ImageDraw.Draw(t).text((4,386),txt,fill=(0,255,255),stroke_width=2,stroke_fill=(0,0,0)); T.append(t)
    for x,k,n,u,p,z in sorted(sus,key=lambda q:-q[0])[:12]:
        u=np.where(np.isnan(u),p,u); tile(k,f'{k} {n} {x:.1f} in off',(u+p)/2,z,[(*u,(0,255,0,255)),(*p,(255,0,0,255))])
    for n,k0 in once[:8]:
        best=[]
        for k in fit:
            if k==k0: continue
            for s_ in((1,-1) if n in sp.POINTS else (1,)):
                w=X[ix[n]]*[s_,1,1]; g=np.degrees(np.arctan2(w[0],-w[1]))-A[k][0]
                if np.hypot(w[0],w[1])>12 and abs((g+180)%360-180)>75: continue   # it faces away from this camera
                c=cams[k]; p,z=persp(c,size[k],pose(w[None],part(n),c[10],c[11],sp.PIVOT)); p=p[0]
                if (p>10).all() and (p<np.array(size[k])-10).all(): best.append((z[0],k,n+('' if n not in sp.POINTS else '_L' if s_>0 else '_R'),p))
        for z,k,m,p in sorted(best,key=lambda q:-q[0])[:2]: tile(k,f'{k} {m}: add mark if visible',p,z,[(*p,(255,0,0,255))])
    f=os.path.join(d,'suspects.png')
    if not T:
        if os.path.exists(f): os.remove(f)
        return
    W=Image.new('RGB',(404*min(4,len(T)),404*-(-len(T)//4))); [W.paste(t,(i%4*404,i//4*404)) for i,t in enumerate(T)]; W.save(f); print('LOOK AT: suspects.png,',len(T),'tiles (green = your mark, red = predicted)')
def main(d):
    sp=read_spec(d)
    P0={**sp.POINTS,**sp.CENTER}; names=list(P0); ix={n:i for i,n in enumerate(names)}; X0=np.array([P0[n] for n in names],float); N=len(names)
    img=[k for k in sp.IMAGES]; size={k:tuple(int(v) for v in cv2.imread(os.path.join(d,p)).shape[1::-1]) for k,p in sp.IMAGES.items()}
    part=lambda n:'gun' if base(n) in sp.GUN else 'turret' if base(n) in sp.TURRET else 'hull'
    def M(k):
        o=sp.MARKS[k]; bad=[n for n in o if base(n) not in ix]
        if bad: raise SystemExit(f'{k}: marks without a POINTS/CENTER entry: {bad}')
        return list(o),np.array([[np.nan if c is None else c for c in v] for v in o.values()],float)
    mk={k:M(k) for k in list(img)+list(sp.DRAWINGS)}; fit=[k for k in img if k not in sp.HOLDOUT]; dr=[k for k in sp.DRAWINGS if k not in sp.HOLDOUT]
    sg={k:np.array([-1. if n.endswith('_R') and base(n)!=n else 1. for n in mk[k][0]]) for k in mk}; id_={k:np.array([ix[base(n)] for n in mk[k][0]]) for k in mk}; pa={k:np.array([part(n) for n in mk[k][0]]) for k in mk}
    def W(X,k): w=X[id_[k]].copy(); w[:,0]*=sg[k]; return w
    def posed(w,k,c):
        for p in('turret','gun'):
            m=pa[k]==p
            if m.any(): w[m]=pose(w[m],p,c[10],c[11],sp.PIVOT)
        return w
    def initd(k):
        a,b=AX[sp.DRAWINGS[k][1]]; w=W(X0,k); u=mk[k][1]; o=[]
        for i,q in((0,a),(1,b)): m=~np.isnan(u[:,i]); s_,c_=np.polyfit(w[m][:,q],u[m,i],1); o+=[c_,s_]
        return o
    cc0=np.array([init_cam(W(X0,k)[(g:=~np.isnan(mk[k][1]).any(1))],mk[k][1][g],size[k]) for k in fit]); dd0=np.array([initd(k) for k in dr]).reshape(-1,4)
    pri=[(compile(e,e,'eval'),t,s_) for e,t,s_ in sp.PRIORS]
    # VOTES: finished 3D points from other independent solves. A point votes only if 2+ solves have it and agree within 1.5 in,
    # so a name that means something else to another marker cannot bend the model.
    pool={}
    for f in sp.VOTES:
        q_=json.load(open(os.path.join(d,f)))   # another solve.json, or a plain {name:[x,y,z]} file
        for n,p_ in q_.get('points',q_).items():
            m_=n if n in ix else base(n) if n.endswith('_L') and base(n) in ix else None
            if p_ is not None and m_: pool.setdefault(m_,[]).append(p_)
    ok_={n:np.mean(v,0) for n,v in pool.items() if len(v)>1 and np.ptp(v,axis=0).max()<=1.5}
    vi=np.array([ix[n] for n in ok_],int); vp=np.array(list(ok_.values()),float).reshape(-1,3)
    if sp.VOTES: print('VOTES used for',len(ok_),'points; ignored (one solve only, or they disagree):',' '.join(n for n in pool if n not in ok_) or 'none')
    def un(x): return x[:3*N].reshape(N,3),x[3*N:3*N+12*len(fit)].reshape(-1,12),x[3*N+12*len(fit):].reshape(-1,4)
    def res(x):
        X,cc,dd=un(x); r=[]
        for k,c in zip(fit,cc): r.append(np.nan_to_num(persp(c,size[k],posed(W(X,k),k,c))[0]-mk[k][1])/(sp.SIGMA.get(k,max(1.2,size[k][0]/400))))
        for k,c in zip(dr,dd): r.append(np.nan_to_num(ortho(c,sp.DRAWINGS[k][1],W(X,k))-mk[k][1])/sp.SIGMA.get(k,1.5))
        e=np.vstack(r); m=np.linalg.norm(e,axis=1,keepdims=True)+1e-9; e=e/m*np.sqrt(4*(np.sqrt(1+m*m/2)-1))
        env=ns_of(names,X); q=[(eval(c,{'__builtins__':{}},env)-t)/s_ for c,t,s_ in pri]
        cen=[X[ix[n]][0]/.15 for n in names if n in sp.CENTER and sp.CENTER[n][0]==0]
        return np.concatenate([e.ravel(),q,((X[vi]-vp)/sp.VOTE_SIGMA).ravel(),cen,((X-X0)/25).ravel()]+[cam_prior(c) for c in cc])
    x0=np.r_[X0.ravel(),cc0.ravel(),dd0.ravel()]; s=least_squares(res,x0,jac=grouped_jac(res,x0),x_scale='jac',max_nfev=200); X,cc,dd=un(s.x)
    sd=np.sqrt(np.maximum(np.diag(np.linalg.pinv(s.jac.T@s.jac)),0))[:3*N].reshape(N,3); cams={k:c for k,c in zip(fit,cc)}; draw={k:c for k,c in zip(dr,dd)}
    for k in sp.HOLDOUT: cams[k]=fit_cam(W(X,k),pa[k],mk[k][1],size[k],sp.PIVOT,max(1.2,size[k][0]/400))
    def az(k): e=-cv2.Rodrigues(cams[k][:3])[0].T@cams[k][3:6]; return np.degrees(np.arctan2(e[0],-e[1])),np.degrees(np.arctan2(e[2]-45,np.hypot(e[0],e[1])))
    A={k:az(k) for k in cams}; print('VIEWS (0 = front, +90 = tank left, 180 = rear / height angle):',' '.join(f"{k}{'*' if k in sp.HOLDOUT else ''}:{a:.0f}/{b:.0f}" for k,(a,b) in A.items()),'(* held out)')
    need=dict(front=(0,28),quarter=(28,65),side=(65,118),rear=(118,181)); fitaz=[abs(A[k][0]) for k in fit]+[90 for k in dr if sp.DRAWINGS[k][1] in('side','right')]; gap=[n for n,(a,b) in need.items() if not any(a<=q<b for q in fitaz)]
    if gap: print('COVERAGE GAP: no fit view from:',', '.join(gap),'-> depth or width there is not measured. Add a photo.')
    for k in cams:
        nm=int((~np.isnan(mk[k][1]).any(1)).sum()); f_=np.exp(cams[k][6])
        if nm<8 or f_>6: print(f'WEAK CAMERA {k}: {nm} full marks, focal {f_:.1f} -> add marks spread in depth, or drop it')
    rows=[]; sus=[]
    if gap and sp.HOLDOUT: print('HOLDOUT results hidden and list not locked: first give the fit set the missing view (swap a held-out photo back now if it is the only one)')
    for k in list(img)+dr:
        if gap and k in sp.HOLDOUT: continue
        w=W(X,k); u=mk[k][1]
        if k in draw: p,sc=ortho(draw[k],sp.DRAWINGS[k][1],w),np.array([draw[k][1],draw[k][3]]); e=np.abs(np.nan_to_num((p-u)/sc)); inf='px/in %.3f x %.3f'%(abs(sc[0]),abs(sc[1]))
        else: p,q=persp(cams[k],size[k],posed(w.copy(),k,cams[k])); e=np.nan_to_num(np.abs(p-u)/q[:,None]); inf='f=%.2f yaw=%.1f el=%.1f'%(np.exp(cams[k][6]),*np.degrees(cams[k][10:12]))
        e=np.linalg.norm(e,axis=1); hold=' HOLDOUT' if k in sp.HOLDOUT else ''; rows.append((hold!='',np.median(e)))
        if not hold: sus+=[(x,k,n,u[i],p[i],abs(sc).mean() if k in draw else q[i]) for i,(n,x) in enumerate(zip(mk[k][0],e)) if x>1.]
        print(f'{k}{hold}: median {np.median(e):.2f} in, rms {np.sqrt((e**2).mean()):.2f} | {inf} | over 1.2 in:',' '.join(f'{n}:{x:.1f}' for n,x in zip(mk[k][0],e) if x>1.2) or 'none')
    for n,p,q in zip(names,X,sd): print(f'{n:12s} {p[0]:7.2f} {p[1]:7.2f} {p[2]:7.2f}  +-{q.max():.1f}')
    loose=[n for n,q in zip(names,sd) if q.max()>1.5]
    if loose: print('LOOSE POINTS (over 1.5 in uncertain, treat as guesses; letters = axes):',' '.join(f"{n}[{''.join(c for c,v in zip('xyz',sd[ix[n]]) if v>1.5)}]" for n in loose))
    seen={n:[k for k in fit+dr if n in id_[k]] for n in range(N)}; once=[n for n in seen if len(seen[n])==1]
    if once: print('SEEN IN ONE PHOTO ONLY (nothing can catch a slip there):',' '.join(names[n] for n in once))
    suspects(d,sp,sus,[(names[n],seen[n][0]) for n in once],X,ix,cams,size,part,A,fit)
    lk=os.path.join(d,'holdout.lock')
    if gap and not os.path.exists(lk): pass
    elif not os.path.exists(lk): json.dump(sorted(sp.HOLDOUT),open(lk,'w'))
    elif json.load(open(lk))!=sorted(sp.HOLDOUT): print('HOLDOUT CHANGED since the first solve',json.load(open(lk)),'->',sorted(sp.HOLDOUT),': check.py will not give a PASS')
    env=ns_of(names,X)
    for (c,t,s_),(e,_,_) in zip(pri,sp.PRIORS):
        v=eval(c,{'__builtins__':{}},env)
        if abs(v-t)>1.5*s_: print('PRIOR PULLED',e,'target',t,'got',round(float(v),2))
    json.dump(dict(points=dict(zip(names,X.tolist())),sd=dict(zip(names,sd.max(1).tolist())),cams={k:c.tolist() for k,c in cams.items()},draw={k:c.tolist() for k,c in draw.items()},size=size,az=A,gap=gap,loose=loose),open(os.path.join(d,'solve.json'),'w'))
if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else '.')
