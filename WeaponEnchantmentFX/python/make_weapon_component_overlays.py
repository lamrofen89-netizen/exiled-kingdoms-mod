#!/usr/bin/env python3
"""Stage 4: component-ID overlay contact sheets for manual shadow review."""
import argparse,zipfile,os,math
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
CELL=140
PALETTE=[(255,60,60),(50,255,90),(60,170,255),(255,220,40),(255,80,240),(50,255,255)]
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('archive'); ap.add_argument('--out',required=True); ap.add_argument('--names',nargs='*')
 ap.add_argument('--alpha-min',type=int,default=1); ap.add_argument('--boost',type=float,default=5)
 args=ap.parse_args(); os.makedirs(args.out,exist_ok=True)
 z=zipfile.ZipFile(args.archive)
 files=[n for n in z.namelist() if n.startswith('sprites/composite/') and n.endswith('.png') and ('mainhand' in n or 'offhand' in n)]
 if args.names: files=[n for n in files if any(k in os.path.basename(n) for k in args.names)]
 for fn in files:
  im=Image.open(z.open(fn)).convert('RGBA'); w,h=im.size
  if w%CELL or h%CELL: continue
  frames=[]
  for r in range(h//CELL):
   for c in range(w//CELL):
    crop=im.crop((c*CELL,r*CELL,(c+1)*CELL,(r+1)*CELL)); arr=np.asarray(crop)
    alpha=arr[:,:,3]
    if not (alpha>0).any(): continue
    labels,n=ndimage.label(alpha>=args.alpha_min,structure=np.ones((3,3),dtype=np.uint8))
    base=arr.copy(); base[:,:,:3]=np.clip(base[:,:,:3].astype(float)*args.boost,0,255).astype(np.uint8)
    for lab in range(1,n+1):
     yy,xx=np.where(labels==lab)
     if len(xx)<2: continue
     color=PALETTE[(lab-1)%len(PALETTE)]
     base[yy,xx,:3]=np.clip(base[yy,xx,:3]*.25+np.array(color)*.75,0,255).astype(np.uint8)
    vis=Image.fromarray(base); bb=vis.getbbox()
    if bb: vis=vis.crop(bb)
    vis.thumbnail((150,150),Image.Resampling.NEAREST)
    frames.append((r,c,vis,n))
  nc=5; cell=200; nr=math.ceil(len(frames)/nc)
  sheet=Image.new('RGB',(nc*cell,nr*cell),(28,28,28)); d=ImageDraw.Draw(sheet)
  for i,(r,c,vis,n) in enumerate(frames):
   x=(i%nc)*cell;y=(i//nc)*cell
   d.text((x+3,y+3),f'{r},{c} components={n}',fill='white')
   sheet.paste(vis,(x+20,y+30),vis)
  stem=os.path.basename(fn)[:-4]; sheet.save(os.path.join(args.out,stem+'_component_overlay.jpg'),quality=94)
 print('Overlay sheets:',len(files))
if __name__=='__main__': main()
