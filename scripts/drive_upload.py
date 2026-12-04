"""Envoie des fichiers dans le dossier Drive VIDEO GEO (secrets GD_*). usage : drive_upload.py fichier ..."""
import os,sys,json,urllib.request,urllib.parse,time
E_=os.environ
tok=json.loads(urllib.request.urlopen('https://oauth2.googleapis.com/token',urllib.parse.urlencode({'client_id':E_['GD_CLIENT_ID'],'client_secret':E_['GD_CLIENT_SECRET'],'refresh_token':E_['GD_REFRESH_TOKEN'],'grant_type':'refresh_token'}).encode()).read())['access_token']
H={'Authorization':'Bearer '+tok}
for f in sys.argv[1:]:
    name=os.path.basename(f);size=os.path.getsize(f);mime='video/mp4' if f.endswith('.mp4') else 'text/plain'
    q=urllib.parse.quote(f"name='{name}' and '{E_['GD_FOLDER']}' in parents and trashed=false")
    if json.loads(urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/drive/v3/files?q='+q,headers=H)).read())['files']:print('déjà là',name);continue
    for t in range(5):
        try:
            r=urllib.request.Request('https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable',data=json.dumps({'name':name,'parents':[E_['GD_FOLDER']]}).encode(),headers={**H,'Content-Type':'application/json; charset=UTF-8','X-Upload-Content-Type':mime,'X-Upload-Content-Length':str(size)})
            loc=urllib.request.urlopen(r).headers['Location'];CH=64*1024*1024;pos=0;fh=open(f,'rb')
            while pos<size:
                d=fh.read(CH);end=pos+len(d)-1
                rq=urllib.request.Request(loc,data=d,method='PUT',headers={'Content-Length':str(len(d)),'Content-Range':f'bytes {pos}-{end}/{size}'})
                try:urllib.request.urlopen(rq)
                except urllib.error.HTTPError as e:
                    if e.code!=308:raise
                pos=end+1
            print('envoyé',name,round(size/1e6),'Mo',flush=True);break
        except Exception as e:print('essai',t+1,name,e,flush=True);time.sleep(20*(t+1))
    else:sys.exit(1)
