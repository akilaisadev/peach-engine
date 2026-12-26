# The AI Mode sparkle. Usage: make-ai-icons.py OUTDIR
import sys
from PIL import Image, ImageDraw
def bez(a,b,c,d,n=30): return [tuple((1-t)**3*p+3*(1-t)**2*t*q+3*(1-t)*t*t*r+t**3*s for p,q,r,s in zip(a,b,c,d)) for t in [i/n for i in range(n+1)]]
def star(x,y,r):
    k=.16*r; p=[(x,y-r),(x+r,y),(x,y+r),(x-r,y)]; out=[]
    for i in range(4):
        a,b=p[i],p[(i+1)%4]; out+=bez(a,(x+(a[0]-x)*.3+(b[0]-x)*.16,y+(a[1]-y)*.3+(b[1]-y)*.16),(x+(b[0]-x)*.3+(a[0]-x)*.16,y+(b[1]-y)*.3+(a[1]-y)*.16),b)
    return out
for z in (16,32,48,128):
    n=z*8; s=n/100; g=Image.new('RGB',(1,n))
    for y in range(n): g.putpixel((0,y),tuple(round(p+(q-p)*y/n) for p,q in zip((255,164,112),(226,70,58))))
    m=Image.new('L',(n,n)); d=ImageDraw.Draw(m)
    for x,y,r in ((42,56,40),(81,19,17)): d.polygon([(a*s,b*s) for a,b in star(x,y,r)],fill=255)
    im=Image.new('RGBA',(n,n)); im.paste(g.resize((n,n)),(0,0),m); im.resize((z,z),Image.LANCZOS).save(f'{sys.argv[1]}/{z}.png',optimize=True)
