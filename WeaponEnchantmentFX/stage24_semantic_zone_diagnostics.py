from PIL import Image, ImageDraw
import numpy as np, os, csv, math
ROOT='/mnt/data/pwfx_stage2/stage21_extracted/sprites/composite'
OUT='/mnt/data/pwfx_stage2/stage24'
FILES=[('female_mainhand_dagger.png',11,9),('female_mainhand_greatstaff.png',11,9),('female_mainhand_crossbow.png',5,4),('male_mainhand_battleaxe.png',11,9)]
THRESH=8; MINCOMP=3

def components(mask):
 h,w=mask.shape; seen=np.zeros_like(mask,bool); comps=[]
 for y,x in zip(*np.where(mask)):
  if seen[y,x]: continue
  stack=[(y,x)]; seen[y,x]=1; pts=[]
  while stack:
   yy,xx=stack.pop(); pts.append((yy,xx))
   for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
    ny,nx=yy+dy,xx+dx
    if 0<=ny<h and 0<=nx<w and mask[ny,nx] and not seen[ny,nx]: seen[ny,nx]=1; stack.append((ny,nx))
  if len(pts)>=MINCOMP: comps.append(pts)
 return comps

def analyze(cell):
 a=np.array(cell.getchannel('A')); m=a>THRESH; pts=[]
 for c in components(m): pts.extend(c)
 if len(pts)<4:return None
 p=np.array([(x,y) for y,x in pts],float); center=p.mean(0); q=p-center
 cov=np.cov(q.T); vals,vec=np.linalg.eigh(cov); axis=vec[:,np.argmax(vals)]; axis/=np.linalg.norm(axis)
 if axis[1]<0: axis=-axis
 perp=np.array([-axis[1],axis[0]]); proj=q@axis; cross=q@perp
 bins=np.linspace(proj.min(),proj.max(),11); widths=[]; counts=[]
 for i in range(10):
  z=(proj>=bins[i])&(proj<(bins[i+1] if i<9 else bins[i+1]+1e-8))
  widths.append(float(np.percentile(cross[z],95)-np.percentile(cross[z],5)) if z.sum() else 0); counts.append(int(z.sum()))
 mx=max(widths) or 1
 wide=[i for i,w in enumerate(widths) if w>=.70*mx and counts[i]>=max(2,len(pts)//100)]
 return dict(area=len(pts),axis_angle=math.degrees(math.atan2(axis[1],axis[0])),widths=widths,counts=counts,wide_bins=wide,mask=m,center=center,axis=axis,bins=bins)

rows=[]
for fn,cols,rr in FILES:
 im=Image.open(os.path.join(ROOT,fn)).convert('RGBA'); cw,ch=im.width//cols,im.height//rr
 contact=Image.new('RGB',(cols*160,rr*160),(24,24,24)); d=ImageDraw.Draw(contact); idx=0
 for row in range(rr):
  for col in range(cols):
   cell=im.crop((col*cw,row*ch,(col+1)*cw,(row+1)*ch)); an=analyze(cell)
   if an:
    pix=np.zeros((cell.height,cell.width,4),dtype=np.uint8); pix[:,:,:3]=22; pix[:,:,3]=255; pix[an['mask']]=[245,210,65,255]
    vis=Image.fromarray(pix); dd=ImageDraw.Draw(vis)
    for b in an['wide_bins']:
     t=(an['bins'][b]+an['bins'][b+1])/2; xy=an['center']+an['axis']*t
     dd.ellipse((xy[0]-4,xy[1]-4,xy[0]+4,xy[1]+4),fill=(255,70,30,255))
    rows.append({'atlas':fn,'cell':idx,'row':row,'col':col,'mask_area':an['area'],'axis_angle_deg':round(an['axis_angle'],1),'width_profile':';'.join(f'{v:.1f}' for v in an['widths']),'wide_bins':';'.join(map(str,an['wide_bins'])),'wide_zone_fraction':round(len(an['wide_bins'])/10,2)})
    vis.thumbnail((145,145)); x=col*160+5;y=row*160+5;contact.paste(vis.convert('RGB'),(x,y)); d.text((x,y+145),f'{idx} A{an["area"]} W{len(an["wide_bins"])}',fill='white')
   idx+=1
 contact.save(os.path.join(OUT,fn.replace('.png','_stage24_zone_map.jpg')),quality=90)
with open(os.path.join(OUT,'stage24_zone_metrics.csv'),'w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print('cells analyzed',len(rows))
