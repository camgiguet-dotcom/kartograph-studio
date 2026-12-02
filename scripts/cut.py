"""découpe : cut.py picks.json ; pick = cle:[source,index,(recadrage),modele]"""
import json,sys,numpy as np
from PIL import Image,ImageEnhance
from rembg import remove,new_session
M=json.load(open('assets/food_raw/meta3.json'));P=json.load(open(sys.argv[1]));cred=json.load(open('assets/food/CREDITS.json'));ses={}
for k,v in P.items():
    b,i=v[0],v[1];im=Image.open(f'assets/food_raw/{b}_{i}.jpg').convert('RGB');w,h=im.size
    if len(v)>2 and v[2]:c=v[2];im=im.crop((int(c[0]*w),int(c[1]*h),int(c[2]*w),int(c[3]*h)))
    mod=v[3] if len(v)>3 else 'isnet-general-use';ses.setdefault(mod,new_session(mod))
    im.thumbnail((1200,1200));o=remove(im,session=ses[mod]);a=o.getchannel('A').point(lambda x:0 if x<40 else min(255,int((x-40)*1.25)));o.putalpha(a);o=o.crop(a.getbbox())
    r=ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(o.convert('RGB')).enhance(1.08)).enhance(1.08)).enhance(1.2);r.putalpha(o.getchannel('A'));r.thumbnail((900,900));r.save(f'assets/food/{k}.png')
    m=[x for x in M[b] if x['i']==i][0];cred=[c for c in cred if c[0]!=k]+[(k,m['title'],m['lic'],m['artist'],m['url'])];print(k,m['title'],'|',m['lic'],r.size)
json.dump(cred,open('assets/food/CREDITS.json','w'),ensure_ascii=False,indent=1)
