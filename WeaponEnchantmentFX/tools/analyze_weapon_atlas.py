#!/usr/bin/env python3
"""Offline weapon atlas inventory, extraction, alpha mask, PCA and contact sheet.
Requires Pillow and NumPy. Never runs inside the Android game.
"""
import argparse, io, math, zipfile, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

TERMS=('axe','battleaxe','club','dagger','dirk','hammer','mace','maul','bow','staff','sword','blade','scimitar','hatchet','greataxe','spear','weapon_')
SAMPLES=['axe1','axe_flames','dirk','dirk_fire','hammer1','hammer_toxic','longbow','longbow_shock','weapon_longsword1','weapon_shortsword1','weapon_shortsword_fire','weapon_dagger1','weapon_dagger_fire','staff0','weapon_bow']

def parse_pack(text):
    page=None; entries=[]; lines=text.splitlines(); i=0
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
                entries.append(dict(name=name,page=page,xy=tuple(map(int,props['xy'].split(','))),size=tuple(map(int,props['size'].split(','))),rotate=props.get('rotate','false')=='true'))
            i=j-1
        i+=1
    return entries

def crop_region(z,e):
    atlas=Image.open(io.BytesIO(z.read('graphics/'+e['page']))).convert('RGBA')
    x,y=e['xy']; w,h=e['size']; im=atlas.crop((x,y,x+w,y+h))
    return im.rotate(90,expand=True) if e['rotate'] else im

def pca(mask):
    y,x=np.nonzero(mask)
    if len(x)<2:return [0,0],0
    pts=np.column_stack((x,y)).astype(float); pts-=pts.mean(0)
    vals,vecs=np.linalg.eigh(np.cov(pts.T)); v=vecs[:,np.argmax(vals)]
    return [float(v[0]),float(v[1])],float(max(vals)/(min(vals)+1e-8))

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('graphics_zip'); ap.add_argument('--out',default='weapon_fx_analysis'); a=ap.parse_args()
    out=Path(a.out); samples=out/'samples'; samples.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(a.graphics_zip) as z:
        entries=parse_pack(z.read('graphics/items.pack').decode())
        selected=[e for e in entries if any(t in e['name'].lower() for t in TERMS) and not e['name'][0].isdigit()]
        crops={e['name']:crop_region(z,e) for e in selected}
        records=[]
        for name,im in crops.items():
            arr=np.asarray(im); mask=arr[:,:,3]>16; axis,elong=pca(mask)
            rgba=arr[mask]; hsv=np.asarray(im.convert('HSV'))[mask]
            records.append(dict(name=name,size=list(im.size),alpha_coverage=float(mask.mean()),axis_xy=axis,pca_elongation=elong,
                mean_rgb=[float(x) for x in rgba[:,:3].mean(0)],median_rgb=[int(x) for x in np.median(rgba[:,:3],0)],
                bright_fraction=float((rgba[:,:3].mean(1)>190).mean()),median_saturation=float(np.median(hsv[:,1]))))
        (out/'inventory.json').write_text(json.dumps(dict(atlas_region_count=len(entries),weapon_like_count=len(crops),regions=records),indent=2))
        (out/'inventory.txt').write_text('\n'.join(f"{r['name']}\t{r['size']}\talpha={r['alpha_coverage']:.3f}\taxis={r['axis_xy']}\tPCA={r['pca_elongation']:.2f}" for r in records))
        cw,ch,cols=120,100,8; rows=math.ceil(len(crops)/cols); sheet=Image.new('RGBA',(cols*cw,rows*ch),(30,30,34,255)); d=ImageDraw.Draw(sheet)
        for i,(name,im) in enumerate(crops.items()):
            x=i%cols*cw; y=i//cols*ch; thumb=im.copy(); thumb.thumbnail((cw-8,ch-28),Image.Resampling.NEAREST)
            sheet.alpha_composite(thumb,(x+(cw-thumb.width)//2,y+2+(ch-28-thumb.height)//2)); d.text((x+3,y+ch-23),name[:18],fill='white')
        sheet.convert('RGB').save(out/'weapon_contact_sheet.jpg',quality=93)
        for name in SAMPLES:
            if name not in crops:continue
            im=crops[name]; mask=Image.fromarray(np.where(np.asarray(im)[:,:,3]>16,255,0).astype('uint8')).convert('RGBA')
            bg=Image.new('RGBA',im.size,(48,48,48,255)); bg.alpha_composite(im)
            dbg=Image.new('RGBA',(im.width*2+8,im.height),(28,28,28,255)); dbg.alpha_composite(bg); dbg.alpha_composite(mask,(im.width+8,0))
            im.save(samples/(name+'.png')); dbg.save(samples/(name+'_alpha_debug.png'))
if __name__=='__main__':main()
