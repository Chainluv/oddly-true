"""Turns the few rendered key frames from set3d.shoot() into every in-between frame (exact, using depth).
p=Plate('renders/town'); img=p.at(t)   # t in seconds -> PIL RGBA, ready to draw text on"""
import json, math, numpy as np, cv2, OpenEXR
from PIL import Image
class Plate:
    def __init__(s,d):
        s.d=d; j=json.load(open(d+'/shot.json')); s.__dict__.update(j); s.W,s.H=j['size']; s.F=s.lens/36*s.W; s.CY=s.H/2+s.shift*s.W; s.c={}
        s.X,s.Y=np.meshgrid(np.arange(s.W,dtype=np.float32)+.5,np.arange(s.H,dtype=np.float32)+.5)
    def pose(s,f):
        u=f/s.last; a,b=np.array(s.cam0,float),np.array(s.cam1,float); return a+(b-a)*u,math.radians(s.yaw[0]+(s.yaw[1]-s.yaw[0])*u)
    def key(s,k):
        if k not in s.c:
            if len(s.c)>3: s.c.clear()
            im=cv2.resize(cv2.imread(f'{s.d}/{k:04d}.png')[...,::-1],(s.W,s.H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
            d=list(OpenEXR.File(f'{s.d}/{k:04d}.exr').channels().values())[0].pixels
            d=np.where(np.abs(d[...,0]-d[...,2])>1e-4*d[...,0],1e5,d[...,0])   # colored pixels are sky
            s.c[k]=(im,cv2.resize(d.astype(np.float32),(s.W,s.H),interpolation=cv2.INTER_NEAREST))
        return s.c[k]
    def warp(s,f,k):
        im,d=s.key(k); W,H,F,CY=s.W,s.H,s.F,s.CY; pf,af=s.pose(f); pk,ak=s.pose(k); a=af-ak; dx,dy,dz=pf-pk
        rm=lambda i,u,v,m:cv2.remap(i,(u-.5).astype(np.float32),(v-.5).astype(np.float32),m,borderMode=cv2.BORDER_REPLICATE)
        ox=math.cos(ak)*dx+math.sin(ak)*dy; oy=-math.sin(ak)*dx+math.cos(ak)*dy; ca,sa=math.cos(a),math.sin(a)
        rx=(s.X-W/2)/F; rz=-(s.Y-CY)/F; vx=rx*ca-sa; vy=rx*sa+ca; z=rm(d,s.X,s.Y,cv2.INTER_NEAREST)
        def uv(z): q=np.maximum((z-oy)/vy,.05); return W/2+F*(ox+q*vx)/z,CY-F*(dz+q*rz)/z
        for _ in range(9): z2=rm(d,*uv(z),cv2.INTER_NEAREST); err=np.abs(z2-z)/z2; z=z2
        u,v=uv(z); bad=(err>.02)|(u<0)|(u>W)|(v<0)|(v>H); return rm(im,u,v,cv2.INTER_CUBIC),cv2.GaussianBlur(bad.astype(np.float32),(0,0),1.5)
    def at(s,t):
        f=min(s.last,max(0,round(t*30)))
        if f in s.keys: out=s.key(f)[0]
        else:
            k0=max(k for k in s.keys if k<f); k1=min(k for k in s.keys if k>f); (a,ba),(b,bb)=s.warp(f,k0),s.warp(f,k1); w=(f-k0)/(k1-k0)
            wa=(1-w)*(1-.98*ba)+1e-4; wb=w*(1-.98*bb)+1e-4; out=(a*wa[...,None]+b*wb[...,None])/(wa+wb)[...,None]
        return Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).convert('RGBA')
