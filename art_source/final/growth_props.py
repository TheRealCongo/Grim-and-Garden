"""puffs: steam. quill: one long quill of Hedgehog's Grudge, upright; its anchor is the root. unmade_bed: the flower bed that stays where he lay; its anchor is the middle.
    blender --background --factory-startup --python growth_props.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.argv = sys.argv[:1]+["--"]
import wardrobe as W
from gg import *
mat("bedsoil","#8c6550","#5c4038",var=.7,ns=6,hatch=.3,spots=("#c9a87c",11,.68)); mat("turf5","#7f9350","#576a3c",var=.65,ns=7,hatch=.3); mat("moss5","#a3ab6a","#76834c",var=.55,ns=8,hatch=.25); r = np.random.RandomState(8)
def bed():
    def soil(U,V):
        a = V*2*math.pi; k = 1+.055*np.sin(a*5+1)+.04*np.sin(a*9); z = np.interp(U,[0,.45,.68,.84,1],[.018,.022,.095,.085,-.012])+.012*np.sin(a*7+U*4)*U; return .66*k*U*np.cos(a),.40*k*U*np.sin(a),z
    g = [sheet(soil,"bedsoil",18,49,.02,1.)]
    for k in range(16): a = k*.3927+r.uniform(-.1,.1); R = r.uniform(.028,.055); g.append(ball((R,R*1.15,R*.75),"bedsoil",10,7,.18,k,.9).x((.63*math.cos(a),.38*math.sin(a),.025)))
    def dent(v): d = np.exp(-((v[:,0]-.0)**2/.004+(v[:,1])**2/.012)); v[:,2] -= .050*d*(v[:,2]>0); return v
    g += [ball((.135,.215,.075),"moss5",26,14,.07,3,p=.85).d(dent).x((-.405,0,.085),(0,0,4))]          # the pillow, with the hollow of his head
    def quilt(U,V):          # turf, thrown back: it comes up from the foot end and turns over
        v = V*2-1; x = np.interp(U,[0,.55,.70,.80,.90,1],[.62,.10,.045,.050,.115,.205]); z = np.interp(U,[0,.10,.30,.55,.70,.80,.90,1],[.015,.105,.125,.115,.120,.170,.178,.160]); s = .06*v*np.sin(U*3); return x+s+.05*v*(U>.0), v*(.318+.02*np.sin(U*9)+.012*np.sin(U*23)), z-.060*np.abs(v)**4+.014*np.sin(v*6+U*7)
    g += [sheet(quilt,"bedsoil",26,21,.030,1.,back="turf5")]
    q = lambda u,v: tuple(float(c) for c in quilt(np.array(u),np.array(v)))
    for k in range(9): v = (k+.5)/9; p = arr(q(1.,v)); g.append(tube([p,p+arr((.030,.012*(-1)**k,-.012)),p+arr((.055+.02*(k%3),.0,-.040))],[.009,.007,.002],"bedsoil",5,3,.7))          # roots along the hem
    for k in range(46):          # grass, long round the edge and short on the quilt
        if k<30: a = k*.2094; b = arr((.60*math.cos(a),.365*math.sin(a),.045)); L = r.uniform(.09,.16); y = math.degrees(a)+r.uniform(-35,35)
        else: b = arr(q(r.uniform(.12,.5),r.uniform(.12,.88))); L = r.uniform(.05,.09); y = r.uniform(0,360)
        g.append(leaf(L,.014,"grass5",-.3,.2,.007,[.8,1.,.8,.5,.05],7,3,ink=.6).x(tuple(b),(0,-r.uniform(45,75),y)))
    for k,(x,y,h) in enumerate(((-.56,.20,.17),(-.50,-.27,.13),(-.14,.385,.20),(-.20,-.375,.12),(.60,.17,.19),(.52,-.26,.11),(.22,-.385,.14))):          # daisies in the border
        t = arr((x*1.10+r.uniform(-.02,.02),y*1.08,h+.06)); g += [tube([(x,y,.04),(x*1.02,y,h*.6),tuple(t)],[.012,.010,.009],"grass5",7,3,.8),W.DAISY[k%4].x(tuple(t),(-28*np.sign(y)*.4,18,k*40),1.12)]
    for k,(u,v) in enumerate(((.16,.30),(.30,.66),(.42,.22),(.46,.82),(.20,.86),(.50,.50))): g.append(W.DAISY[(k+1)%4].x(tuple(arr(q(u,v))+arr((0,0,.028))),(6*(k%3-1),10,k*31),.92))          # and on the quilt
    return gsum(g)
PX = 64; camera(3*PX,PX,PX//2)          # puffs: three clouds side by side, 64 px each, for Boiling Over and Slow Puncture
place([(W.cloud(k,.205),M(tuple(RIGHT*(k-1)*PX/PPU))) for k in range(3)],[0],3*PX); q = os.path.join(TMP,"p_puffs.png"); shoot(q); a = readpng(q); writepng(os.path.join(ART,"puffs.png"),a); manifest("props","puffs",{"file":"puffs.png","size":[3*PX,PX],"anchor":[PX//2,PX//2],"cells":3}); print("edge",float(max(a[0,:,3].max(),a[-1,:,3].max(),max(a[:,k*PX,3].max() for k in range(3)))))
render_prop("quill",[(W.QUILL,frame_z((0,0,0),CUP))],120,160,120); render_prop("unmade_bed",[(bed(),M(rot=(0,0,28)))],420,340,190); print("RENDERED")
