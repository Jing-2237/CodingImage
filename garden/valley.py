from art import *
def draw(previous):
 r=np.random.default_rng(3951);R=random.Random(6);w,h=W,800
 x,y=grid(w,h)
 field=fnoise(r,w,h,[((610,102),.75),((200,58),.31),((64,22),.18),((17,6),.05),((6,3),.02)])
 sky=fade('b5cad9','ffefdb',sat((y+field*31+60)/291))
 sky=fade(sky,'ffecd3',.95*np.exp(-((x-1420)/620)**2-((y-180)/228)**2))
 sky=fade(sky,'fffdf0',.81*np.exp(-((x-1480)/286)**2-((y-171)/135)**2))
 def mountains(n,baseline,tint,tone,crown):
  nonlocal sky
  ridge=baseline+fnoise(r,w,1,[(108,11),(48,5.5),(15,2.7),(4,1.1),(1,.78)])
  masks=Image.new('L',(w,h));d=ImageDraw.Draw(masks)
  d.polygon([(0,h)]+list(enumerate(ridge[0].tolist()))+[(w,h)],255)
  for i in range(5700):
   u=R.randrange(w);v=ridge[0,u]+4;k=R.uniform(.07,1)**2*crown+2
   d.ellipse((u-k*.46,v-k,u+k*.46,v+k*.6),255)
   if i%4==0:d.polygon([(u-k*.42,v),(u+k*.42,v),(u-1,v-k*1.3)],255)
  mask=np.asarray(masks.filter(ImageFilter.GaussianBlur(1.85-n*.48)))/np.float32(255)
  vapour=fnoise(r,w,h,[((285,45),.7),((130,26),.42),((48,16),.18),((19,6),.07),((4,3),.03)])
  nrm=fnoise(r,w,h,[(65,.72),(22,.4),(8,.27),(3,.24),(1,.13)])
  t=y-ridge
  light=np.exp(-((x-1460)/510)**2-((y-216)/340)**2)
  bg=fade(tint,tone,np.clip((t*.68+(y-205)*.34+vapour*37-14*n)/144,.0,1))
  bg+=nrm[...,None]*(1.7+n*2)
  bg=fade(bg,'ffe4cd',light*(.37-.04*n))
  sky=fade(sky,bg,mask)
  sky=fade(sky,'ffecd9',sat(vapour*.25+.42)*np.exp(-((y-295-69*n)/68)**2)*.55)
 mountains(0,211+37*np.sin(x*.006)+28*np.cos(x*.004+1),'99aabc','f3e4d9',4)
 mountains(1,268+41*np.sin(x*.0054+2)+34*np.cos(x*.0034+2),'748898','eae3db',9)
 mountains(2,347+33*np.sin(x*.0056+3)-52*np.cos(x*.0072),'415d64','e2e1d8',19)
 mist=fnoise(r,w,h,[((81,22),.46),((21,14),.15),((480,120),.35)])
 sky=fade(sky,'9caeaa',smooth((y-433+mist*31)/195))
 sky=fade(sky,'81928e',smooth((y-614)/165));sky+=noise(r,w,h,1)[...,None]*1.27
 # A continuous, empty valley lake under the later garden reflections.
 x,y=grid(w,H-630)
 rip=fnoise(r,w,H-630,[((120,6),.62),((46,2),.53),((18,1),.36),((5,1),.24)])
 sy=np.clip(648-y*.95+rip*(1+y*.015),0,h-1).astype(int)
 water=fade(sky[sy,x.astype(int)],'547677',.28+smooth(y/519)*.42)
 water+=rip[...,None]*2.3
 water[:125]=fade(sky[630:755],water[:125],smooth(y[:125]/125))
 im=blank();im.paste(image(sky),(0,0));im.paste(image(water),(0,630));return im
