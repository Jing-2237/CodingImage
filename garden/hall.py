"""Water pavilion, gallery, footing, access bridge. One complete group.
All measurements in architectural study coordinates. The horizon is y=419.
"""
from art import *
from math import sqrt
def draw(previous):
 R=random.Random(4117);r=R.uniform;pick=R.choice;nr=np.random.default_rng(660)
 s=2;layer=Image.new('RGBA',(1640*s,818*s));d=ImageDraw.Draw(layer)
 def XY(points):return [(int(x*s+.5),int(y*s+.5)) for x,y in points]
 def p(v,f):d.polygon(XY(v),C(f))
 def l(v,f,w=1):d.line(XY(v),C(f),max(1,round(w*s)),joint='curve')
 def e(x,y,rx,ry,f):d.ellipse((int((x-rx)*s),int((y-ry)*s),int((x+rx)*s),int((y+ry)*s)),C(f))
 def box(x,y,X,Y,f):d.rectangle((round(x*s),round(y*s),round(X*s),round(Y*s)),C(f))
 def panel(v,shader):
  xs,ys=zip(*v);x=int(min(xs))-1;y=int(min(ys))-1;w=int(max(xs))-x+3;h=int(max(ys))-y+3
  mask=Image.new('L',(w*s,h*s))
  ImageDraw.Draw(mask).polygon(XY([(a-x,b-y) for a,b in v]),255)
  X,Y=grid(w,h);z=shader(X+x,Y+y,w,h)
  tile=image(z).resize(mask.size,Image.Resampling.BICUBIC)
  layer.paste(tile,(x*s,y*s),mask)
 def wood(x,y,X,Y,w,lit=1):
  l([(x,y),(X,Y)],'160f10',w)
  l([(x-w*.13,y),(X-w*.13,Y)],mix('151116','533222',lit),w*.52)
  l([(x-w*.33,y),(X-w*.33,Y)],mix('37221e','bc7743',lit),w*.105)
  l([(x+w*.31,y),(X+w*.31,Y)],'201719',w*.21)
 def glaze(points,co,t):
  mask=Image.new('L',layer.size)
  ImageDraw.Draw(mask).polygon(XY(points),int(255*t))
  layer.paste(C(co),[0,0,*layer.size],mask)
 def along(A,B,t):return tuple(x+(y-x)*t for x,y in zip(A,B))
 def facade(A,B,D,E):
  def pt(u,v):return along(along(A,B,u),along(D,E,u),v)
  def quad(u,v,U,V,f):p([pt(u,v),pt(U,v),pt(U,V),pt(u,V)],f)
  return pt,quad
 # granite footings
 def masonry(A,B,D,E,n,rows,lit,shade):
  pt,quad=facade(A,B,D,E)
  p([A,B,E,D],shade)
  for j in range(rows):
   bounds=[0]+[min(1,(i+.61*(j%2)+r(-.16,.16))/n) for i in range(1-j%2,n)]+[1]
   for u,U in zip(bounds,bounds[1:]):
    v=j/rows;V=(j+1)/rows
    if U-u<.015:continue
    base=mix(lit,shade,r(.09,.37)+.13*j)
    quad(u+.001,v+.013,U-.001,V-.006,base)
    l([pt(u+.002,v+.025),pt(U-.001,v+.025)],mix(base,'ffe5ac',.22),.85)
    l([pt(u+.001,v+.011),pt(u+.001,V)],mix(base,'282528',.43),1.3)
    for i in range(39):
     x,y=pt(r(u+.003,U-.003),r(v+.032,V-.035))
     e(x,y,r(.25,1.2),r(.16,.64),mix(base,pick(['352522','f4ddc1']),r(.07,.42)))
  for j in range(1430):
   u=r(0,1);v=r(.78,1)
   x,y=pt(u,v);e(x,y,r(.31,2.9),r(.25,1.2),mix(lit,shade,r(.6,.99)))
  l([D,E],'242321',3)
 masonry((92,590),(720,595),(92,663),(720,671),6,3,'e8af74','4b3934')
 masonry((720,595),(1087,558),(720,671),(1087,616),6,3,'878079','28262a')
 # side storey at a receding angle
 def side(x,y,X,Y,rightTop,rightBottom):
  return facade((x,y),(X,rightTop),(x,Y),(X,rightBottom))
 st,q=side(716,325,1070,598,352,554)
 q(0,0,1,1,'292022')
 q(0,.66,1,1,'a5a29c');q(0,.74,1,1,'c3bdb0')
 for i in range(18):
  t=i/18
  q(t+.005,.048,t+.052,.689,pick(['211e20','1c1b1e','191b1c','231e20']))
  q(t+.01,.12,t+.046,.62,pick(['363130','333131','302f31','27282b']))
  for j in range(3):
   u=t+.013+j*.012
   q(u,.124,u+.004,.62,'1c1618')
   q(u+.004,.17,u+.005,.57,'64534a')
  q(t+.049,.055,t+.052,.735,'504036')
  q(t+.052,.055,t+.054,.731,'1a1316')
  for v in [.14,.54,.62,.646]:q(t,v,t+.052,v+.012,'1e191c')
 q(0,.68,1,.71,'17161b');q(0,.71,1,.718,'83684d')
 # Plaster on the sunlit front, cool top shade and late-day patches through leaves
 def plaster(X,Y,w,h):
  f=fnoise(nr,w,h,[(47,.36),(17,.33),(6,.21),(2,.07)])
  t=smooth((Y-375+.044*(X-320)+f*7)/91)
  dapple=fnoise(nr,w,h,[(83,.64),(25,.46),(11,.29),(4,.1)])
  shade=smooth((dapple-.16)/1.45)
  exposure=sat(t*(.25+.6*smooth((X-227)/394)+.32*shade)-.1)
  vals=fade('644836','ffdc94',exposure)
  vals=fade('24191a',vals,sat(.44+t*.75))
  vals+=(f*6+noise(nr,w,h,1)*2.2)[...,None]
  return vals
 panel([(127,334),(731,318),(731,568),(127,562)],plaster)
 # Receding cast shadows of lattice, pillars and roof across the limewash
 for i in range(52):
  x=128+i*10.3
  p([(x,517),(x+4,516),(x+23,553),(x+18,552)],'9b6738' if x>440 else '63472e')
 for x in [144,279,425,575,703]:
  glaze([(x,384),(x+17,380),(x+15,553),(x,556)],'4f3728',.53)
 for k in range(72):
  x=r(121,687);y=r(372,398)
  l([(x,376),(x+4,y+5)],'483220',r(2,6))
 # left opening with openwork sash
 box(131,369,291,548,'21191a')
 for i in range(10):
  x=138+i*15;box(x,375,x+13,540,pick(['393534','2f2c2a','1e1c1c']))
  l([(x,377),(x,542)],'604433',1.6)
  for j in range(7):l([(x,386+j*22),(x+12,397+j*22),(x,408+j*22)],'201a1a',2.4)
 box(269,360,278,547,'1f1817')
 # round portal. The disk is not a black fill: the room has depth and a side screen.
 for i,f in [(85,'d39857'),(82,'674428'),(79,'1a1719'),(74,'141315')]:e(495,486,i,i,f)
 for i in range(17):
  x=437+i*7.3;y=486-sqrt(max(0,74**2-(x-495)**2))
  box(x,y+6,x+6.2,530,pick(['292323','1a1a1c','262324','1a191b']))
  if i in (4,7,13):l([(x,y+4),(x,532)],'503427',1.4)
  for j in range(6):
   Y=450+j*11
   if Y>y+7:box(x,Y,x+6,Y+2,'141214')
 for x in [451,480,508]:
  box(x,485,x+16,514,'111216')
  for y in [490,498,506]:box(x,y,x+13,y+2,'826747')
 box(512,419,516,535,'140f12')
 # outer gallery, carved brackets beneath the canopy
 for i in range(4):
  L=105+153*i
  for direction in (1,-1):
   x=L+((1-direction)*.5)*153
   l([(x,365),(x+direction*72,365),(x+direction*72,378),(x+direction*42,378),(x+direction*42,385),(x+direction*21,385),(x+direction*21,396),(x,396)],'241817',3)
   for j in range(4):
    X=x+direction*(6+j*19);y=390-6*j
    l([(X,y),(X,y-14),(X+direction*15,y-14),(X+direction*15,y-5),(X+direction*7,y-5),(X+direction*7,y-10)],'251814',2.5)
 for i,x in enumerate([108,259,410,561,713]):
  wood(x,320,x,556,13.8,1 if i in (3,4) else .66)
  for y,w,f in [(361,18,'1f1513'),(368,15,'63412b'),(370,13,'201616'),(532,19,'281819'),(541,21,'554438')]:box(x-w/2,y,x+w/2,y+6,f)
  for j in [-1,1]:
   p([(x,357),(x+j*51,357),(x+j*48,364),(x+j*22,370),(x+j*8,387),(x,395)],'251615')
   l([(x+j*6,386),(x+j*24,367),(x+j*47,362)],'815532',1.8)
 # white plinth
 def apron(X,Y,w,h):
  t=(X-410)*.0016+.55+.09*noise(nr,w,h,27)
  return fade('aa8364','ffe4ac',sat(t))+(noise(nr,w,h,1)*3+(Y-563)*.53)[...,None]
 panel([(100,539),(720,544),(720,598),(100,594)],apron)
 p([(720,545),(1073,511),(1073,563),(720,599)],'aba79e')
 wood(726,334,729,544,11,.25)
 l([(726,523),(1071,498)],'37291e',4)
 l([(96,539),(720,544)],'7b5031',6)
 # mahogany leaners and balcony bars
 for a,b in [(99,258),(258,409),(409,562),(562,613)]:
  for x in np.arange(a+6,b-3,11):
   y=534+.009*x
   l([(x,y),(x-6,y-25),(x-4,y-32)],'1c1314',5.2)
   l([(x-1.4,y-1),(x-8,y-23)],'98603c',1.25)
  for y,col,t in [(498,'482618',6),(495,'ad7449',1.5),(508,'321b11',3.5),(534,'271719',7),(539,'8b5432',2.1)]:
   l([(a,y+.009*a),(b,y+.009*b)],col,t)
  wood(a,487,a,544,7)
  e(a,486,5,5,'291a16')
 wood(613,489,613,541,9)
 # upper storey. Each window has a transom and mitred fretwork.
 def screen(A,B,D,E,count,side):
  u,q=facade(A,B,D,E)
  q(0,0,1,1,'15151a' if side else '281914')
  def colour(i,x):
   sun=exp(-((i/count-.51)/.29)**2)
   return mix('7c7665' if side else '9d744c','ffd58a',x*(.13 if side else sun))
  for i in range(count):
   t=i/count;dx=1/count
   for j in range(2):
    v=j*.433+.079
    def Q(a,b,c,d,f):q(t+a*dx,v+b*.42,t+c*dx,v+d*.42,f)
    Q(.058,.02,.948,.985,'21191a')
    Q(.084,.066,.915,.933,colour(i,.94))
    Q(.1,.09,.887,.92,'493123' if not side else '312729')
    Q(.128,.126,.858,.876,colour(i,.84))
    Q(.217,.206,.791,.79,'2e201b' if not side else '241b19')
    Q(.249,.239,.756,.733,colour(i,.73))
    Q(.278,.277,.728,.703,mix('333336' if side else '654730','e5bd7b',r(.06,.42)))
    for a in [.145,.800]:
     Q(a,.13,a+.024,.867,'462f23')
    for f in [.18,.805]:Q(.128,f,.856,f+.027,'462d1c')
    for a in [.211,.71]:
     for f in [.192,.68]:Q(a,f,a+.061,f+.095,'362018')
   q(t,.01,t+.041*dx,.97,'896041' if not side else '45362e')
   q(t+.94*dx,.02,t+dx,.997,'181417')
  for y,w,f in [(0,.095,'100f13'),(.49,.042,'271915'),(.936,.067,'1d181a'),(.957,.012,'977250')]:q(0,y,1,y+w,f)
 screen((216,169),(659,154),(216,294),(659,290),8,False)
 screen((659,154),(1007,197),(659,290),(1007,314),10,True)
 # rounded bands of fired tiles on a ruled, gently up-curved roof plane
 def roof(a,b,d0,d1,n,side=False,lift=32):
  def coord(t,v):
   x,y=along(along(a,b,t),along(d0,d1,t),v)
   y+=12*sin(pi*v)-lift*(abs(t*2-1)**7)*v
   return x,y
  def trace(v):
   return [coord(i/108,v) for i in range(109)]
  area=trace(0)+trace(1)[::-1]
  p(area,'29282a')
  edge=trace(1)
  for k,color in [(21,'100f13'),(14,'201a19'),(10,'1c191c'),(5,'3f3832')]:l([(x,y+k*.47) for x,y in edge],color,k)
  for i in range(n):
   tint=r(-.09,.09)
   seg=9 if not side else 7
   def fill(U,V,P,Q,col):
    coords=[coord((i+x)/n,y) for x,y in [(U,P),(V,P),(V,Q),(U,Q)]]
    p(coords,col)
   for j in range(seg):
    t=j/seg;u=(j+1)/seg
    base=mix('18171b' if not side else '11131a','66605a' if not side else '464851',r(.18,.56)+tint)
    fill(-.04,1.05,t,u+.007,base)
    fill(.667,1.03,t,u,mix(base,'131319',.76))
    fill(.78,.99,t,u,mix(base,'b4a690' if not side else '9ea3a8',r(.17,.39)))
    fill(.807,.858,t,u,mix(base,'d2c4ac',r(.19,.47)))
    fill(.022,.25,t,u,mix(base,'141215',.44))
    l([coord((i+.07)/n,u),coord((i+.98)/n,u+.008)],'161516' if not side else '101116',r(.71,1.83))
    if i%3!=2:l([coord((i+.28)/n,u-.014),coord((i+.86)/n,u-.009)],'564c40' if not side else '373435',.64)
   x,y=coord((i+.46)/n,1);dw=(d1[0]-d0[0])/n*.49
   z=r(.79,1.02)
   p([(x-dw,y-1),(x+dw,y-1),(x+dw*.78,y+4),(x,y+10*z),(x-dw*.76,y+5)],pick(['776853','665747','4f4740']) if not side else '4d4845')
   e(x,y+2,dw*.69,2.7,'332c28' if not side else '252329')
   e(x+dw,y,2.8,2.3,'898377' if not side else '565350')
  l(trace(.01),'1d1a19',3)
  l(trace(.02),'766153' if not side else '574c43',1.1)
 def ridge(points,bright=1):
  l(points,'1c191b',15)
  l([(x,y-4) for x,y in points],mix('58544f','cca978',bright),10)
  l([(x,y-7) for x,y in points],mix('79736a','f3d4a0',bright),3)
  l([(x,y-1) for x,y in points],'4d4239',1.5)
  l([(x,y-3) for x,y in points],'816f5a',.85)
 def horn(x,y,sign=1):
  v=[(x,y+8),(x+8*sign,y-1),(x+18*sign,y-17),(x+20*sign,y-33)]
  l(v,'211c1e',9);l([(u-3,k-3) for u,k in v],'97806a',2)
  for i in range(4):
   X=x+sign*(1+i*4);Y=y-i*6
   e(X,Y,6-i*.52,3,'332725');l([(X-4,Y-2),(X+2,Y-2)],'b49a74',1.25)
 # gable with a lime mortar relief
 p([(174,141),(436,32),(709,104),(972,165),(996,221),(178,201)],'504538')
 p([(658,101),(866,94),(1020,152),(1017,200),(684,162)],'332d2c')
 # Continuous receding slope, seen between the gable and the far ridge
 p([(439,40),(837,88),(971,124),(1045,124),(1039,183),(671,142)],'2c2725')
 for j in range(85):
  t=j/84;x,y=along((451,43),(840,88),t);X,Y=along((682,130),(1007,164),t)
  l([(x,y),(x+(X-x)*.31,y+(Y-y)*.42),(X,Y)],'514841',1)
 p([(173,123),(196,120),(166,178),(147,174)],'493f33')
 p([(1008,134),(1047,126),(1044,191),(1012,190)],'242326')
 ridge([(441,39),(841,90),(887,102),(968,125),(1020,133),(1047,126)],.5)
 for j in range(740):
  x=r(309,646);Y=43+abs(x-438)*.32
  if Y>=118:continue
  y=r(Y,118)
  e(x,y,r(.5,4),r(.4,3),pick(['937757','594a3a','41332d','816750','bea172','3b332d']))
 ridge([(173,124),(253,109),(330,86),(392,55),(436,34),(499,61),(590,90),(653,100),(694,96)],.93)
 for i in [-1,1]:
  for j in range(3):
   h=14-j*3
   q=[(438+i*(16+39*j+h*cos(k/7)),83+j*7+h*sin(k/7)) for k in range(30)]
   l(q,'4d3a29',6);l([(x,y-1) for x,y in q],'ab8255',2.1)
 e(439,80,8,10,'a08661');e(438,82,5,6,'514334')
 horn(1046,128,1);horn(173,126,-1)
 roof((646,110),(974,141),(693,175),(1048,215),45,True,24)
 roof((275,119),(608,100),(148,198),(697,175),44,False,25)
 ridge([(602,100),(644,116),(679,125),(696,127),(713,119)],.85)
 horn(695,149);horn(150,173,-1);horn(1045,193)
 # lower roof
 p([(996,315),(1136,340),(1134,356),(1076,352)],'201f1e')
 p([(208,281),(664,277),(1016,303),(1124,374),(720,387),(69,385)],'2b2826')
 roof((665,278),(1004,306),(761,371),(1134,388),51,True,30)
 roof((208,281),(662,277),(54,374),(761,371),55,False,31)
 ridge([(208,281),(186,299),(146,322),(92,336),(59,336)],.47)
 ridge([(662,277),(695,302),(725,321),(747,329),(765,324)],1)
 ridge([(1000,304),(1048,330),(1091,344),(1118,344),(1137,338)],.36)
 horn(54,343,-1);horn(762,340);horn(1132,357)
 for x in [205,367,555,676]:
  y=386
  l([(x,y-13),(x,y+2)],'261614',1.6)
  e(x,y+4,6,9,'7f2012');e(x-1,y+3,4,7,'bf3918');e(x-2,y+2,1.5,4,'ff8845')
  l([(x,y+11),(x,y+17)],'812919',1.2)
 # connected zig-zag slab bridge. Paired stone piers and hand rails in perspective
 def span(x0,y0,x1,y1,N,size):
  def P(u,v=0):
   x,y=along((x0,y0),(x1,y1),u)
   return (x,y+v*size)
  for j in range(N):
   u=(j+.15)/N;x,y=P(u,0);w=35*size
   foot=782-73*u if x0>1000 else 711+72*u
   for k in [-1,0]:
    X=x+14*size*k;Y=y+12*k
    p([(X-w,Y),(X+w,Y),(X+w,foot),(X-w,foot-4)],'343334' if k else '685e52')
    p([(X-w,Y),(X-w+16,Y),(X-w+17,foot-3),(X-w,foot-4)],'926f50')
    p([(X-w,Y),(X+w,Y),(X+w,Y+25),(X-w,Y+19)],'362e29')
    l([(X-w,foot-8),(X+w,foot-4)],'372f2a',6)
    for a in range(14):
     yy=Y+26+(a*1.719%1)*(foot-Y-28)
     xj=X+sin(a*3.17)*w*.8
     l([(xj,yy),(xj+sin(a+1)*5,yy+2)],'564b3b',2)
  dx=-26 if x0>1000 else 44
  def B(u,V):
   x,y=P(u,V)
   return x+dx,y-27
  p([P(0,0),P(1,0),B(1,0),B(0,0)],'a89980')
  l([B(0,0),B(1,0)],'39291f',6)
  for j in range(2*N):
   l([B(j/(2*N),0),P(j/(2*N),0)],'655747',1.8)
  l([B(0,-43),B(1,-43)],'695340',9)
  l([B(0,-48),B(1,-48)],'e1b376',2.6)
  for j in range(N+1):
   l([B(j/N,-47),B(j/N,0)],'594837',11)
   l([B(j/N,-51),B(j/N,-45)],'ddb47c',14)
  for t,col,width in [(-18,'453933',12),(-8,'736050',11),(0,'bd946b',17),(6,'463930',5)]:
   l([P(0,t),P(1,t)],col,width*size)
  for j in range(N):
   a=j/N;b=(j+1)/N
   l([P(a,-7),P(b,-7)],'e7b77f',3.4*size)
   l([P(a,-15),P(a,6)],'4b3725',2)
   for t in [-53,-16]:
    x,y=P(a,t);X,Y=P(b,t)
    l([(x,y),(X,Y)],'614838',14*size);l([(x,y-3),(X,Y-3)],'a98460',10*size)
    l([(x,y-8),(X,Y-8)],'e0b383',2.2*size)
   for u in [a,b-.025]:
    x,y=P(u,-54)
    l([P(u,-57),P(u,-7)],'735339',15*size);l([(x-4,y),(x-4,y+47*size)],'ca9357',6*size)
    box(x-10*size,y-10*size,x+10*size,y-4*size,'af8863')
    l([(x-10*size,y-11*size),(x+9*size,y-11*size)],'f6c485',2)
 span(1082,676,1576,624,3,.74)
 span(643,602,1099,680,3,.98)
 # Keep stone texture sharper than the wash across the facade
 a=np.asarray(layer.resize((1640,818),Image.Resampling.LANCZOS)).copy()
 X,Y=grid(1640,818);q=fnoise(nr,1640,818,[(1,4.5),(3,2.8),(9,2.6),(28,3.4),(79,3)])
 q+=fnoise(nr,1640,818,[(1,4.5),(3,2.3),(5,1.9),(23,4)])*smooth((Y-529)/60)
 # Natural shadows from branches. Cooler light on the east side.
 dap=fnoise(nr,1640,818,[(46,1),(23,.65),(7,.26),(3,.12)])
 m=1-.34*smooth((dap+.23)/1.1)*(.23+.77*sat(1-((X-425)/450)**2))*smooth((Y-181)/194)
 m-=sat((Y-611)/53)*(.19+.16*sat((X-716)/30))
 gl=np.exp(-((X-428)/123)**2-((Y-222)/32)**2)
 edge=np.exp(-((X-571)/334)**2-((Y-617)/76)**2)
 shade=smooth((X-716)/100)
 for k in range(3):
  p0=a[:,:,k].astype('f')
  a[:,:,k]=np.clip(p0*m+q*sat(.28+p0/112)+gl*[113,72,34][k]+edge*[48,23,6][k]+shade*[0,4,9][k]+[3,4,5][k],0,255)
 z=blank();z.paste(Image.fromarray(a),(221,133))
 return texture(z,5454,.74,.39,.36)
