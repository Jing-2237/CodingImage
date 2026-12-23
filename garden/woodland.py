"""One continuous far bank, mottled deciduous forest and its bank."""
from art import *
from trees import tree,shrub
def draw(previous):
 R=random.Random(1869);r=R.uniform
 z=blank()
 # distant forest
 for i in range(43):
  x=-13+i*50;h=121+99*(1+sin(x*.004+.6))+r(-23,49)
  tree(z,(x,617),h,r(129,246),R.choice(['green','bottle','ochre','bottle']),i,lean=r(-33,30),light=.05,density=1,limbs=5)
 z=blur(z,1.7)
 a=np.asarray(z).copy();h=655;x,y=grid(W,h)
 a[:h,:,:3]=fade(a[:h,:,:3],'c6ccc3',sat(.24+.37*np.exp(-((x-1532)/366)**2)+.18*np.exp(-((y-530)/71)**2)))
 z=Image.fromarray(a)
 # garden canopy
 for k,(x,y,h,w,col,lean,ex,den) in enumerate([
 (109,635,432,397,'green',-57,-.12,1.3),(352,627,478,420,'amber',-56,.04,1.1),
 (951,635,441,449,'ochre',80,-.05,1.2),(1170,619,360,304,'copper',70,-.13,.74),
 (773,636,526,587,'copper',-77,.08,.72),(2057,630,487,527,'ochre',13,-.1,.64),
 (1812,649,393,312,'russet',-4,-.07,.75),(1306,625,281,297,'green',-14,-.13,1.22),
 (666,642,414,410,'green',6,-.15,1.3),(281,634,301,386,'bottle',39,-.05,1.28),
 (1913,641,322,373,'bottle',-44,-.04,1.33)]):
  tree(z,(x,y),h,w,col,k+267,lean=lean,light=ex,density=den,limbs=10)
 d=ImageDraw.Draw(z)
 d.rectangle((0,587,W,642),(30,36,28))
 for i in range(78):
  x=i*27;h=r(24,122)*(.87+.24*sin(.012*x));q=R.choice(['green','bottle','bottle','green','ochre'])
  shrub(z,x,613-h*.61,r(43,167),h,q,1600+i,-.18)
 for i in range(4200):
  x=r(0,W);y=r(596,644);w=r(1,18);v=r(1,8)
  d.ellipse((x-w,y-v,x+w,y+v),R.choice([(32,37,29),(36,36,33),(43,47,41),(21,30,26),(47,46,36),(54,54,46)]))
 for i in range(108):
  x=r(-20,W);h=r(9,39)*(1+.36*sin(x*.026))
  shrub(z,x,627-h*.7,r(25,80),h,R.choice(['bottle','bottle','green','green','amber']),2656+i,-.20,.61)
 for i in range(61):
  x=r(0,W);y=r(626,645);w=r(5,43);h=r(3,13)
  d.polygon([(x-w,y),(x-w*.62,y-h),(x+w*.52,y-h*.87),(x+w,y),(x+w*.44,y+3)],R.choice([(37,38,30),(33,34,34),(46,44,37)]))
  d.line((x-w*.62,y-h,x+w*.52,y-h*.87,x+w*.69,y-h*.74),R.choice([(86,75,61),(113,103,87),(58,56,48)]),2)
 # golden atmospheric scatter
 h=667
 x,y=grid(W,h)
 a=np.asarray(z).copy()
 t=np.exp(-((x-1494)/410)**2-((y-280)/308)**2)
 f=.016+.18*t+.14*np.exp(-((y-576)/72)**2)
 a[:h,:,:3]=fade(a[:h,:,:3],'e6d4c3',f)
 z=Image.fromarray(a)
 return texture(z,712,1,.74,.78)
