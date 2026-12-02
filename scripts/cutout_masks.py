# découpes manuelles (assiettes) : coordonnées sur une grille 480x400
import json,os,requests
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
M=json.load(open('assets/food_raw/meta.json'))
E={'weisswurst':('weisswurst_3',(242,199,233,187)),'gruenesosse':('gruenesosse_3',(233,206,173,175)),'labskaus':('labskaus_2',(235,196,210,151)),'quarkkeulchen':('quarkkeulchen_3',(232,196,219,190)),
'spaetzle':('spaetzle_0','pan'),'currywurst':('currywurst_7',[(58,178),(112,152),(158,152),(163,78),(172,72),(185,75),(183,150),(200,150),(330,120),(380,136),(425,178),(436,200),(430,240),(400,300),(330,308),(140,316),(84,290),(50,238)])}
cred=json.load(open('assets/food/CREDITS.json'))
for k,(r,s) in E.items():
    im=Image.open(f'assets/food_raw/{r}.jpg').convert('RGB');w,h=im.size;S=3;m=Image.new('L',(w*S,h*S));d=ImageDraw.Draw(m);fx,fy=w*S/480,h*S/400
    if s=='pan':
        d.pieslice(((243-222)*fx,(188-132)*fy,(243+222)*fx,(188+132)*fy),180,360,fill=255);d.pieslice(((243-222)*fx,(187-172)*fy,(243+222)*fx,(187+172)*fy),0,180,fill=255)
    elif isinstance(s,tuple):
        x,y,a,b=s;d.ellipse(((x-a)*fx,(y-b)*fy,(x+a)*fx,(y+b)*fy),fill=255)
    else:d.polygon([(x*fx,y*fy) for x,y in s],fill=255)
    m=m.resize((w,h),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8))
    q=ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.12)).enhance(1.08)).enhance(1.25);q.putalpha(m);q.crop(m.getbbox()).save(f'assets/food/{k}.png')
    b,i=r.rsplit('_',1);x=[x for x in M[b] if x['i']==int(i)][0];cred=[c for c in cred if c[0]!=k]+[(k,x['title'],x['lic'],x['artist'],x['url'])]
json.dump(cred,open('assets/food/CREDITS.json','w'),ensure_ascii=False,indent=1)
