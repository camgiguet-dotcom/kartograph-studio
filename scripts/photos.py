"""Photos libres. 
 search : photos.py search photos/NOM.json   -> photos/NOM.meta.json + planches photos/NOM_*.jpg
   NOM.json = {"cle": {"wiki":"Titre exact de l'article de.wikipedia","q":"recherche Commons en secours","card":"Nom affiché (personne) ou absent"}}
 pick   : photos.py pick photos/NOM.picks.json -> assets/food/cle.png + CREDITS
   picks = {"cle":[numero,"A"|"B"|"O"]} A/B = découpes, O = photo ovale entière (assiette vue de haut) ; pour une carte : [numero,"C"]"""
import requests,json,sys,time,io,os,re,numpy as np
from PIL import Image,ImageDraw,ImageEnhance,ImageFilter,ImageFont
S=requests.Session();S.headers['User-Agent']='kartograph-photos/1.0 (github actions)'
def get(u,**p):
    for t in range(6):
        try:
            r=S.get(u,params=p or None,timeout=40)
            if r.ok:
                if p.get('format')=='json':   # Wikimedia répond parfois 200 avec une erreur : on réessaie au lieu de planter
                    e=r.json().get('error')
                    if e:
                        if re.search('ratelimit|maxlag|readonly|internal|timeout|unavailable',str(e.get('code')),re.I):time.sleep(8*(t+1));continue
                        return None
                return r
            if r.status_code==404:return None
        except Exception:pass
        time.sleep(8*(t+1))
    return None
CO='https://commons.wikimedia.org/w/api.php'
def info(titles,api=CO):
    r=get(api,action='query',format='json',titles='|'.join(titles),prop='imageinfo',iiprop='url|extmetadata|size|mime',iiurlwidth=1280)
    return list(r.json().get('query',{}).get('pages',{}).values()) if r else []
def ok(p,nonfree=False):
    if 'imageinfo' not in p:return None
    i=p['imageinfo'][0];m=i.get('extmetadata',{});lic=m.get('LicenseShortName',{}).get('value','')
    if i.get('mime') not in(('image/jpeg','image/png','image/svg+xml') if nonfree else ('image/jpeg','image/png')) or (i['width']<(150 if nonfree else 420) and i.get('mime')!='image/svg+xml'):return None
    if not nonfree and (not re.search(r'CC0|CC BY|Public domain|PD|Attribution|GFDL',lic,re.I) or re.search('NC|ND',lic)):return None
    return dict(title=p['title'],lic=lic,artist=re.sub('<[^>]+>','',m.get('Artist',{}).get('value',''))[:120].strip(),url=i['descriptionurl'],src=i.get('thumburl') or i['url'])
def cands(v):
    if v.get('nonfree'):   # affiche officielle : image de l'infobox de l'article en.wikipedia (images non libres absentes de de.wikipedia)
        out=[]
        for lang in('en','de'):
            api=f'https://{lang}.wikipedia.org/w/api.php'
            r=get(api,action='query',format='json',titles=v.get('en') if lang=='en' and v.get('en') else v['wiki'],prop='revisions',rvprop='content',rvslots='main',redirects=1,formatversion=2)
            try:txt=r.json()['query']['pages'][0]['revisions'][0]['slots']['main']['content']
            except Exception:continue
            for m in re.findall(r'\|\s*(?:image|Bild|poster|cover)\s*=\s*(?:\[\[)?(?:File:|Datei:|Image:)?([^\n|\]<{]+\.(?:jpg|jpeg|png|svg|JPG|PNG|SVG))',txt)[:2]:
                for q in info(['File:'+m.strip()],api):
                    c=ok(q,True)
                    if c and c['url'] not in [x['url'] for x in out]:c['lic']=c['lic'] or 'non libre (affiche)';out.append(c)
            time.sleep(.5)
            if out:break
        if out:return out[:3]
    T=[]
    if v.get('wiki'):
        for lang in('de','en'):
            r=get(f'https://{lang}.wikipedia.org/w/api.php',action='query',format='json',titles=v['wiki'],prop='pageimages',piprop='name',redirects=1,pilicense='free')
            for p in (r.json().get('query',{}).get('pages',{}).values() if r else []):
                if p.get('pageimage'):T.append('File:'+p['pageimage'])
            time.sleep(.4)
    if v.get('q'):
        r=get(CO,action='query',format='json',list='search',srsearch='filetype:bitmap '+v['q'],srnamespace=6,srlimit=7)
        T+=[x['title'] for x in (r.json().get('query',{}).get('search',[]) if r else [])]
    T=list(dict.fromkeys(t.replace('_',' ') for t in T))[:8]
    if not T:return []
    d={p['title']:ok(p) for p in info(T)};return [d[t] for t in T if d.get(t)][:3]
def img(c):
    b=get(c['src'])
    if not b:return None
    im=Image.open(io.BytesIO(b.content))
    if im.mode in('RGBA','LA','P'):   # logo transparent : posé sur fond blanc
        im=im.convert('RGBA');bg=Image.new('RGB',im.size,'white');bg.paste(im,(0,0),im);return bg
    return im.convert('RGB')
_s={}
def cut(im,mod):
    from rembg import remove,new_session
    n={'A':'isnet-general-use','B':'u2net'}[mod]
    if n not in _s:_s[n]=new_session(n)
    im=im.copy();im.thumbnail((900,900));o=remove(im,session=_s[n]);a=o.getchannel('A').point(lambda x:0 if x<40 else min(255,int((x-40)*1.25)));o.putalpha(a);b=a.getbbox()
    return finish(o.crop(b)) if b else o
