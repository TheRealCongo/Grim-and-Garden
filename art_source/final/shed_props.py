"""rake_lies: the rake on the ground with its teeth up. blender --background --factory-startup --python shed_props.py
The anchor is the middle of its shaft. Same rake as in his hand, see wardrobe4.py."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from gg import *
import wardrobe as W
d = arr((math.cos(math.radians(-62)),math.sin(math.radians(-62)),.0)); d /= np.linalg.norm(d)
render_prop("rake_lies",[(W.RAKE(),frame_z(-d*.60+arr((0,0,.045)),d,np.cross((0,0,1.),d)))],460,360,190)
