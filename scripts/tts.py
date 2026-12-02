"""Voix en UNE SEULE prise (aucun raccord). usage : tts.py story.json nom"""
import sys,json,asyncio,edge_tts,subprocess,numpy as np,soundfile as sf,os,re
st=json.load(open(sys.argv[1]));name=sys.argv[2];SR=44100;FF=os.environ.get('FF','.venv/bin/ffmpeg');os.makedirs('out/tts',exist_ok=True)
async def say(t,p):
    W=[];f=open(p,'wb')
    async for c in edge_tts.Communicate(t,st['voice'],rate=st['rate'],boundary='WordBoundary').stream():
        if c['type']=='audio':f.write(c['data'])
        elif c['type']=='WordBoundary':W.append([c['text'],c['offset']/1e7])
    f.close();return W
parts=[];txt=[]
lead=st.get('lead','')       # phrase d'échauffement prononcée puis retirée (le 1er mot sinon avalé)
for s in st['scenes']:
    it=[x[0] for x in s['items']]
    parts.append([(s['land'],'land'),(s['verb'],'verb')]+[y for k,x in enumerate(it) for y in (([('und','und')] if k==len(it)-1 and k else [])+[(x,k)])])
    txt.append(f"{s.get('say',s['land'])} {s['verb']} "+(', '.join(it[:-1])+' und ' if len(it)>1 else '')+it[-1]+'.')
if st.get('outro'):parts.append([(x,'outro') for x in st['outro']]);txt.append(' '.join(st['outro']))
p=f'out/tts/{name}_raw';W=asyncio.run(say((lead+' '+' '.join(txt)).strip(),p+'.mp3'))
subprocess.run([FF,'-v','error','-y','-i',p+'.mp3','-ar',str(SR),'-ac','1',p+'.wav']);a,_=sf.read(p+'.wav')
n=lambda x:re.sub(r'[^a-zäöüß0-9]','',x.lower());q=0
def take(ph):
    global q
    tg=n(ph);s0=W[q][1];b=''
    while q<len(W) and len(b)<len(tg):b+=n(W[q][0]);q+=1
    assert b==tg,(b,tg);return s0
if lead:take(lead)
sc=[[(take(ph),ph,k) for ph,k in P] for P in parts]
cut=0
if lead:   # coupe dans le silence, juste avant le 1er mot
    j=int(sc[0][0][0]*SR);h=int(.01*SR);en=[np.sqrt((a[x:x+h]**2).mean()) for x in range(j-int(.3*SR),j+int(.02*SR),h)]
    quiet=[i for i,v in enumerate(en) if v<.004];cut=j-int(.3*SR)+(quiet[-1] if quiet else int(np.argmin(en)))*h;print('coupe',cut/SR,'mot',sc[0][0][0],'niveau',min(en))
else:cut=max(0,np.where(np.abs(a)>.003)[0][0]-int(.04*SR))
e=np.where(np.abs(a)>.003)[0][-1]+int(.15*SR);a=a[cut:e];f=int(.01*SR);a[:f]*=np.linspace(0,1,f);a[-f:]*=np.linspace(1,0,f);a/=np.abs(a).max()/.85;o=cut/SR
out=[];starts=[max(0,S[0][0]-o) for S in sc]
for i,S in enumerate(sc):
    out.append(dict(start=starts[i],end=(starts[i+1]-.4 if i+1<len(sc) else len(a)/SR),steps=[(max(0,x-o),w,k) for x,w,k in S],**({'outro':True} if i==len(sc)-1 and st.get('outro') else {})))
    print([(round(x-o,2),w) for x,w,k in S])
sf.write(f'out/tts/{name}.wav',np.r_[a,np.zeros(int(.8*SR))],SR);json.dump(out,open(f'out/tts/{name}.json','w'),ensure_ascii=False,indent=1);print('total',len(a)/SR)
