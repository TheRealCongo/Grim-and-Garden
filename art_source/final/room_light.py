"""Puts the passes of room.py together: the night behind the panes, the glass, the lamp light.
python room_light.py <folder with the passes> [another folder to write into]
-> ui/pictures/x_room_back.png with bare hooks, and what is laid over it: each thing as it looks when it is chosen, the four keys and three fillings for the jar.
Prints where each piece goes (at) and what it covers (boxes), for ui/greenhouse.gd."""
import math, os, sys
import numpy as np
from PIL import Image, ImageChops, ImageOps, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT+"/ui/source"); sys.dont_write_bytecode = True
from pen import Page, ellipse
from paint import seed
W, H, D, EYE, HOR, TB, RW = 1280, 720, 12., 3.8, 230, -3.6, 7.0
R, UI = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ROOT + "/ui/pictures"
big = (W*2, H*2)
rd = lambda n, mode="RGB": np.asarray(Image.open(f"{R}/{n}.png").convert(mode).resize(big, Image.LANCZOS), np.float32)/255
def scr(r, t, z): k = D/(D-t)*100; return ((W/2+r*k)*2, (HOR+(EYE-z)*k)*2)
NAMES = ["bench","keys","gerald","wardrobe","ledger","gramophone","key_duke","key_widow","key_morell","key_count","jar","shed"]
w8 = np.asarray(Image.open(f"{R}/which.png").convert("RGBA").resize(big, Image.NEAREST), np.float32); lin8 = np.where(w8[...,0]/255<=.04045, w8[...,0]/255/12.92, ((w8[...,0]/255+.055)/1.055)**2.4)*16; near8 = np.rint(lin8); sure = (np.abs(lin8-near8)<.14)&(w8[...,3]>200)&(w8[...,0]==w8[...,1])
gather = {}; boxes = {}
for i,n in enumerate(NAMES,1):
    g = Image.fromarray(((sure&((near8==i)|((n=="bench")&(near8==11))))*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MinFilter(5)); gather[n] = np.asarray(g.filter(ImageFilter.GaussianBlur(3)).point(lambda v: max(0,min(255,(v-128)*5+128))),np.float32)/255; boxes[n] = [v//2 for v in g.getbbox()]
print("boxes", boxes)
# the night: the hill and the moon of the lost screen, further away and with more moon
lost = Image.open(f"{ROOT}/ui/pictures/lost_back.png").convert("RGB").resize(big, Image.LANCZOS)
k = 1.15; wide = lost.resize((int(2560*k),int(1440*k)), Image.LANCZOS); sh = 1024          # its tree between the keys and the wardrobe; the moon is hung again where the fan leaves room for it
back = Image.new("RGB", big, (30,25,45)); back.paste(wide.crop((sh,0,wide.width,1440)),(0,30)); back.paste(ImageOps.mirror(wide).crop((0,0,2560,1440)),(wide.width-sh,30)); back.paste(back.crop((0,31,2560,34)).resize((2560,34)),(0,0))
back = back.filter(ImageFilter.GaussianBlur(2.2))
b = np.asarray(back, np.float32)/255; Y, X = np.mgrid[0:big[1],0:big[0]].astype(np.float32)
moon, mr = (1812,352), 140
d0 = np.hypot(X-moon[0],Y-moon[1])
for r,q in ((560,.05),(400,.07),(270,.10)): b = b+(q*np.clip((r-d0)/6,0,1))[...,None]*np.array([.75,.72,1.])
disc = Image.new("RGB", (W,H)); page = Page(W,H,"e6dcc0",9); mx,my = moon[0]/2,moon[1]/2
for x,y,r in ((-26,-22,15),(22,14,19),(-8,34,9),(34,-28,8),(-42,18,7)): page.fill(ellipse(mx+x,my+y,r,r*.8,wob=.1,rng=page.rng),"c9bd9f"); page.pen(ellipse(mx+x,my+y,r,r*.8,start=170,end=330),1.6,"8f8474")
page.hatch([(mx+20,my-80),(mx+80,my-80),(mx+80,my+80),(mx-20,my+80)],58,6,1.2,"8f8474",keep=.7)
dm = np.clip((mr-d0)/3,0,1)[...,None]; b = b*(1-dm)+np.asarray(page.img.resize(big,Image.LANCZOS),np.float32)/255*np.array([1.16,1.02,1.10])*dm
ln = np.clip(1-np.abs(d0-mr)/4.5,0,1)[...,None]; b = b*(1-ln)+np.array([.11,.08,.13])*ln
# the panes: each its own tint, dirt in the corners, a few streaks of light
rng = np.random.default_rng(5); tint = np.ones(big[::-1]+(1,), np.float32)*np.array([.86,.97,1.0],np.float32); add = np.zeros(big[::-1], np.float32)
cols = [i*RW/6 for i in range(-6,7)]
inside = Image.new("L", big, 0); top_ = lambda r: 3.55+2.75*math.sqrt(max(0,1-(r/RW)**2))+.42*math.exp(-(r/.75)**2)
ImageDraw.Draw(inside).polygon([scr(-RW,TB,.7)]+[scr(RW*math.sin(q),TB,top_(RW*math.sin(q))) for q in np.linspace(-math.pi/2,math.pi/2,61)]+[scr(RW,TB,.7)], fill=255)
hx, hy = scr(-5.22,TB,2.88); hole = [(hx+q*math.cos(a)*.62,hy+q*math.sin(a)*.86) for q,a in zip((92,46,84,40,96,52,88,44,98,38,86,50),np.linspace(0,2*math.pi,13))]
inside_d = ImageDraw.Draw(inside); inside_d.polygon(hole, fill=0)          # one pane is broken: that is how the root got in
def pane(poly, k):
    global tint
    m = Image.new("L", big, 0); ImageDraw.Draw(m).polygon(poly, fill=255); m = ImageChops.multiply(m, inside); box = m.getbbox()
    if not box: return
    a = np.asarray(m.crop(box), np.float32)/255; s = (slice(box[1],box[3]), slice(box[0],box[2]))
    tint[s] *= 1-a[...,None]*(1-(np.array([.86,.96,.93])+rng.uniform(-.09,.06)))
    yy, xx = np.mgrid[0:a.shape[0],0:a.shape[1]]; edge = np.minimum(np.minimum(xx,a.shape[1]-xx)/60, np.minimum(yy,(a.shape[0]-yy)*.45)/60); tint[s] *= (1-a*.30*np.clip(1-edge,0,1))[...,None]
    q = xx+yy*.62; at = rng.uniform(.2,.6)*a.shape[1]+a.shape[0]*.2; w = rng.uniform(14,34)
    if rng.random() < .7: add[s] += a*.075*((np.abs(q-at)<w)+(np.abs(q-at-w*2.4)<w*.35))
for i in range(12):
    for z0, z1 in ((.74,2.15),(2.15,3.55)): pane([scr(cols[i],TB,z0),scr(cols[i+1],TB,z0),scr(cols[i+1],TB,z1),scr(cols[i],TB,z1)], i)
for i in range(12):
    a0, a1 = math.pi*i/12, math.pi*(i+1)/12
    for q0, q1 in ((1.,2.35),(2.35,9.)):
        P = lambda q, a: scr(max(-RW,min(RW,q*math.cos(a))),TB,3.55+min(q*math.sin(a),3.)*(1 if q<2.3 else 1)); pane([P(q0,a0),P(q1,a0),P(q1,a1),P(q0,a1)], i)
b = b*tint+add[...,None]*np.array([.80,.92,1.])
broken = Image.new("L", big, 0); ImageDraw.Draw(broken).polygon([scr(cols[1],TB,2.15),scr(cols[2],TB,2.15),scr(cols[2],TB,3.55),scr(cols[1],TB,3.55)], fill=255); gone = Image.new("L", big, 0); ImageDraw.Draw(gone).polygon(hole, fill=255)
br, go = (np.asarray(q.filter(ImageFilter.GaussianBlur(1)),np.float32)[...,None]/255 for q in (broken,gone)); b = b+br*(1-go)*np.array([.10,.13,.14]); b = b*(1-go*.55)          # what is left of the glass is pale, the hole black
crack = Image.new("L", big, 0); cd = ImageDraw.Draw(crack); cd.line(hole+hole[:1], fill=255, width=6, joint="curve")
for (x,y),k in zip(hole[::2],(1.5,1.3,1.6,1.4,1.7,1.35)): cd.line([(x,y),(hx+(x-hx)*k+9,hy+(y-hy)*k-7),(hx+(x-hx)*k*1.25,hy+(y-hy)*k*1.25)], fill=150, width=3)
b = b+(np.asarray(crack,np.float32)/255*.62)[...,None]*np.array([.75,.86,.92])
# lamp light also catches the dirt on the glass
lamps = [(1.52,-.85,3.72+.34,1.0,680),(-5.68,-1.32,2.28+.23,.6,380),(5.80,-1.95,2.45+.23,.6,380)]
warm = np.array([1.,.66,.30],np.float32); glow = np.zeros(big[::-1],np.float32)
for r,t,z,k,rad in lamps: x,y = scr(r,t,z); d = np.hypot(X-x,Y-y)/rad; glow += k*np.clip(1-d,0,1)**2.2
b = b+glow[...,None]*warm*.32
# the room: ink and colour times light
gain = 2.3
v = (1-.42*np.clip(np.hypot((X/big[0]-.5)*1.05,(Y/big[1]-.47)*1.0)-.36,0,1)**1.3*1.7)[...,None]
def room(look, light):
    look, light = rd(look,"RGBA"), rd(light,"RGBA")
    L = light[...,:3]/np.maximum(light[...,3:],1e-3); L = np.asarray(Image.fromarray((np.clip(L,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2)),np.float32)/255
    lum = np.maximum(L.max(-1,keepdims=True),1e-3); L = L/lum*lum**.68; lit = L*gain; lit = 1.5*(1-np.exp(-lit/1.5)); lit = lit*.93+.07*np.array([.72,.70,.95])
    out = look[...,:3]*lit
    flame = (look[...,0]>.9)&(look[...,1]>.72)&(look[...,2]<.68)&(glow>.32); out = np.where(flame[...,None], look[...,:3], out)
    a = look[...,3:]; out = out*a+b*(1-a)
    return 1-(1-np.clip(out,0,1))*(1-np.clip(glow,0,1)[...,None]*warm*.30)
def chosen(out, n):          # the chosen thing: brighter, with a rim of warm light. Also: how far from it anything has changed
    mk = gather[n]; m = Image.fromarray((mk*255).astype(np.uint8)); near = np.asarray(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.6)),np.float32)/255; far = np.asarray(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(26)),np.float32)/255
    new = mk[...,None]*(1-(1-out*1.22)*(1-np.array([.07,.05,.02])))+(1-mk[...,None])*(out+(far*.55)[...,None]*np.array([1.,.72,.36])); rim = np.clip(near-mk,0,1)[...,None]
    return new*(1-rim)+rim*np.array([1.,.86,.55]), np.maximum(np.maximum(mk,near),np.clip(far*1.05-.02,0,1))
