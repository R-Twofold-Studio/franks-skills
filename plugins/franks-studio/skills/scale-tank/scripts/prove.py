"""prove.py DIR [KEY,KEY] : everything you need to judge a build, in one go (about 20 s). Runs check.py with the damage test, draws the model on the held-out photos,
the worst fit photo and any KEY you name (proof_photos.png), and renders 4 views plus the casting (proof_views.png). Use check/overlay/view alone only to look closer."""
import sys,os,json,subprocess,numpy as np,cv2; K=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,K)
import solve as S,check as C,overlay as O
d=sys.argv[1]; sp=S.read_spec(d); cast=getattr(sp,'CASTINGS',['SHIELD_main'])
def view(out,*a): return [sys.executable,K+'/view.py',d+'/tank.blend',f'{d}/{out}',*a]
jobs=[subprocess.Popen(view('_v1.png','--views','q1,qr,front,side'),stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)]
M,L=C.load(d); R,c,E=C.grade(sp,d,M,L,True,True); json.dump({k:v.tolist() for k,v in c.items()},open(d+'/check_cams.json','w'))
if cast and cast[0] in M:   # close-up of the first casting, framed from its own size
    v=M[cast[0]][0]; lo,hi=v.min(0),v.max(0); m=(lo+hi)/2; jobs.append(subprocess.Popen(view('_v2.png','--views','q1,front','--only',cast[0].split('_')[0]+'_','--crop='+','.join(f'{x:.1f}' for x in(*m,np.ptp(v,0).max()*1.25))),stdout=subprocess.DEVNULL,stderr=subprocess.PIPE))
worst=sorted((k for k in c if k not in sp.HOLDOUT),key=lambda k:-np.median([x for (q,_),(_,x) in E.items() if q==k]))[:1]
keys=list(dict.fromkeys([k for k in sp.HOLDOUT]+(sys.argv[2].split(',') if len(sys.argv)>2 else [])+worst)); SV=S.load(d); T=[]
for k in keys: O.draw(d,k,sp,M,L,SV,900); T.append(cv2.imread(f'{d}/ov_{k}.png'))
def sheet(T):   # two columns, black padding
    w=max(t.shape[1] for t in T); rows=[]
    for i in range(0,len(T),2): r=T[i:i+2]+[np.zeros((1,w,3),np.uint8)]*(2-len(T[i:i+2])); h=max(t.shape[0] for t in r); rows.append(np.hstack([cv2.copyMakeBorder(t,0,h-t.shape[0],0,w-t.shape[1],cv2.BORDER_CONSTANT) for t in r]))
    return np.vstack(rows)
cv2.imwrite(d+'/proof_photos.png',sheet(T)); C.sabotage(sp,d,M,L,R['score']); V=[]
for i,j in enumerate(jobs,1):
    e=j.communicate()[1]
    if j.returncode: print('RENDER FAILED:',e.decode()[-300:]); continue
    V.append(cv2.imread(f'{d}/_v{i}.png')); os.remove(f'{d}/_v{i}.png')
if V: w=max(v.shape[1] for v in V); cv2.imwrite(d+'/proof_views.png',np.vstack([cv2.copyMakeBorder(v,0,0,0,w-v.shape[1],cv2.BORDER_CONSTANT) for v in V]))
print('LOOK AT: proof_photos.png ('+', '.join(keys)+') and proof_views.png')
