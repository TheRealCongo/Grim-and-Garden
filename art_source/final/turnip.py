import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gg import *
setup(16)
mat("body", "#e3d6ab", "#b9b47e", var=.45, grad=("#9a5583",.36,.58), rings=(9,.10,"#8b4a72"), ns=4.5, hf=12); mat("lid", "#8f4c78", "#6e3a62", var=.5)
mat("limb", "#a2607f", "#7a4465", var=.55); mat("leaf", "#87a24a", "#567a38", var=.65, spots=("#8a6538",7.,.60)); mat("leafd", "#a88c45", "#7e6236", var=.6); mat("stem", "#a5627a", "#7f8f4c", var=.6)
mat("eye", "#f2e27a", "#e0b84e", hatch=0, edge=.35, flatlit=.6); mat("mouth", "#41182a", hatch=0, edge=0); mat("teeth", "#f0e4bd", "#cdb989", hatch=0, flatlit=.5); flat("pupil", "#1a1115")
mat("iron", "#97939a", "#6f6870", gloss=.45, spots=("#a5673f",9,.62)); mat("wood", "#93653f", "#64422f", ns=9)

BP = [(0,-.02),(.035,.0),(.10,.055),(.23,.15),(.335,.28),(.372,.42),(.350,.55),(.26,.655),(.13,.705),(.05,.695),(0,.69)]
rz = lambda z: np.interp(z, [p[1] for p in BP[:9]], [p[0] for p in BP[:9]])
def fp(y, z, l=0.):
    r = float(rz(z)); return arr([math.sqrt(max(r*r-y*y, .0004))+l, y, z])
body = [lathe(BP, "body", 30, .035, 3, sm=3)]
_fc = {}
def FACEK(open_, brow, shut=0.):
    k = (round(open_*10)/10,round(brow/4)*4,round(shut*5)/5)
    if k not in _fc: _fc[k] = face(*k)
    return _fc[k]
def face(open_, brow, shut=0.):
    g = []
    for s in (1,-1):
        c = fp(s*.138,.470,-.030); d = (1,s*.20,.22); g += [eyeball(c,d,.108,.24), lidcap(c,d,.108,s*(24+brow)*(1-shut),lerp(.30,.92,shut),"lid",1.1)]
        g.append(tube([fp(s*.02,.500-brow*.0012,.062), fp(s*.13,.575,.066), fp(s*.250,.610,.020)], [.022,.034,.008], "lid", 8, 3, .9))
        g += [stroke([fp(s*.225,.40,.004),fp(s*.24,.34,.004),fp(s*.22,.28,.004)],.005), stroke([fp(s*.11,.340,.006),fp(s*.16,.335,.006),fp(s*.20,.350,.006)],.004)]
    g.append(maw(fp, .165+.02*open_, lambda t: .325-.055*t*t+.02*np.cos(t*7), lambda t: .245-.12*open_+(.06+.075*open_)*t*t+.01*np.cos(t*9+1), nt=6, nb=5, L=.060, tw=.024)); return gsum(g)
for a in (.9,1.7,2.6,3.5,4.4,5.3): body.append(stroke([(rz(z)*math.cos(a+.05*math.sin(z*30))*1.012, rz(z)*math.sin(a+.05*math.sin(z*30))*1.012, z) for z in np.linspace(.50,.64,5)], .0045))
for z,a,L in ((.10,2.4,.14),(.14,4.1,.12),(.07,.9,.10),(.20,3.3,.10)): body.append(tube([(rz(z)*.9*math.cos(a),rz(z)*.9*math.sin(a),z),((rz(z)+L*.6)*math.cos(a+.2),(rz(z)+L*.6)*math.sin(a+.2),z-.02),((rz(z)+L)*math.cos(a+.1),(rz(z)+L)*math.sin(a+.1),z-.07)],[.012,.007,.002],"limb",6,3,.6))
body += [seam([(rz(z)*1.012*math.cos(a0+.2*math.sin(z*9)),rz(z)*1.012*math.sin(a0+.2*math.sin(z*9)),z) for z in (.62,.54,.46,.38,.30)]) for a0 in (-1.05,2.5)]
body = gsum(body)

