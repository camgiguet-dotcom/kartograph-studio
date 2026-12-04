"""Autorise une seule fois l'envoi des vidéos dans Google Drive, puis range les clés dans les secrets GitHub (jamais affichées).
python3 scripts/drive_auth.py   (lit client_secret_*.json dans Téléchargements)"""
import glob,http.server,json,os,subprocess,sys,threading,urllib.parse,urllib.request
f=sorted(glob.glob(os.path.expanduser('~/Downloads/client_secret_*.json')),key=os.path.getmtime)[-1]
c=json.load(open(f));c=c.get('installed') or c.get('web');CID,CSEC=c['client_id'],c['client_secret']
got={}
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        got.update({k:v[0] for k,v in urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).items()})
        self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers()
        self.wfile.write("<h2>C'est bon ✅ Tu peux fermer cette page.</h2>".encode())
    def log_message(self,*a):pass
srv=http.server.HTTPServer(('127.0.0.1',0),H);red=f'http://127.0.0.1:{srv.server_port}'
url='https://accounts.google.com/o/oauth2/v2/auth?'+urllib.parse.urlencode({'client_id':CID,'redirect_uri':red,'response_type':'code','scope':'https://www.googleapis.com/auth/drive','access_type':'offline','prompt':'consent','login_hint':'cam.giguet@gmail.com'})
open(os.path.expanduser('~/Projects/kartograph-studio/out/drive_auth_url.txt'),'w').write(url)
print('URL prête',flush=True)
while 'code' not in got and 'error' not in got:srv.handle_request()
if 'error' in got:sys.exit('refusé : '+got['error'])
tok=json.loads(urllib.request.urlopen('https://oauth2.googleapis.com/token',urllib.parse.urlencode({'code':got['code'],'client_id':CID,'client_secret':CSEC,'redirect_uri':red,'grant_type':'authorization_code'}).encode()).read())
if 'refresh_token' not in tok:sys.exit('pas de clé longue durée')
H={'Authorization':'Bearer '+tok['access_token']}
me=json.loads(urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/drive/v3/about?fields=user(emailAddress),storageQuota',headers=H)).read())
q=urllib.parse.quote("name='VIDEO GEO' and mimeType='application/vnd.google-apps.folder' and 'root' in parents and trashed=false")
L=json.loads(urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/drive/v3/files?q='+q,headers=H)).read())['files']
if L:fid=L[0]['id']
else:
    rq=urllib.request.Request('https://www.googleapis.com/drive/v3/files',data=json.dumps({'name':'VIDEO GEO','mimeType':'application/vnd.google-apps.folder'}).encode(),headers={**H,'Content-Type':'application/json'})
    fid=json.loads(urllib.request.urlopen(rq).read())['id']
q=me['storageQuota'];print('Compte :',me['user']['emailAddress'],'| libre (Go) :',round((int(q.get('limit',0))-int(q.get('usage',0)))/1e9,1) if q.get('limit') else 'illimité','| dossier VIDEO GEO :',fid)
gh=os.path.expanduser('~/.local/bin/gh')
for n,v in(('GD_FOLDER',fid),('GD_CLIENT_ID',CID),('GD_CLIENT_SECRET',CSEC),('GD_REFRESH_TOKEN',tok['refresh_token'])):
    subprocess.run([gh,'secret','set',n,'-R','camgiguet-dotcom/kartograph-studio'],input=v.encode(),check=True)
print('secrets enregistrés ✓')
