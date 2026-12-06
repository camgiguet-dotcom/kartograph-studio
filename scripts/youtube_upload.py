"""Met une vidéo finie en ligne sur YouTube (Short) avec l'API officielle, programmée à une heure de pointe allemande.
python scripts/youtube_upload.py out/NOM.mp4 out/NOM.txt STORY.json      secrets YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
python scripts/youtube_upload.py --check                                 vérifie juste l'accès
Créneaux (heure de Berlin) selon le n° du jour dans le nom AAAAMMJJ-n : 1 -> 17:00, 2 -> 19:30.
YouTube : 2 vidéos par jour maximum (même compte Google que les autres chaînes) ; la n°3 reste sur Instagram seulement
(sauf envoi manuel avec YT_AT).
Si le créneau est déjà passé : publiée tout de suite."""
import datetime as dt,json,os,re,sys,time,urllib.parse,urllib.request
from zoneinfo import ZoneInfo
SLOTS={1:(17,0),2:(19,30)}
def http(m,u,data=None,h=None,tries=5):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,data=data,method=m,headers=h or {}),timeout=900) as r:return r.status,dict(r.headers),r.read()
        except urllib.error.HTTPError as e:
            b=e.read().decode()[:800]
            if e.code<500 or i==tries-1:sys.exit(f'Erreur YouTube {e.code} : {b}')
        except Exception as e:
            if i==tries-1:raise
        time.sleep(10*(i+1))
_,_,b=http('POST','https://oauth2.googleapis.com/token',urllib.parse.urlencode({'client_id':os.environ['YT_CLIENT_ID'],'client_secret':os.environ['YT_CLIENT_SECRET'],'refresh_token':os.environ['YT_REFRESH_TOKEN'],'grant_type':'refresh_token'}).encode())
AUTH={'Authorization':'Bearer '+json.loads(b)['access_token']}
if '--check' in sys.argv:
    _,_,b=http('GET','https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&mine=true',h=AUTH)
    it=json.loads(b)['items'][0];print('Accès OK ->',it['snippet']['title'],it['statistics']);sys.exit(0)
mp4,txt,story=sys.argv[1:4]
name=os.path.basename(mp4)[:-4]
_n=re.match(r'\d{8}-(\d+)',name)
if _n and int(_n.group(1)) not in SLOTS and not os.environ.get('YT_AT'):
    print(f'{name} : pas sur YouTube (2 vidéos par jour maximum), Instagram seulement.');sys.exit(0)
S=json.load(open(story)) if os.path.exists(story) else {}
cap=open(txt).read().strip() if os.path.exists(txt) else S.get('title',name)
title=(S.get('title') or cap.split('#')[0]).strip()
title=(title[:85].rstrip()+' #shorts')
tags=[t.lstrip('#') for t in cap.split() if t.startswith('#')]+['deutschland','karte','bundesländer','shorts']
desc=cap+'\n\nJeden Tag neue Karten! Folge Der Kartograf für Teil zwei 🗺️\n\nKarten: EOX Sentinel-2 cloudless (CC BY 4.0). Bilder: Wikimedia Commons (freie Lizenzen).'
status={'selfDeclaredMadeForKids':False,'containsSyntheticMedia':True}
m=re.match(r'(\d{8})-(\d+)',name);berlin=ZoneInfo('Europe/Berlin');when=None
if m and int(m.group(2)) in SLOTS:
    h,mi=SLOTS[int(m.group(2))];d=dt.datetime.strptime(m.group(1),'%Y%m%d')
    when=dt.datetime(d.year,d.month,d.day,h,mi,tzinfo=berlin)
    if when<dt.datetime.now(berlin)+dt.timedelta(minutes=20):when=None
AT=os.environ.get('YT_AT','')
if AT=='now':when=None
elif AT:
    h,mi=map(int,AT.split(':'));when=dt.datetime.now(berlin).replace(hour=h,minute=mi,second=0,microsecond=0)
    if when<dt.datetime.now(berlin)+dt.timedelta(minutes=20):when+=dt.timedelta(days=1)
if when:status.update(privacyStatus='private',publishAt=when.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
else:status['privacyStatus']='public'
meta=json.dumps({'snippet':{'title':title,'description':desc,'tags':tags[:20],'categoryId':'27','defaultLanguage':'de','defaultAudioLanguage':'de'},'status':status}).encode()
size=os.path.getsize(mp4)
_,hd,_=http('POST','https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',data=meta,
            h={**AUTH,'Content-Type':'application/json; charset=UTF-8','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':str(size)})
loc=hd.get('Location') or hd.get('location')
with open(mp4,'rb') as f:_,_,b=http('PUT',loc,data=f.read(),h={**AUTH,'Content-Type':'video/mp4'},tries=3)
v=json.loads(b)
print(f"YouTube ✓ « {title} » -> https://youtube.com/shorts/{v.get('id')} | {v.get('status',{}).get('privacyStatus')}"+(f" | en ligne à {when:%H:%M} (Berlin)" if when else ''))
