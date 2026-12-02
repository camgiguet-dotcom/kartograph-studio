"""recherche de photos libres : search.py '{"cle":"requête",...}' fichier_meta"""
import requests,json,sys,time,io,os
from PIL import Image
S=requests.Session();S.headers['User-Agent']='map-video-research/1.0'
Q=json.loads(sys.argv[1]);out=sys.argv[2];meta=json.load(open(out)) if os.path.exists(out) else {}
for k,q in Q.items():
    for t in range(4):
        r=S.get('https://commons.wikimedia.org/w/api.php',params=dict(action='query',format='json',generator='search',gsrsearch='filetype:bitmap '+q,gsrnamespace=6,gsrlimit=8,prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=1280))
        if r.ok:break
        time.sleep(15*(t+1))
    if not r.ok:print(k,'ERR',r.status_code);continue
    i=0;meta[k]=[]
    for p in sorted(r.json().get('query',{}).get('pages',{}).values(),key=lambda p:p['index']):
        ii=p['imageinfo'][0];em=ii.get('extmetadata',{})
        try:
            b=S.get(ii.get('thumburl') or ii['url'],timeout=30)
            if b.status_code==429:time.sleep(20);b=S.get(ii['thumburl'],timeout=30)
            im=Image.open(io.BytesIO(b.content)).convert('RGB')
        except Exception:continue
        im.save(f'assets/food_raw/{k}_{i}.jpg',quality=93);meta[k].append(dict(i=i,title=p['title'],lic=em.get('LicenseShortName',{}).get('value',''),artist=em.get('Artist',{}).get('value','')[:200],url=ii['descriptionurl'],thumb=ii.get('thumburl')));i+=1;time.sleep(1)
    print(k,i,flush=True);json.dump(meta,open(out,'w'),ensure_ascii=False,indent=1)
