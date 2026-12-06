"""Liste les vidéos YouTube programmées (privées avec date de mise en ligne) ; --annuler retire la programmation (elles restent privées).
python scripts/youtube_programmees.py            -> liste
python scripts/youtube_programmees.py --annuler  -> enlève la date (vidéo privée, ne sortira pas)"""
import datetime as dt,json,os,sys,urllib.parse,urllib.request
def http(m,u,data=None,h=None):
    with urllib.request.urlopen(urllib.request.Request(u,data=data,method=m,headers=h or {}),timeout=120) as r:return r.read()
tok=json.loads(http('POST','https://oauth2.googleapis.com/token',urllib.parse.urlencode({'client_id':os.environ['YT_CLIENT_ID'],'client_secret':os.environ['YT_CLIENT_SECRET'],'refresh_token':os.environ['YT_REFRESH_TOKEN'],'grant_type':'refresh_token'}).encode()))['access_token']
A={'Authorization':'Bearer '+tok}
ch=json.loads(http('GET','https://www.googleapis.com/youtube/v3/channels?part=snippet,contentDetails&mine=true',h=A))['items'][0]
print('Chaîne :',ch['snippet']['title'])
up=ch['contentDetails']['relatedPlaylists']['uploads'];ids=[];pt=''
while True:
    j=json.loads(http('GET','https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId='+up+('&pageToken='+pt if pt else ''),h=A))
    ids+=[i['contentDetails']['videoId'] for i in j.get('items',[])];pt=j.get('nextPageToken')
    if not pt:break
prog=[]
for k in range(0,len(ids),50):
    for v in json.loads(http('GET','https://www.googleapis.com/youtube/v3/videos?part=snippet,status,contentDetails&id='+','.join(ids[k:k+50]),h=A)).get('items',[]):
        if v['status'].get('publishAt'):prog.append(v)
if '--tout' in sys.argv:
    vs=[]
    for k in range(0,len(ids),50):vs+=json.loads(http('GET','https://www.googleapis.com/youtube/v3/videos?part=snippet,status,contentDetails&id='+','.join(ids[k:k+50]),h=A)).get('items',[])
    for v in sorted(vs,key=lambda v:v['snippet']['publishedAt']):print('  TOUT |',v['snippet']['publishedAt'],'|',v['contentDetails']['duration'],'|',v['status']['privacyStatus'],v['status'].get('publishAt',''),'|',v['id'],'|',v['snippet']['title'])
prog.sort(key=lambda v:v['status']['publishAt'])
print(f'{len(ids)} vidéos au total, {len(prog)} programmée(s) :')
for v in prog:print(' ',v['status']['publishAt'],'UTC |',v['id'],'|',v['snippet']['title'])
if '--annuler' in sys.argv:
    for v in prog:
        st={k:v['status'][k] for k in ('selfDeclaredMadeForKids','containsSyntheticMedia','license','embeddable','publicStatsViewable') if k in v['status']}
        st['privacyStatus']='private'
        http('PUT','https://www.googleapis.com/youtube/v3/videos?part=status',data=json.dumps({'id':v['id'],'status':st}).encode(),h={**A,'Content-Type':'application/json'})
        print('  programmation retirée :',v['id'],v['snippet']['title'])
