"""Stats lecture seule YouTube + Instagram -> out/channel_stats.json (aucun secret affiché).
Workflow channel-stats. Secrets : YT_CLIENT_ID/YT_CLIENT_SECRET/YT_REFRESH_TOKEN, IG_TOKEN, IG_USER_ID (optionnel)."""
import json, os, urllib.parse, urllib.request, urllib.error
def get(u, h=None):
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=h or {}), timeout=60).read())
    except urllib.error.HTTPError as e: return {'error': e.code, 'body': e.read().decode()[:300]}
out = {'channel': {}, 'youtube': [], 'ig_account': {}, 'instagram': []}
try:
    t = json.loads(urllib.request.urlopen('https://oauth2.googleapis.com/token', urllib.parse.urlencode({
        'client_id': os.environ['YT_CLIENT_ID'], 'client_secret': os.environ['YT_CLIENT_SECRET'],
        'refresh_token': os.environ['YT_REFRESH_TOKEN'], 'grant_type': 'refresh_token'}).encode()).read())
    H = {'Authorization': 'Bearer ' + t['access_token']}; Y = 'https://www.googleapis.com/youtube/v3'
    ch = get(f'{Y}/channels?part=snippet,statistics,contentDetails&mine=true', H)['items'][0]
    out['channel'] = {'title': ch['snippet']['title'], **ch['statistics']}
    up = ch['contentDetails']['relatedPlaylists']['uploads']; ids = []; tok = ''
    for _ in range(4):
        p = get(f'{Y}/playlistItems?part=contentDetails&maxResults=50&playlistId={up}' + (f'&pageToken={tok}' if tok else ''), H)
        ids += [i['contentDetails']['videoId'] for i in p.get('items', [])]; tok = p.get('nextPageToken')
        if not tok: break
    for k in range(0, len(ids), 50):
        for v in get(f'{Y}/videos?part=snippet,statistics,status,contentDetails&id={",".join(ids[k:k+50])}', H).get('items', []):
            out['youtube'].append({'id': v['id'], 'title': v['snippet']['title'], 'published': v['snippet']['publishedAt'],
                'status': v['status']['privacyStatus'], 'publishAt': v['status'].get('publishAt'), 'duration': v['contentDetails']['duration'], **v['statistics']})
except Exception as e: out['yt_error'] = repr(e)[:300]
T = os.environ.get('IG_TOKEN'); IG = os.environ.get('IG_USER_ID') or os.environ.get('IG_DEFAULT')
if T and IG:
    G = 'https://graph.facebook.com/v24.0'
    out['ig_account'] = get(f'{G}/{IG}?fields=username,followers_count,media_count&access_token={T}')
    url = f'{G}/{IG}/media?fields=id,caption,timestamp,like_count,comments_count,media_product_type&limit=50&access_token={T}'
    for _ in range(3):
        p = get(url)
        for m in p.get('data', []):
            ins = get(f'{G}/{m["id"]}/insights?metric=views,reach,saved,shares,total_interactions,ig_reels_avg_watch_time,ig_reels_video_view_total_time&access_token={T}')
            m['insights'] = {d['name']: d['values'][0]['value'] for d in ins.get('data', [])} if 'data' in ins else ins
            sk = get(f'{G}/{m["id"]}/insights?metric=reels_skip_rate&access_token={T}')
            if 'data' in sk: m['insights']['skip_rate'] = sk['data'][0]['values'][0]['value']
            m['caption'] = (m.get('caption') or '')[:90]; out['instagram'].append(m)
        url = p.get('paging', {}).get('next')
        if not url: break
os.makedirs('out', exist_ok=True); json.dump(out, open('out/channel_stats.json', 'w'), ensure_ascii=False, indent=1)
print('YT', len(out['youtube']), 'IG', len(out['instagram']), out.get('yt_error', ''), json.dumps(out['ig_account'])[:200])