def leaves(sway0, wilt0, ph=0., fl=0.):
    """floppy leafy hair; sway leans the whole crop backwards, tips lag more"""
    g = []
    for k,(az,tilt,L,W,m) in enumerate(((10,34,.44,.115,"leaf"),(80,44,.42,.105,"leaf"),(150,40,.48,.12,"leaf"),(215,46,.40,.10,"leafd"),(290,42,.45,.115,"leaf"),(330,8,.52,.12,"leaf"))):
        sway = sway0+fl*math.sin(ph-k*.9); wilt = wilt0+.8*fl*math.sin(ph-k*.9-1.2)
        a = math.radians(az); el = math.radians(90-tilt); d = arr([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]); b = arr([.05*math.cos(a),.05*math.sin(a),.68]); back = arr([-1,0,0])*sway
        p1 = b+d*.10+back*.05; p2 = b+d*.17+back*.12; g.append(tube([b-d*.02,p1,p2],[.030,.022,.018],"stem",8,3,.9)); cu = -.55-wilt-abs(sway)*.3
        x = d*.8+back*.8+arr([0,0,-.05]); x /= np.linalg.norm(x); y = np.cross((0,0,1),x); y /= max(np.linalg.norm(y),1e-6); m4 = np.eye(4); m4[:3,0]=x; m4[:3,1]=y; m4[:3,2]=np.cross(x,y); m4[:3,3]=p2-x*.04
        g.append((leaf(L,W,m,cu,.35,.014,[.12,.35,.55,.95,.80,1.05,.85,.60,.05],17,7,.22,k)+stroke([(L*u,0,cu*u*u*L+.012) for u in np.linspace(.02,.85,6)],.008,3,"stem")).x(m=m4))
    return gsum(g)
_lv = {}
def LV(s,w,ph=0.,fl=0.):
    k = (round(s,2),round(w,2),round(ph%6.2832,1) if fl else 0.,round(fl,2))
    if k not in _lv: _lv[k] = leaves(*k)
    return _lv[k]
FORK = gsum([tube([(0,0,0),(.004,.003,.25),(0,0,.52)],[.022,.019,.021],"wood",9,4,.95,wobble=.12), tube([(0,0,.50),(0,0,.60)],[.026,.022],"iron",9,1,.9), tube([(0,-.10,.70),(0,-.085,.635),(0,0,.61),(0,.085,.635),(0,.10,.70)],.019,"iron",8,4,.95)]
       + [tube([(0,y,.62 if abs(y)<.05 else .67),(.012,y*1.05,.80),(-.012,y*1.02,.95)],[.018,.0165,.003],"iron",8,3,.95) for y in (-.10,-.034,.034,.10)])
CLAW = gsum([ball((.045,.040,.045),"limb",12,8,.08)]+[tube([(.0,.03*c,.03*s),(.045,.045*c,.045*s),(.080,.012*c,.012*s)],[.020,.017,.007],"limb",7,3,.8) for c,s in ((1,.3),(-.9,.6),(-.2,-1),(.3,1.))])

def build(z=.10, sq=1., lean=(0,0,0), xy=(0,0), feet=None, face=(.35,0), fork=((.10,.44,.12),(.06,.05,1),.36), handR=(.16,-.50,.40), sway=.1, wilt=0., flut=(0.,0.)):
    w = 1/math.sqrt(sq); B = M((xy[0]+.03,xy[1],z),arr(lean)+arr((0,-15,0)),(w,w,sq)); I = np.eye(4); out = [(body,B),(FACEK(*face),B),(LV(sway,wilt,*flut),B)]
    for k in range(6):
        a = math.radians(30+60*k); f = feet[k] if feet else (0,0); h = xf(B,[(.20*math.cos(a),.20*math.sin(a),.16)])[0]; g = arr((.36*math.cos(a)+f[0],.36*math.sin(a),f[1]))
        o = arr([math.cos(a),math.sin(a),0]); kn = h*.42+g*.58+o*.10+arr([0,0,.13]); tip = g+o*.075+arr([0,0,-.012])
        out.append((tube([h,h*.5+kn*.5+arr([0,0,.02]),kn,g*.65+kn*.35,g+arr([0,0,.018]),tip],[.050,.046,.043,.032,.027,.004],"limb",9,3,1.,wobble=.12,seed=k),I))
        out.append((tube([kn,kn+o*.05+arr([-o[1]*.05,o[0]*.05,.01])],[.014,.002],"limb",6,1,.6),I))
    F = frame_z(fork[0],fork[1]); out.append((FORK,F))
    for s in (1,-1):
        sh = xf(B,[(.05,s*.33,.40)])[0]
        if s>0: h = xf(F,[(0,0,fork[2])])[0]; ax = F[:3,2]; bk = h-sh; bk = bk-ax*(bk@ax); bk /= max(np.linalg.norm(bk),1e-6); hm = np.eye(4); hm[:3,0]=bk; hm[:3,2]=ax; hm[:3,1]=np.cross(ax,bk); hm[:3,3]=h-bk*.045
        else: h = arr(handR); d = h-sh; d[2]*=.4; hm = frame_z(h,d)@M(rot=(0,-90,0))
        out.append((CLAW,hm)); e = (sh+h)/2+arr([-.03,s*.07,-.06]); out.append((tube([sh,e,hm[:3,3]],[.044,.036,.032],"limb",9,5,1.,wobble=.12,seed=9+s),I))
    return out
