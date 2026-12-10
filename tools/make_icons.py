import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src, emoji, outres, previewdir = sys.argv[1:5]
S = 1080; dp = S/108.0
def circ(n, ss=4):
    m = Image.new('L', (n*ss, n*ss), 0); ImageDraw.Draw(m).ellipse((0,0,n*ss-1,n*ss-1), fill=255)
    return m.resize((n,n), Image.LANCZOS)
def rr(n, r, ss=4):
    m = Image.new('L', (n*ss, n*ss), 0); ImageDraw.Draw(m).rounded_rectangle((0,0,n*ss-1,n*ss-1), radius=int(r*ss), fill=255)
    return m.resize((n,n), Image.LANCZOS)
# background layer: original icon fills the visible 72dp, edges replicated out to 108dp
vis = int(72*dp); pad = (S-vis)//2
a = np.array(Image.open(src).convert('RGBA').resize((vis,vis), Image.LANCZOS))
bg = Image.fromarray(np.pad(a, ((pad,S-vis-pad),(pad,S-vis-pad),(0,0)), mode='edge'), 'RGBA')
# rounded-square mask the dock uses: 72dp square, corner radius RR; keep MARGIN inside it
RR = 0.25*72; MARGIN = 2.0
def inside_rr(xs, ys):
    lo, hi = 18 + MARGIN, 90 - MARGIN; r = RR - MARGIN
    x = xs/dp; y = ys/dp
    if x.min() < lo or y.min() < lo or x.max() > hi or y.max() > hi: return False
    cx = np.clip(x, lo + r, hi - r); cy = np.clip(y, lo + r, hi - r)
    return bool((((x-cx)**2 + (y-cy)**2) <= r*r + 1e-6).all())
# foreground layer: Apple briefcase only (soft shadow), pushed bottom-right as far as the 66dp safe circle allows
SAFE = 32.5
e = Image.open(emoji).convert('RGBA'); e = e.crop(e.getbbox())
k = (0.37*72*dp)/max(e.size); er = e.resize((int(e.width*k), int(e.height*k)), Image.LANCZOS)
shadow = Image.new('RGBA', er.size, (0,0,0,0)); shadow.putalpha(er.getchannel('A').point(lambda v: int(v*0.40)))
def place(off):
    f = Image.new('RGBA', (S,S), (0,0,0,0)); x = int(S/2 + off - er.width/2); y = int(S/2 + off - er.height/2)
    sl = Image.new('RGBA', (S,S), (0,0,0,0)); sl.alpha_composite(shadow, (x, y + int(0.6*dp)))
    f.alpha_composite(sl.filter(ImageFilter.GaussianBlur(0.6*dp))); f.alpha_composite(er, (x, y)); return f
fg = None
for off in range(0, int(30*dp), 2):
    f = place(off); ys, xs = np.nonzero(np.array(f)[:,:,3] > 8)
    if not inside_rr(xs, ys): break
    fg = f; c = S/2 + off
b = max(er.size)/dp/2
# check: every visible foreground pixel within the safe circle
ys, xs = np.nonzero(np.array(fg)[:,:,3] > 8)
far = np.sqrt((xs-S/2)**2 + (ys-S/2)**2).max()/dp
print('briefcase centre %.1fdp, width %.0fdp (%.0f%% of 72dp), farthest pixel %.2fdp from centre (circle safe limit 33)' % (c/dp, 2*b, 200*b/72, far))
dens = {'mdpi':1,'hdpi':1.5,'xhdpi':2,'xxhdpi':3,'xxxhdpi':4}
full = bg.copy(); full.alpha_composite(fg); v = full.crop((pad,pad,pad+vis,pad+vis))
sq = v.copy(); sq.putalpha(rr(vis, RR*dp)); ci = v.copy(); ci.putalpha(circ(vis))
for name, m in dens.items():
    dd = os.path.join(outres, 'mipmap-'+name); os.makedirs(dd, exist_ok=True)
    N = int(108*m)
    bg.resize((N,N), Image.LANCZOS).save(os.path.join(dd,'ic_launcher_background.png'))
    fg.resize((N,N), Image.LANCZOS).save(os.path.join(dd,'ic_launcher_foreground.png'))
    N = int(48*m)
    sq.resize((N,N), Image.LANCZOS).save(os.path.join(dd,'ic_launcher.png'))
    ci.resize((N,N), Image.LANCZOS).save(os.path.join(dd,'ic_launcher_round.png'))
# preview
P = 320; cv = Image.new('RGBA', (P*3+260, P+70), (248,248,248,255)); dr = ImageDraw.Draw(cv)
g = full.resize((P,P), Image.LANCZOS); gd = ImageDraw.Draw(g); q = P/108
gd.rounded_rectangle((20*q,20*q,88*q,88*q), radius=(RR-MARGIN)*q, outline=(0,150,255,255), width=2); gd.rectangle((18*q,18*q,90*q,90*q), outline=(255,255,255,255))
shots = [('circle mask', ci.resize((P,P), Image.LANCZOS)), ('rounded square mask', sq.resize((P,P), Image.LANCZOS)), ('layers: blue = rounded-square limit', g)]
x = 20
for t, im in shots:
    dr.text((x, 14), t, fill=(0,0,0,255)); cv.alpha_composite(im, (x, 40)); x += P + 20
cv.alpha_composite(sq.resize((64,64), Image.LANCZOS), (x+10, 40)); cv.alpha_composite(ci.resize((64,64), Image.LANCZOS), (x+90, 40))
dr.text((x+10, 14), 'dock size', fill=(0,0,0,255))
os.makedirs(previewdir, exist_ok=True); cv.convert('RGB').save(os.path.join(previewdir, 'icon_preview_v5.png'))
