from PIL import Image, ImageDraw
import numpy as np, os, csv, math
from scipy.ndimage import label, gaussian_filter, binary_dilation, distance_transform_edt

ROOT='/mnt/data/pwfx_stage2/stage21_extracted/sprites/composite'
OUT='/mnt/data/pwfx_stage2/stage26'
FILES=[('female_mainhand_dagger.png',11,9),('female_mainhand_greatstaff.png',11,9),('female_mainhand_crossbow.png',5,4),('male_mainhand_battleaxe.png',11,9)]
STRATEGIES=['uniform','broad','endpoint','hybrid']

def analyze(alpha):
    raw=alpha>8; lab,n=label(raw); cnt=np.bincount(lab.ravel()); cnt[0]=0
    mask=np.zeros_like(raw)
    for i in range(1,len(cnt)):
        if cnt[i]>=3: mask|=(lab==i)
    coords=np.argwhere(mask)
    if len(coords)<4:return None
    xy=coords[:,::-1].astype(float); center=xy.mean(0); q=xy-center
    vals,vec=np.linalg.eigh(np.cov(q.T)); axis=vec[:,np.argmax(vals)]; axis/=np.linalg.norm(axis)
    if axis[1]<0:axis=-axis
    perp=np.array([-axis[1],axis[0]]); proj=q@axis; cross=q@perp
    bins=np.linspace(proj.min(),proj.max(),11); widths=[]; counts=[]
    for b in range(10):
        z=(proj>=bins[b])&(proj<(bins[b+1] if b<9 else bins[b+1]+1e-8))
        widths.append(np.percentile(cross[z],95)-np.percentile(cross[z],5) if z.sum() else 0); counts.append(int(z.sum()))
    maxw=max(widths) or 1; broad=np.zeros(len(coords),bool)
    for b in range(10):
        if widths[b]>=.7*maxw and counts[b]>=max(2,len(coords)//100):
            broad|=(proj>=bins[b])&(proj<(bins[b+1] if b<9 else bins[b+1]+1e-8))
    endpoints=(proj<=proj.min()+.2*(proj.max()-proj.min()))|(proj>=proj.max()-.2*(proj.max()-proj.min()))
    return mask,coords,axis,broad,endpoints

def select(coords,broad,endpoints,strategy,seed,n):
    rng=np.random.default_rng(seed); pool=np.arange(len(coords))
    if strategy=='broad':pool=pool[broad]
    elif strategy=='endpoint':pool=pool[endpoints]
    elif strategy=='hybrid':
        a=pool[broad]; b=pool[~broad]; n1=int(n*.65); n2=n-n1; chunks=[]
        if len(a):chunks.append(rng.choice(a,size=max(1,n1),replace=len(a)<n1))
        if len(b):chunks.append(rng.choice(b,size=max(1,n2),replace=len(b)<n2))
        chosen=np.concatenate(chunks) if chunks else pool
        return coords[chosen[:n]]
    if not len(pool):pool=np.arange(len(coords))
    return coords[rng.choice(pool,size=n,replace=len(pool)<n)]

def render(mask,anchors,axis,seed,height,spread,intensity):
    h,w=mask.shape; rng=np.random.default_rng(seed); m=mask.astype(bool); yy,xx=np.mgrid[0:h,0:w]
    attach=binary_dilation(m,iterations=max(1,spread//4)); dist=distance_transform_edt(~attach)
    glow=gaussian_filter(np.exp(-(dist/max(1.5,spread*.45))**2)*.12,sigma=.7)
    tongue=np.zeros((h,w),np.float32); ang=math.atan2(axis[1],axis[0]); ax=np.array([math.cos(ang),math.sin(ang)])
    for y,x in anchors:
        ht=int(rng.integers(max(3,height//2),height+1)); wid=int(rng.integers(1,max(2,spread//3+1)))
        sway=int(np.sin(x*.12+y*.06)*spread*.3+rng.integers(-max(1,spread//2),max(2,spread//2+1)))
        offset=ax[0]*rng.normal(0,spread*.55); tx=int(np.clip(x+sway+offset,0,w-1))
        ty=max(0,y-ht); midy=max(0,y-int(ht*.5)); midx=int(np.clip(x+offset*.3,0,w-1))
        lay=Image.new('L',(w,h)); d=ImageDraw.Draw(lay)
        d.polygon([(x-wid,y),(x+wid,y),(midx+wid,midy),(tx,ty),(midx-wid,midy)],fill=int(rng.integers(130,230)))
        tongue=np.maximum(tongue,np.asarray(lay,dtype=np.float32)/255)
    noise=gaussian_filter(rng.random((h,w)),sigma=(1,.7)); flick=.8+.2*np.sin(xx*.1+yy*.07)
    body=np.clip(np.maximum(tongue,glow*.6)*(0.72+.35*noise)*flick,0,1)
    core=gaussian_filter(m.astype(np.float32),sigma=(.4,.6))*flick
    t=np.clip(body*.8+core*.65,0,1); r=np.clip(170+85*t,0,255); g=np.clip(35+200*t**1.25,0,255); b=np.clip(8+28*(1-t),0,255)
    hot=np.clip(core*.6,0,1); r=np.maximum(r,255*hot); g=np.maximum(g,245*hot); b=np.maximum(b,135*hot)
    a=np.clip((body*.48+glow*.1+core*.22)*intensity,0,.62)
    return Image.fromarray(np.stack([r,g,b,a*255],axis=2).astype('uint8'),'RGBA')

rows=[]
for fn,cols,rr in FILES:
    atlas=Image.open(os.path.join(ROOT,fn)).convert('RGBA'); cw,ch=atlas.width//cols,atlas.height//rr
    sheets={s:Image.new('RGB',(cols*160,rr*160),(24,24,24)) for s in STRATEGIES}; idx=0
    for row in range(rr):
        for col in range(cols):
            cell=atlas.crop((col*cw,row*ch,(col+1)*cw,(row+1)*ch)); an=analyze(np.array(cell.getchannel('A')))
            if an:
                mask,coords,center_axis,broad,endpoints=an; area=int(mask.sum()); n=max(3,min(55,int(area*.12)))
                height=int(np.clip(8+1.25*np.sqrt(area),8,30)); spread=int(np.clip(1+.35*np.sqrt(area),2,8)); intensity=float(np.clip(.72+.18*np.sqrt(area/250),.72,.90))
                for s in STRATEGIES:
                    anchors=select(coords,broad,endpoints,s,1000+idx,n); ov=render(mask,anchors,center_axis,1000+idx,height,spread,intensity)
                    comp=cell.copy(); comp.alpha_composite(ov); bg=Image.new('RGBA',cell.size,(45,45,45,255)); bg.alpha_composite(comp)
                    vis=bg.convert('RGB').resize((145,145)); x=col*160+5;y=row*160+5;sheets[s].paste(vis,(x,y)); ImageDraw.Draw(sheets[s]).text((x,y+145),f'{idx} A{area}',fill='white')
                    aa=np.array(ov.getchannel('A')); eligible=(broad.sum()/area if s=='broad' else endpoints.sum()/area if s=='endpoint' else 1)
                    rows.append(dict(atlas=fn,cell=idx,strategy=s,mask_area=area,anchors=len(anchors),eligible_fraction=round(float(eligible),4),overlay_alpha_sum=int(aa.sum()),overlay_pixels_alpha_gt8=int((aa>8).sum()),adaptive_height=height,spread=spread,intensity=round(intensity,4)))
            idx+=1
    for s in STRATEGIES:sheets[s].save(os.path.join(OUT,fn.replace('.png','')+'_'+s+'_stage26.jpg'),quality=92)
with open(os.path.join(OUT,'stage26_metrics.csv'),'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print('Rows:',len(rows),'unique cells:',len(set((r['atlas'],r['cell']) for r in rows)))
for s in STRATEGIES:
    rs=[r for r in rows if r['strategy']==s]
    print(s,'mean alpha',round(np.mean([r['overlay_alpha_sum'] for r in rs])),'mean pixels alpha>8',round(np.mean([r['overlay_pixels_alpha_gt8'] for r in rs])),'eligible',round(np.mean([r['eligible_fraction'] for r in rs]),3))
