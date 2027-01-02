"""overlay.py DIR key1,key2 [width] [x0,y0,x1,y1] : model edges (red) + marks (green dot, blue line to the model's landmark) over each image, hidden lines removed. Writes DIR/ov_KEY.png"""
import sys,os,json,numpy as np,cv2; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import solve as S,check as C
def draw(d,k,sp,M,L,SV,W=1100,crop=None):
    ck=json.load(open(d+'/check_cams.json')) if os.path.exists(d+'/check_cams.json') else {}
    im=cv2.imread(os.path.join(d,sp.IMAGES[k] if k in sp.IMAGES else sp.DRAWINGS[k][0])); x0,y0,x1,y1=crop or (0,0,im.shape[1],im.shape[0]); z=W/(x1-x0); im=cv2.resize(im[y0:y1,x0:x1],None,fx=z,fy=z,interpolation=3); cam=np.array(ck[k]) if k in ck else SV.cams.get(k); g=np.zeros_like(im); A=[];Z=[];I=[]
    for n,(v,t) in M.items():
        if 'rivet' in n or 'antenna' in n: continue
        pt='gun' if n.startswith(('SHIELD_','GUN_')) else 'turret' if n.startswith('TURRET_') else 'hull'
        if cam is None: p=S.ortho(SV.draw[k],sp.DRAWINGS[k][1],v); w={'side':-v[:,0],'right':v[:,0],'front':v[:,1],'rear':-v[:,1],'top':-v[:,2]}[sp.DRAWINGS[k][1]]; q=np.c_[v[:,1],v[:,2],w]
        else: q=S.pose(v,pt,cam[10],cam[11],sp.PIVOT)@cv2.Rodrigues(cam[:3])[0].T+cam[3:6]; p=S.persp(cam,SV.size[k],S.pose(v,pt,cam[10],cam[11],sp.PIVOT))[0]; w=q[:,2]
        nn=np.cross(q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]]); l=np.linalg.norm(nn,axis=1)+1e-9; nn=np.abs(nn/l[:,None]); A.append((p[t]-[x0,y0])*z); Z.append(w[t].mean(1)); I.append(60+nn*190)
    A=np.clip(np.concatenate(A),-4000,8000);Z=np.concatenate(Z);I=np.concatenate(I)
    for i in np.argsort(-Z): cv2.fillConvexPoly(g,(A[i]*8).astype(np.int32),I[i].tolist(),shift=3)
    im[cv2.Canny(g,40,90)>0]=(0,0,255)
    for n,u in sp.MARKS.get(k,{}).items():
        if None in u or n not in L: continue
        b=S.base(n); pt='gun' if b in sp.GUN else 'turret' if b in sp.TURRET else 'hull'; m=(S.ortho(SV.draw[k],sp.DRAWINGS[k][1],L[n][None]) if cam is None else S.persp(cam,SV.size[k],S.pose(L[n][None],pt,cam[10],cam[11],sp.PIVOT))[0])[0]; f=lambda a:tuple(int(c) for c in (np.array(a)-[x0,y0])*z); cv2.line(im,f(u),f(m),(255,80,0),2); cv2.circle(im,f(u),3,(0,255,0),-1)
    cv2.imwrite(f'{d}/ov_{k}.png',im); print(f'{d}/ov_{k}.png',im.shape[1],'x',im.shape[0])
if __name__=='__main__':
    d=sys.argv[1]; sp=S.read_spec(d); M,L=C.load(d); SV=S.load(d)
    for k in sys.argv[2].split(','): draw(d,k,sp,M,L,SV,int(sys.argv[3]) if len(sys.argv)>3 else 1100,list(map(int,sys.argv[4].split(','))) if len(sys.argv)>4 else None)
