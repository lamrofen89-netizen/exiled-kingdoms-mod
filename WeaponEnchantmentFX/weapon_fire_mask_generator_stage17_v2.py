#!/usr/bin/env python3
"""Stage17 v2: mask-driven fire overlay with alpha-aware weapon mask extraction."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import label, binary_dilation, gaussian_filter, distance_transform_edt

def extract_mask(image, threshold=8, largest=True, keep_components=False):
    im=Image.open(image).convert('RGBA')
    alpha=np.asarray(im)[:,:,3]
    mask=(alpha>threshold)
    if largest and not keep_components:
        lab,n=label(mask)
        if n:
            counts=np.bincount(lab.ravel()); counts[0]=0
            mask=(lab==counts.argmax())
    return mask.astype(np.uint8), im

def flame_overlay(mask, frame, seed=991, height=22, spread=6, intensity=1.0):
    h,w=mask.shape; rng=np.random.default_rng(seed+frame*92821)
    yy,xx=np.mgrid[0:h,0:w]
    m=mask.astype(bool)
    if not m.any(): return Image.new('RGBA',(w,h))
    attach=binary_dilation(m,iterations=max(1,spread//2))
    dist=distance_transform_edt(~attach)
    glow=np.exp(-(dist/max(2.0,spread*1.25))**2)*0.45
    glow=gaussian_filter(glow,sigma=max(1.0,spread*0.55))
    tongue=np.zeros((h,w),np.float32)
    coords=np.argwhere(m)
    count=max(8,min(130,int(len(coords)*0.30)))
    selected=coords[rng.choice(len(coords),size=count,replace=len(coords)<count)]
    for y,x in selected:
        ht=int(rng.integers(max(5,height//2),height+1))
        wid=int(rng.integers(1,max(2,spread//2+1)))
        sway=int(np.sin(frame*0.62+x*0.17+y*0.05)*spread*0.65+rng.integers(-spread,spread+1))
        tipx=int(np.clip(x+sway,0,w-1)); tipy=max(0,y-ht)
        midy=max(0,y-int(ht*0.48)); midx=int(np.clip(x+sway*0.4+rng.integers(-wid,wid+1),0,w-1))
        layer=Image.new('L',(w,h),0); d=ImageDraw.Draw(layer)
        d.polygon([(x-wid,y),(x+wid,y),(midx+wid,midy),(tipx,tipy),(midx-wid,midy)],fill=int(rng.integers(120,230)))
        tongue=np.maximum(tongue,np.asarray(layer,dtype=np.float32)/255)
    noise=gaussian_filter(rng.random((h,w)),sigma=(1.3,0.8))
    flicker=0.72+0.28*np.sin(frame*0.75+xx*0.11+yy*0.06)
    body=np.clip(np.maximum(tongue,glow*0.8)*(0.58+0.9*noise)*flicker,0,1)
    core=gaussian_filter(m.astype(np.float32),sigma=(0.5,0.9))*flicker
    t=np.clip(body*0.95+core*0.7,0,1)
    r=np.clip(150+105*t,0,255); g=np.clip(24+220*t**1.25,0,255); b=np.clip(8+75*(1-t),0,255)
    hot=np.clip(core*0.55,0,1)
    r=np.maximum(r,255*hot); g=np.maximum(g,245*hot); b=np.maximum(b,185*hot)
    alpha=np.clip((body*0.68+glow*0.28+core*0.34)*intensity,0,0.88)
    return Image.fromarray(np.stack([r,g,b,alpha*255],axis=2).astype(np.uint8),'RGBA')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('sprite',help='RGBA sprite frame with transparent background')
    ap.add_argument('--out',default='stage17_v2')
    ap.add_argument('--frames',type=int,default=12)
    ap.add_argument('--height',type=int,default=22)
    ap.add_argument('--spread',type=int,default=6)
    ap.add_argument('--intensity',type=float,default=1.0)
    ap.add_argument('--threshold',type=int,default=8)
    ap.add_argument('--keep-components',action='store_true')
    args=ap.parse_args()
    mask,base=extract_mask(args.sprite,args.threshold,largest=not args.keep_components,keep_components=args.keep_components)
    frames=[flame_overlay(mask,i,height=args.height,spread=args.spread,intensity=args.intensity) for i in range(args.frames)]
    out=Path(args.out); out.parent.mkdir(parents=True,exist_ok=True)
    strip=Image.new('RGBA',(base.width*args.frames,base.height))
    for i,fr in enumerate(frames): strip.alpha_composite(fr,(i*base.width,0))
    strip.save(str(out)+'_overlay_strip.png')
    frames[0].save(str(out)+'_overlay.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,disposal=2)
    Image.fromarray(mask*255).save(str(out)+'_mask.png')
    comps=[]
    for i in [0,3,6,9]:
        comp=base.copy(); comp.alpha_composite(frames[i])
        bg=Image.new('RGBA',base.size,(66,66,66,255)); bg.alpha_composite(comp)
        d=ImageDraw.Draw(bg); d.rectangle((0,0,base.width-1,15),fill=(0,0,0)); d.text((3,2),f'frame {i}',fill='white')
        comps.append(bg.convert('RGB'))
    sheet=Image.new('RGB',(base.width*len(comps),base.height))
    for i,c in enumerate(comps): sheet.paste(c,(i*base.width,0))
    sheet.resize((base.width*len(comps)*2,base.height*2)).save(str(out)+'_contact.jpg')
    print(f'Mask pixels={int(mask.sum())}, canvas={base.size}, outputs={out}_*')
if __name__=='__main__': main()
