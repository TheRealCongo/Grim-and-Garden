# The post of the railing in the Weigh House, cut from the boards of the railing itself: post.py <weigh_rail.png> <out.png>
import sys
from PIL import Image, ImageDraw, ImageFilter
rail=Image.open(sys.argv[1]).convert('RGBA')
K=8; W,H=41,176
ink=(29,18,24,255)
wood=rail.crop((44,12,130,20)).convert('RGB').resize((H*K,30*K),Image.BICUBIC).rotate(90,expand=True)   # a stretch of its upper board, stood on end
def shape(grow):
    m=Image.new('L',(W*K,H*K),0); d=ImageDraw.Draw(m); g=grow*K
    d.polygon([(11*K-g,22*K),(29.5*K+g,21*K),(30.5*K+g,172*K+g),(10*K-g,172.5*K+g)],fill=255)       # the post, a little crooked
    d.polygon([(7*K-g,24*K+g),(8*K-g,14*K),(20*K,6*K-g*1.2),(33*K+g,13.5*K),(34*K+g,23.5*K+g)],fill=255)  # and its cap
    return m
out=Image.new('RGBA',(W*K,H*K),(0,0,0,0))
out.paste(Image.new('RGBA',out.size,ink),(0,0),shape(3.2))
paint=Image.new('RGB',out.size); paint.paste(wood.resize(out.size),(0,0))
shade=Image.new('L',out.size,255); d=ImageDraw.Draw(shade)
d.rectangle((23*K,0,W*K,H*K),fill=176); d.rectangle((0,24*K,W*K,29*K),fill=120)
shade=shade.filter(ImageFilter.GaussianBlur(1.2*K))
paint=Image.composite(paint,Image.new('RGB',out.size,(38,24,28)),shade)
out.paste(paint.convert('RGBA'),(0,0),shape(0))
d=ImageDraw.Draw(out)
d.line([(7.5*K,24*K),(33.5*K,23.3*K)],fill=ink,width=int(2.4*K))
d.line([(16*K,48*K),(17.5*K,66*K),(16.5*K,80*K)],fill=(60,38,34,255),width=int(1.2*K)); d.line([(25*K,118*K),(24*K,140*K)],fill=(60,38,34,255),width=int(1.1*K))
out.resize((W,H),Image.LANCZOS).save(sys.argv[2])
