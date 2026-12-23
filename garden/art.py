"""Procedural scenery. Native pixel grid with local supersampling for fine features."""
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageColor
import numpy as np, random, math
from math import sin,cos,pi,hypot,atan2,exp
W,H=2048,1280
def vec(s):
 if isinstance(s,str):return np.array(ImageColor.getrgb('#'+s.lstrip('#')),dtype='f')
 return np.asarray(s,dtype='f')
def rgb(s):return tuple(map(int,np.clip(np.rint(vec(s)),0,255)))
def C(s):return ImageColor.getrgb('#'+s.lstrip('#')) if isinstance(s,str) else s
def mix(a,b,t):return rgb(vec(a)*(1-t)+vec(b)*t)
def sat(t):return np.clip(t,0,1)
def grid(w=W,h=H):return np.arange(w,dtype='f')[None,:],np.arange(h,dtype='f')[:,None]
def smooth(t):t=sat(t);return t*t*(3-2*t)
def fade(a,b,t):return vec(a)+(vec(b)-vec(a))*t[...,None]
def image(a):return Image.fromarray(np.clip(a+.5,0,255).astype('uint8'))
def blank():return Image.new('RGBA',(W,H))
def noise(r,w,h,s,sy=None):
 a=r.standard_normal((max(1,round(h/(sy or s))),max(1,round(w/s))),dtype=np.float32)
 return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def fnoise(r,w,h,scales):
 a=np.zeros((h,w),'f')
 for scale,val in scales:
  a+=noise(r,w,h,*(scale if type(scale) in (list,tuple) else [scale]))*val
 return a
def blur(im,b):
 if b>0:return im.convert('RGBa').filter(ImageFilter.GaussianBlur(b)).convert('RGBA')
 return im
def texture(im,seed,amplitude=1,warp=0,soft=.5):
 r=np.random.default_rng(seed);box=im.getbbox()
 if not box:return im
 a=im.crop(box);w,h=a.size
 if warp:
  src=np.asarray(a.convert('RGBa'))
  dx,dy=[fnoise(r,w,h,[(2,.58),(6,.39),(18,.35),(44,.56)])*warp for _ in range(2)]
  x,y=grid(w,h);x=np.clip(x+dx,0,w-1.01);y=np.clip(y+dy,0,h-1.01)
  i=x.astype('i');j=y.astype('i');x-=i;y-=j;x=x[...,None];y=y[...,None]
  a=Image.fromarray(((src[j,i]*(1-x)+src[j,i+1]*x)*(1-y)+(src[j+1,i]*(1-x)+src[j+1,i+1]*x)*y).astype('uint8'),'RGBa').convert('RGBA')
 a=blur(a,soft)
 p=np.asarray(a).copy()
 n=fnoise(r,w,h,[(1,2.8),(2,1.12),(5,.86),(12,.56),(28,.52)])*amplitude
 for k in range(3):
  p[:,:,k]=np.clip(p[:,:,k]+n*np.minimum(1.5,.4+p[:,:,k]/105)+.5,0,255)
 z=blank();z.paste(Image.fromarray(p),box[:2]);return z