def finish(o):
    r=ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(o.convert('RGB')).enhance(1.07)).enhance(1.06)).enhance(1.15);r.putalpha(o.getchannel('A'));r.thumbnail((900,900));return r
def oval(im):
    w,h=im.size;m=Image.new('L',(w*2,h*2));ImageDraw.Draw(m).ellipse((8,8,w*2-8,h*2-8),fill=255);im=im.convert('RGBA');im.putalpha(m.resize((w,h)));return finish(im)
def card(im,name):
    import cv2
    w,h=im.size
    if w/h>1.6:   # logo / bandeau : on le centre entier sur fond blanc
        bg=Image.new('RGB',(int(w*1.1),int(w*1.1/.8)),'white');bg.paste(im,(int(w*.05),(bg.height-h)//2));im=bg;w,h=im.size
    g=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2GRAY);cy=h*.38;cx=w/2;side=min(w,h*.8)
    try:
        f=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml').detectMultiScale(g,1.1,6,minSize=(w//12,w//12))
        if len(f):x,y,fw,fh=max(f,key=lambda z:z[2]*z[3]);cx,cy=x+fw/2,y+fh*.62;side=min(w,h*.8,max(fw*2.3,min(w,h)*.3))
    except Exception:pass
    ch=side/.8;x0=min(max(0,cx-side/2),w-side);y0=min(max(0,cy-ch*.46),h-ch);im=im.crop((int(x0),int(y0),int(x0+side),int(y0+ch))).resize((640,800),Image.LANCZOS)
    W,H=660,930;c=Image.new('RGBA',(W,H));m=Image.new('L',(W,H));ImageDraw.Draw(m).rounded_rectangle((0,0,W-1,H-1),38,fill=255);base=Image.new('RGB',(W,H),'white');base.paste(im,(10,10));d=ImageDraw.Draw(base);d.rectangle((10,810,W-11,H-11),fill=(15,15,15))
    f=58
    while 1:
        ft=ImageFont.truetype('assets/fonts/Oswald.ttf',f);ft.set_variation_by_axes([700]);b=d.textbbox((0,0),name.upper(),font=ft)
        if b[2]-b[0]<W-50:break
        f-=3
    d.text((W/2,864),name.upper(),font=ft,fill='white',anchor='mm');c.paste(base,(0,0));c.putalpha(m);return c
def search(p):
    R=json.load(open(p));n=p[:-5];meta=json.load(open(n+'.meta.json')) if os.path.exists(n+'.meta.json') else {}
    rows=[]
    for k,v in R.items():
        try:C=meta.get(k) or cands(v)
        except Exception as e:print('ECHEC',k,repr(e)[:150],flush=True);C=[]   # un raté ne bloque plus les autres
        meta[k]=C;row=[]
        for i,c in enumerate(C):
            try:
                im=img(c);L=None if im is None else [card(im,v['card'])] if v.get('card') else [im,cut(im,'A'),cut(im,'B')]
            except Exception as e:print('ECHEC image',k,i,repr(e)[:150],flush=True);L=None
            row.append((i,L));time.sleep(.6)
        rows.append((k,row));print(k,len(C),flush=True);json.dump(meta,open(n+'.meta.json','w'),ensure_ascii=False,indent=1)
        if len(rows)==6:sheet(rows,n);rows=[]
    if rows:sheet(rows,n)
def sheet(rows,n):
    global PG
    cw=300;W=Image.new('RGB',(130+5*cw,6*215),(90,170,225));d=ImageDraw.Draw(W)
    for r,(k,row) in enumerate(rows):
        d.text((4,r*215+90),k,fill='black')
        for i,(j,L) in enumerate(row):
            if not L:continue
            x=130+i*cw;d.text((x+3,r*215+2),f'n {j}',fill='red')
            if len(L)==1:
                o=L[0].copy();o.thumbnail((200,190));W.paste(o,(x+30,r*215+15),o)
            else:
                o=L[0].copy();o.thumbnail((145,95));W.paste(o,(x+75,r*215+12))
                for q,o in enumerate(L[1:]):o=o.copy();o.thumbnail((145,100));W.paste(o,(x+q*148,r*215+112),o);d.text((x+q*148+2,r*215+100),'AB'[q],fill='black')
    W.save(f'{n}_{PG}.jpg',quality=82);PG+=1
PG=0
def pick(p):
    P=json.load(open(p));n=p[:-11];meta=json.load(open(n+'.meta.json'));R=json.load(open(n+'.json'));cf='assets/food/CREDITS.json';cred=json.load(open(cf))
    tiles=[]
    for k,(i,mode) in P.items():
        c=meta[k][i];im=img(c)
        if im is None:print('ECHEC',k);continue
        o=card(im,R[k]['card']) if mode=='C' else oval(im) if mode=='O' else cut(im,mode)
        o.save(f'assets/food/{k}.png');cred=[x for x in cred if x[0]!=k]+[[k,c['title'],c['lic'],c['artist'],c['url']]];t=o.copy();t.thumbnail((190,190));tiles.append((k,t));time.sleep(.6)
    json.dump(cred,open(cf,'w'),ensure_ascii=False,indent=1)
    W=Image.new('RGB',(7*200,(len(tiles)//7+1)*215),(90,170,225));d=ImageDraw.Draw(W)
    for i,(k,t) in enumerate(tiles):W.paste(t,(i%7*200,i//7*215+15),t);d.text((i%7*200,i//7*215),k,fill='black')
    W.save(n+'_final.jpg',quality=85);print('ok',len(tiles))
{'search':search,'pick':pick}[sys.argv[1]](sys.argv[2])
