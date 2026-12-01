#!/usr/bin/env python3
"""Stage18 v3 prototype: localized warm fire, reduced halo, mask-based attachment."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import label,binary_dilation,gaussian_filter,distance_transform_edt

def mask_from_sprite(path, threshold=8, keep_components=False):
 im=Image.open(path).convert('RGBA'); a=np.asarray(im)[:,:,3]; m=a>threshold
 if not keep_components:
  lab,n=label(m)
  if n:
   counts=np.bincount(lab.ravel()); counts[0]=0; m=lab==counts.argmax()
 return m.astype(np.uint8),im

def fire(mask, frame, height=20, spread=5, intensity=1.0, seed=90210):
 h,w=mask.shape; rng=np.random.default_rng(seed+frame*92821); yy,xx=np.mgrid[0:h,0:w]; m=mask.astype(bool)
 if not m.any(): return Image.new('RGBA',(w,h))
 attach=binary_dilation(m,iterations=max(1,spread//3))
 dist=distance_transform_edt(~attach)
 glow=np.exp(-(dist/max(1.7,spread*0.55))**2)*0.20
 glow=gaussian_filter(glow,sigma=max(0.5,spread*0.22))
 tongue=np.zeros((h,w),np.float32); coords=np.argwhere(m)
 count=max(5,min(70,int(len(coords)*0.18)))
 selected=coords[rng.choice(len(coords),size=count,replace=len(coords)<count)]
 for y,x in selected:
  ht=int(rng.integers(max(4,height//2),height+1)); wid=int(rng.integers(1,max(2,spread//3+1)))
  sway=int(np.sin(frame*0.65+x*0.17+y*0.05)*spread*0.4+rng.integers(-spread//2,spread//2+1))
  tx=int(np.clip(x+sway,0,w-1)); ty=max(0,y-ht); my=max(0,y-int(ht*0.52)); mx=int(np.clip(x+sway*0.3+rng.integers(-wid,wid+1),0,w-1))
  layer=Image.new('L',(w,h)); d=ImageDraw.Draw(layer)
  d.polygon([(x-wid,y),(x+wid,y),(mx+wid,my),(tx,ty),(mx-wid,my)],fill=int(rng.integers(145,235)))
  tongue=np.maximum(tongue,np.asarray(layer,dtype=np.float32)/255)
 noise=gaussian_filter(rng.random((h,w)),sigma=(1.0,0.65)); flick=0.78+0.22*np.sin(frame*0.8+xx*0.13+yy*0.08)
 body=np.clip(np.maximum(tongue,glow*0.55)*(0.72+0.42*noise)*flick,0,1)
 core=gaussian_filter(m.astype(np.float32),sigma=(0.45,0.65))*flick
 t=np.clip(body*0.82+core*0.8,0,1)
 r=np.clip(170+85*t,0,255); g=np.clip(38+190*t**1.25,0,255); b=np.clip(5+35*(1-t),0,255)
 hot=np.clip(core*0.65,0,1); r=np.maximum(r,255*hot); g=np.maximum(g,245*hot); b=np.maximum(b,125*hot)
 alpha=np.clip((body*0.50+glow*0.14+core*0.26)*intensity,0,0.70)
 return Image.fromarray(np.stack([r,g,b,alpha*255],axis=2).astype(np.uint8),'RGBA')

def main():
 p=argparse.ArgumentParser(); p.add_argument('sprite'); p.add_argument('--out',default='stage18_v3'); p.add_argument('--frames',type=int,default=12); p.add_argument('--height',type=int,default=20); p.add_argument('--spread',type=int,default=5); p.add_argument('--intensity',type=float,default=1); p.add_argument('--threshold',type=int,default=8); p.add_argument('--keep-components',action='store_true'); a=p.parse_args()
 m,base=mask_from_sprite(a.sprite,a.threshold,a.keep_components); fs=[fire(m,i,a.height,a.spread,a.intensity) for i in range(a.frames)]
 out=Path(a.out); out.parent.mkdir(parents=True,exist_ok=True)
 strip=Image.new('RGBA',(base.width*a.frames,base.height))
 for i,f in enumerate(fs): strip.alpha_composite(f,(i*base.width,0))
 strip.save(str(out)+'_strip.png'); fs[0].save(str(out)+'_anim.gif',save_all=True,append_images=fs[1:],duration=100,loop=0,disposal=2)
 Image.fromarray(m*255).save(str(out)+'_mask.png')
 comps=[]
 for i in [0,3,6,9]:
  comp=base.copy(); comp.alpha_composite(fs[i]); bg=Image.new('RGBA',base.size,(68,68,68,255)); bg.alpha_composite(comp); comps.append(bg.convert('RGB'))
 sheet=Image.new('RGB',(base.width*4,base.height))
 for i,c in enumerate(comps): sheet.paste(c,(i*base.width,0))
 sheet.resize((base.width*8,base.height*2)).save(str(out)+'_contact.jpg')
 print(f'Mask pixels={int(m.sum())}; output={out}')
if __name__=='__main__': main()
