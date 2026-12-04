"""Publie sur Instagram (@der.kartograf) la prochaine vidéo pas encore postée, en Reel, via l'API officielle de Meta.
Secrets : IG_TOKEN (utilisateur système zodiac-publisher), IG_USER_ID ; GH_TOKEN pour lire les Releases.
  python scripts/instagram_post.py           -> publie 1 vidéo (la plus ancienne non publiée)
  python scripts/instagram_post.py --check   -> vérifie l'accès
Les vidéos 4K sont réduites en 1080x1920 (limite Instagram). Suivi : un fichier par vidéo dans posted/instagram/."""
import json,os,subprocess,sys,time,urllib.parse,urllib.request
API='https://graph.facebook.com/v24.0';TOKEN=os.environ['IG_TOKEN'];IG=os.environ.get('IG_USER_ID') or '17841440409004828'
REPO=os.environ.get('GITHUB_REPOSITORY','camgiguet-dotcom/kartograph-studio');import datetime as _d;from zoneinfo import ZoneInfo as _Z
TODAY=_d.datetime.now(_Z('Europe/Berlin')).strftime('%Y%m%d')  # seulement les vidéos fabriquées CE jour-là
POSTED='posted/instagram'
def call(m,u,p=None,data=None,h=None):
    if p:u+=('&' if '?' in u else '?')+urllib.parse.urlencode(p)
    try:
        with urllib.request.urlopen(urllib.request.Request(u,data=data,method=m,headers=h or {}),timeout=600) as r:return json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:raise SystemExit(f'Erreur Instagram {e.code} : {e.read().decode()[:600]}')
def gh(*a):return subprocess.run(['gh',*a,'--repo',REPO],check=True,capture_output=True,text=True).stdout
if '--check' in sys.argv:
    print('Accès OK ->',call('GET',f'{API}/{IG}',{'fields':'username,followers_count,media_count','access_token':TOKEN}));sys.exit(0)
os.makedirs(POSTED,exist_ok=True)
done=set(os.listdir(POSTED))
rel=json.loads(gh('release','list','--limit','100','--json','tagName,name,createdAt'))
rel=[r for r in rel if r['tagName'].startswith('video-') and r['name'][:8].isdigit() and r['name'][:8]==TODAY and r['name'] not in done]
rel.sort(key=lambda r:r['name'])
if '--name' in sys.argv:  # vidéo précise (même ancienne)
    want=sys.argv[sys.argv.index('--name')+1]
    rel=[r for r in json.loads(gh('release','list','--limit','100','--json','tagName,name')) if r['name']==want]
if '--at' in sys.argv:  # attendre l'heure de Berlin indiquée (HH:MM)
    import datetime as dt;from zoneinfo import ZoneInfo
    b=ZoneInfo('Europe/Berlin');h,mi=map(int,sys.argv[sys.argv.index('--at')+1].split(':'))
    t=dt.datetime.now(b).replace(hour=h,minute=mi,second=0,microsecond=0);w=(t-dt.datetime.now(b)).total_seconds()
    if w>0:print(f'Attente jusqu à {h:02d}:{mi:02d} Berlin ({w/60:.0f} min)',flush=True);time.sleep(max(0,w-240))  # ~4 min de préparation
if not rel:print('Rien à publier sur Instagram.');sys.exit(0)
tag,name=rel[0]['tagName'],rel[0]['name']
os.makedirs('dl',exist_ok=True);gh('release','download',tag,'-p','*.mp4','-p','*.txt','-D','dl','--clobber')
cap=open(f'dl/{name}.txt').read().strip() if os.path.exists(f'dl/{name}.txt') else name
v='dl/ig.mp4'
subprocess.run(['ffmpeg','-y','-v','error','-i',f'dl/{name}.mp4','-vf','scale=1080:1920:flags=lanczos,fps=30','-c:v','libx264','-preset','slow','-crf','18',
                '-maxrate','20M','-bufsize','40M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',v],check=True)
size=os.path.getsize(v);print(f'{name} -> {size/1e6:.1f} Mo')
data=open(v,'rb').read();cid=None
for i in range(1):
    c=call('POST',f'{API}/{IG}/media',{'media_type':'REELS','upload_type':'resumable','caption':cap,'share_to_feed':'true','thumb_offset':'1500','access_token':TOKEN})
    try:
        call('POST',c.get('uri') or f'https://rupload.facebook.com/ig-api-upload/v24.0/{c["id"]}',data=data,h={'Authorization':f'OAuth {TOKEN}','offset':'0','file_size':str(size)})
        cid=c['id'];break
    except SystemExit as e:print('envoi refusé :',e);time.sleep(20)
if not cid:  # Instagram va chercher la version 1080p, mise en ligne dans la Release
    os.replace(v,f'dl/{name}-ig.mp4');gh('release','upload',tag,f'dl/{name}-ig.mp4','--clobber')
    url=f'https://github.com/{REPO}/releases/download/{tag}/{name}-ig.mp4';print('Envoi par lien :',url)
    cid=call('POST',f'{API}/{IG}/media',{'media_type':'REELS','video_url':url,'caption':cap,'share_to_feed':'true','thumb_offset':'1500','access_token':TOKEN})['id']
for _ in range(90):
    st=call('GET',f'{API}/{cid}',{'fields':'status_code,status','access_token':TOKEN})
    if st.get('status_code')=='FINISHED':break
    if st.get('status_code') in('ERROR','EXPIRED'):raise SystemExit(f'Traitement refusé : {st}')
    time.sleep(10)
else:raise SystemExit('Traitement trop long.')
pub=call('POST',f'{API}/{IG}/media_publish',{'creation_id':cid,'access_token':TOKEN})
print('Instagram ✓',name,'id',pub.get('id'))
open(f'{POSTED}/{name}','w').write(str(pub.get('id')))
