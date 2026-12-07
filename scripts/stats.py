"""Stats YouTube + Instagram -> out/stats.json (aucun secret affiché). Lancé par le workflow stats."""
import json,os,urllib.parse,urllib.request
def get(u,h=None):
    try:return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=h or {}),timeout=60).read())
    except urllib.error.HTTPError as e:return {'error':e.code,'body':e.read().decode()[:300]}
out={'youtube':[],'instagram':[],'channel':{},'ig_account':{}}
# YouTube
t=json.loads(urllib.request.urlopen('https://oauth2.googleapis.com/token',urllib.parse.urlencode({'client_id':os.environ['YT_CLIENT_ID'],'client_secret':os.environ['YT_CLIENT_SECRET'],'refresh_token':os.environ['YT_REFRESH_TOKEN'],'grant_type':'refresh_token'}).encode()).read())
H={'Authorization':'Bearer '+t['access_token']};Y='https://www.googleapis.com/youtube/v3'
ch=get(f'{Y}/channels?part=statistics,contentDetails&mine=true',H)['items'][0];out['channel']=ch['statistics']
up=ch['contentDetails']['relatedPlaylists']['uploads']
ids=[i['contentDetails']['videoId'] for i in get(f'{Y}/playlistItems?part=contentDetails&maxResults=50&playlistId={up}',H).get('items',[])]
if ids:
    for v in get(f'{Y}/videos?part=snippet,statistics,status,contentDetails&id={",".join(ids)}',H).get('items',[]):
        out['youtube'].append({'id':v['id'],'title':v['snippet']['title'],'published':v['snippet']['publishedAt'],'status':v['status']['privacyStatus'],'publishAt':v['status'].get('publishAt'),'duration':v['contentDetails']['duration'],**v['statistics']})
for v in out['youtube']:
    c=get(f'{Y}/commentThreads?part=snippet&maxResults=40&order=relevance&videoId={v["id"]}',H)
    v['comments']=[i['snippet']['topLevelComment']['snippet']['textOriginal'][:160] for i in c.get('items',[])]
# YouTube Analytics (rétention) si autorisé
a=get('https://youtubeanalytics.googleapis.com/v2/reports?ids=channel==MINE&startDate=2026-12-01&endDate=2026-12-31&metrics=views,averageViewDuration,averageViewPercentage,subscribersGained&dimensions=video&sort=-views&maxResults=50',H)
out['yt_analytics']=a
# Instagram
G='https://graph.facebook.com/v24.0';T=os.environ['IG_TOKEN'];IG=os.environ['IG_USER_ID']
out['ig_account']=get(f'{G}/{IG}?fields=username,followers_count,media_count&access_token={T}')
for m in get(f'{G}/{IG}/media?fields=id,caption,timestamp,like_count,comments_count,permalink,media_product_type&limit=50&access_token={T}').get('data',[]):
    ins=get(f'{G}/{m["id"]}/insights?metric=views,reach,saved,shares,total_interactions,ig_reels_avg_watch_time,ig_reels_video_view_total_time&access_token={T}')
    m['insights']={d['name']:d['values'][0]['value'] for d in ins.get('data',[])} if 'data' in ins else ins
    cm=get(f'{G}/{m["id"]}/comments?fields=text&limit=50&access_token={T}');m['comments']=[x.get('text','?')[:160] for x in cm.get('data',[])] if 'data' in cm else cm
    m['caption']=(m.get('caption') or '')[:70];out['instagram'].append(m)
os.makedirs('out',exist_ok=True);json.dump(out,open('out/stats.json','w'),ensure_ascii=False,indent=1);print(json.dumps(out,ensure_ascii=False))
