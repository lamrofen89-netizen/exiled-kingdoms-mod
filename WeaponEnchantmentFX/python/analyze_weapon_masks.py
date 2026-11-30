#!/usr/bin/env python3
"""Alpha-mask geometry inventory for transparent sprite atlases. Pillow + NumPy required."""
from pathlib import Path
import argparse,json,csv
from PIL import Image
import numpy as np
def runs(bits):
 out=[]; start=None
 for i,b in enumerate(bits):
  if b and start is None:start=i
  elif not b and start is not None:out.append([start,i]);start=None
 if start is not None:out.append([start,len(bits)])
 return out
def analyze(p,threshold=8):
 im=Image.open(p).convert('RGBA'); a=np.asarray(im)[:,:,3]; m=a>=threshold; y,x=np.where(m)
 bbox=None if not len(x) else [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]
 comps=[]
 try:
  import cv2
  n,labels,stats,cent=cv2.connectedComponentsWithStats(m.astype(np.uint8),8)
  for i in range(1,n):
   xx,yy,w,h,area=stats[i]
   if area>=2: comps.append(dict(x=int(xx),y=int(yy),w=int(w),h=int(h),area=int(area),cx=round(float(cent[i][0]),2),cy=round(float(cent[i][1]),2)))
 except ImportError: pass
 comps.sort(key=lambda c:c['area'],reverse=True)
 return dict(file=str(p),width=im.width,height=im.height,bbox=bbox,alpha_threshold=threshold,pixel_count=int(m.sum()),alpha_fraction=float(m.mean()),row_runs=runs(m.any(axis=1)),column_runs=runs(m.any(axis=0)),components=comps[:500])
def main():
 ap=argparse.ArgumentParser();ap.add_argument('input',type=Path);ap.add_argument('--out',type=Path,default=Path('weapon_fx_analysis'));ap.add_argument('--threshold',type=int,default=8);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 files=[a.input] if a.input.is_file() else sorted(a.input.rglob('*.png')); records=[]
 for p in files:
  r=analyze(p,a.threshold);records.append(r);(a.out/(p.stem+'.json')).write_text(json.dumps(r,indent=2),encoding='utf-8')
 (a.out/'summary.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
 with (a.out/'summary.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow(['file','width','height','bbox','pixels','alpha_fraction','components','largest_component_area'])
  for r in records:w.writerow([r['file'],r['width'],r['height'],r['bbox'],r['pixel_count'],r['alpha_fraction'],len(r['components']),r['components'][0]['area'] if r['components'] else 0])
 print(f'Analyzed {len(records)} images -> {a.out}')
if __name__=='__main__':main()
