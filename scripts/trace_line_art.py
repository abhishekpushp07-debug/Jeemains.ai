import sys, numpy as np, cv2, potrace
src, out, thr, dil, blur = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
im = cv2.imread(src)
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
sat = (im.max(2).astype(int) - im.min(2).astype(int))
mask = ((g > thr) & (sat < 40)).astype(np.uint8)
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3,3),np.uint8))
# drop small specks
n, lab, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
keep = np.zeros_like(mask)
for i in range(1, n):
    if stats[i, cv2.CC_STAT_AREA] > 400: keep[lab == i] = 1
mask = keep
if dil > 0: mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*dil+1, 2*dil+1)))
if blur > 0:
    m = cv2.GaussianBlur(mask.astype(np.float32), (0,0), blur); mask = (m > 0.5).astype(np.uint8)
ys, xs = np.nonzero(mask); x0,x1,y0,y1 = xs.min(), xs.max(), ys.min(), ys.max()
pad = 4; mask = mask[y0-pad:y1+pad+1, x0-pad:x1+pad+1]
cv2.imwrite(out + ".png", mask*255)
h, w = mask.shape; S = 100.0 / max(w, h); ox = (100 - w*S)/2; oy = (100 - h*S)/2
bm = potrace.Bitmap(~mask.astype(bool))
plist = bm.trace(turdsize=30, alphamax=1.0, opticurve=True, opttolerance=0.3)
f = lambda p: f"{p.x*S+ox:.2f} {p.y*S+oy:.2f}"
d = []
for curve in plist:
    d.append("M" + f(curve.start_point))
    for seg in curve.segments:
        if seg.is_corner: d.append("L" + f(seg.c) + "L" + f(seg.end_point))
        else: d.append("C" + f(seg.c1) + " " + f(seg.c2) + " " + f(seg.end_point))
    d.append("Z")
path = "".join(d)
open(out + ".d", "w").write(path)
open(out + ".svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="400" height="400"><rect width="100" height="100" fill="#15161b"/><path d="{path}" fill="#f2f3f6" fill-rule="evenodd"/></svg>')
print(out, "bbox", w, h, "curves", len(plist), "chars", len(path))
