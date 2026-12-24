import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import *
def flecks(col, seed, n, kind, cols, a=(.35,.8), size=(.012,.022)):
    """small painted marks; those near a border are shared by all variants and wrap round, so tiles still join"""
    W = win(S)*win(T_)
    for sd, edge in ((100+len(kind),True),(seed,False)):
        r = np.random.RandomState(sd)
        for k in range(n):
            x,y = r.rand(2); an = r.uniform(0,3.14); q = r.uniform(*size); cc = hx(cols[r.randint(len(cols))]); al = r.uniform(*a); near = min(x,1-x,y,1-y) < .12
            if near != edge: continue
            dx=(S-x+.5)%1-.5; dy=(T_-y+.5)%1-.5; u = dx*math.cos(an)+dy*math.sin(an); v = -dx*math.sin(an)+dy*math.cos(an)
            if kind=="leaf":
                d = np.hypot(u/2.1, v*(1+.5*np.clip(u/q,-1,1))); m = 1-sm(d,q*.75,q*.95); rib = (1-sm(np.abs(v),.0012,.0032))*m; rim = m*(sm(d,q*.62,q*.80)); col = col+(cc-col)*(m*al)[...,None]; col = col*(1-.38*np.maximum(rib,rim)*al)[...,None]
            elif kind=="blade":
                m = 1-sm(np.abs(dx+.10*dy*math.sin(an*9)*8*dy/q*.05+dy*math.cos(an)*.5),q*.10*(1.2-np.clip(dy/q/3,0,1)),q*.24); m = m*(dy>0)*(1-sm(dy,q*2.2,q*3.)); col = col+(cc-col)*(m*al)[...,None]
            else:
                m = 1-sm(np.hypot(dx,dy),q*.55,q); col = col+(cc-col)*(m*al)[...,None]
    return col
