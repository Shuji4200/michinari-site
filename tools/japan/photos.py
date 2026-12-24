#!/usr/bin/env python3
"""/japan/ の写真（紺の1色＋東京タワーだけ赤）を images/ の写真から作る。 python3 tools/japan/photos.py"""
from PIL import Image,ImageFilter
import numpy as np
ROOT=__import__('pathlib').Path(__file__).resolve().parents[2]
R=str(ROOT/'images')+'/';O=str(ROOT/'japan/img')+'/'
def duo(f,lo=(7,13,25),hi=(196,208,224),g=1.35):
    a=np.asarray(Image.open(R+f).convert('RGB')).astype('f4')/255
    l=(a@np.array([.3,.55,.15],'f4'));p=np.percentile(l,[1,99]);l=np.clip((l-p[0])/(p[1]-p[0]),0,1)**g
    o=np.array(lo,'f4')/255*(1-l[...,None])+np.array(hi,'f4')/255*l[...,None]
    return a,l,o
a,l,o=duo('hero-tokyo.webp',lo=(5,11,24),hi=(150,172,206),g=1.5)
h,w=l.shape
# 空の上を暗く
y=np.linspace(0,1,h)[:,None,None];o=o*(0.42+0.58*np.clip(y/.5,0,1))
rgb=a;r=rgb[...,0]-np.maximum(rgb[...,1],rgb[...,2])
for f,n in [('v2-cmo.webp','h-services'),('v2-cta.webp','h-setup'),('about-street.webp','h-partners')]:
    _,_,x=duo(f,hi=(150,164,186),g=1.3);Image.fromarray((np.clip(x,0,1)*255).astype('u1')).save(O+n+'.webp',quality=80)
Y,X=np.mgrid[0:h,0:w].astype('f4')
m=np.clip(r*5,0,1)*(np.abs(X-1040)<95)*(Y>235)*(Y<705)
hw=np.interp(Y[:,0],[240,300,335,345,430,440,520,521],[1.2,2,6,5,8,14,17,17])[:,None]
core=np.clip(hw-np.abs(X-1039)+.5,0,1)*(Y>240)*(Y<522)
o=o*(1-core[...,None]*.85)+np.array([.86,.88,.92],'f4')*(core*.85)[...,None]*np.clip(l[...,None]*1.1+.1,0,1)
red=np.array([.93,.20,.13],'f4')*(0.45+1.15*l[...,None])
o=o*(1-m[...,None])+red*m[...,None]
gl=np.asarray(Image.fromarray((np.maximum(m,core*.7)*255).astype('u1')).resize((w//4,h//4)).filter(ImageFilter.GaussianBlur(11)).resize((w,h),Image.BICUBIC)).astype('f4')/255
o=o+gl[...,None]*np.array([.62,.10,.06],'f4')*.9
im=Image.fromarray((np.clip(o,0,1)*255).astype('u1'));im.save(O+'hero-dusk.webp',quality=84)
