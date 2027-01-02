"""archive.py save T STORE NAME [--replace] : keep a tank that passed: scripts, render, photo links and a tank.json stamp with the skill's fingerprint.
archive.py list STORE : say which saved tanks an older version of this skill made. Both rewrite STORE/README.md, the log."""
import sys,os,re,json,glob,shutil,hashlib,importlib.util
K=os.path.dirname(os.path.abspath(__file__))
def fingerprint():
    """Code for the parts that decide how a tank turns out: the scripts, and SKILL.md from the rules to the worked examples. Other edits do not age a tank."""
    h=hashlib.sha256(); md=open(os.path.join(K,'..','SKILL.md'),encoding='utf-8').read()
    a,b=md.index('\n## Rules that decide accuracy'),md.index('\n## Worked examples'); h.update(' '.join(md[a:b].split()).encode())
    for f in sorted(glob.glob(K+'/*.py')):
        if os.path.basename(f)!='archive.py': h.update(os.path.basename(f).encode()+open(f,encoding='utf-8').read().encode())
    return h.hexdigest()[:10]
def log(store):
    now=fingerprint(); R=[]
    for f in sorted(glob.glob(store+'/*/tank.json')): t=json.load(open(f,encoding='utf-8')); R.append((os.path.basename(os.path.dirname(f)),t,t['skill']==now))
    o=['# Saved tanks','',f'Compared with scale-tank `{now}`. "Older version" means the skill has changed since, so the tank does not fully show what it can do now.','','| Tank | Made | Held-out median | 90% within | Skill |','|---|---|---|---|---|']
    o+=[f"| [{t['name']}]({d}/) | {t['made']} | {t['result']['median']:.2f} in | {t['result']['p90']:.2f} in | {'current' if same else 'older version'} `{t['skill']}` |" for d,t,same in R]
    if R: open(store+'/README.md','w',encoding='utf-8').write('\n'.join(o)+'\n')
    for d,t,same in R: print(f"{t['name']} ({d}), {t['made']}:",'made with the current skill' if same else 'made with an older version of the skill, so it does not fully show what the skill does now')
    if not R: print('no saved tanks')
def save(T,store,name,replace=False):
    rp=T+'/result.json'
    if not os.path.exists(rp): sys.exit('no result.json: run prove.py first')
    r=json.load(open(rp))
    if not r['pass']: sys.exit('NOT SAVED: the last check did not PASS')
    late=[f for f in('spec.py','cast.py','build.py','tank.blend') if os.path.exists(f'{T}/{f}') and os.path.getmtime(f'{T}/{f}')>os.path.getmtime(rp)]
    if late: sys.exit(f"NOT SAVED: {' '.join(late)} changed after the last check, run prove.py again")
    s=importlib.util.spec_from_file_location('spec',T+'/spec.py'); sp=importlib.util.module_from_spec(s); s.loader.exec_module(sp); files=set(sp.IMAGES.values())|{v[0] for v in getattr(sp,'DRAWINGS',{}).values()}
    if os.path.exists(T+'/cast.py'): s=importlib.util.spec_from_file_location('cast',T+'/cast.py'); c=importlib.util.module_from_spec(s); s.loader.exec_module(c); files|=set(getattr(c,'IMAGES',{}).values())
    src={}
    for f in glob.glob(T+'/**/sources.json',recursive=True): src.update({os.path.relpath(os.path.join(os.path.dirname(f),n),T):u for n,u in json.load(open(f)).items()})
    photos={f:src.get(os.path.normpath(f)) for f in sorted(files)}; slug=re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-')
    if not slug: sys.exit('NAME needs letters or digits')
    out=f"{store}/{slug}-{r['skill']}"
    if os.path.exists(out):
        if not replace: sys.exit(f'NOT SAVED: {out} exists, add --replace to overwrite it')
        shutil.rmtree(out)
    os.makedirs(out)
    for f in('spec.py','cast.py','build.py','holdout.lock','proof_views.png',*getattr(sp,'VOTES',[])):   # never proof_photos.png: it contains other people's photos
        if os.path.exists(f'{T}/{f}'): os.makedirs(os.path.dirname(f'{out}/{f}'),exist_ok=True); shutil.copy(f'{T}/{f}',f'{out}/{f}')
    json.dump(dict(name=name,made=r['made'],skill=r['skill'],result=r['result'],photos=photos),open(out+'/tank.json','w',encoding='utf-8'),indent=1)
    print('SAVED',out); no=[f for f,u in photos.items() if not u]
    if no: print('no link known for (add it to tank.json by hand):',*no)
    log(store)
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x!='--replace']
    if a[:1]==['save'] and len(a)==4: save(*a[1:],replace='--replace' in sys.argv)
    elif a[:1]==['list'] and len(a)==2: log(a[1])
    else: sys.exit(__doc__)
