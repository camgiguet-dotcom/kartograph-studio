import json,sys,io,requests,os
from PIL import Image,ImageEnhance
from rembg import remove,new_session
M={**json.load(open('assets/food_raw/meta.json')),**json.load(open('assets/food_raw/meta2.json'))}
P={'weisswurst':('weisswurst',3),'brezel':('brezel2',7,(.15,.1,.85,.85)),'haxe':('haxe',0),'maultaschen':('maultaschen',3),'spaetzle':('spaetzle',0),'kirschtorte':('kirschtorte',0),'gruenesosse':('gruenesosse',7),'handkaese':('handkaese',2),'frankfurter':('frankfurter',7),'currywurst':('currywurst',7),'doener':('doener2',2),'berliner':('berliner',0),'fischbroetchen':('fischbroetchen',4),'franzbroetchen':('franzbroetchen',0),'labskaus':('labskaus',2),'quarkkeulchen':('quarkkeulchen',3),'eierschecke':('eierschecke',1),'stollen':('stollen3',0,(.25,.0,1,.7))}
s=new_session('isnet-general-use');cred=[]
for k,v in P.items():
    m=[x for x in M[v[0]] if x['i']==v[1]][0]
    raw=f'assets/food_raw/hi_{k}.jpg'
    if not os.path.exists(raw):
        b=requests.get(m['thumb'].replace('/640px','/1280px').replace('/960px','/1280px'),headers={'User-Agent':'map-video-research/1.0'})
        open(raw,'wb').write(b.content if b.ok else open(f'assets/food_raw/{v[0]}_{v[1]}.jpg','rb').read())
    im=Image.open(raw).convert('RGB')
    if len(v)>2:w,h=im.size;c=v[2];im=im.crop((int(c[0]*w),int(c[1]*h),int(c[2]*w),int(c[3]*h)))
    im.thumbnail((1000,1000));o=remove(im,session=s)
    a=o.getchannel('A').point(lambda x:0 if x<40 else min(255,int((x-40)*1.25)));o.putalpha(a);o=o.crop(a.getbbox())
    r=ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(o.convert('RGB')).enhance(1.08)).enhance(1.1)).enhance(1.25);r.putalpha(o.getchannel('A'));r.save(f'assets/food/{k}.png')
    cred.append((k,m['title'],m['lic'],m['artist'],m['url']));print(k,m['lic'],r.size,flush=True)
json.dump(cred,open('assets/food/CREDITS.json','w'),ensure_ascii=False,indent=1)
W=Image.new('RGB',(6*240,3*240),(240,200,60))
for i,k in enumerate(P):
    o=Image.open(f'assets/food/{k}.png');o.thumbnail((230,230));W.paste(o,(i%6*240+5,i//6*240+5),o)
W.save('out/food.jpg')
