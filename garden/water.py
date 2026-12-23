"""Reflection plane. House foundation and bridge recede in two opposite directions.
A full continuous water surface is inserted behind the other intact objects."""
from art import *
def draw(previous):
 w=W;start=615;h=H-start;x,y=grid(w,h);y=y+start
 r=np.random.default_rng(88415)
 def src(i):
  im=Image.open('layers/%02d.png'%i)
  return np.asarray(blur(im,.66))
 # Normal displacement of the sky and mirrored silhouettes by capillary waves
 n=fnoise(r,w,h,[((124,16),.63),((60,4),.59),((33,1.48),.63),((11,1),.27),((3,1),.12)])
 n2=fnoise(r,w,h,[((204,26),1.5),((60,8),.85),((32,3),.38)])
 strength=.78+smooth((y-627)/650)*2.36
 dx=n2*strength*.57;dy=(n*.94+n2*.36)*strength
 X=np.clip(np.rint(x+dx),0,w-1).astype('i')
 def project(b,base,s=1):
  Y=np.clip(np.rint(2*base-y+(y-base)*(1-s)+dy),0,H-1).astype('i')
  return b[Y,X]
 sky=src(1);trees=src(2)
 refl=project(sky,646)[:,:,:3].astype('f')
 wood=project(trees,644)
 refl=fade(refl,wood[:,:,:3],wood[:,:,3]/np.float32(255))
 del sky,trees,wood
 shadows=sat(1-(y-641)/93)*.47
 # long part of the water hall
 b=src(3)
 base=794+9*sat((x-312)/636)-56*sat((x-940)/369)
 lb=project(b,base)
 alpha=sat(lb[:,:,3].astype('f')/255)*smooth((y-base+5)/7)
 # Continue the stone elevation behind the bridge deck where the camera
 # sees stone in reflection but the actual direct view is obscured.
 Ybase=2*base-y+dy
 vertical=(base-Ybase)/(1-.19*sat((x-941)/363))
 material=np.where(vertical<65,0.,1.).astype('f')
 stone=fade('4b4943','87827a',material)
 stone=fade(stone,'282730',sat((vertical-119)/6))
 stone+=(noise(r,w,h,2)*2+n2*2)[...,None]
 rockside=smooth((x-915)/25)*smooth((1090-x)/59)*smooth((Ybase-646)/26)
 alpha*=1-smooth((x-1304)/5)*smooth((Ybase-596)/49)
 lb[:,:,:3]=fade(lb[:,:,:3],stone,rockside)
 del stone,Ybase,material,vertical
 refl=fade(refl,lb[:,:,:3],alpha)
 shadows=shadows+.39*alpha*sat(1-(y-base)/86)
 # walkway, near and receding halves. Replace missing pier shafts at the waterline.
 deck=736+77*sat((x-862)/452)-56*sat((x-1313)/479)
 ba=842+70*sat((x-868)/450)-73*sat((x-1318)/489)
 Y=2*ba-y+dy;Yint=np.clip(np.rint(Y),0,H-1).astype('i')
 bridge=b[Yint,X]
 t=sat(bridge[:,:,3].astype('f')/255)*smooth((Y-deck+90)/17)*smooth((y-ba+21)/8)*smooth((x-853)/11)
 # Dark underface and silhouette of the slab in the reflected view.
 band=smooth((Y-deck+12)/4)*smooth((deck+25-Y)/8)*smooth((x-852)/24)*smooth((1794-x)/13)
 refl=fade(refl,bridge[:,:,:3],t)
 refl=fade(refl,'2d221d',band*.94)
 shadows+=sat((x-817)/85)*sat((1396-x)/194)*sat((1070-y)/170)*.56
 shadows+=.65*sat(1-abs(y-ba)/89)*smooth((x-811)/80)*smooth((1803-x)/90)
 del b,bridge,lb,Yint,t
 # stone banks have irregular edge heights
 for num,lim,axis in [(4,x>1640,854+sat((x-1798)/235)*61),(5,x<367,1037-106*sat((x-11)/289))]:
  obj=src(num);col=project(obj,axis)
  weight=col[:,:,3].astype('f')/255*smooth((y-axis+12)/16)
  refl=fade(refl,col[:,:,:3],weight)
  edge=smooth((x-1528)/203) if num==4 else smooth((403-x)/174)
  shadows+=.73*sat(1-abs(y-axis)/81)*edge
  del obj,col,weight
 # colored absorption, sky scatter and reflected light on the small waves
 x0=np.exp(-((x-1380)/518)**2)
 sigma=sat(.52+.17*(y-804)/540+.025*n)
 clear=fade('112429','263634',x0*.82)
 water=clear*(1-sigma[...,None])+refl*sigma[...,None]
 water*=1-.57*sat(shadows)[...,None]
 water+=vec('100e09')*sat(1-abs(y-832)/226)[...,None]*np.exp(-((x-655)/350)**2)[...,None]
 water=fade(water,'738185',sat(n2*.01+.082)*smooth((y-812)/455))
 water+=(n*1.4+noise(r,w,h,1)*1.33)[...,None]
 out=blank();out.paste(image(water),(0,start))
 # floating tallow leaves and the glitter of their edges
 d=ImageDraw.Draw(out);R=random.Random(330);u=R.uniform
 for i in range(981):
  X=u(0,w);Y=u(648,H)
  if X>417 and X<1540 and u(0,1)<.82:continue
  k=u(.35,1.27)*(.84+(Y-816)/462)
  length=u(.75,3.41)*k
  A=u(-.22,.22);a=cos(A);b=sin(A);v=u(0,1)
  c=C(R.choice(['854125','653c1c','a87235','bc8c4a','574422','b58741','a64c21']))
  d.line((X-length,Y+1,X+length*1.3,Y+1),fill=C('2a251c'),width=1)
  d.polygon([(X-a*length,Y-b*length),(X,Y-.8*k),(X+.76*length,Y+b*length),(X,Y+k*.72)],c)
  if v<.23:d.point((X-1,Y-1),C('dcb671'))
 return texture(out,988,.63,0,.41)
