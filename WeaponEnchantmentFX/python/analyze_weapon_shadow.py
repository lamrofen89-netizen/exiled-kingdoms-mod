#!/usr/bin/env python3
"""Experimental weapon-vs-shadow mask candidates from RGBA composite atlases.

Emits competing masks; no single luminance rule is asserted as correct.
"""
from pathlib import Path
import argparse, json, csv
import numpy as np
from PIL import Image

def candidate_masks(a, alpha_min=8):
    rgb=a[:,:,:3].astype(np.float32); alpha=a[:,:,3].astype(np.float32)
    lum=rgb.mean(axis=2); chroma=rgb.max(axis=2)-rgb.min(axis=2)
    vis=alpha>=alpha_min; vals=lum[vis]
    q=np.percentile(vals,[20,35,50,65,80]) if len(vals) else np.zeros(5)
    masks={
      'alpha_only':vis,
      'alpha_lum_12':vis&(lum>=12),
      'alpha_lum_24':vis&(lum>=24),
      'alpha_lum_40':vis&(lum>=40),
      'alpha_lum_60':vis&(lum>=60),
      'alpha_chroma_12':vis&(chroma>=12),
      'alpha_lum_or_chroma':vis&((lum>=24)|(chroma>=18)),
      'adaptive_q35':vis&(lum>=q[1]),
      'adaptive_q50':vis&(lum>=q[2]),
      'adaptive_q65':vis&(lum>=q[3]),
    }
    return masks,{'lum_percentiles':q.tolist(),'visible_pixels':int(vis.sum()),'alpha_min':alpha_min}

def bbox(mask):
    y,x=np.where(mask)
    return None if len(x)==0 else [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]

def process(path,outdir,alpha_min):
    a=np.asarray(Image.open(path).convert('RGBA')); masks,meta=candidate_masks(a,alpha_min)
    stem=path.stem; d=outdir/stem; d.mkdir(parents=True,exist_ok=True)
    meta.update({'file':path.name,'size':[int(a.shape[1]),int(a.shape[0])]})
    for name,m in masks.items():
        Image.fromarray((m*255).astype(np.uint8)).save(d/f'{name}.png')
        meta[name+'_bbox']=bbox(m);meta[name+'_count']=int(m.sum())
    # Diagnostic image: contrast-stretched grayscale RGB on black, alpha shown separately.
    rgb=a[:,:,:3].astype(np.float32);alpha=a[:,:,3].astype(np.float32)
    lum=rgb.mean(2); visible=alpha>0
    low,high=np.percentile(lum[visible],[2,98]) if visible.any() else (0,255)
    if high<=low:high=low+1
    stretch=np.clip((lum-low)*255/(high-low),0,255).astype(np.uint8)
    Image.fromarray(stretch,'L').save(d/'contrast_luminance.png')
    Image.fromarray(alpha.astype(np.uint8),'L').save(d/'alpha.png')
    (d/'metrics.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    return meta,d

def main():
    ap=argparse.ArgumentParser();ap.add_argument('input',type=Path);ap.add_argument('--out',type=Path,default=Path('shadow_mask_candidates'));ap.add_argument('--alpha-min',type=int,default=8);args=ap.parse_args()
    files=sorted(args.input.rglob('*.png')) if args.input.is_dir() else [args.input]
    args.out.mkdir(parents=True,exist_ok=True);summary=[]
    for p in files:
        m,_=process(p,args.out,args.alpha_min);summary.append(m)
    (args.out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    with (args.out/'summary.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['file','visible_pixels','alpha_only','lum12','lum24','lum40','lum60','adaptive_q35','adaptive_q50','adaptive_q65'])
        for m in summary:w.writerow([m['file'],m['visible_pixels'],m['alpha_only_count'],m['alpha_lum_12_count'],m['alpha_lum_24_count'],m['alpha_lum_40_count'],m['alpha_lum_60_count'],m['adaptive_q35_count'],m['adaptive_q50_count'],m['adaptive_q65_count']])
    print(f'Processed {len(summary)} images. Candidate masks are diagnostic, not validated.')
if __name__=='__main__':main()
