"""Starfall Classic | original procedural texture workshop.
Copyright (C) 2026 xixing404-pixel
No image inputs: orthographic spheres, seeded mathematical fields and light.
SPDX-License-Identifier: GPL-3.0-only
Distributed without warranty. See LICENSE and LICENSING.md.
Run --help for the safe empty-output workflow.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from dataclasses import dataclass
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

DEFAULT_SEED = 815027
# Selected variants may differ by world after the local art review.
SELECTED = ("A", "B", "A", "B", "A")  # sky, Azure, Rubra, Glacia, Luna
F32 = np.float32

def smooth(a, b, v):
    """Cubic smoothstep, including reversed edges."""
    q = np.clip((v-a)/(b-a), 0, 1)
    return q*q*(3-2*q)

def mix(a, b, t):
    return a+(b-a)*t

def rgb(v):
    return np.asarray(v, dtype=F32)

def shade_mix(a, b, w):
    return mix(rgb(a), rgb(b), w[..., None])

def ramp(value, stops):
    """Piecewise colour gradient over a geological scalar field."""
    points, colors = zip(*stops)
    return np.stack([np.interp(value, points, [c[i] for c in colors]) for i in range(3)], axis=-1).astype(F32)

class Field:
    """Seeded periodic 3-D lattice. Quintic interpolation avoids grid edges.

    Surface sampling uses true 3-D unit normals, not a wrapped 2-D map,
    so there is no longitude seam. Distinct offsets decorrelate layers.
    """
    def __init__(self, rng):
        self.lattice = rng.uniform(-1,1,(96,96,96)).astype(F32)

    def sample(self, x,y,z, frequency=1., tag=0):
        offset = (17.13+tag*11.93, 31.71+tag*7.19, 9.63+tag*13.01)
        xyz = [np.asarray(a*frequency+b, dtype=F32) for a,b in zip((x,y,z),offset)]
        ix,iy,iz = [np.floor(a).astype(np.int32) for a in xyz]
        u,v,w = [a-np.floor(a) for a in xyz]
        u,v,w = [q*q*q*(q*(q*6-15)+10) for q in (u,v,w)]
        ix,iy,iz = ix%96,iy%96,iz%96
        jx,jy,jz = (ix+1)%96,(iy+1)%96,(iz+1)%96
        g=self.lattice
        a=mix(g[ix,iy,iz],g[jx,iy,iz],u)
        b=mix(g[ix,jy,iz],g[jx,jy,iz],u)
        c=mix(g[ix,iy,jz],g[jx,iy,jz],u)
        d=mix(g[ix,jy,jz],g[jx,jy,jz],u)
        return mix(mix(a,b,v),mix(c,d,v),w)

    def bands(self, x,y,z, base, layers=5, tag=0, decay=.52):
        total=0.; weight=1.; norm=0.
        for i in range(layers):
            total=total+weight*self.sample(x,y,z,base*2.07**i,tag+i*3)
            norm+=weight
            weight*=decay
        return total/norm

@dataclass
class Sphere:
    size: int
    def __post_init__(self):
        s=(np.arange(self.size,dtype=F32)+.5)*2/self.size-1
        xx,yy=np.meshgrid(s,-s)
        radial=np.sqrt(xx*xx+yy*yy)
        divisor=np.maximum(radial,1.000001)
        self.x=xx/divisor;self.y=yy/divisor
        self.z=np.sqrt(np.maximum(0,1-self.x*self.x-self.y*self.y))
        self.r=radial
        # Upper-left key light, consistent across all four worlds.
        self.sun=rgb((-.49,.47,.735));self.sun/=np.linalg.norm(self.sun)
        self.lambert=np.clip(self.x*self.sun[0]+self.y*self.sun[1]+self.z*self.sun[2],0,1)
        self.lat=self.y*.93+self.x*.24

    def warped(self, f, amount=.17, tag=0):
        x,y,z=self.x,self.y,self.z
        return (x+amount*f.bands(x,y,z,2.6,3,tag),
                y+amount*f.bands(x,y,z,2.8,3,tag+11),
                z+amount*f.bands(x,y,z,2.4,3,tag+22))

    def light(self, color, height, strength=.018, atmosphere=None):
        """Relief gradients darken down-sun slopes; atmosphere is shallow."""
        dy,dx=np.gradient(height.astype(F32))
        relief=np.clip((-dx*self.sun[0]+dy*self.sun[1])*self.size*strength,-.30,.29)
        lum=np.clip(.20+.83*self.lambert**.72+relief*(.28+.72*self.lambert),.11,1.13)
        result=color*lum[...,None]
        result+=rgb((4,6,13))*(1-self.lambert[...,None])*.43
        if atmosphere:
            rim=(1-self.z)**3.2*(.24+.76*self.lambert)
            result=mix(result,rgb(atmosphere),rim[...,None]*.43)
        # The game clips to its exact disk. Fill outside the disk with
        # the nearest rim shade rather than introducing black corner artefacts.
        return np.uint8(np.clip(result,0,255))

def azure(s, f, rng, variant):
    x,y,z=s.warped(f,.19 if variant=="A" else .28,4)
    mass=f.bands(x,y,z,2.65 if variant=="A" else 3.1,5,9)
    broad=f.sample(x,y,z,1.65,29)
    high=f.bands(x,y,z,14,5,31,decay=.59)
    fold=(1-np.abs(f.bands(x,y,z,9,5,55)))**5
    elevation=mass*.84+broad*.36+high*.12-.012
    land=smooth(-.005,.022,elevation)
    shelf=smooth(-.15,-.01,elevation)
    sea=shade_mix((8,28,71),(23,103,148),shelf)
    sea+=rgb((4,19,24))*smooth(-.05,-.012,elevation)[...,None]
    moist=f.bands(x,y,z,5.5,4,83)
    altitude=np.maximum(0,elevation)
    mountains=fold*smooth(.04,.33,altitude)
    soil=ramp(moist, [(-.7,(159,126,75)),(-.15,(112,122,62)),(.12,(65,111,58)),(.6,(28,94,65))])
    soil=mix(soil,rgb((116,104,93)),smooth(.08,.32,altitude)[...,None]*.70)
    soil=mix(soil,rgb((190,174,147)),smooth(.32,.62,mountains)[...,None]*.65)
    snow=smooth(.65,.95,np.abs(s.lat)+.25*mountains)*land
    soil=mix(soil,rgb((222,233,231)),snow[...,None]*.84)
    beach=(1-smooth(.006,.047,elevation))*land
    soil=mix(soil,rgb((172,159,111)),beach[...,None]*.57)
    detail=f.bands(x,y,z,57,3,103,.58)
    color=mix(sea,soil,land[...,None])+detail[...,None]*rgb((16,18,14))
    height=land*(altitude*.40+mountains*.15+high*.045)
    planet=s.light(color,height,.014,atmosphere=(91,174,244)).astype(F32)
    # Ocean glint (subtle, not a solid plastic specular highlight).
    half=s.sun+rgb((0,0,1));half/=np.linalg.norm(half)
    spec=np.maximum(0,s.x*half[0]+s.y*half[1]+s.z*half[2])**37
    planet+=rgb((36,61,66))*((1-land)*spec)[...,None]
    # Two independently displaced vortex fields; a broad latitudinal flow.
    cx,cy=s.x.copy(),s.y.copy()
    for ox,oy,spin in ((-.36,.24,1.9),(.40,-.33,-2.2)):
        dx,dy=cx-ox,cy-oy; rr=dx*dx+dy*dy
        angle=spin*np.exp(-rr/.09)
        cx,cy=ox+dx*np.cos(angle)-dy*np.sin(angle),oy+dx*np.sin(angle)+dy*np.cos(angle)
    drift=.07*np.sin(cy*18+f.sample(cx,cy,s.z,4,128)*3)
    clouds=f.bands(cx+drift,cy,s.z,10,6,141,.57)
    humid=f.bands(cx,cy,s.z,3.1,3,166)
    ribbons=np.sin(cy*17+2.8*humid+2*cx)*.07
    mask=smooth(.01,.49,clouds+humid*.27+ribbons*.65)
    mask*=.90*smooth(.02,.15,s.z)
    shadow=np.roll(mask,(3,4),(0,1))
    planet*=1-shadow[...,None]*.11
    cloud_rgb=rgb((220,236,245))*(.27+.77*s.lambert[...,None]**.67)
    planet=mix(planet,cloud_rgb,mask[...,None])
    return np.uint8(np.clip(planet,0,255))

def rubra(s, f, rng, variant):
    x,y,z=s.warped(f,.28 if variant=="B" else .18,12)
    broad=f.bands(x,y,z,3.2,5,39)
    ridges=(1-np.abs(f.bands(x,y,z,12,5,61)))**4
    fissure=(1-smooth(.016,.14,np.abs(f.sample(x,y,z,7.8,82))))*smooth(-.24,.27,broad)
    strata=np.sin(20*broad+5*f.sample(x,y,z,6,97)+s.lat*12)*smooth(-.17,.35,broad)
    grain=f.bands(x,y,z,43,4,112,.58)
    height=broad*.43+ridges*.13-fissure*.22+grain*.025+strata*.014
    weather=broad*.78+grain*.2+ridges*.12
    color=ramp(weather,[(-.65,(61,29,37)),(-.25,(106,45,39)),(.03,(160,70,46)),(.29,(187,106,65)),(.7,(231,150,91))])
    color+=strata[...,None]*rgb((5,3,2))+grain[...,None]*rgb((13,8,5))
    color=mix(color,rgb((62,35,36)),fissure[...,None]*.47)
    # Sunlit aeolian veil over low elevation, tinted from local dust.
    dust=smooth(.15,.49,f.bands(x,y,z,5,4,140))*smooth(.2,-.45,broad)*.32
    color=mix(color,rgb((208,143,92)),dust[...,None])
    return s.light(color,height,.018,atmosphere=(188,104,73))

def glacia(s,f,rng,variant):
    x,y,z=s.warped(f,.22 if variant=="A" else .33,13)
    basin=f.bands(x,y,z,3.6,5,43)
    high=f.bands(x,y,z,16,5,62)
    # Thin irregular connected ice faults on warped geological fields.
    faults=np.abs(f.sample(x,y,z,8.6,77)+.17*f.sample(x,y,z,23,78))
    cracks=1-smooth(.013,.085,faults)
    shelf=smooth(-.21,.05,basin)
    frost=smooth(-.13,.26,basin+.14*high+.23*np.abs(s.lat))
    color=shade_mix((15,51,91),(86,155,190),shelf)
    color=mix(color,rgb((196,221,229)),frost[...,None])
    glacier=(1-np.abs(f.bands(x,y,z,10,5,104)))**5
    color=mix(color,rgb((233,238,237)),(glacier*frost*.41)[...,None])
    color=mix(color,rgb((31,89,128)),(cracks*frost*.54)[...,None])
    grain=f.bands(x,y,z,54,3,122,.53)
    color+=grain[...,None]*rgb((19,22,25))
    cap=smooth(.68,.95,np.abs(s.lat)+.14*high)
    color=mix(color,rgb((234,241,244)),cap[...,None]*.64)
    height=basin*.27+glacier*.10-cracks*.055+high*.045
    return s.light(color,height,.014,atmosphere=(151,215,241))

def luna(s,f,rng,variant):
    x,y,z=s.warped(f,.10,17)
    maria=f.bands(x,y,z,3.6,5,23)
    grit=f.bands(x,y,z,25,5,84,.57)
    height=(maria*.07+grit*.025).astype(F32)
    color=ramp(maria,[(-.65,(88,92,107)),(-.2,(116,120,128)),(.15,(155,153,151)),(.65,(185,183,176))])
    n=s.size
    # Project 3-D spherical crater centers to bounded patches. Chord distance
    # creates natural foreshortening at the limb; bowls and raised rims differ.
    sizes=np.r_[rng.uniform(.10,.25,12 if variant=="A" else 17),rng.uniform(.033,.12,38),rng.uniform(.012,.045,115)]
    for radius in sorted(sizes,reverse=True):
        az=rng.uniform(0,2*np.pi); zc=rng.uniform(.14,1)
        radial=np.sqrt(1-zc*zc);xc=radial*np.cos(az);yc=radial*np.sin(az)
        # Conservative screen bounds include ejecta beyond the rim.
        lim=radius*1.65
        i0=max(0,int((1-yc-lim)*n/2));i1=min(n,int((1-yc+lim)*n/2)+2)
        j0=max(0,int((1+xc-lim)*n/2));j1=min(n,int((1+xc+lim)*n/2)+2)
        sl=np.s_[i0:i1,j0:j1]
        dist=np.sqrt(np.maximum(0,2*(1-(s.x[sl]*xc+s.y[sl]*yc+s.z[sl]*zc))))/radius
        bowl=-np.maximum(0,1-dist*dist)**1.6
        rim=np.exp(-((dist-.96)/.105)**2)
        eject=np.exp(-((dist-1.10)/.29)**2)
        height[sl]+=radius*(bowl*1.15+rim*.49+eject*.04)
        color[sl]+=rgb((31,30,27))*(rim*(.58+grit[sl]*.15)+eject*.23)[...,None]
        color[sl]+=rgb((36,38,42))*bowl[...,None]
    color+=grit[...,None]*rgb((23,24,26))
    return s.light(color,height,.044,atmosphere=None)

def space(n, f, rng, variant):
    q=(np.arange(n,dtype=F32)+.5)*2/n-1
    x,y=np.meshgrid(q,q);z=F32(.327)
    nx=x+.26*f.bands(x,y,z,2.1,4,1)
    ny=y+.26*f.bands(x,y,z,2.2,4,12)
    haze=f.bands(nx,ny,z,2.2,6,19,.61)
    thread=f.bands(nx,ny,z,9,5,44,.58)
    # Diagonal filament. Keep central subject and UI darker.
    arm=np.exp(-((ny+(.47 if variant=="A" else -.36)*nx-.16*np.sin(nx*4))/.33)**2)
    dust=smooth(-.35,.51,haze)*arm
    dust*=.42+.58*smooth(.1,.9,np.sqrt(x*x+y*y))
    wisps=smooth(.02,.47,thread)*arm
    purple=smooth(-.28,.36,f.sample(nx,ny,z,2.7,72))
    color=np.zeros((n,n,3),F32)+rgb((3,5,14))
    color+=rgb((27,36,75))*dust[...,None]
    color+=rgb((52,23,76))*(dust*purple*.70)[...,None]
    color+=rgb((17,38,68))*(wisps*.40)[...,None]
    # A distant tilted, diffuse spiral (subtle rather than a second focal point).
    gx=x+.69;gy=y-.33
    a=.5;u=gx*np.cos(a)-gy*np.sin(a);v=(gx*np.sin(a)+gy*np.cos(a))*2.8
    r=np.sqrt(u*u+v*v);theta=np.arctan2(v,u)
    spiral=(.5+.5*np.cos(2*theta+14*r))**4*np.exp(-r*10)
    core=np.exp(-(r/.085)**2)
    color+=rgb((34,32,64))*(spiral*.47+core*.27)[...,None]
    im=Image.fromarray(np.uint8(np.clip(color,0,255)),mode="RGB")
    # Field of sparse subpixel stars plus a handful of small luminous stars.
    layer=Image.new("RGB",(n,n));draw=ImageDraw.Draw(layer)
    glow=Image.new("RGB",(n,n));gd=ImageDraw.Draw(glow)
    for i in range(430):
        px=float(rng.uniform(0,n-1));py=float(rng.uniform(0,n-1))
        mag=rng.random()**5
        radius=(.32+mag*1.22)*n/1440
        palette=((132,160,211),(190,209,237),(234,216,183))[int(rng.integers(0,3))]
        col=tuple(int(v*(.25+.64*mag)) for v in palette)
        draw.ellipse((px-radius,py-radius,px+radius,py+radius),fill=col)
        if mag>.75:
            rr=radius*3.1
            gd.ellipse((px-rr,py-rr,px+rr,py+rr),fill=tuple(int(v*.27) for v in col))
    from PIL import ImageChops
    im=ImageChops.add(im,glow.filter(ImageFilter.GaussianBlur(max(1,n/720))))
    return ImageChops.add(im,layer)

def render_world(name, n, seed, variant):
    index=("space","p0","p1","p2","p3").index(name)
    rng=np.random.default_rng(np.random.SeedSequence([seed,index,1 if variant=="A" else 2]))
    f=Field(rng)
    if name=="space":return space(n,f,rng,variant)
    sphere=Sphere(n)
    pixels=(azure,rubra,glacia,luna)[index-1](sphere,f,rng,variant)
    return Image.fromarray(pixels,mode="RGB")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True,help="new or empty directory; existing files are never overwritten")
    p.add_argument("--seed",type=int,default=DEFAULT_SEED)
    p.add_argument("--variant",choices=["selected","A","B"],default="selected")
    p.add_argument("--preview",action="store_true",help="smaller 480/720 px previews; not runtime textures")
    args=p.parse_args()
    if not(0<=args.seed<2**32):p.error("seed must be an unsigned 32-bit integer")
    out=args.output
    if out.is_symlink() or (hasattr(out,"is_junction") and out.is_junction()):p.error("output must not be a symlink/junction")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):p.error("output must be a new or empty directory")
    out.mkdir(parents=True,exist_ok=True)
    for i,name in enumerate(("space","p0","p1","p2","p3")):
        variant=SELECTED[i] if args.variant=="selected" else args.variant
        n=(720 if name=="space" else 480) if args.preview else (1440 if name=="space" else 960)
        im=render_world(name,n,args.seed,variant)
        with (out/(name+".webp")).open("xb") as fp:
            im.save(fp,format="WEBP",quality=90 if name=="space" else 91,method=6)
        print(f"{name}: {n}×{n}, variant {variant}",flush=True)

if __name__=="__main__":
    main()
