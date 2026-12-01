from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter
import os, zipfile

OUT='/mnt/data/pwfx_stage2/stage16'
W=H=140
N=12

def noise(rng, sigma):
    n=gaussian_filter(rng.normal(size=(H,W)),sigma)
    n/=max(n.std(),1e-6)
    return n

def gen(i, glow=False):
    rng=np.random.default_rng(20261201+i*109+(500 if glow else 0))
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    x=(xx-69.5)/70
    y=yy/139
    t=i/N*2*np.pi
    nlarge=noise(rng,8); nmid=noise(rng,3); nfine=noise(rng,1.3)
    drift=.10*np.sin(t+3*y)+.06*np.sin(2.2*t+6*y)+.035*nlarge
    center=drift
    base_width=.62*np.sqrt(np.clip(y,0,1))+.045
    edge_turb=(.11*nlarge+.055*nmid+.025*nfine)*(0.35+0.9*y)
    body=np.abs(x-center)<(base_width+edge_turb)
    tongue_union=np.zeros((H,W),np.float32)
    centers=[-.68,-.40,-.12,.18,.46,.70]
    for k,c in enumerate(centers):
        ph=t*1.1+k*1.25
        sway=.14*np.sin(ph)+.08*np.sin(ph*1.7)
        cx=c+sway*(.3+.7*y)+.06*nlarge
        tip=.05+.22*(.5+.5*np.sin(ph+.7*k))
        local_w=.055+.16*np.clip((y-tip)/(.85-tip+1e-5),0,1)
        tongue=np.exp(-((x-cx)/(local_w+1e-5))**2*1.7)
        tongue*=np.clip((y-tip)/(.14+1e-5),0,1)*(y>tip)
        tongue_union=np.maximum(tongue_union,tongue)
    mask=np.maximum(body.astype(np.float32)*.92,tongue_union*.9)
    mask=np.clip(mask+.16*nlarge+.11*nmid+.05*nfine,0,1)
    mask*=np.clip((y-.02)/.08,0,1)
    alpha=gaussian_filter(mask,sigma=1.0 if not glow else 3.2)
    if glow: alpha=np.clip(alpha*.24,0,1)
    core_width=.18+.25*y
    core=np.exp(-(x/(core_width+.03*nmid))**2*2.4)*np.clip((y-.12)/.2,0,1)*np.clip((.88-y)/.3,0,1)
    core=np.clip(core,0,1)
    R=np.ones_like(y)
    G=.16+.62*y+.12*np.clip(nmid,-1,1)
    B=.012+.025*y
    if not glow:
        G=G*(1-core)+.98*core
        B=B*(1-core)+.65*core
        tipcool=np.clip((.3-y)/.3,0,1)
        G=G*(1-.18*tipcool)
    else:
        G=.28+.18*y
        B=np.ones_like(y)*.015
    rgba=np.stack([R,np.clip(G,0,1),np.clip(B,0,1),np.clip(alpha,0,1)],-1)
    return Image.fromarray((rgba*255).astype('uint8'),'RGBA')

if __name__=='__main__':
    for glow,name in [(False,'fire_small_procedural_v3.png'),(True,'fire_medium_procedural_v3.png')]:
        fs=[gen(i,glow) for i in range(N)]
        sheet=Image.new('RGBA',(W*N,H),(0,0,0,0))
        for i,f in enumerate(fs): sheet.alpha_composite(f,(i*W,0))
        sheet.save(os.path.join(OUT,name))
