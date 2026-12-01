#!/usr/bin/env python3
"""Stage 5 exploratory component-pair geometry diagnostics. Heuristic only."""
import argparse,zipfile,json,csv,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
CELL=140
GRID={(1260,1540):(9,11),(560,700):(4,5)}
def describe(labels, rgb, alpha):
 out=[]
 for i in range(1,labels.max()+1):
  ys,xs=np.where(labels==i)
  if len(xs)<3: continue
  pix=rgb[ys,xs]; lum=pix[:,0]*.299+pix[:,1]*.587+pix[:,2]*.114
  out.append(dict(id=int(i),area=len(xs),bbox=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)],cx=float(xs.mean()),cy=float(ys.mean()),w=int(xs.max()-xs.min()+1),h=int(ys.max()-ys.min()+1),luma=float(lum.mean())))
 return out
def gap(a,b):
 x0,y0,x1,y1=a['bbox']; X0,Y0,X1,Y1=b['bbox']
 dx=max(0,X0-x1,x0-X1); dy=max(0,Y0-y1,y0-Y1)
 return math.hypot(dx,dy)
def scorepair(a,b):
 dark,bright=(a,b) if a['luma']<=b['luma'] else (b,a)
 g=gap(dark,bright); sep=max(0,min(1,(bright['luma']-dark['luma'])/70)); darkness=max(0,min(1,(32-dark['luma'])/32)); close=max(0,1-g/48); balance=min(dark['area'],bright['area'])/max(dark['area'],bright['area'])
 score=100*(.32*sep+.22*darkness+.26*close+.12*balance+.08)
 return score,dark,bright,g
def run(im,name,threshold):
 cols,rows=GRID.get(im.size,(im.width//CELL,im.height//CELL)); frames=[]
 for r in range(rows):
  for c in range(cols):
   crop=im.crop((c*CELL,r*CELL,(c+1)*CELL,(r+1)*CELL)).convert('RGBA')
   a=np.array(crop); mask=a[:,:,3]>=threshold
   if not mask.any(): continue
   labels,n=ndimage.label(mask,structure=np.ones((3,3),int)); comps=describe(labels,a[:,:,:3],a[:,:,3]); pairs=[]
   for i,x in enumerate(comps):
    for y in comps[i+1:]:
     s,d,b,g=scorepair(x,y)
     if g<=80:pairs.append(dict(score=round(s,2),gap=round(g,2),dark=d,bright=b,offset=[round(b['cx']-d['cx'],2),round(b['cy']-d['cy'],2)]))
   pairs.sort(key=lambda p:p['score'],reverse=True)
   frames.append(dict(row=r,col=c,count=len(comps),components=comps,pairs=pairs[:3]))
 return dict(name=name,size=list(im.size),grid=[cols,rows],threshold=threshold,frames=frames)
def overlay(im,data,path):
 cols,rows=data['grid']; out=Image.new('RGB',(cols*CELL,rows*CELL),(30,30,30)); draw=ImageDraw.Draw(out)
 for f in data['frames']:
  c,r=f['col'],f['row']; cell=im.crop((c*CELL,r*CELL,(c+1)*CELL,(r+1)*CELL)).convert('RGB')
  arr=np.asarray(cell).astype(float); cell=Image.fromarray(np.clip(arr*3,0,255).astype('uint8')).convert('RGBA')
  if f['pairs']:
   p=f['pairs'][0]
   for comp,color in [(p['dark'],(30,180,255,190)),(p['bright'],(255,60,80,190))]:
    x0,y0,x1,y1=comp['bbox']; layer=Image.new('RGBA',(CELL,CELL)); d=ImageDraw.Draw(layer);d.rectangle((x0,y0,x1-1,y1-1),outline=color,width=2);d.ellipse((int(comp['cx'])-3,int(comp['cy'])-3,int(comp['cx'])+3,int(comp['cy'])+3),fill=color);cell=Image.alpha_composite(cell,layer)
  out.paste(cell.convert('RGB'),(c*CELL,r*CELL));label=f"{r},{c} n={f['count']}"; 
  if f['pairs']:label+=f" S={f['pairs'][0]['score']:.0f}"
  draw.rectangle((c*CELL,r*CELL,c*CELL+80,r*CELL+12),fill='black');draw.text((c*CELL+2,r*CELL+1),label,fill='white')
 out.save(path)
def main():
 p=argparse.ArgumentParser();p.add_argument('sprites_zip');p.add_argument('--out',default='stage5');p.add_argument('--names',default='dagger,crossbow,axe,hammer,staff,wand');p.add_argument('--alpha',type=int,default=1);a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(a.sprites_zip) as z:
  files=[n for n in z.namelist() if n.startswith('sprites/composite/') and n.endswith('.png')]
  chosen=[]
  for key in a.names.split(','):
   hits=[n for n in files if key in Path(n).stem and 'male_mainhand_' in n and 'female' not in n]
   if hits:chosen.append(hits[0])
  for n in chosen:
   im=Image.open(z.open(n)).convert('RGBA');d=run(im,Path(n).stem,a.alpha);folder=out/Path(n).stem;folder.mkdir(exist_ok=True);(folder/'geometry.json').write_text(json.dumps(d,indent=2))
   rows=[]
   for f in d['frames']:
    for rank,pair in enumerate(f['pairs'],1):rows.append(dict(row=f['row'],col=f['col'],rank=rank,score=pair['score'],gap=pair['gap'],offset_x=pair['offset'][0],offset_y=pair['offset'][1],dark_area=pair['dark']['area'],bright_area=pair['bright']['area'],dark_luma=pair['dark']['luma'],bright_luma=pair['bright']['luma']))
   with open(folder/'candidate_pairs.csv','w',newline='') as fp:
    w=csv.DictWriter(fp,fieldnames=rows[0].keys() if rows else ['row']);w.writeheader();w.writerows(rows)
   overlay(im,d,folder/'pair_geometry_overlay.jpg');print(Path(n).stem,len(d['frames']),len(rows))
if __name__=='__main__':main()
