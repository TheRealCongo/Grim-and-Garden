"""Packs the rendered frames of a character into pages without Blender: python packer.py <name>"""
import sys, os, json, types, time
from unittest.mock import MagicMock
class Any_(MagicMock): pass
sys.modules["bpy"] = Any_(); m = types.ModuleType("mathutils"); m.Matrix = Any_(); sys.modules["mathutils"] = m
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gg, numpy as np
from PIL import Image
gg.readpng = lambda p: np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)/255
_man = gg.manifest
def man(*a):
    l = os.path.join(gg.ART,".lock"); t = time.time()
    while True:
        try: os.mkdir(l); break
        except FileExistsError:
            if time.time()-t > 60: raise
            time.sleep(.2)
    try:
        if gg.UP>1:          # same frame and anchor as the normal sheet, only UP times as large
            k,n,e = a; o = json.load(open(os.path.join(os.environ['GG_BASE'],'sprites.json')))['characters'][n]; assert 'sharp' not in o; ax,ay = (v*gg.UP for v in o['anchor']); dx,dy = ax-e['anchor'][0],ay-e['anchor'][1]
            e['rects'] = [[p,x,y,w,h,ox+dx,oy+dy] for p,x,y,w,h,ox,oy in e['rects']]; e['frame'],e['anchor'],e['sharp'] = [v*gg.UP for v in o['frame']],[ax,ay],gg.UP
        _man(*a)
    finally: os.rmdir(l)
gg.manifest = man; gg.camera = lambda *a: None
name,anims,w,h,ay,blob,sp,*vw = json.load(open(os.path.join(gg.TMP,sys.argv[1]+"_s"+("" if gg.UP==1 else "%dx"%gg.UP),"meta.json"))); gg.SP[0] = sp
gg.render_char(name,[None],[tuple(a) for a in anims],w,h,ay,blob,only=["pack"],views=vw[0] if vw else range(8),mono=vw[1] if len(vw)>1 else ())
