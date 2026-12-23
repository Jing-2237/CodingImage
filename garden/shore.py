from art import *
from trees import shrub,tree
def boulder(im,x,y,w,h,seed,lum=1.0):
 r=np.random.default_rng(seed);u,v=grid(w,h);u=u/w;v=v/h
 a=fnoise(r,w,h,[(w*.28,.97),(w*.12,.54),(w*.05,.21),(w*.025,.13),(1,.055)])
 b=fnoise(r,w,h,[(h*.29,.78),(h*.12,.5),(h*.04,.18),(2,.09)])
 xx=(u-.5)*2.28+.088*a+.096*b;yy=(v-.55)*2.32+.12*b
 q=1.0-abs(xx)**2.72-abs(yy)**2.62-.13*a
 mask=smooth(q*12+.27)*smooth(1.5-31*(v-.95+.011*b))
 m=fnoise(r,w,h,[(16,.95),(8,.49),(3,.23),(1,.19)])
 n=fnoise(r,w,h,[(4,.83),(2,.72),(1,.68)])
 fiss=abs(b+a*.3+v*5-.7*u-2.6);deep=np.exp(-fiss*11)*.099
 depth=np.maximum(q,0)**.49-.092*b-.06*a-deep+.044*m+.009*n
 gy,gx=np.gradient(depth)
 gx*=w*.39;gy*=h*.39
 L=sat((.38-gx*.4+gy*.95)/np.sqrt(1+gx*gx+gy*gy))
 z=(.36+.27*sat(1.8-v*2.13)+L*.6+.024*n-.053*m-.17*deep)*lum
 grey=fade('4f5257','c1b5a3',sat(.41+b*.29+a*.16))
 grey=grey*z[...,None]
 grey=fade(grey,'15191d',sat((v-.31)*1.1+.17*a)*.91)
 grey=fade(grey,'2d300e',.79*smooth(.5+m*.95+(.42-v)*3-.9+.22*n))
 grey+=sat((.44-v)*2.3+m*.4-.13)[...,None]*vec('2a210e')
 out=image(grey).convert('RGBA');out.putalpha(image(255*mask));im.alpha_composite(out,(x-w//2,y-h))
def sedge(z,x,y,S,seed):
 R=random.Random(seed);r=R.uniform;d=ImageDraw.Draw(z)
 for i in range(141):
  a=r(-1,1);h=S*r(.31,1)*(1-.21*abs(a));X=x+r(-9,9);Y=y+r(-2,3)
  dx=a*h*1.3;dy=-h+abs(a)**2*h*1.4
  pts=[(X+dx*t,Y+dy*t*t-1.68*h*t*(1-t)) for t in [0,.15,.25,.41,.6,.8,1]]
  co=R.choice(['162319','344125','555426','65682f','92934e','8c6d31','3d5125'])
  d.line(pts,C(co),int(r(1.2,2.6)))
def group(z,seed,coords):
 for i,(x,y,w,h,lum) in enumerate(coords):boulder(z,x,y,w,h,seed+i,lum)
def fallen(z,seed,x,y,w,h,n):
 R=random.Random(seed);r=R.uniform;d=ImageDraw.Draw(z)
 for i in range(n):
  u=r(-1,1);X=x+w*u;Y=y+r(-1,1)*h*math.sqrt(1-u*u)
  d.line((X,Y,X+r(-4.4,4.4),Y+r(-1.7,1.7)),C(R.choice(['af4d19','791f0d','d27c2d','763814','997331','a83b16'])),R.choice([1,1,2]))
