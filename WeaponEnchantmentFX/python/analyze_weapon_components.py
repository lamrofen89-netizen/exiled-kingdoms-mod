#!/usr/bin/env python3
"""Stage 3: frame-wise connected-component and RGB/alpha diagnostics.
This is diagnostic tooling, not a weapon/shadow classifier.
"""
import argparse, zipfile, os, json, math, csv
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
CELL=140
def components(crop, alpha_min):
 arr=np.asarray(crop.convert('RGBA')); rgb=arr[:,:,:3]; a=arr[:,:,3]
 labels,n=ndimage.label(a>=alpha_min,structure=np.ones((3,3),dtype=np.uint8))
 out=[]
 for label in range(1,n+1):
  yy,xx=np.where(labels==label)
  if len(xx)<2: continue
  pix=rgb[yy,xx].astype(np.float32); av=a[yy,xx].astype(np.float32)
  lum=pix@np.array([.299,.587,.114])
  out.append({'area':int(len(xx)),'bbox':[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)],
   'rgb_mean':[round(float(x),2) for x in pix.mean(axis=0)],'luminance_mean':round(float(lum.mean()),2),
   'luminance_median':round(float(np.median(lum)),2),'alpha_mean':round(float(av.mean()),2),
   'near_black_fraction':round(float((lum<=8).mean()),3),'low_luma_fraction':round(float((lum<=24).mean()),3)})
 return sorted(out,key=lambda x:x['area'],reverse=True)
def enhanced(crop, boost):
 arr=np.asarray(crop.convert('RGBA')).copy()
 arr[:,:,:3]=np.clip(arr[:,:,:3].astype(np.float32)*boost,0,255).astype(np.uint8)
 return Image.fromarray(arr)
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('archive'); ap.add_argument('--out',required=True); ap.add_argument('--names',nargs='*')
 ap.add_argument('--alpha-min',type=int,default=1); ap.add_argument('--boost',type=float,default=5.0)
 args=ap.parse_args(); os.makedirs(args.out,exist_ok=True)
 z=zipfile.ZipFile(args.archive)
 files=[n for n in z.namelist() if n.startswith('sprites/composite/') and n.endswith('.png') and ('mainhand' in n or 'offhand' in n)]
 if args.names: files=[n for n in files if any(k in os.path.basename(n) for k in args.names)]
 index=[]
 for fn in files:
  im=Image.open(z.open(fn)).convert('RGBA'); w,h=im.size
  if w%CELL or h%CELL: index.append({'file':fn,'status':'grid-invalid','size':[w,h]}); continue
  cols,rows=w//CELL,h//CELL; stem=os.path.basename(fn)[:-4]; folder=os.path.join(args.out,stem); os.makedirs(folder,exist_ok=True)
  frames=[]; per_frame=[]
  for r in range(rows):
   for c in range(cols):
    crop=im.crop((c*CELL,r*CELL,(c+1)*CELL,(r+1)*CELL))
    if not (np.asarray(crop)[:,:,3]>0).any(): continue
    comps=components(crop,args.alpha_min); per_frame.append({'row':r,'col':c,'components':comps}); frames.append((r,c,crop))
  tw=180; nc=5; nr=math.ceil(len(frames)/nc); sheet=Image.new('RGB',(nc*tw,nr*tw),(32,32,32)); draw=ImageDraw.Draw(sheet)
  for i,(r,c,crop) in enumerate(frames):
   x=(i%nc)*tw;y=(i//nc)*tw; draw.text((x+3,y+3),f'{r},{c}',fill='white')
   bb=crop.getbbox(); tight=crop.crop(bb) if bb else crop
   vis=enhanced(tight,args.boost); vis.thumbnail((150,145),Image.Resampling.NEAREST)
   sheet.paste(vis,(x+15,y+25),vis)
  sheet.save(os.path.join(folder,'enhanced_contact.jpg'),quality=94)
  report={'file':fn,'size':[w,h],'grid':[cols,rows],'cell_px':CELL,'alpha_min':args.alpha_min,'rgb_boost':args.boost,'frames':per_frame,
   'warning':'Connected components/features are diagnostic. Do not treat near-black as shadow or bright as weapon without visual validation.'}
  json.dump(report,open(os.path.join(folder,'components.json'),'w'),indent=2)
  with open(os.path.join(folder,'components.csv'),'w',newline='') as f:
   writer=csv.writer(f); writer.writerow(['row','col','component','area','bbox','rgb_mean','luma_mean','luma_median','alpha_mean','near_black_fraction','low_luma_fraction'])
   for fr in per_frame:
    for i,co in enumerate(fr['components']):
     writer.writerow([fr['row'],fr['col'],i+1,co['area'],co['bbox'],co['rgb_mean'],co['luminance_mean'],co['luminance_median'],co['alpha_mean'],co['near_black_fraction'],co['low_luma_fraction']])
  index.append({'file':fn,'status':'processed','occupied_frames':len(frames),'grid':[cols,rows],'output':folder})
 json.dump(index,open(os.path.join(args.out,'index.json'),'w'),indent=2)
 print('Processed',sum(x.get('status')=='processed' for x in index),'atlas(s)')
if __name__=='__main__': main()
