#!/usr/bin/env python3
"""Stage17 mask-driven procedural weapon fire overlay prototype."""
import argparse, math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter

def load_mask(path, threshold=8, largest=True):
    im=Image.open(path).convert("RGBA")
    a=np.asarray(im)[:,:,3]
    if np.count_nonzero(a>threshold) < 20:
        rgb=np.asarray(im.convert("RGB"))
        a=(rgb.mean(axis=2)<220).astype(np.uint8)*255
    m=(a>threshold).astype(np.uint8)
    if largest:
        try:
            from scipy.ndimage import label
            lab,n=label(m)
            if n:
                counts=np.bincount(lab.ravel()); counts[0]=0
                m=(lab==counts.argmax()).astype(np.uint8)
        except Exception:
            pass
    return m

def flame_frame(mask, frame, seed, intensity=1.0, flame_height=18, spread=5):
    h,w=mask.shape
    rng=np.random.default_rng(seed+frame*7919)
    from scipy.ndimage import binary_dilation
    yy,xx=np.mgrid[0:h,0:w]
    flame=Image.new("L",(w,h),0)
    from PIL import ImageDraw
    draw=ImageDraw.Draw(flame)
    points=np.argwhere(mask>0)
    if len(points):
        count=max(12,min(90,len(points)//7))
        chosen=points[rng.choice(len(points),size=count,replace=len(points)<count)]
        for y,x in chosen:
            height=int(rng.integers(max(5,flame_height//2),flame_height+1))
            width=int(rng.integers(2,max(3,spread+2)))
            drift=int(rng.integers(-spread,spread+1)+math.sin(frame*0.55+x*0.08)*2)
            tipx=int(x+drift+rng.integers(-2,3))
            tipy=max(0,int(y-height))
            midy=int(y-height*0.45)
            midx=int(x+drift*0.4+rng.integers(-width,width+1))
            draw.polygon([(x-width,y),(x+width,y),(midx+width//2,midy),(tipx,tipy),(midx-width//2,midy)],fill=int(rng.integers(90,180)))
    tongue=np.asarray(flame,dtype=np.float32)/255
    expanded=binary_dilation(mask,iterations=max(1,spread//2)).astype(np.float32)
    halo=gaussian_filter(expanded,sigma=max(1.0,spread*0.55))
    flicker=0.65+0.35*np.sin(frame*0.8+xx*0.13+yy*0.09)
    n=gaussian_filter(rng.random((h,w)),sigma=(1.1,0.7))
    body=np.clip(np.maximum(tongue,halo*0.65)*(0.55+0.9*n)*flicker,0,1)
    core=np.clip(mask*(0.6+0.4*flicker),0,1)
    alpha=np.clip((body*0.92+core*0.85)*intensity,0,0.94)
    t=np.clip(body*0.8+core*0.9,0,1)
    r=255*np.clip(0.35+0.65*t,0,1)
    g=255*np.clip(0.04+0.92*t**1.5,0,1)
    b=255*np.clip(0.01+0.2*(1-t),0,1)
    hot=np.clip(core*(0.65+0.35*flicker),0,1)
    r=np.maximum(r,255*hot); g=np.maximum(g,250*hot); b=np.maximum(b,190*hot)
    return Image.fromarray(np.stack([r,g,b,alpha*255],axis=2).astype(np.uint8),"RGBA")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("mask",help="RGBA sprite or mask PNG")
    ap.add_argument("--out",default="weapon_fire_stage17")
    ap.add_argument("--frames",type=int,default=12)
    ap.add_argument("--height",type=int,default=14)
    ap.add_argument("--spread",type=int,default=5)
    ap.add_argument("--intensity",type=float,default=1.0)
    ap.add_argument("--keep-components",action="store_true")
    args=ap.parse_args()
    m=load_mask(args.mask,largest=not args.keep_components)
    frames=[flame_frame(m,i,12345,args.intensity,args.height,args.spread) for i in range(args.frames)]
    out=Path(args.out); out.parent.mkdir(parents=True,exist_ok=True)
    strip=Image.new("RGBA",(m.shape[1]*args.frames,m.shape[0]))
    for i,fr in enumerate(frames): strip.alpha_composite(fr,(i*m.shape[1],0))
    strip.save(str(out)+"_overlay_strip.png")
    frames[0].save(str(out)+"_preview.gif",save_all=True,append_images=frames[1:],duration=100,loop=0,disposal=2)
    Image.fromarray(m*255).save(str(out)+"_mask.png")
    print(f"Mask pixels={int(m.sum())}; output={out}_overlay_strip.png")
if __name__=="__main__": main()
