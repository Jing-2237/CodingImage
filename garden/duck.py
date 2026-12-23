"""One complete mandarin drake, its contact shadow, wake and distorted reflection."""
from art import *
def draw(previous):
 R=random.Random(7713);r=R.uniform;choice=R.choice
 b=Image.new('RGBA',(386,227));d=ImageDraw.Draw(b)
 def line(points,col,s=1):d.line(points,C(col),s,joint='curve')
 def ell(x,y,a,h,col):d.ellipse((x-a,y-h,x+a,y+h),C(col))
 def paint(points,col):d.polygon(points,C(col))
 # tail and folded wing
 paint([(165,159),(95,145),(60,154),(16,163),(43,167),(92,192),(136,193)],'211d1d')
 paint([(132,157),(70,156),(19,162),(62,169),(90,191),(136,192)],'393937')
 paint([(141,160),(67,163),(81,182),(94,193),(126,192)],'a5a59d')
 for j in range(7):
  line([(140,147+j*3),(89,147+j*2),(57,151+j*.4)],choice(['b1bcc3','322a29','141922']),1)
 # breast, water line, side and folded back
 ell(217,170,94,24,'231a18')
 ell(280,166,39,37,'241a24')
 paint([(99,167),(129,144),(187,142),(270,149),(285,173),(301,191),(258,197),(119,193)],'131722')
 for i in range(43):
  t=i/43
  ell(202,174-10*t,72-53*t,21-17*t,mix('674629','ddbb85',t**.64))
 for i in range(22):
  k=i/22;ell(291+7*k,165-5*k,28-25*k,30-27*k,mix('241828','5f4961',k))
 for j in range(2):
  p=255+13*j
  line([(p,152),(p+13,176),(p+29,194)],'100f15',12)
  line([(p+1,152),(p+14,176),(p+31,194)],'e7e4cc',4)
 for i in range(560):
  x=r(152,251);y=r(172,191)
  line([(x,y),(x+r(1,4),y-1)],choice(['795733','976d44','674c2c','a27e48']),1)
 paint([(145,150),(186,141),(234,149),(194,149)],'15567c')
 # upright sail feather
 paint([(138,180),(122,156),(114,132),(118,114),(129,105),(162,94),(167,117),(179,139),(188,147),(169,151)],'3a1a16')
 for i in range(34):
  t=i/34
  paint([(137,177-23*t),(119+6*t,133),(121+10*t,112),(160,96+18*t),(167,128),(178,144-7*t),(157,153-12*t)],mix('9d431d','ea9748',t))
 line([(120,132),(118,118),(124,110),(143,100),(158,95)],'ffe0ad',3)
 line([(139,177),(156,158),(169,152),(190,147)],'131824',6)
 line([(141,176),(156,158),(169,151),(190,146)],'d5e1e1',2)
 line([(164,115),(168,135),(180,145)],'ede0bf',3)
 # nape and white supercilium
 paint([(228,146),(238,114),(261,75),(284,61),(304,59),(327,65),(338,85),(334,99),(316,103),(310,147),(286,157),(255,149),(275,102)],'121e26')
 ell(302,82,34,22,'af501c')
 paint([(229,142),(246,100),(264,73),(287,62),(317,65),(268,89),(243,133)],'5d211a')
 paint([(245,125),(262,82),(286,65),(310,62),(329,71),(337,85),(333,93),(322,91),(300,85),(273,90)],'f3e7c6')
 line([(257,96),(270,79),(290,66),(311,64)],'385972',4)
 for i in range(15):
  t=i/15;ell(321,90,13-8*t,9-6*t,mix('dea651','996123',t))
 paint([(334,83),(363,101),(362,105),(328,98)],'af1822')
 line([(336,88),(360,102)],'ef604e',4)
 line([(357,100),(362,102),(363,104)],'ffedc4',3)
 # fine radiating ruff
 paint([(249,140),(267,103),(294,82),(320,89),(332,96),(310,111),(305,139),(279,157),(257,153)],'582612')
 for j in range(84):
  t=j/84;k=r(-1,1)
  x=318-t*21;y=96-t*15;X=317-67*t;Y=138+17*sin(t*pi)+r(-6,4)
  line([(x,y),(.51*(x+X)-12,(y+Y)*.5-11+k*2),(X,Y)],choice(['d38a44','5b2411','f6bd79','562513','833816','351913']),choice([1,1,2]))
 ell(316,78,7,5,'ece1c3');ell(316,78,5,4,'110f10');ell(318,77,1.6,1.3,'fcebd4')
 # oblique barbs and soft skylight on the ruff and breast
 for i in range(130):
  t=r(0,1);X=306-43*t;Y=100+30*t+r(-6,10)
  line([(X,Y),(X-3-8*t,Y+5),(X-3-10*t,Y+12)],choice(['cf7630','38120b','512214','d79d5a','6e2910','6e2e11']),1)
 v=np.asarray(b).copy();nr=np.random.default_rng(138)
 X,Y=grid(386,227)
 z=sat((Y-139)/55)
 for i in range(3):
  V=v[:,:,i].astype('f')
  v[:,:,i]=np.clip(V*(.94-.31*z*z)+noise(nr,386,227,1)*7+[10,8,6][i],0,255)
 b=Image.fromarray(v)
 # Draw the foreshortened wake on the water plane. Light on the near edge,
 # broken troughs and a wider separation in perspective.
 z=blank();d=ImageDraw.Draw(z);cx=1412;cy=1154;sz=.444
 for j in range(6):
  for sign in [1,-1]:
   L=r(158,310)+j*14
   for i in range(103):
    t=i/103;u=math.sin(t*math.pi*.5)
    v=math.sqrt(max(0,1-(1-t)**6))
    X=cx-71-j*9+L*u;Y=cy+sign*(5+j*2+u*(11+j*.64))*v
    if r(0,1)<.12:continue
    a=int((1-.8*u)*r(.4,1)*max(7,161-j*23))
    d.line((X,Y,X+r(1.5,5.5),Y+r(-.75,.76)),(28,28,24,a),R.choice([1,1,2]))
    d.line((X,Y-1.8,X+r(1,8),Y-1.9),(236,218,167,int(a*.61)),1)
 for i in range(61):
  x=cx+r(-91,71);y=cy+r(-4,4)
  d.line((x,y,x+r(1,19),y+.2),(24,29,30,128),2)
 b=b.transpose(Image.Transpose.FLIP_LEFT_RIGHT).resize((171,101),Image.Resampling.LANCZOS)
 # Reflection from the water line
 a=np.asarray(b);ref=np.zeros_like(a)
 for y in range(68):
  j=min(100,max(0,86-int(y*1.12+r(-2.5,2.5))))
  ref[y]=np.roll(a[j],int(r(-1.8,1.8)*(1+y/18)),axis=0)
  ref[y,:,3]=(ref[y,:,3]*r(.59,.91)*(1-y/117)).astype('uint8')
  ref[y,:,:3]=(ref[y,:,:3]*.72).astype('uint8')
 z.alpha_composite(blur(Image.fromarray(ref),.51),(cx-86,cy))
 z.alpha_composite(b,(cx-86,cy-86))
 for i in range(78):
  x=cx+r(-66,62);y=cy+r(-1.2,1.9)
  d.line((x,y,x+r(1,6),y),choice([(55,45,34,135),(25,18,15,172),(248,234,202,119)]),1)
 return texture(z,912,.77,.26,.38)