def cut(want, over, alpha, name):          # a piece that, laid over `over`, gives `want`
    alpha = np.where(alpha<.012,0,alpha); w = np.argwhere(alpha>0); (y0,x0),(y1,x1) = w.min(0)//4*4, (w.max(0)+4)//4*4; s = (slice(y0,y1),slice(x0,x1)); al = alpha[s][...,None]
    c = np.clip(np.where(al>0,(want[s]-(1-al)*over[s])/np.maximum(al,1e-3),0),0,1)
    Image.fromarray((np.concatenate([c,al],-1)*255+.5).astype(np.uint8),"RGBA").save(f"{UI}/x_room_{name}.png"); at[name] = [int(x0)//2,int(y0)//2]
at = {}; bare = room("look0","light0"); full = room("look","light"); plate = bare*v
Image.fromarray((np.clip(plate,0,1)*255+.5).astype(np.uint8)).save(f"{UI}/x_room_back.png")
for n in NAMES:
    if n.startswith("key_"): cut(full*v, plate, gather[n], n)
    elif n not in ("keys","gerald","jar"): new, al = chosen(bare,n); cut(np.clip(new,0,1)*v, plate, al, n)
# the seeds in the jar, by pen and in the light that falls on the glass: a few, half, full
glass = np.asarray(Image.fromarray(((sure&(near8==11))*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(1)),np.float32)/255
(gy0,gx0),(gy1,gx1) = (f(0)//2 for f in (np.argwhere(glass>.5).min,np.argwhere(glass>.5).max)); shade = np.asarray(Image.fromarray((np.clip(plate,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)),np.float32)/255/np.array([.60,.66,.62])
for n, rows in enumerate((2,6,12),1):
    page = Page(W,H,None,20+n); rng = page.rng; page.fill([(gx0-9,gy1+9),(gx0-9,gy1-rows*5.6+6),(gx1+9,gy1-rows*5.6+6),(gx1+9,gy1+9)],"5a3a1e")
    for row in reversed(range(rows)):
        for k in range(-1,9):
            if row == rows-1 and rng.random() < .35: continue
            seed(page, gx0+k*7.6+(row%2)*3.8+rng.uniform(-1,1), gy1-4-row*5.6+rng.uniform(-1.2,1.2), .43)
    page.img.putalpha(page.seen); p = np.asarray(page.img.resize(big,Image.LANCZOS),np.float32)/255; cut(p[...,:3]*shade, plate, p[...,3]*glass, f"seeds_{n}")
print("at", at)
