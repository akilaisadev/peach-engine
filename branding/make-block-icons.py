# The Peach Block shield, at every size the ad blocker needs. Usage: make-block-icons.py OUTDIR
import sys
from PIL import Image, ImageDraw
D='M50 4 C64 14 80 18 94 18 V48 C94 72 76 88 50 97 C24 88 6 72 6 48 V18 C20 18 36 14 50 4 Z'
def bez(a,b,c,d,n=40): return [tuple((1-t)**3*p+3*(1-t)**2*t*q+3*(1-t)*t*t*r+t**3*s for p,q,r,s in zip(a,b,c,d)) for t in [i/n for i in range(n+1)]]
shape=bez((50,4),(64,14),(80,18),(94,18))+bez((94,48),(94,72),(76,88),(50,97))+bez((50,97),(24,88),(6,72),(6,48))+bez((6,18),(20,18),(36,14),(50,4))
def draw(size,on):
    k=8; n=size*k; s=n/100; g=Image.new('RGB',(1,n))
    a,b=((255,157,107),(214,58,48)) if on else ((165,155,150),(120,110,105))
    for y in range(n): g.putpixel((0,y),tuple(round(p+(q-p)*y/n) for p,q in zip(a,b)))
    mask=Image.new('L',(n,n)); ImageDraw.Draw(mask).polygon([(x*s,y*s) for x,y in shape],fill=255)
    im=Image.new('RGBA',(n,n)); im.paste(g.resize((n,n)),(0,0),mask); d=ImageDraw.Draw(im)
    pts=[(30,51),(45,66),(71,36)] if on else [(32,50),(68,50)]; w=11 if size>16 else 13
    d.line([(x*s,y*s) for x,y in pts],fill='white',width=round(w*s),joint='curve')
    for x,y in pts: d.ellipse([(x-w/2)*s,(y-w/2)*s,(x+w/2)*s,(y+w/2)*s],fill='white')
    return im.resize((size,size),Image.LANCZOS)
for z in (16,32,64,128): draw(z,1).save(f'{sys.argv[1]}/icon_{z}.png',optimize=True); draw(z,0).save(f'{sys.argv[1]}/icon_{z}_off.png',optimize=True)
draw(512,1).save(f'{sys.argv[1]}/icon_512.png',optimize=True)
open(f'{sys.argv[1]}/ublock.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="#ff9d6b"/><stop offset="1" stop-color="#d63a30"/></linearGradient></defs><path fill="url(#g)" d="{D}"/><path fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" d="M30 51 45 66 71 36"/></svg>\n')
