"""Autorise UNE fois la chaîne YouTube « Der Kartograf », puis range les clés dans les secrets GitHub (jamais affichées).
python3 scripts/youtube_auth.py   (lit client_secret_*.json dans Téléchargements) -> choisir la chaîne Der Kartograf, puis Autoriser."""
import glob,http.server,json,os,subprocess,sys,urllib.parse,urllib.request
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
url='https://accounts.google.com/o/oauth2/v2/auth?'+urllib.parse.urlencode({'client_id':CID,'redirect_uri':red,'response_type':'code',
 'scope':'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly',
 'access_type':'offline','prompt':'consent select_account'})
os.makedirs(os.path.expanduser('~/Projects/kartograph-studio/out'),exist_ok=True)
open(os.path.expanduser('~/Projects/kartograph-studio/out/yt_auth_url.txt'),'w').write(url)
print('URL prête',flush=True)
while 'code' not in got and 'error' not in got:srv.handle_request()
if 'error' in got:sys.exit('refusé : '+got['error'])
tok=json.loads(urllib.request.urlopen('https://oauth2.googleapis.com/token',urllib.parse.urlencode({'code':got['code'],'client_id':CID,'client_secret':CSEC,'redirect_uri':red,'grant_type':'authorization_code'}).encode()).read())
if 'refresh_token' not in tok:sys.exit('pas de clé longue durée')
ch=json.loads(urllib.request.urlopen(urllib.request.Request('https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true',headers={'Authorization':'Bearer '+tok['access_token']})).read()).get('items',[{}])[0]
title=ch.get('snippet',{}).get('title');print('Chaîne autorisée :',title,'| id',ch.get('id'))
if 'kartograf' not in (title or '').lower():sys.exit('Ce n\'est pas Der Kartograf : rien enregistré, relance et choisis la bonne chaîne.')
gh=os.path.expanduser('~/.local/bin/gh')
for n,v in(('YT_CLIENT_ID',CID),('YT_CLIENT_SECRET',CSEC),('YT_REFRESH_TOKEN',tok['refresh_token'])):
    subprocess.run([gh,'secret','set',n,'-R','camgiguet-dotcom/kartograph-studio'],input=v.encode(),check=True)
print('secrets YouTube enregistrés ✓')
