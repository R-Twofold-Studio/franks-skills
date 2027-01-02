"""Labelled pixel grids for marking. Labels are ORIGINAL pixels whatever the zoom.
grid.py OUTDIR img [img@x0,y0,x1,y1 ...] : many at once. A plain img is the whole picture -> OUTDIR/g_NAME.png, about 1500 px. @box is an enlarged crop; crops are packed four to a sheet -> OUTDIR/crops_1.png ... with the photo's name on each. @box! gives that crop a full-size picture of its own (castings)."""
import sys,os; from PIL import Image,ImageDraw
def grid(f,o=None,box=None,width=1500,pts=()):   # pts: (x,y,colour) rings; o=None returns the picture
    im=Image.open(f).convert('RGB'); x0,y0,x1,y1=box or (0,0,*im.size); x0,y0,x1,y1=max(x0,0),max(y0,0),min(x1,im.width),min(y1,im.height); s=min(width/(x1-x0),width/(y1-y0),8); st=next(q for q in(5,10,20,25,50,100,200,500) if q*s>=45)
    im=im.crop((x0,y0,x1,y1)); im=im.resize((int(im.width*s),int(im.height*s)),3); ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov); t=dict(fill=(255,255,0,255),stroke_width=2,stroke_fill=(0,0,0,255))
    for x in range(-(-x0//st)*st,x1,st): d.line([((x-x0)*s,0),((x-x0)*s,im.height)],fill=(255,0,0,110)); d.text(((x-x0)*s+1,0),str(x),**t)
    for y in range(-(-y0//st)*st,y1,st): d.line([(0,(y-y0)*s),(im.width,(y-y0)*s)],fill=(255,0,0,110)); d.text((1,(y-y0)*s),str(y),**t)
    for x,y,c in pts: u,v=(x-x0)*s,(y-y0)*s; d.ellipse([u-7,v-7,u+7,v+7],outline=c,width=3)
    im=Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB')
    if o is None: return im
    im.save(o); print(o,'step',st)
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); C=[]
    for a in sys.argv[2:]:
        f,_,b=a.partition('@'); n=os.path.splitext(os.path.basename(f))[0]
        if b.endswith('!'): i=1+len([x for x in os.listdir(out) if x.startswith(f'big_{n}')]); grid(f,f'{out}/big_{n}_{i}.png',tuple(map(int,b[:-1].split(',')))); continue
        if not b: grid(f,f'{out}/g_{n}.png'); continue
        im=grid(f,None,tuple(map(int,b.split(','))),780); im=im.crop((0,0,780,min(im.height,780))); ImageDraw.Draw(im).text((6,im.height-16),n,fill=(0,255,255),stroke_width=2,stroke_fill=(0,0,0)); C.append(im)
    j=len([x for x in os.listdir(out) if x.startswith('crops_')])
    for k in range(0,len(C),4):   # four crops to a sheet: fewer pictures to open, same pixels per inch
        q=C[k:k+4]; R=[q[:2],q[2:]]; h=[max((t.height for t in x),default=0) for x in R]; W=Image.new('RGB',(1566 if len(q)>1 else 780,sum(h)+6)); [W.paste(t,(786*c,(h[0]+6)*i)) for i,x in enumerate(R) for c,t in enumerate(x)]; j+=1; W.save(f'{out}/crops_{j}.png'); print(f'{out}/crops_{j}.png',len(q),'crops')
