# Original Peach wallpapers: thin sheets of light fanned over each other. Drawn from formulas, no source images.
# Usage: make-wallpapers.py OUTDIR [width]   (needs numpy and Pillow)
import sys, numpy as np
from PIL import Image
out=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 2560; H=W*9//16
y,x=np.mgrid[0:H,0:W].astype(np.float32); x=x/W; y=y/H
lin=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
def ramp(v,cols):
    cs=np.array([lin(c)**2.2 for c in cols]); p=np.linspace(0,1,len(cs)); v=np.clip(v,0,1)
    return np.stack([np.interp(v,p,cs[:,i]) for i in range(3)],-1).astype(np.float32)
def fan(img,cols,n,curve,light,strength,reach,flip=False):
    for k in range(n):
        t=k/(n-1); c=curve(x,t); d=(y-c)*(-1 if flip else 1)             # >0 is under this sheet's edge
        px=1.6/H; inside=np.clip(d/px+.5,0,1)
        body=np.exp(-np.maximum(d,0)/(reach*(.55+.9*t)))                  # fades out below the edge
        rim=np.exp(-np.maximum(d,0)/.0035)*(.35+.65*np.sin(3.1*x+5*t)**2) # bright rim
        col=ramp(t*.8+.22*np.sin(2.6*x+3.4*t)+.1,cols)
        fade=np.clip(1.15-np.abs(x-.5)*.25,0,1)
        a=(inside*body*strength*fade)[...,None]
        img=img*(1-a)+col*a
        if light: img=img*(1-.05*(inside*np.exp(-np.maximum(d,0)/.02))[...,None])
        img=img+(inside*rim*(.16 if light else .20))[...,None]*(ramp(np.full_like(x,.92),cols))
    return img
def finish(img,name):
    r=np.random.default_rng(1); a=np.clip(img,0,1)**(1/2.2)+r.normal(0,.0045,(H,W,1)); Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f'{out}/{name}.webp',quality=86,method=6)
def base(top,bot):
    v=np.clip(y+.15*(x-.5),0,1)[...,None]; return lin(top)**2.2*(1-v)+lin(bot)**2.2*v
# each curve: edge height (0 top, 1 bottom) along x; t runs from the back sheet to the front one
low=lambda x,t:1.02-.50*x**1.5+.44*t*(1-.75*x)+.085*np.sin(5.2*x-2.4*t+.6)*(1-.3*t)-.05
left=lambda x,t:-.06+.62*np.exp(-x*(3.1+2.6*t))*(1.15-t)+.05*np.sin(6*x+3*t)*np.exp(-2*x)
wave=lambda x,t:.80+.30*t-.16*np.sin(3.4*x+1.9*t-.5)-.10*x*(1-t)
sweep=lambda x,t:1.05-.62*(1-x)**1.7+.40*t*(1-.7*(1-x))+.07*np.sin(5*x+2.6*t)
P={'silk':(low,left,['#7a1238','#d9323a','#ff6b3d','#ff9d6b','#ffd3b0'],['#ff9f86','#ffb491','#ffc9a4','#ffe0c9','#fff3e8'],('#1a100f','#2a1512'),('#fffaf6','#ffeee3')),
   'dusk':(wave,None,['#2b1a6b','#6b3bb0','#c2549c','#ff7d73','#ffc79c'],['#b9aef2','#d3b6f0','#f3bcd8','#ffc9bd','#ffe8d6'],('#0f0e1c','#1d1432'),('#f8f6ff','#f1ebfb')),
   'grove':(sweep,None,['#063b3a','#0c7a66','#35b184','#b5d67a','#fff0b0'],['#8fd6c6','#a9e0c8','#cdebc2','#ecf2c6','#fffbe6'],('#0b1514','#10211e'),('#f5fbf7','#e9f5ee'))}
for n,(main,second,dk,lt,bd,bl) in P.items():
    for mode,cols,b in(('dark',dk,bd),('light',lt,bl)):
        L=mode=='light'; img=base(*b)
        if second: img=fan(img,cols,9,second,L,.42 if L else .34,.16,flip=True)
        img=fan(img,cols,15,main,L,.62 if L else .60,.26)
        finish(img,f'{n}-{mode}')
