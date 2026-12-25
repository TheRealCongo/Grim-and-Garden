"""The missing pictures in their gilt, what is left where one hung, and what Gerald keeps under his hat. Everything here is drawn from the front.
    scene_props.py <canvases> [name,name,...]     the canvases come from ui/source/sitters.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerald as G, gg
from gg import *


FRONT = np.eye(4); FRONT[:3,0],FRONT[:3,1],FRONT[:3,2] = RIGHT,CUP,CDIR          # x right, y up, z towards whoever looks
mat("gilt","#c79b48","#8a6430",var=.55,ns=6,gloss=.55,hatch=.35,spots=("#7d8a55",8,.70)); mat("giltd","#8a6a38","#5c4326",var=.5,ns=6,hatch=.4); mat("woodf","#7a5238","#533627",ns=9); mat("nailm","#8b8790","#5b5864",var=.5,gloss=.45,spots=("#8a5a40",12,.60)); mat("crumb","#b9a88a","#8d7c62",var=.5)
W,H = .935,1.170          # the outer edge of the moulding, 130 x 170 px
def rail(a, b, r, m, off, seed, fl=1.):
    a,b = arr(a),arr(b); return tube([a+(b-a)*t+arr((0,0,off)) for t in np.linspace(0,1,7)],r,m,10,2,1.,flat=fl,wobble=.07,seed=seed)
def moulding(w=W, h=H):
    g = []; x,y = w/2-.054,h/2-.054
    for k,(a,b) in enumerate((((-x,y,0),(x,y,0)),((-x,-y,0),(x,-y,0)),((-x,-y,0),(-x,y,0)),((x,-y,0),(x,y,0)))):
        g += [rail(a,b,.050,"gilt",.0,k)]; q = lambda p: arr(p)*arr(((x-.052)/x,(y-.052)/y,0))+arr((0,0,.02)); g.append(rail(q(a),q(b),.020,"giltd",.03,k+4))
        n = 9 if k<2 else 12          # egg and dart, more or less
        for i in range(n): t = (i+.5)/n; p_ = arr(a)+(arr(b)-arr(a))*t; g.append(ball((.024,.036,.018) if k>1 else (.036,.024,.018),"gilt",9,6,.05,i,.55).x(p_+arr((0,0,.056))))
    for sx in (1,-1):
        for sy in (1,-1):          # a scroll of leaves on every corner
            c = arr((sx*x,sy*y,.05)); g.append(ball((.050,.050,.034),"gilt",14,9,.03,ink=.9).x(c)); g.append(ball((.020,.020,.016),"giltd",9,6,0,ink=.6).x(c+arr((0,0,.034))))
            for az,L in ((0,.150),(90,.170),(45,.080)): g.append(leaf(L,.040,"gilt",.05,.5,.018,[.5,1.,.85,.95,.6,.05],9,5,.10,int(az)+sx+1,ink=.85).x(tuple(c+arr((0,0,.012))),(0,-6,math.degrees(math.atan2(-sy*math.sin(math.radians(az)),-sx*math.cos(math.radians(az)))))))
    top = arr((0,h/2-.030,.04)); g += [leaf(.150,.038,"gilt",.25*s,.4,.018,[.5,1,.9,1,.6,.05],9,5,.1,s+3,ink=.85).x(tuple(top),(0,-4,90-s*62)) for s in (1,-1)]
    g += [ball((.040,.044,.034),"gilt",13,9,.03).x(top+arr((0,.022,.03)))]+[ball((.010,.012,.008),"inkline",8,6,0,ink=0).x(top+arr((s*.016,.026,.062))) for s in (1,-1)]+[box((.034,.022,.030),"gilt",.007,ink=.7).x(top+arr((0,-.018,.026)))]          # a small skull, for company
    return gsum(g)
def picture(name, cx, cy, path):
    im = bpy.data.images.load(path); m = mat("cv_"+name,"#ffffff","#ffffff",var=0.,hatch=0,edge=0,flatlit=.86,tex=im,tn=0.)
    nu = 9; u,v = np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nu),indexing="ij"); V_ = np.stack([(u.ravel()-.5)*cx,(v.ravel()-.5)*cy,np.zeros(nu*nu)],-1)
    return Geo(V_,grid_faces(nu,nu),"cv_"+name,np.stack([u.ravel(),v.ravel()],-1),0.)
def shot(name, parts, w, h, at=(0.,0.)):
    """exactly w x h, the middle of the thing in the middle, or `at` (units) off it"""
    camera(w,h,h/2); place([(g,FRONT@M((at[0],at[1],0))@m) for g,m in parts],[0],w); q = os.path.join(TMP,"p_%s.png"%name); shoot(q); a = rimlight(readpng(q)); e = a[...,3]>.02
    if e[0].any() or e[-1].any() or e[:,0].any() or e[:,-1].any(): print("WARNING touches the edge",name)
    return a
def save(name, a, anchor): writepng(os.path.join(ART,name+".png"),a); manifest("props",name,{"file":name+".png","size":[a.shape[1],a.shape[0]],"anchor":list(anchor)})
I = np.eye(4)
if __name__=="__main__":
    a = args(); src = a[0]; only = a[1].split(",") if len(a)>1 else None; want = lambda n: only is None or n in only
    if want("portraits"):
        MO = moulding()
        for k,n in enumerate(("duke","widow","morell","count")):
            back = box((W-.10,H-.10,.02),"woodf",.004,ink=0).x((0,0,-.03)); save("portrait_"+n, shot("portrait_"+n,[(MO,I),(back,I),(picture(n,W-.165,H-.165,os.path.join(src,"canvas_%s.png"%n)),I)],140,180,(0,-.026)),(70,162))
    if want("crucifix"): save("crucifix", shot("crucifix",[(G.CROSS,frame_z((0,0,0),(0,1,0),(0,0,1))@M(sc=.87))],90,150,(0,.012)),(45,75))
    if want("bits"):
        c = [rail((-.13,-.015,0),(.150,-.045,0),.044,"gilt",0,1),rail((-.13,-.015,0),(-.100,.080,0),.042,"gilt",0,2),rail((-.075,.020,0),(.150,-.004,0),.015,"giltd",.03,3),ball((.046,.046,.036),"gilt",13,9,.03).x((-.13,-.015,.045)),ball((.018,.018,.014),"giltd",9,6,0,ink=.6).x((-.13,-.015,.080))]
        c += [ball((.028,.020,.016),"gilt",9,6,.05,i,.55).x((x_,-.022-.010*i,.044)) for i,x_ in enumerate((-.050,.018,.086))]+[leaf(.10,.030,"gilt",.05,.5,.016,[.5,1.,.85,.95,.6,.05],8,5,.1,4,ink=.8).x((-.12,-.01,.055),(0,-6,-8))]
        c += [tube([(.152,-.070+.026*j,.0),(.185+.012*(j%2),-.074+.028*j,.004)],[.013,.002],"woodf",6,1,.7) for j in range(3)]+[tube([(-.102,.082,.0),(-.094,.112,.0)],[.018,.002],"woodf",6,1,.7)]+[ball((.012,.010,.008),"gilt",7,5,.2,2,.8).x((.09,.075,0)),ball((.010,.009,.008),"woodf",7,5,.2,3,.8).x((.02,.105,0))]
        save("portrait_frame", shot("portrait_frame",[(gsum(c).x(sc=.93),I)],60,40,(-.012,-.012)),(30,22))
        n = [tube([(-.120,.030,.01),(-.02,.022,.01),(.060,.004,.01),(.108,-.050,.01),(.120,-.090,.008)],[.021,.020,.019,.014,.003],"nailm",9,5,1.),lathe([(0,-.012),(.050,-.012),(.054,.0),(.040,.014),(0,.018)],"nailm",16,.04,ink=1.).x((-.128,.031,.01),(0,-90,-6),(1.,1.,1.))]
        n += [ball((r,r*.8,r*.7),"crumb",8,6,.2,k,.8).x((x_,y_,0)) for k,(x_,y_,r) in enumerate(((-.03,-.055,.020),(.015,-.075,.013),(-.075,-.040,.012),(.06,.055,.012)))]
        save("portrait_nail", shot("portrait_nail",[(gsum(n),I)],60,40,(.004,.010)),(30,22))
    if want("patch"):          # 88 x 96, laid on the wall by the game: paler where the picture kept the damp off, a line of soot round it, and the nail
        w,h = 88,96; Y,X = np.mgrid[0:h,0:w]+.5; r = np.random.RandomState(7)
        def cloud(q): n_ = r.normal(size=(int(h/q)+3,int(w/q)+3)); yy,xx = Y/q,X/q; y0,x0 = yy.astype(int),xx.astype(int); fy,fx = yy-y0,xx-x0; fy,fx = fy*fy*(3-2*fy),fx*fx*(3-2*fx); return (n_[y0,x0]*(1-fx)+n_[y0,x0+1]*fx)*(1-fy)+(n_[y0+1,x0]*(1-fx)+n_[y0+1,x0+1]*fx)*fy
        wv = cloud(9)*1.1+cloud(3)*.45; d = np.maximum(np.abs(X-44)-32,np.abs(Y-52)-38)+wv          # below 0 inside
        ss = lambda x,a,b: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); pale = 1-ss(d,-2.5,1.5); soot = np.exp(-((d-2.5)/3.4)**2)*(.75+.25*np.clip(cloud(6),-1,1)); down = np.exp(-((d-4.)/6.)**2)*ss(Y,40,90)*.35
        o = np.zeros((h,w,4)); mot = np.clip(.5+.28*cloud(11)+.16*cloud(4),0,1); inner = np.exp(-((d+8.)/1.6)**2)*.16; lay = np.zeros((h,w,4)); lay[...,:3] = arr((.13,.085,.085)); lay[...,3] = np.clip(soot*.62+down,0,.70)
        top = np.zeros((h,w,4)); top[...,:3] = arr((.90,.80,.63))*(.93+.09*mot)[...,None]; top[...,3] = pale*(.40+.16*mot-inner*.35); o = over(top,lay)
        for (x0,y0),(x1,y1) in (((50,24),(57,41)),((57,41),(53,53)),((30,70),(38,80))):          # cracks
            t = np.clip(((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2),0,1); q = np.hypot(X-x0-t*(x1-x0),Y-y0-t*(y1-y0)); k = np.zeros((h,w,4)); k[...,:3] = (.13,.08,.09); k[...,3] = np.clip(1.25-q,0,1)*.6; o = over(k,o)
        n = gsum([tube([(-.02,.03,.03),(0,.0,.05),(.020,-.060,.05),(.016,-.105,.03)],[.016,.017,.015,.003],"nailm",9,4,1.),ball((.034,.032,.018),"nailm",13,8,.03,ink=1.).x((-.022,.040,.055))]); z = shot("nail_",[(n,I)],w,h,(.0,.225)); o = over(z,o); save("portrait_patch",o,(44,48))
    print("DONE props")