def ground(name, tex, h, hatch=.08, gloss=0., extras=()):
    setup(16); props(); mat("soil","#888888",tex=image("f",tex),hatch=hatch,edge=0.,gloss=gloss); e=.06
    g = grid(lambda U,V: (lerp(-.5-e,.5+e,U), lerp(-.5-e,.5+e,V), h(lerp(-e,1+e,U)%1,lerp(-e,1+e,V)%1)),"soil",80); g.st = g.v[:,:2]+.5; w,hh,ay = 240,180,100
    camera(w,hh,ay); place([(g,np.eye(4))]+[(x,np.eye(4)) for x in extras],[0],w); q = os.path.join(TMP,"fl.png"); shoot(q); a = readpng(q)
    Y,X = np.mgrid[0:hh,0:w]; a[...,3] = np.abs(X+.5-w/2)/96+np.abs(Y+.5-ay)/48 <= 1+1.5/48
    a = a[ay-51:ay+51, w//2-100:w//2+100]; writepng(os.path.join(ART,name+".png"), a); manifest("props",name,{"file":name+".png","size":[200,102],"anchor":[100,51]})
    if name[-1]=="0" or name=="pool":      # ragged, feathered patch (about 1.8 tiles wide) to scatter over region borders
        e=.80; g = grid(lambda U,V: (lerp(-.5-e,.5+e,U), lerp(-.5-e,.5+e,V), h(lerp(-e,1+e,U)%1,lerp(-e,1+e,V)%1)),"soil",120); g.st = g.v[:,:2]+.5; w,hh,ay = 480,250,125
        camera(w,hh,ay); place([(g,np.eye(4))],[0],w); shoot(q); b = readpng(q); Y,X = np.mgrid[0:hh,0:w]; u = (X+.5-w/2)/96; v = (Y+.5-ay)/48; gx,gy = (u+v)/2,(v-u)/2; an = np.arctan2(gy,gx)
        k = len(name); rad = 1.02+.07*np.sin(an*3+k)+.05*np.sin(an*5+k*2)+.04*np.sin(an*9+k)+.10*(fbm(9,77+k,3,s=(gx+1.8)/3.6%1,t=(gy+1.8)/3.6%1)-.5)*2; b[...,3] *= sm(rad-np.hypot(gx,gy),0.,.34)
        nm = "patch_"+name.replace("floor_","").rstrip("0"); b = b[5:-5,30:-30]; writepng(os.path.join(ART,nm+".png"), b); manifest("props",nm,{"file":nm+".png","size":[420,240],"anchor":[210,120]})
    return a
if __name__ == "__main__":
    F = {}
    for i in (0,1):
        s = 700+i*31
        t = soil(("#926642","#80553c","#a07549","#4a2c26"),s,calm=.30,amount=.4); t = flecks(t,s,150,"leaf",("#b9763b","#a55f38","#8d4f3a","#c08e4b","#7d4b3a"),(.30,.62),(.014,.026)); F["litter%d"%i] = ground("floor_litter%d"%i,t,hgt(s,.02))
        t = soil(("#5f7a68","#4c6660","#6f8a6a","#2b3a3c"),s+1,calm=.45,amount=.3); t = flecks(t,s,220,"dot",("#7f9a72","#8aa886","#4a6a66","#9ab58c"),(.25,.6),(.008,.020)); F["fungal%d"%i] = ground("floor_fungal%d"%i,t,hgt(s+1,.035))
        t = soil(("#7d5a5c","#694a54","#8d6860","#3a2530"),s+2,calm=.35,amount=.6); fur = .5+.5*np.sin(T_*2*math.pi*3+.5*np.sin(S*2*math.pi)); t = t*(.86+.24*fur)[...,None]; t = flecks(t,s,60,"dot",("#a3806a","#5a3c48"),(.3,.6),(.005,.011))
        F["garden%d"%i] = ground("floor_garden%d"%i,t,lambda a,b,q=hgt(s+2,.02): q(a,b)+.022*np.sin(b*2*math.pi*3+.5*np.sin(a*2*math.pi)))
        t = soil(("#ab916c","#9b805f","#b89e78","#6b4f3c"),s+3,calm=.3,amount=.8)
        for k,(y0,am,ph) in enumerate(((.28,.05,0),(.71,.04,2))): d = np.abs(T_-(y0+am*np.sin(S*2*math.pi+ph)+.012*np.sin(S*6*math.pi+i))); m = 1-sm(d,.006,.014); t = t*(1-.08*m-.05*(1-sm(np.abs(d-.013),.001,.005)))[...,None]
        F["roots%d"%i] = ground("floor_roots%d"%i,t,hgt(s+3,.018))
        t = soil(("#7e8464","#6b7259","#90936c","#3a3f38"),s+4,calm=.4,amount=.3); t = flecks(t,s,230,"blade",("#a0a377","#5b6650","#8b9468","#b0ab80"),(.35,.75),(.016,.030)); F["grave%d"%i] = ground("floor_grave%d"%i,t,hgt(s+4,.02))
        t = soil(("#ab8a66","#9c7a5a","#ba9b74","#664837"),s+5,calm=.35,amount=.8); t = flecks(t,s,60,"dot",("#c9b08a","#80614a"),(.3,.6),(.004,.009)); F["path%d"%i] = ground("floor_path%d"%i,t,hgt(s+5,.014))
    f1 = fbm(3,900,4); f2 = fbm(5,911,3); sw = np.sin((f1*5+f2*2)*2*math.pi); a,b,c = hx("#37463a"),hx("#27322f"),hx("#6f8a4c")
    t = a+(b-a)*sm(f1,.35,.65)[...,None]; t = t+(c-t)*((1-sm(np.abs(sw),.04,.20))*sm(f2,.42,.62)*.55)[...,None]; t = flecks(t,5,26,"dot",("#8aa35c","#5b7048","#a9b87a"),(.35,.7),(.008,.022)); F["pool"] = ground("pool",t,lambda a,b: 0*a,0.)
    # banks for the two far edges of a pool, drawn only where the neighbour is dry ground
    setup(16); props(); t = soil(("#7d5b47","#664838","#8d6c50","#33232a"),41,sides=True); mat("bank","#888888",tex=image("b",t*(.62+.38*T_[...,None])),hatch=.2,edge=0.)
    for nm,fn in (("pool_bank_x",lambda U,V:(-.5+.02*V*0,lerp(-.5,.5,U),lerp(-.16,.004,V))),("pool_bank_y",lambda U,V:(lerp(-.5,.5,U),.5,lerp(-.16,.004,V)))):
        g = grid(fn,"bank",50); g.st = np.stack([(g.v[:,1] if nm[-1]=="x" else g.v[:,0])+.5, g.v[:,2]*2+.9],-1)
        n = g.normals().mean(0); 
        if n@CDIR < 0: g.f = g.f[:, ::-1]
        render_prop(nm,[(g,np.eye(4))],240,180,100,pad=0)
    names = ["litter","fungal","garden","roots","grave","path"]; big = np.zeros((760,1500,4),np.float32); r = np.random.RandomState(2)
    for a in range(16):
        for b in range(16):
            X0,Y0 = 750+(a-b)*96-100, -390+(a+b)*48; reg = int(np.clip((a-b+8)//3,0,5)); k = names[reg]; f = F["pool"] if (a,b) in ((9,9),(9,10),(10,10)) else F["%s%d"%(k,r.randint(2))]
            if X0<0 or Y0<0 or X0+200>1500 or Y0+102>760: continue
            big[Y0:Y0+102,X0:X0+200] = over(f, big[Y0:Y0+102,X0:X0+200])
    writepng(os.path.join(TMP,"grounds.png"), bg(big,"#ff00ff"))
