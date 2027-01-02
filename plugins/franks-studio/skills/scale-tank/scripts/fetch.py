"""fetch.py OUTDIR url [url ...]  (or a text file with one 'url [name]' per line) : download references in parallel, one site at a time per host so nobody is hammered, then OUTDIR/contact.jpg with names and sizes.
Says honestly who it is. A refusal (403, 429, robots) is reported and skipped, never worked around."""
import sys,os,re,json,time,urllib.request,urllib.parse; from concurrent.futures import ThreadPoolExecutor; from PIL import Image,ImageDraw,ImageOps
out=sys.argv[1]; os.makedirs(out,exist_ok=True); L=[l.split() for l in open(sys.argv[2]) if l.strip()] if len(sys.argv)==3 and os.path.exists(sys.argv[2]) else [[u] for u in sys.argv[2:]]; H={}; U={}
for q in L: H.setdefault(urllib.parse.urlparse(q[0]).netloc,[]).append(q)
def host(J):
    r=[]
    for i,q in enumerate(J):
        if i: time.sleep(2.5 if 'wiki' in q[0] else .5)
        n=q[1] if len(q)>1 else re.sub(r'[^\w.-]','_',os.path.basename(urllib.parse.unquote(urllib.parse.urlparse(q[0]).path))) or 'file'
        try: d=urllib.request.urlopen(urllib.request.Request(q[0],headers={'User-Agent':'scale-tank-skill/1.0 (personal 3D modelling reference)'}),timeout=40).read(); open(f'{out}/{n}','wb').write(d); U[n]=q[0]; r.append((n,f'{len(d)//1024} KB'))
        except Exception as e:
            r.append((n,f'SKIPPED {e}'))
            if '429' in str(e) or '403' in str(e): r.append((urllib.parse.urlparse(q[0]).netloc,f'refused us, {len(J)-i-1} more from it not tried')); break
    return r
with ThreadPoolExecutor(8) as P: R=[x for r in P.map(host,H.values()) for x in r]
sj=out+'/sources.json'; U={**(json.load(open(sj)) if os.path.exists(sj) else {}),**U}; json.dump(U,open(sj,'w'),indent=1)   # name -> link, kept for archive.py
T=[]
for n,m in R:
    print(n,m)
    try: im=Image.open(f'{out}/{n}').convert('RGB')
    except Exception: continue
    t=ImageOps.pad(im,(380,285)); ImageDraw.Draw(t).text((5,5),f'{n} {im.width}x{im.height}',fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0)); T.append(t)
if T:
    W=Image.new('RGB',(380*4,285*-(-len(T)//4))); [W.paste(t,(i%4*380,i//4*285)) for i,t in enumerate(T)]; W.save(f'{out}/contact.jpg'); print('LOOK AT:',f'{out}/contact.jpg')
