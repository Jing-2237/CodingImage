"""Trees are continuous from root to twig. Leaflets are lit by a shared canopy field."""
from art import *
PALETTES={
 'copper':['30252a','61332a','9f4620','c56828','e49644','ffb744','ffdc80'],
 'amber':['34251f','644325','a86520','d9891b','edaa27','ffce51','fff08a'],
 'ochre':['292427','494122','79632a','b88e31','d9ae46','f4d379','fff599'],
 'green':['101c20','1c2920','283923','42552b','667337','909351','dad47c'],
 'bottle':['101921','19251f','253525','304032','40533b','60714a','929b62'],
 'russet':['301723','62231c','882514','b53511','df480c','fd7719','ffb241'],
 'red':['200f15','460d10','770e13','a41b12','cf2312','f44613','ff8339']
}
def palette(name):
 out=[]
 for i in range(256):
  t=i/256*6;j=int(t);k=t-j;a,b=PALETTES[name][j:j+2]
  out.append(mix(a,b,k))
 return out
PALS={s:palette(s) for s in PALETTES}
def tree(im,base,high,width,pig,seed,lean=0,light=0,density=1.,fine=1.,limbs=11,spread=1.0,bark='251f21',leaf=1):
 R=random.Random(seed);r=R.uniform;choice=R.choice
 d=ImageDraw.Draw(im);x0,y0=base;x1=x0+lean;y1=y0-high
 s=high/530;stem=max(4,high*.056);half=width/2
 mark=C(bark);pals=PALS[pig];clusters=[]
 trunkLight=C('856047');deep=C('19191b')
 def branch(x,y,X,Y,w,v,lvl,front=False):
  length=hypot(X-x,Y-y);count=max(2,int(length/(12*s+2)))
  prev=x,y;curve=r(-1,1)*min(28,length*.1)
  ang=atan2(Y-y,X-x);nx=sin(ang);ny=-cos(ang)
  mid=[]
  for i in range(1,count+1):
   t=i/count;f=t*t
   a=(t*(1-t)*4*curve+r(-1.75,1.75)*(1 if lvl<4 else .47))
   xx=x+(X-x)*t+a*nx;yy=y+(Y-y)*t+a*ny
   dy=(xx-prev[0],yy-prev[1]);ds=max(.01,hypot(*dy));n=-dy[1]/ds;u=dy[0]/ds
   m=max(.31,w*(1-t)+v*t);cc=mark if i%5 else deep
   def line(z,k,col):
    d.line((prev[0]+z*n,prev[1]+z*u,xx+z*n,yy+z*u),col,max(1,int(k+.5)))
   if m>2:
    line(0,m,deep);line(m*.11,m*.73,cc)
    if m>4:
     line(.33*m,m*.22,choice([trunkLight,(82,60,43),(56,48,40)]))
     for _ in range(int(m*.26)):
      line(r(-.42,.46)*m,r(.46,1.5),choice([cc,deep,(56,49,39),(38,32,27)]))
   else:line(0,m,cc)
   prev=xx,yy;mid.append(prev)
  if lvl>1:
   for k in range(2+(lvl==3)):
    a=ang+(1 if k%2 else -1)*r(.18,.82)
    xx,yy=mid[int(r(.28,.93)*count)]
    a-=.17*cos(a)
    dist=length*r(.37,.7)
    branch(xx,yy,xx+dist*cos(a),yy+dist*sin(a),m*.81,.21,lvl-1,front)
  if lvl==1 and R.random()<min(1,density*1.26):
   clusters.append((xx,yy,r(.58,1.48),front))
 # trunk and branch scaffold
 hubx=x0+lean*.42;huby=y0-high*.39
 branch(x0,y0,hubx,huby,stem*1.23,stem*.82,0)
 for k in range(limbs):
  sign=(-1 if k%2 else 1)
  y=huby+high*r(-.02,.17);x=x0+(hubx-x0)*(y0-y)/(y0-huby)
  dx=sign*r(.19,.78)
  if k>limbs-4:dx=r(-.29,.32)
  tx=x1+half*dx
  ty=y1+high*(r(.21,.42)+abs(dx)**2*.2)
  if k>limbs-4:ty=y1+high*r(.16,.27)
  wx=x+(tx-x)*r(.42,.74);wy=y+(ty-y)*r(.36,.64)
  branch(x,y,wx,wy,stem*r(.32,.62),stem*.26,0)
  branch(wx,wy,tx,ty,stem*.28,stem*.097,3)
  for j in range(7):
   a=r(-2.84,-.23);q=r(.07,.19)
   xx=tx+q*width*cos(a);yy=ty+q*high*sin(a)
   branch(tx,ty,xx,yy,stem*.097,stem*.039,3,j%3==0)
   if R.random()<.41:branch(xx,yy,xx+cos(a)*r(.035,.14)*width,yy+sin(a)*r(.02,.1)*high,max(.61,s),.25,2,True)
 # Fine foliage with spatially correlated penumbra, radial light fall-off and a bright rim
 R.shuffle(clusters)
 clusters.sort(key=lambda t:t[-1])
 for cx,cy,k,front in clusters:
  if cx<-55 or cy<-58 or cy>H+40 or cx>W+55:continue
  qx=(cx-x1)/half;qy=(cy-y1)/high
  exposure=.39+.18*qx+.39*(.32-qy)+.14*sin(cx*.043+cy*.016)+.078*cos(cy*.094-cx*.021)+.07*sin(cx*.181+cy*.122)+.07*front+light
  exposure+=r(-.18,.18)
  z=high*.028*k*spread;scale=max(.78,s**.55)*leaf
  sample=max(4,int((z/scale)**1.42*.55*density))
  for _ in range(sample):
   a=r(0,pi*2);m=r(0,1)**.51
   px=cx+cos(a)*z*m;py=cy+sin(a)*z*m*.71
   shad=exposure+.1*cos(a)-.12*sin(a)+r(-.16,.16)
   for i in range(4):
    X=px+r(-4,4)*scale;Y=py+r(-3,3)*scale
    t=shad+r(-.18,.18)
    if R.random()<.032:t+=.41
    co=pals[max(0,min(255,int(247*t)))]
    w=r(.46,2.25)*scale;ang=r(-1.3,1.3)
    d.line((X-w*cos(ang),Y-w*sin(ang),X+w*cos(ang),Y+w*sin(ang)),co,max(1,int(r(1.,3.55)*scale)))
def shrub(im,x,y,rx,ry,pig,seed,light=0,scale=1):
 R=random.Random(seed);r=R.uniform;pals=PALS[pig];d=ImageDraw.Draw(im)
 d.ellipse((x-rx*.92,y-ry*.9,x+rx*.92,y+ry*.8),pals[31])
 for _ in range(int(38+rx*ry*.065/scale**2)):
  a=r(0,2*pi);t=r(0,1)**.5;u=cos(a)*t;v=sin(a)*t
  cx=x+rx*u;cy=y+ry*v
  exposure=.35+.13*u-.2*v+.1*sin(cx*.058+cy*.04)+.08*sin(cy*.12-cx*.05)+r(-.12,.15)+light
  for _ in range(14):
   X=cx+r(-6,6)*scale;Y=cy+r(-4.5,4.5)*scale
   tint=max(0,min(255,int(226*(exposure+r(-.21,.21)+(cy-Y)/41))))
   d.line((X,Y,X+r(-3.4,3.4)*scale,Y+r(-3.4,.5)*scale),pals[tint],int(r(.5,3.9)*scale)+1)
