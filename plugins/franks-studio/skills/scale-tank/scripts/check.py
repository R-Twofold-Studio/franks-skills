"""check.py DIR [--sabotage] : grade DIR/tank.blend + landmarks.json against DIR/spec.py. Nothing here reads the builder's fitted cameras:
each image camera is re-solved from the MODEL's own landmarks, then the miss is measured in inches. HOLDOUT images are the honest score.
PASS limits: held-out landmarks median <=0.75 in and p90 <=2.5 ; outlines median <=0.75 ; every part group rms <=1.5 ; every PUBLISHED row in tolerance ; castings closed ; landmarks on mesh."""
import sys,os,json,numpy as np,cv2; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import solve as S,archive,datetime; from scipy.spatial import cKDTree
def load(d):
    import bpy; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(d+'/tank.blend')); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); M={}
    for o in bpy.context.scene.objects:
        if o.type!='MESH': continue
        e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); W=np.array(o.matrix_world)
        if len(t): M[o.name]=((v.reshape(-1,3)@W[:3,:3].T+W[:3,3])/.0254,t.reshape(-1,3))
        e.to_mesh_clear()
    return M,{k:np.array(v,float) for k,v in json.load(open(d+'/landmarks.json')).items()}
def grade(sp,d,M,L,show=True,marks=False):
    T=('TURRET_',);GU=('SHIELD_','GUN_'); part=lambda n:'gun' if S.base(n) in sp.GUN or n in sp.GUN else 'turret' if S.base(n) in sp.TURRET or n in sp.TURRET else 'hull'; E={};O={};out=[];miss=set(); cams={}
    for k,mk in sp.MARKS.items():
        ks=[n for n in mk if n in L]; miss|={n for n in mk if n not in L}; U=np.array([[np.nan if c is None else c for c in mk[n]] for n in ks],float); W=np.array([L[n] for n in ks]); hold=k in sp.HOLDOUT
        if k in sp.DRAWINGS:
            a,b=S.AX[sp.DRAWINGS[k][1]]; c=[]
            for i,q in((0,a),(1,b)): g=~np.isnan(U[:,i]); s_,c_=np.polyfit(W[g][:,q],U[g,i],1); r=U[g,i]-s_*W[g][:,q]-c_; g2=np.where(g)[0][np.abs(r)<=np.percentile(np.abs(r),75)+1e-9]; s_,c_=np.polyfit(W[g2][:,q],U[g2,i],1); c+=[c_,s_]
            e=np.linalg.norm(np.nan_to_num((S.ortho(c,sp.DRAWINGS[k][1],W)-U)/[c[1],c[3]]),axis=1)
        else:
            if len(ks)<7: out.append(f'{k}: only {len(ks)} usable marks, skipped'); continue
            sz=tuple(int(v) for v in cv2.imread(os.path.join(d,sp.IMAGES[k])).shape[1::-1]); pa=[part(n) for n in ks]
            try: c=S.fit_cam(W,pa,U,sz,sp.PIVOT,max(1.2,sz[0]/400))
            except SystemExit: out.append(f'{k}: camera failed'); continue
            cams[k]=c; V=np.vstack([S.pose(w[None],p,c[10],c[11],sp.PIVOT) for w,p in zip(W,pa)]); p,sc=S.persp(c,sz,V); e=np.linalg.norm(np.nan_to_num((p-U)/sc[:,None]),axis=1)
            for pr,pts in sp.OUTLINES.get(k,{}).items():
                ms=[v for n,v in M.items() if n.startswith(pr)]; z=max(1,int(np.ceil(1600/sz[0]))); im=np.zeros((sz[1]*z+400,sz[0]*z+400),np.uint8); pp='gun' if pr in GU else 'turret' if pr in T else 'hull'; ss=[]
                for v,t in ms:
                    uv,s1=S.persp(c,sz,S.pose(v,pp,c[10],c[11],sp.PIVOT)); ss.append(np.median(s1))
                    for tri in np.round(np.clip((uv*z+200)*16,-3e5,3e5)).astype(np.int32)[t]: cv2.fillConvexPoly(im,tri,255,shift=4)
                cs,_=cv2.findContours(im,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
                if cs: O[(k,pr)]=(hold,cKDTree((np.vstack(cs).reshape(-1,2)-200)/z).query(np.array(pts,float))[0]/np.median(ss))
        for n,x in zip(ks,e): E[(k,n)]=(hold,float(x))
        out.append(f"{k}{' HOLDOUT' if hold else ''}: median {np.median(e):.2f} in | worst "+' '.join(f'{n}:{x:.1f}' for n,x in sorted(zip(ks,e),key=lambda q:-q[1])[:4]))
    for (k,pr),(h,e) in O.items(): out.append(f"{k}{' HOLDOUT' if h else ''} outline {pr}: median {np.median(e):.2f} max {e.max():.2f} in at {tuple(sp.OUTLINES[k][pr][int(np.argmax(e))])}")
    def bb(*p):
        v=[m[0] for n,m in M.items() if n.startswith(p)]; v=np.vstack(v) if v else np.zeros((1,3)); return v.min(0),v.max(0)
    env={**S.ns_of(list(L),list(L.values())),'dx':lambda *p:np.ptp(bb(*p),axis=0)[0],'dy':lambda *p:np.ptp(bb(*p),axis=0)[1],'dz':lambda *p:np.ptp(bb(*p),axis=0)[2],'lo':lambda a,*p:bb(*p)[0]['xyz'.index(a)],'hi':lambda a,*p:bb(*p)[1]['xyz'.index(a)],'angle':lambda a,b:np.degrees(np.arctan2(abs(a.y-b.y),abs(a.z-b.z))),
      'contact':lambda *p,pitch=0:(lambda v:np.ptp(v[v[:,2]<v[:,2].min()+.6][:,1]))(np.vstack([m[0] for n,m in M.items() if n.startswith(p)]))-pitch}
    pub=[]
    for name,ex,t,tol in sp.PUBLISHED:
        try: v=float(eval(ex,{'__builtins__':{}},env))
        except Exception as q: v=float('nan'); out.append(f'PUBLISHED {name}: {q}')
        pub.append((name,v,t,abs(v-t)<=tol))
    CAST=getattr(sp,'CASTINGS',['SHIELD_main']); import trimesh; cast=[(n,trimesh.Trimesh(*M[n]).is_watertight) for n in M if n in getattr(sp,'CASTINGS',['SHIELD_main'])]
    f=trimesh.util.concatenate([trimesh.Trimesh(v,t,process=False) for v,t in M.values()]); tb=f.triangles; lo_,hi_=tb.min(1)-.5,tb.max(1)+.5
    def near(p_): i=np.nonzero(((p_>=lo_)&(p_<=hi_)).all(1))[0]; return len(i)>0 and np.linalg.norm(trimesh.triangles.closest_point(tb[i],np.repeat(p_[None],len(i),0))-p_,axis=1).min()<=.5   # only triangles whose box is within 0.5 in can matter
    off=[(n,round(float(trimesh.proximity.closest_point(f,p_[None])[1][0]),1)) for n,p_ in L.items() if not near(p_)]
    st=lambda h:np.array([x for a,x in E.values() if a==h] or [9.]); so=lambda h:np.concatenate([e for a,e in O.values() if a==h] or [np.array([9.])]); H=any(a for a,_ in E.values()); e,o=st(H),so(H and any(a for a,_ in O.values()))
    RG=('wheel','sprocket','idler','roller','w1','w2','w3','w4','w5','w6','w7','spr','idl','r1','r2','r3','r4','r5'); gr=lambda n:'running gear' if S.base(n).startswith(RG) else part(n); GM={}   # one bad assembly must not hide in the overall median
    for (k_,n),(h,x) in E.items():
        if h==H: GM.setdefault(gr(n),[]).append(x)
    GM={g:(float(np.sqrt(np.mean(np.square(np.minimum(v,8))))),len(v)) for g,v in GM.items()}; worst=max([v for v,_ in GM.values()] or [9.])
    c=lambda x,g,b:float(np.clip((b-x)/(b-g),0,1)); tot=15*c(np.median(e),.5,4)+10*c(np.percentile(e,90),1.5,6)+20*c(worst,.8,3.5)+20*c(np.median(o),.4,3)+25*np.mean([p[3] for p in pub] or [0])+5*(all(x for _,x in cast) and len(cast)>0)+5*(not off)
    why=[]   # reasons the score cannot be trusted, whatever the numbers say
    if H:
        for g,n in(('hull',5),('turret',4),('running gear',4),('gun',1)):
            if GM.get(g,(0,0))[1]<n: why.append(f'held-out photos have only {GM.get(g,(0,0))[1]} {g} marks, need {n}')
        if len(sp.HOLDOUT)<2: why.append('need 2 held-out photos')
        if not any(h for h,_ in O.values()): why.append('no OUTLINES on a held-out photo')
        if CAST and not any(h and pr in GU for (k_,pr),(h,_) in O.items()): why.append('no casting outline on a held-out photo')
    else: why.append('no held-out photos')
    lk=d+'/holdout.lock'
    if os.path.exists(lk) and json.load(open(lk))!=sorted(sp.HOLDOUT): why.append('HOLDOUT was changed after the first solve')
    if os.path.exists(d+'/solve.json'):
        J=json.load(open(d+'/solve.json')); why+=[f'no fit view from: {x}' for x in J.get('gap',[])]; lo=[n for n in J.get('loose',[]) if n in {S.base(q) for q in L}]
        if lo:
            m_='landmarks nobody measured (over 1.5 in uncertain): '+' '.join(lo)
            if len(lo)>.08*len({S.base(q) for q in L}): why.append(m_)   # a few are allowed, but named
            elif show: print('GUESSED (report these):',m_)
    if CAST and os.path.exists(d+'/cast.json'): why+=['casting: '+x for x in json.load(open(d+'/cast.json')).get('weak',['run castfit.py again'])]
    R=dict(holdout=H,median=np.median(e),p90=np.percentile(e,90),worst_group=worst,outline=np.median(o),published=f'{sum(p[3] for p in pub)}/{len(pub)}',score=round(tot,1)); ok=H and R['median']<=.75 and R['p90']<=2.5 and R['outline']<=.75 and worst<=1.5 and not why and all(p[3] for p in pub) and all(x for _,x in cast) and not off
    if show:
        json.dump({'pass':bool(ok),'made':str(datetime.date.today()),'skill':archive.fingerprint(),'result':{k:round(float(v),2) if isinstance(v,float) else v for k,v in R.items()},'untrusted':why},open(d+'/result.json','w'))   # archive.py reads this
        print('\n'.join(out)); [print('PUBLISHED',('ok  ' if p[3] else 'FAIL'),p[0],round(p[1],2),'target',p[2]) for p in pub]; print('castings closed',cast or 'NONE NAMED'); print('landmarks off mesh',off or 'none')
        print('rms by part, in:',{g:(round(v,2),f'{n} marks') for g,(v,n) in GM.items()})
        if miss: print('marks with no landmark in the model:',sorted(miss))
        for q_ in getattr(sp,'DROPPED',[]): print('DROPPED held-out mark (report this):',*q_)
        print('NOTE: no HOLDOUT images, this is a self-graded score' if not H else ''); print({k:round(v,2) if isinstance(v,float) else v for k,v in R.items()},'PASS' if ok else 'NOT PASSED'); [print('  cannot be trusted:',w_) for w_ in why]
    return (R,cams,E) if marks else (R,cams)
_J=None
def _sab(i): sp,d,M,L,mod,T=_J; nm,f,pre,sets=T[i]; m,l=mod(f,pre,sets); return nm,grade(sp,d,m,l,False)[0]['score']
def sabotage(sp,d,M,L,b):  # the grader must notice known damage, else its score means nothing
    global _J; tp=('TURRET_',); gp=('SHIELD_','GUN_')
    def mod(f,pre,sets): return {n:((f(v) if n.startswith(pre) else v),t) for n,(v,t) in M.items()},{n:(f(p[None])[0] if (n in sets or S.base(n) in sets) else p) for n,p in L.items()}
    allt=list(sp.TURRET)+list(sp.GUN); run=[n for n in L if n.startswith(('wheel','sprocket','idler','roller'))]
    T=(('turret 8% too wide',lambda v:v*[1.08,1,1],tp,sp.TURRET),('turret+gun 2.5 in too far back',lambda v:v+[0,2.5,0],tp+gp,allt),('gun+shield 2.5 in too high',lambda v:v+[0,0,2.5],gp,sp.GUN),('running gear 3 in too far forward',lambda v:v+[0,-3,0],('WHEEL','SPROCKET','IDLER','ROLLER','BOGIE','TRACK'),run),('whole tank 6% too small',lambda v:v*.94,'',list(L)),('hull stretched 6% in length',lambda v:v*[1,1.06,1],'',list(L))); _J=(sp,d,M,L,mod,T)
    if hasattr(os,'fork'):
        import multiprocessing as mp   # fork: workers share the loaded model
        with mp.get_context('fork').Pool(os.cpu_count()) as P: o=P.map(_sab,range(len(T)),chunksize=1)
    else: o=[_sab(i) for i in range(len(T))]
    for nm,x in o: print(f"{nm:36s} score {b} -> {x}  {'caught' if x<b-1.5 else 'MISSED: add marks/published rows that see this'}")
if __name__=='__main__':
    d=sys.argv[1]; sp=S.read_spec(d); M,L=load(d); R,c=grade(sp,d,M,L); json.dump({k:v.tolist() for k,v in c.items()},open(d+'/check_cams.json','w'))
    if '--sabotage' in sys.argv: sabotage(sp,d,M,L,R['score'])
