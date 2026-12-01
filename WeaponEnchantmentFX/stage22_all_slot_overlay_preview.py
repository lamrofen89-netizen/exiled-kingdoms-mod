#!/usr/bin/env python3
"""Apply Stage19 v4 fire to each occupied atlas cell in representative weapon atlases."""
import zipfile,argparse,math,csv
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from generator_v4 import analyze_mask,fire
CELL=140
SAMPLES={'female_dagger':'sprites/composite/female_mainhand_dagger.png','female_greatstaff':'sprites/composite/female_mainhand_greatstaff.png','female_crossbow':'sprites/composite/female_mainhand_crossbow.png','male_battleaxe':'sprites/composite/male_mainhand_battleaxe.png'}
def main():
 p=argparse.ArgumentParser();p.add_argument('sprites_zip');p.add_argument('--out',default='stage22');p.add_argument('--threshold',type=int,default=8);p.add_argument('--min-component',type=int,default=3);p.add_argument('--height',type=int,default=22);p.add_argument('--spread',type=int,default=5);p.add_argument('--intensity',type=float,default=.9);p.add_argument('--axis-spread',action='store_true');a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True);z=zipfile.ZipFile(a.sprites_zip);metrics=[]
 for name,path in SAMPLES.items():
  atlas=Image.open(z.open(path)).convert('RGBA');tiles=[]
  for r in range(atlas.height//CELL):
   for c in range(atlas.width//CELL):
    src=atlas.crop((c*CELL,r*CELL,(c+1)*CELL,(r+1)*CELL));alpha=np.asarray(src)[:,:,3];mask,area,ncc,largest,angle,elong=analyze_mask(alpha,a.threshold,a.min_component,False)
    if not mask.any():continue
    overlay=fire(mask,0,a.height,a.spread,a.intensity,seed=1337+r*100+c,axis_angle=angle,axis_spread=a.axis_spread);comp=src.copy();comp.alpha_composite(overlay);bg=Image.new('RGBA',(CELL,CELL),(46,48,53,255));bg.alpha_composite(comp);tile=bg.convert('RGB').resize((CELL*2,CELL*2),Image.Resampling.NEAREST);d=ImageDraw.Draw(tile);d.rectangle((0,0,90,25),fill=(20,20,20));d.text((3,4),f'{r},{c}',fill='white');tiles.append(tile);metrics.append([name,path,r,c,area,ncc,largest,int(mask.sum()),round(angle,2),round(elong,3)])
  cw=280;cols=5;sheet=Image.new('RGB',(cols*cw,math.ceil(len(tiles)/cols)*cw),(32,34,38))
  for i,t in enumerate(tiles):sheet.paste(t,((i%cols)*cw,(i//cols)*cw))
  sheet.save(out/f'{name}_all_slots_fire.jpg',quality=92)
 with open(out/'stage22_slot_metrics.csv','w',newline='',encoding='utf-8') as f:w=csv.writer(f);w.writerow(['sample','atlas_path','row','column','raw_alpha_pixels','components','largest_component','kept_pixels','pca_angle','elongation']);w.writerows(metrics)
if __name__=='__main__':main()
