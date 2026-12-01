#!/usr/bin/env python3
"""Stage29 reproducible offline dagger fire-model sweep."""
from pathlib import Path
import argparse, math, csv
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import label, gaussian_filter, binary_dilation, distance_transform_edt

def keep_mask(alpha, threshold=8, min_component=3):
    raw=alpha>threshold
    labels,n=label(raw)
    counts=np.bincount(labels.ravel()); counts[0]=0
    kept=np.zeros(raw.shape,dtype=bool)
    for i in range(1,len(counts)):
        if counts[i]>=min_component: kept |= labels==i
    return kept

def render(mask, anchors, axis, seed, height, spread, intensity, height_mult, glow_mult):
    h,w=mask.shape; rng=np.random.default_rng(seed); m=mask.astype(bool)
    yy,xx=np.mgrid[0:h,0:w]
    attached=binary_dilation(m,iterations=max(1,spread//4))
    dist=distance_transform_edt(~attached)
    glow=gaussian_filter(np.exp(-(dist/max(1.5,spread*.45))**2)*.12,sigma=.7)*glow_mult
    tongue=np.zeros((h,w),np.float32)
    ax=np.asarray(axis,dtype=float); ax/=np.linalg.norm(ax)
    effective=max(3,int(height*height_mult))
    for y,x in anchors:
        ht=int(rng.integers(max(3,effective//2),effective+1))
        wid=int(rng.integers(1,max(2,spread//3+1)))
        sway=int(np.sin(x*.12+y*.06)*spread*.3+rng.integers(-max(1,spread//2),max(2,spread//2+1)))
        offset=ax[0]*rng.normal(0,spread*.55)
        tx=int(np.clip(x+sway+offset,0,w-1)); ty=max(0,y-ht)
        midy=max(0,y-int(ht*.5)); midx=int(np.clip(x+offset*.3,0,w-1))
        layer=Image.new('L',(w,h)); draw=ImageDraw.Draw(layer)
        draw.polygon([(x-wid,y),(x+wid,y),(midx+wid,midy),(tx,ty),(midx-wid,midy)],fill=int(rng.integers(130,230)))
        tongue=np.maximum(tongue,np.asarray(layer,dtype=np.float32)/255)
    noise=gaussian_filter(rng.random((h,w)),sigma=(1,.7))
    flick=.8+.2*np.sin(xx*.1+yy*.07)
    body=np.clip(np.maximum(tongue,glow*.6)*(0.72+.35*noise)*flick,0,1)
    core=gaussian_filter(m.astype(np.float32),sigma=(.4,.6))*flick
    t=np.clip(body*.8+core*.65,0,1)
    r=np.clip(170+85*t,0,255); g=np.clip(35+200*t**1.25,0,255); b=np.clip(8+28*(1-t),0,255)
    hot=np.clip(core*.6,0,1); r=np.maximum(r,255*hot); g=np.maximum(g,245*hot); b=np.maximum(b,135*hot)
    a=np.clip((body*.48+glow*.1+core*.22)*intensity,0,.62)
    return Image.fromarray(np.stack([r,g,b,a*255],axis=2).astype('uint8'),'RGBA')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('atlas',type=Path,help='RGBA dagger atlas, 140px cells')
    ap.add_argument('--out',type=Path,default=Path('stage29_out'))
    args=ap.parse_args(); args.out.mkdir(parents=True,exist_ok=True)
    cell=140; atlas=Image.open(args.atlas).convert('RGBA'); rows,cols=atlas.height//cell,atlas.width//cell
    variants=[('baseline_min3_h1_g1',3,1.,1.)]+[(f'min{m}_h{hm:.2f}_g{gm:.1f}',m,hm,gm) for m in [5,8,12,16] for hm in [1.25,1.5,1.75] for gm in [1.,1.5]]
    metrics=[]; sheets={}
    for row in range(rows):
      for col in range(cols):
        src=atlas.crop((col*cell,row*cell,(col+1)*cell,(row+1)*cell))
        mask=keep_mask(np.asarray(src)[:,:,3]); coords=np.argwhere(mask)
        if len(coords)<4: continue
        xy=coords[:,::-1].astype(float); centered=xy-xy.mean(0)
        vals,vec=np.linalg.eigh(np.cov(centered.T)); axis=vec[:,np.argmax(vals)]
        if axis[1]<0: axis=-axis
        area=len(coords); height=int(np.clip(8+1.25*np.sqrt(area),8,30))
        spread=int(np.clip(1+.35*np.sqrt(area),2,8)); intensity=float(np.clip(.72+.18*np.sqrt(area/250),.72,.90))
        for name,mn,hm,gm in variants:
          n=max(mn,min(55,int(area*.12)))
          rng=np.random.default_rng(1000+row*100+col)
          selected=coords[rng.choice(len(coords),size=min(n,len(coords)),replace=len(coords)<n)]
          ov=render(mask,selected,axis,1000+row*100+col,height,spread,intensity,hm,gm)
          composite=src.copy(); composite.alpha_composite(ov)
          bg=Image.new('RGBA',(cell,cell),(44,46,51,255)); bg.alpha_composite(composite)
          sheets.setdefault(name,[]).append((row,col,bg.convert('RGB').resize((cell*2,cell*2),Image.Resampling.NEAREST)))
          a=np.asarray(ov)[:,:,3]; metrics.append([row,col,area,name,mn,hm,gm,int(a.sum()),int((a>8).sum())])
    for name,tiles in sheets.items():
      width=280; ncols=5
      sheet=Image.new('RGB',(ncols*width,math.ceil(len(tiles)/ncols)*width),(32,34,38)); draw=ImageDraw.Draw(sheet)
      for i,(r,c,tile) in enumerate(tiles):
        x=(i%ncols)*width; y=(i//ncols)*width; sheet.paste(tile,(x,y)); draw.text((x+4,y+4),f'{r},{c}',fill='white')
      sheet.save(args.out/f'{name}.jpg',quality=92)
    with open(args.out/'stage29_metrics.csv','w',newline='',encoding='utf-8') as f:
      w=csv.writer(f); w.writerow(['row','column','mask_pixels','variant','min_anchor','height_multiplier','glow_multiplier','alpha_sum','pixels_alpha_gt8']); w.writerows(metrics)
    print(f'occupied cells={len(set((m[0],m[1]) for m in metrics))}; variants={len(variants)}; renders={len(metrics)}')

if __name__=='__main__': main()
