#!/usr/bin/env python3
"""Exploratory PCA projection endpoint scoring for weapon sprites.
This creates diagnostic overlays only; it is not a production/runtime segmentation.
Requires Pillow + NumPy.
"""
import zipfile,io,os,math
import numpy as np
from PIL import Image,ImageDraw

SAMPLES=['dirk','weapon_longsword1','weapon_shortsword1','weapon_dagger1','staff0','axe1','hammer1']
def parse_regions(lines):
    page=None; reg={}; i=0
    while i<len(lines):
        line=lines[i]
        if line.endswith('.png') and not line.startswith(' '): page=line
        elif line and not line.startswith(' ') and page:
            name=line.strip(); props={}; j=i+1
            while j<len(lines) and lines[j].startswith('  '):
                s=lines[j].strip()
                if ':' in s:
                    k,v=s.split(':',1); props[k.strip()]=v.strip()
                j+=1
            if 'xy' in props and 'size' in props:
                reg[name]=(page,tuple(map(int,props['xy'].split(','))),tuple(map(int,props['size'].split(','))))
            i=j-1
        i+=1
    return reg
def main():
    z=zipfile.ZipFile('/mnt/data/graphics.zip'); reg=parse_regions(z.read('graphics/items.pack').decode().splitlines())
    out='/mnt/data/ProceduralWeaponFX_Research/segmentation_debug'; os.makedirs(out,exist_ok=True)
    for name in SAMPLES:
        pg,(x,y),(w,h)=reg[name]; im=Image.open(io.BytesIO(z.read('graphics/'+pg))).convert('RGBA').crop((x,y,x+w,y+h)); a=np.asarray(im)
        yy,xx=np.nonzero(a[:,:,3]>16); pts=np.stack([xx,yy],1); c=pts.mean(0); centered=pts-c
        vals,vecs=np.linalg.eigh(np.cov(centered.T)); axis=vecs[:,np.argmax(vals)]; proj=centered@axis; mn,mx=proj.min(),proj.max(); t=(proj-mn)/(mx-mn+1e-8)
        rgb=a[yy,xx,:3].astype(float); brown=(rgb[:,0]>rgb[:,1]*1.15)&(rgb[:,1]>rgb[:,2]*1.1)&(rgb[:,0]>65)
        low=brown[t<.25].mean() if (t<.25).any() else 0; high=brown[t>.75].mean() if (t>.75).any() else 0
        side='low' if low>high else 'high'; score=max(low,high)
        print(f'{name}: handle-side guess={side}, brown score={score:.2f}, PCA axis={axis.round(2)}')
        if side=='low': handle=t<.22; guard=(t>=.22)&(t<.32); candidate=t>=.32
        else: handle=t>.78; guard=(t<=.78)&(t>.68); candidate=t<=.68
        overlay=np.asarray(im).copy(); overlay[yy[handle],xx[handle]]=(255,110,30,255); overlay[yy[guard],xx[guard]]=(255,230,60,255); overlay[yy[candidate],xx[candidate]]=(30,190,255,255)
        canvas=Image.new('RGBA',(im.width*2+10,im.height),(30,30,30,255)); canvas.alpha_composite(im); canvas.alpha_composite(Image.fromarray(overlay,'RGBA'),(im.width+10,0))
        ImageDraw.Draw(canvas).text((2,2),name,fill='white')
        canvas.save(out+'/'+name+'_projection_overlay.png')
    ims=[Image.open(out+'/'+n+'_projection_overlay.png') for n in SAMPLES]; cw,ch,cols=320,160,2; rows=math.ceil(len(ims)/cols); grid=Image.new('RGB',(cols*cw,rows*ch),(24,24,24)); d=ImageDraw.Draw(grid)
    for i,im in enumerate(ims):
        x=i%cols*cw; y=i//cols*ch; im.thumbnail((cw-10,ch-10),Image.Resampling.NEAREST); grid.paste(im,(x+5,y+5),im)
    grid.save(out+'/projection_contact.jpg',quality=92)
if __name__=='__main__': main()
