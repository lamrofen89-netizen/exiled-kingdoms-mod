#!/usr/bin/env python3
"""Stage 2: fixed-grid weapon atlas slicing and alpha diagnostics.

Empirical grid hypothesis: 140x140 cells in supplied composite mainhand/offhand
atlases. This tool generates per-cell alpha threshold masks and contact sheets.
Masks are diagnostics only; weapon-vs-shadow classification is not solved.
"""
import argparse, zipfile, os, json, math
from PIL import Image, ImageDraw
import numpy as np
CELL=140
THRESHOLDS=(32,64,96,128,160,192,224)
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('archive'); ap.add_argument('--out',required=True)
 ap.add_argument('--names',nargs='*',help='optional filename substring filters')
 args=ap.parse_args(); os.makedirs(args.out,exist_ok=True)
 z=zipfile.ZipFile(args.archive)
 entries=[n for n in z.namelist() if n.startswith('sprites/') and n.lower().endswith('.png') and ('mainhand' in n or 'offhand' in n)]
 if args.names: entries=[n for n in entries if any(f in os.path.basename(n) for f in args.names)]
 index=[]
 for entry in entries:
  img=Image.open(z.open(entry)).convert('RGBA'); w,h=img.size
  if w%CELL or h%CELL:
   index.append({'file':entry,'size':[w,h],'status':'non-divisible-grid'}); continue
  cols,rows=w//CELL,h//CELL; stem=os.path.basename(entry).replace('.png',''); outdir=os.path.join(args.out,stem); os.makedirs(outdir,exist_ok=True)
  occupied=[]; tiles=[]
  for r in range(rows):
   for c in range(cols):
    crop=img.crop((c*CELL,r*CELL,(c+1)*CELL,(r+1)*CELL)); a=np.array(crop)[:,:,3]
    if (a>0).any():
     bbox=Image.fromarray(a).getbbox()
     occupied.append({'row':r,'col':c,'bbox_alpha_nonzero':list(bbox),'alpha_nonzero':int((a>0).sum()),'alpha_max':int(a.max()),'alpha_mean_nonzero':float(a[a>0].mean()),'threshold_counts':{str(t):int((a>=t).sum()) for t in THRESHOLDS}})
     tiles.append((r,c,crop))
     for t in (64,128,192):
      mask=Image.fromarray(np.where(a>=t,255,0).astype('uint8'),'L')
      m=Image.new('RGBA',(CELL,CELL),(255,255,255,0)); m.putalpha(mask); m.save(os.path.join(outdir,f'cell_{r:02d}_{c:02d}_alpha{t}.png'))
  tile=220; ncol=4; nrow=math.ceil(len(tiles)/ncol); sheet=Image.new('RGB',(ncol*tile,nrow*tile),(38,38,38)); draw=ImageDraw.Draw(sheet)
  for i,(r,c,crop) in enumerate(tiles):
   x=(i%ncol)*tile; y=(i//ncol)*tile; draw.text((x+4,y+4),f'cell {r},{c}',fill='white')
   crop.thumbnail((180,180)); sheet.paste(crop,(x+20,y+26),crop)
  sheet.save(os.path.join(outdir,'contact_alpha.png'))
  report={'archive_entry':entry,'size':[w,h],'cell_px':CELL,'grid':[cols,rows],'occupied_cells':len(occupied),'cells':occupied,'note':'Empirical grid; alpha masks are diagnostic and not weapon-vs-shadow labels.'}
  json.dump(report,open(os.path.join(outdir,'grid_report.json'),'w'),indent=2)
  index.append({'file':entry,'size':[w,h],'grid':[cols,rows],'occupied_cells':len(occupied),'output':outdir,'status':'processed'})
 json.dump(index,open(os.path.join(args.out,'index.json'),'w'),indent=2)
 print(f'Processed {sum(x.get("status")=="processed" for x in index)} atlas(es). Index: {args.out}/index.json')
if __name__=='__main__': main()