REST = dict(z=.10, sq=1., lean=(0.,0.,0.), xy=(0.,0.), feet=((0.,0.),)*6, face=(.35,0.,0.), fork=((.10,.46,.10),(.06,.08,1.),.36), handR=(.18,-.50,.38), sway=.12, wilt=0., flut=(0.,0.))
def K(**kw): return {**REST, **kw}
FR = lambda x,z: tuple((x,z) if q in (0,5) else (0.,0.) for q in range(6))        # the two front legs
def leafy(D, dt, loop=False, gain=1., x0=None):
    """crop follows the body on a spring: it lags behind the lean and the hop and swings past"""
    lean = arr([d["lean"][1]+90*d["xy"][0] for d in D]); hop = arr([d["z"]+.55*(d["sq"]-1) for d in D])
    a = follow(lean,dt,3.4,.22,loop,x0 and x0[0]); b = follow(hop,dt,4.2,.25,loop,x0 and x0[1])
    for d,l,la,h,ha in zip(D,lean,a,hop,b): d["sway"] += gain*float(np.clip((l-la)*.020,-.5,.6)); d["wilt"] += gain*float(np.clip((h-ha)*2.6,-.28,.42))
    return D
def frames(an, n):
    if an=="idle":
        D = []
        for i in range(n):
            w = 2*math.pi*i/n; b = math.sin(w-.35*math.sin(w)); c = math.cos(w); sh = BLINK.get(i,0.)          # in quick, out slowly
            D.append(K(sq=1+.055*b, lean=(1.4*math.sin(w+.6)-1.4*math.sin(.6),1.2*b,0), sway=.12+.06*math.sin(w-1.), wilt=.05*math.sin(w-.8), flut=(w,.05), fork=((.10,.46,.10+.022*math.sin(w-.5)),(.06,.08+.03*math.sin(w-.9),1),.36), handR=(.18,-.50,.38+.035*math.sin(w-.7)), face=(.35+.06*b,0.,sh)))
        return leafy(D,1/15,True,.6)
    if an=="walk":           # two hops per round, tripod of legs by turns
        D = []
        for i in range(n):
            w = 2*math.pi*i/n; q = (2*i/n)%1; s,c = math.sin(w),math.cos(w); p = min(max((q-.10)/.80,0),1); h = 4*p*(1-p)
            sq = track([(0.,.86),(.14,1.0),(.26,1.10),(.50,1.02),(.80,1.07),(.92,.96),(1.,.86)],q,True)
            ft = tuple((.13*math.cos(w+(math.pi if k%2 else 0)), .13*max(0,math.sin(w+(math.pi if k%2 else 0)))) for k in range(6))
            D.append(K(z=.09+.10*h, sq=sq, lean=(7*c,9+5*math.cos(2*w+.4),3*s), feet=ft, sway=.36, wilt=.02, flut=(2*w,.07), fork=((.16+.05*c,.44,.17+.07*h),(.20,.02+.10*s,1),.36), handR=(.18-.12*c,-.48,.42+.05*h), face=(.35+.15*h,0.,0.)))
        return leafy(D,1/24,True)
    WE = K(z=.07, sq=.87, lean=(0,-20,14), xy=(-.12,0.), sway=-.02, wilt=.08, fork=((-.62,.42,.46),(1,-.05,.06),.30), handR=(.44,-.42,.52), face=(0.,-10.,0.))
    def wind(n):
        ks = [(0.,K()),(.12,K(sq=1.05,lean=(0,6,-4),xy=(.02,0.),handR=(.20,-.50,.44),face=(.2,0.,0.))),(.42,K(z=.06,sq=.82,lean=(0,-25,18),xy=(-.15,0.),fork=((-.68,.42,.50),(1,-.08,.02),.30),handR=(.48,-.40,.58),feet=FR(.03,.05),face=(0.,-10.,0.))),(.60,WE),(1.,WE)]
        D = []
        for i in range(n):
            d = track(ks,(i+1)/n); j = shiver(i,n,.55,.010); d["xy"] = (d["xy"][0]+j*.6,d["xy"][1]+j); d["lean"] = (d["lean"][0]+j*130,d["lean"][1],d["lean"][2]); d["flut"] = (i*1.9,.03+.06*(i/n>.5)); D.append(d)
        return D
    def hit(n):
        OUT = K(z=.12, sq=1.16, lean=(0,17,-9), xy=(.13,0.), feet=FR(.13,.08), fork=((-.36,.27,.43),(1,-.08,-.02),.12), handR=(-.10,-.52,.52), face=(.9,8.,0.), sway=.30)
        ks = [(0.,WE),(.12,{**WE,"sq":1.02,"lean":(0,-4,6),"xy":(-.04,0.),"face":(.6,8.,0.)}),(.26,OUT),(.42,K(z=.09,sq=.86,lean=(0,21,-14),xy=(.20,0.),feet=FR(.15,0.),fork=((.03,.26,.33),(1,-.10,-.07),.12),handR=(-.18,-.50,.54),face=(.9,8.,0.),sway=.30)),(.56,K(sq=.93,lean=(0,16,-12),xy=(.17,0.),feet=FR(.14,0.),fork=((-.03,.26,.34),(1,-.10,-.05),.12),handR=(-.12,-.52,.50),face=(.8,8.,0.),sway=.2)),(.80,K(sq=1.05,lean=(0,-3,2),xy=(.03,0.),feet=FR(.04,.03),fork=((.06,.44,.14),(.34,.06,1.),.34),handR=(.16,-.50,.44),face=(.5,2.,0.))),(1.,K())]
        D = [track(ks,(i+1)/n) for i in range(n)]
        for i,d in enumerate(D): d["flut"] = (i*1.6,.05)
        return D
    if an in ("windup","attack"):        # sprung as one movement, so the leaves run on from one into the other
        a,b = wind(10),hit(10); D = leafy(a+b,[.05]*10+[.024]*10,x0=(0.,.10))[0 if an=="windup" else 10:][:10]
        if an=="attack":
            for i,k in ((7,.35),(8,.7),(9,1.)): D[i]["sway"] = lerp(D[i]["sway"],.12,k); D[i]["wilt"] = lerp(D[i]["wilt"],0.,k)
        return D
    H = [K(z=.12,sq=1.08,lean=(3,-10,0),xy=(-.05,0.),sway=.1,fork=((.05,.50,.20),(-.18,.20,1),.36),handR=(.20,-.48,.60),feet=FR(0.,.05),face=(.9,8.,0.)),K(z=.13,sq=.86,lean=(8,-23,0),xy=(-.10,0.),sway=-.35,wilt=.25,fork=((.0,.50,.26),(-.35,.35,1),.36),handR=(.20,-.46,.72),feet=FR(0.,.10),face=(.9,8.,0.)),K(z=.12,sq=.92,lean=(3,-20,2),xy=(-.10,0.),sway=-.22,wilt=.36,fork=((.0,.50,.24),(-.30,.30,1),.36),handR=(.22,-.48,.70),feet=FR(0.,.08),face=(.7,8.,.4)),K(z=.11,sq=1.03,lean=(5,-13,0),xy=(-.07,0.),sway=.02,wilt=.12,fork=((.04,.49,.19),(-.16,.20,1),.36),handR=(.20,-.49,.56),feet=FR(0.,.04),face=(.6,4.,.2))]
    return H
_fr = {}
def pose(an, i, n):
    if an not in _fr: _fr[an] = frames(an,n)
    return build(**_fr[an][i])
if __name__=="__main__":
    A = [("idle",18,15),("walk",16,24),("windup",10,20),("attack",10,40),("hurt",4,20)]; a = args()
    render_char("turnip", pose, A, 440, 360, 250, .38, test=eval(a[1]) if a and a[0]=="test" else None, only=a[0].split(",") if a else None)
