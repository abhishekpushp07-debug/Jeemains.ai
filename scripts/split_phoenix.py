import cv2, numpy as np, potrace, re
m=(cv2.imread('phoenix.png',0)>127).astype(np.uint8)
h,w=m.shape; S=100.0/max(w,h); ox=(100-w*S)/2; oy=(100-h*S)/2
n,lab,st,_=cv2.connectedComponentsWithStats(m,8)
L_FEATH={2,4,7,8}; R_FEATH={3,5,6,9}
left=np.zeros_like(m); right=np.zeros_like(m); body=np.zeros_like(m)
X=np.tile(np.arange(w),(h,1))
for i in range(1,n):
    c=(lab==i)
    if i in L_FEATH: left|=c
    elif i in R_FEATH: right|=c
    elif i==1:
        left|=c&(X<250); right|=c&(X>382); body|=c&(X>=250)&(X<=382)
    else: body|=c
def trace(mask):
    bm=potrace.Bitmap(~mask.astype(bool)); pl=bm.trace(turdsize=30,alphamax=1.0,opticurve=True,opttolerance=0.3)
    f=lambda p: f"{p.x*S+ox:.1f} {p.y*S+oy:.1f}"
    d=[]
    for c in pl:
        d.append("M"+f(c.start_point))
        for s in c.segments:
            d.append(("L"+f(s.c)+"L"+f(s.end_point)) if s.is_corner else ("C"+f(s.c1)+" "+f(s.c2)+" "+f(s.end_point)))
        d.append("Z")
    return re.sub(r'(\d)\.0(?=\D)', r'\1', "".join(d))
out={k:trace(v) for k,v in (("BODY",body),("WING_L",left),("WING_R",right))}
print({k:len(v) for k,v in out.items()})
print("pivots", 250*S+ox, 245*S+oy, 382*S+ox, 245*S+oy)
for k,v in out.items(): open(f'ph_{k}.d','w').write(v)
svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="300" height="300"><rect width="100" height="100" fill="#222"/>'
for k,col in (("BODY","#fff"),("WING_L","#9cf"),("WING_R","#f9c")): svg+=f'<path d="{out[k]}" fill="{col}" fill-rule="evenodd"/>'
open('split.svg','w').write(svg+'</svg>')
import cairosvg; cairosvg.svg2png(url='split.svg', write_to='split.png', output_width=300)
