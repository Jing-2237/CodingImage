"""Extra canvas outside the viewfinder. Locked in-frame PNGs remain read-only."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageChops
import math,random,types,sys,json,importlib,hashlib
import numpy as np
import art,trees,shore,oldtree,maples,woodland
W=2048;H=1280
def world(index,ox,oy,right):
 size=(W+ox+right,H+oy)
 def empty():return Image.new('RGBA',size)
 class Painter:
  def __init__(self,im,*a,**kw):self.d=ImageDraw.Draw(im,*a,**kw)
  def pts(self,q):
   if isinstance(q[0],(float,int,np.number)):return tuple(v+(ox if j%2==0 else oy) for j,v in enumerate(q))
   return [(x+ox,y+oy) for x,y in q]
  def line(self,q,*a,**kw):self.d.line(self.pts(q),*a,**kw)
  def ellipse(self,q,*a,**kw):self.d.ellipse(self.pts(q),*a,**kw)
  def polygon(self,q,*a,**kw):self.d.polygon(self.pts(q),*a,**kw)
  def rectangle(self,q,*a,**kw):self.d.rectangle(self.pts(q),*a,**kw)
 def clone(func,**globals_):
  ns=func.__globals__.copy()
  ns.update(globals_)
  return types.FunctionType(func.__code__,ns,func.__name__,func.__defaults__)
 override=types.SimpleNamespace(Draw=Painter)
 fn={name:clone(getattr(module,name),ImageDraw=override) for name,module in [('tree',trees),('shrub',trees),('sedge',shore),('fallen',shore)]}
 def group(z,seed,coords):return shore.group(z,seed,[(x+ox,y+oy,*tail) for x,y,*tail in coords])
 widegrain=clone(art.texture,blank=empty)
 def grid(w,h):x,y=art.grid(size[0],h);return x-ox,y
 source={2:woodland,4:maples,5:oldtree}[index]
 model=clone(source.draw,ImageDraw=override,group=group,texture=widegrain,blank=empty,grid=grid,**fn)
 s=model(None)
 # Finish both ends of the embankment outside the original field of view.
 under=empty();R=random.Random(781);r=R.uniform;D=Painter(under)
 if index==5:
  D.polygon([(-359,867),(-207,737),(31,696),(102,881),(0,997),(-256,973)],art.C('25241a'))
  trees.tree(under,(ox-146,oy+786),682,506,'ochre',541,lean=-67,light=-.05,density=.87)
  # The original trunk divides again beyond the photographic frame
  D.line([(-13,208),(-39,153),(-78,80),(-112,40)],art.C('241e16'),10)
  D.line([(-21,192),(-82,171),(-150,61)],art.C('211e18'),9)
  def spray(x,y,distance,ang,n):
   X=x+distance*math.cos(ang);Y=y+distance*math.sin(ang)
   D.line([(x,y),(x+(X-x)*.5+r(-5,5),y+(Y-y)*.5+r(-5,5)),(X,Y)],art.C('261d15'),max(1,round(.23*n*n)))
   if n:
    for a in [-1,0,1]:spray(X,Y,distance*r(.54,.78),ang+.67*a+r(-.52,.52),n-1)
   elif r(0,1)<.83:
    for _ in range(10):
     u=X+r(-17,17);v=Y+r(-13,13)
     D.line((u,v,u+r(-7,7),v+r(-7,7)),art.C(R.choice(['c68818','e7a01c','704209','f3c539','b07717'])),R.randint(2,6))
  spray(-110,43,87,-1.81,5)
  spray(-149,60,92,-2.23,5)
  for j in range(17):fn['shrub'](under,r(-315,16),r(678,807),r(56,105),r(56,119),'bottle',447+j,-.13,1.28)
  for j in range(30):
   x=-344+12*j;fn['shrub'](under,x,r(802,908),r(40,110),r(40,82),'green',808+j,-.15)
  group(under,83,[(x,round(987+.115*x+r(-12,12)),int(r(103,207)),int(r(109,196)),.63) for x in range(-399,55,75)])
  for x in range(-380,0,49):fn['sedge'](under,x,round(888+.08*x),r(58,114),-x)
 elif index==4:
  D.polygon([(2000,727),(2153,702),(2334,801),(2341,857),(2030,912)],art.C('282517'))
  for i in range(24):fn['shrub'](under,r(2040,2265),r(667,779),r(45,89),r(47,101),'green',224+i,-.14)
  group(under,141,[(x,round(918-(x-2048)*.16+r(-9,9)),int(r(102,172)),int(r(124,216)),.72) for x in range(2051,2380,55)])
  for x in range(2083,2358,38):fn['sedge'](under,x,round(831-(x-2048)*.16),r(34,85),x)
 else:
  for sx,l in [(0,-1),(2048,1)]:
   D.polygon([(sx,554),(sx+l*147,584),(sx+l*232,635),(sx,644)],art.C('26251d'))
   for j in range(18):
    x=sx+l*r(10,175)
    fn['shrub'](under,x,580,r(41,87),r(38,92),'bottle',217+j,-.11)
   group(under,966,[(sx+l*x,646,int(r(49,106)),int(r(37,68)),.68) for x in range(30,251,38)])
 under=widegrain(under,532,.86,.75,.65)
 under.alpha_composite(s)
 path=Path(f'layers/{index:02d}.png')
 assert hashlib.sha256(path.read_bytes()).hexdigest()==path.with_suffix('.sha256').read_text().strip()
 locked=Image.open(path)
 under.paste(locked,(ox,oy))
 assert under.crop((ox,oy,ox+W,oy+H)).tobytes()==locked.tobytes()
 x,y,a,b=under.getbbox()
 print('layer',index,'actual extents',x-ox,y-oy,a-ox,b-oy,'available',-ox,-oy,W+right)
 out=under.crop((x-2,y-2,a+2,b+2));out.save(f'wide/{index:02d}.png')
 view=Image.new('RGB',out.size,'#e7e5de');view.paste(out,mask=out.getchannel('A'));view.thumbnail((790,527));view.save(f'wide/check{index}.jpg',quality=92)
 return [x-ox-2,y-oy-2]
if __name__=='__main__':
 Path('wide').mkdir(exist_ok=True)
 offsets={2:world(2,473,0,499),4:world(4,0,0,558),5:world(5,725,475,0)}
 Path('wide/offset.json').write_text(json.dumps(offsets))
