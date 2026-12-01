#!/usr/bin/env python3
"""Stage21 composite grid audit. Alpha only; no chronology inference."""
import zipfile, csv, argparse
from PIL import Image
CELL=140
def grid(im):
 im=im.convert('RGBA'); w,h=im.size
 if w%CELL or h%CELL:return None
 a=im.getchannel('A'); rows,cols=h//CELL,w//CELL
 return [[a.crop((c*CELL,r*CELL,(c+1)*CELL,(r+1)*CELL)).getbbox() is not None for c in range(cols)] for r in range(rows)]
def main():
 p=argparse.ArgumentParser();p.add_argument('sprites_zip');p.add_argument('--out',default='inventory.csv');p.add_argument('--actor',default='sprites/female_knight.png');a=p.parse_args()
 z=zipfile.ZipFile(a.sprites_zip); ref=grid(Image.open(z.open(a.actor))); rows=[]
 for n in z.namelist():
  if not(n.startswith('sprites/composite/') and n.endswith('.png')):continue
  im=Image.open(z.open(n));g=grid(im)
  if g is None: rows.append([n,im.width,im.height,'','','','NO_140_GRID']);continue
  rr,cc=len(g),len(g[0]); occ=sum(map(sum,g));match='N/A'
  if (rr,cc)==(len(ref),len(ref[0])):
   dif=sum(g[r][c]!=ref[r][c] for r in range(rr) for c in range(cc));match='EXACT' if dif==0 else f'DIFF_{dif}'
  rows.append([n,im.width,im.height,rr,cc,occ,match])
 with open(a.out,'w',newline='',encoding='utf-8') as f:w=csv.writer(f);w.writerow(['path','width','height','rows','columns','occupied_cells','actor_grid_match']);w.writerows(rows)
 print(f'{len(rows)} composites audited -> {a.out}')
if __name__=='__main__':main()
