import requests,math,os,io,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
S=requests.Session();S.headers['User-Agent']='map-video/1.0'
def tile(z,x,y):
    return (x*256.0,y*256.0)
def xy(lon,lat,z):
    n=2**z*256;return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def build(z,lo0,la0,lo1,la1,out):
    x0,y0=[int(v//256) for v in xy(lo0,la1,z)];x1,y1=[int(v//256) for v in xy(lo1,la0,z)]
    W=Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256));miss=0
    def g(t):
        x,y=t
        for _ in range(4):
            try:
                r=S.get(f'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg',timeout=20)
                if r.ok:return t,Image.open(io.BytesIO(r.content)).convert('RGB')
            except Exception:pass
        return t,None
    with ThreadPoolExecutor(6) as ex:
        for (x,y),im in ex.map(g,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]):
            if im:W.paste(im,((x-x0)*256,(y-y0)*256))
            else:miss+=1
    W.save(out);json={'z':z,'ox':x0*256,'oy':y0*256};import json as j;j.dump(json,open(out+'.json','w'));print(out,W.size,'miss',miss)
build(7,-6,38,28,62,'assets/tiles/z7.png')
build(9,4.5,46.3,16.5,55.8,'assets/tiles/z9.png')
