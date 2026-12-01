#!/usr/bin/env python3
"""Stage19 v4 diagnostic generator: configurable connected-component masks and PCA axis."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import label, gaussian_filter, binary_dilation, distance_transform_edt

def analyze_mask(alpha, threshold=8, min_component=1, largest_only=False):
 raw=alpha>threshold; lab,n=label(raw); counts=np.bincount(lab.ravel()); counts[0]=0
 keep=np.zeros_like(raw)
 if n:
  if largest_only: keep=lab==counts.argmax()
  else:
   for k in range(1,len(counts)):
    if counts[k]>=min_component: keep |= lab==k
 coords=np.argwhere(keep)
 if len(coords)>=3:
  xy=coords[:,::-1].astype(float); cov=np.cov(xy.T); vals,vecs=np.linalg.eigh(cov); v=vecs[:,np.argmax(vals)]; angle=float(np.degrees(np.arctan2(v[1],v[0]))); elong=float(vals.max()/(vals.min()+1e-6))
 else: angle=0.; elong=1.
 return keep, int(raw.sum()), int(n), int(counts.max() if n else 0), angle, elong

def fire(mask,frame,height=22,spread=5,intensity=.9,seed=1337,axis_angle=0,axis_spread=True):
 h,w=mask.shape; rng=np.random.default_rng(seed+frame*70001); m=mask.astype(bool); yy,xx=np.mgrid[0:h,0:w]
 if not m.any(): return Image.new('RGBA',(w,h))
 attach=binary_dilation(m,iterations=max(1,spread//4)); dist=distance_transform_edt(~attach); glow=gaussian_filter(np.exp(-(dist/max(1.5,spread*.45))**2)*.12,sigma=.7)
 coords=np.argwhere(m); n=max(3,min(55,int(len(coords)*.12))); selected=coords[rng.choice(len(coords),size=n,replace=len(coords)<n)]
 tongue=np.zeros((h,w),np.float32); ang=np.radians(axis_angle); axis=np.array([np.cos(ang),np.sin(ang)])
 for y,x in selected:
  ht=int(rng.integers(max(3,height//2),height+1)); wid=int(rng.integers(1,max(2,spread//3+1)))
  sway=int(np.sin(frame*.55+x*.12+y*.06)*spread*.3+rng.integers(-max(1,spread//2),max(2,spread//2+1)))
  offset=axis[0]*rng.normal(0,spread*.55) if axis_spread else 0
  tx=int(np.clip(x+sway+offset,0,w-1)); ty=max(0,y-ht); midy=max(0,y-int(ht*.5)); midx=int(np.clip(x+offset*.3,0,w-1))
  lay=Image.new('L',(w,h)); d=ImageDraw.Draw(lay); d.polygon([(x-wid,y),(x+wid,y),(midx+wid,midy),(tx,ty),(midx-wid,midy)],fill=int(rng.integers(130,230))); tongue=np.maximum(tongue,np.asarray(lay,dtype=np.float32)/255)
 noise=gaussian_filter(rng.random((h,w)),sigma=(1,.7)); flick=.8+.2*np.sin(frame*.8+xx*.1+yy*.07); body=np.clip(np.maximum(tongue,glow*.6)*(0.72+.35*noise)*flick,0,1); core=gaussian_filter(m.astype(np.float32),sigma=(.4,.6))*flick
 t=np.clip(body*.8+core*.65,0,1); r=np.clip(170+85*t,0,255); g=np.clip(35+200*t**1.25,0,255); b=np.clip(8+28*(1-t),0,255); hot=np.clip(core*.6,0,1); r=np.maximum(r,255*hot); g=np.maximum(g,245*hot); b=np.maximum(b,135*hot); a=np.clip((body*.48+glow*.1+core*.22)*intensity,0,.62)
 return Image.fromarray(np.stack([r,g,b,a*255],axis=2).astype('uint8'),'RGBA')
def main():
 p=argparse.ArgumentParser(); p.add_argument('sprite'); p.add_argument('--out',default='stage19'); p.add_argument('--threshold',type=int,default=8); p.add_argument('--min-component',type=int,default=2); p.add_argument('--largest-only',action='store_true'); p.add_argument('--frames',type=int,default=12); p.add_argument('--height',type=int,default=22); p.add_argument('--spread',type=int,default=5); p.add_argument('--intensity',type=float,default=.9); p.add_argument('--axis-spread',action='store_true'); a=p.parse_args()
 im=Image.open(a.sprite).convert('RGBA'); mask,rawarea,ncc,largest,ang,elong=analyze_mask(np.asarray(im)[:,:,3],a.threshold,a.min_component,a.largest_only); out=Path(a.out); out.parent.mkdir(parents=True,exist_ok=True)
 fs=[fire(mask,i,a.height,a.spread,a.intensity,axis_angle=ang,axis_spread=a.axis_spread) for i in range(a.frames)]; strip=Image.new('RGBA',(im.width*a.frames,im.height))
 for i,f in enumerate(fs): strip.alpha_composite(f,(i*im.width,0))
 strip.save(str(out)+'_strip.png'); fs[0].save(str(out)+'_anim.gif',save_all=True,append_images=fs[1:],duration=100,loop=0,disposal=2); Image.fromarray(mask.astype(np.uint8)*255).save(str(out)+'_mask.png')
 comp=im.copy(); comp.alpha_composite(fs[0]); bg=Image.new('RGBA',im.size,(58,58,58,255)); bg.alpha_composite(comp); bg.convert('RGB').resize((im.width*4,im.height*4)).save(str(out)+'_preview.jpg',quality=92)
 print(f'raw_pixels={rawarea} components={ncc} largest={largest} kept={int(mask.sum())} axis={ang:.2f} elongation={elong:.2f}')
if __name__=='__main__': main()
