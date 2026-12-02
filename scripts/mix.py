"""Voix + musique + bruitages calés sur le minutage du rendu (out/tts/NOM_events.json)"""
import sys,json,numpy as np,soundfile as sf,subprocess
n=sys.argv[1];SR=44100;rng=np.random.default_rng(3)
def norm(x,p):return x/np.abs(x).max()*p
def bp(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(F*(1/(1+(lo/np.maximum(f,1))**4))*(1/(1+(f/hi)**4)),len(x))
def whoosh(d,up):
    N=int(d*SR);t=np.linspace(0,1,N);nz=rng.standard_normal((2,N));o=[]
    for c in nz:
        x=sum(bp(c,f,f*1.9)*np.exp(-((t-(.2+.6*k/5 if up else .8-.6*k/5))/.2)**2) for k,f in enumerate((200,320,520,800,1250,1900)))
        o.append(x*np.sin(np.pi*t)**1.5)
    return norm(np.array(o).T,1)
def pop():      # petit clic rond
    N=int(.09*SR);t=np.arange(N)/SR;x=np.sin(2*np.pi*np.cumsum(520+900*np.exp(-t*90))/SR)*np.exp(-t*55);x+=bp(rng.standard_normal(N),1800,7000)*np.exp(-t*400)*.5;return norm(x*np.minimum(1,t/.001),1)
def fill():     # bulle douce quand la région se colore
    N=int(.22*SR);t=np.arange(N)/SR;return norm(np.sin(2*np.pi*np.cumsum(260+420*t/.22)/SR)*np.sin(np.pi*t/.22)**2,1)
def ding():
    N=int(.7*SR);t=np.arange(N)/SR;return norm(sum(w*np.sin(2*np.pi*f*t) for f,w in((1318,1),(2637,.3),(1976,.5)))*np.exp(-t*7)*np.minimum(1,t/.002),1)
def rd(a):subprocess.run([__import__('os').environ.get('FF','.venv/bin/ffmpeg'),'-v','error','-y']+a+['-ar',str(SR),'-ac','2',f'out/tts/_m.wav']);return sf.read('out/tts/_m.wav')[0]
E=json.load(open(f'out/tts/{n}_events.json'));D=E['dur'];L=int((D+.2)*SR)
v=rd(['-i',f'out/tts/{n}.wav','-af','loudnorm=I=-15:TP=-1.5']);m=rd(['-stream_loop','-1','-t',str(D+1),'-i','assets/lofi.mp3','-af','loudnorm=I=-30'])
mix=np.zeros((L,2));fx=np.zeros((L,2));k=min(L,len(v));mix[:k]+=v[:k];k=min(L,len(m));mix[:k]+=m[:k]*np.minimum(1,np.linspace(D,0,k)/.4)[:,None]
for t,kind in E['ev']:
    x={'in':lambda:whoosh(.5,1)*.22,'out':lambda:whoosh(.75,0)*.26,'pan':lambda:whoosh(.22,1)*.07,'pop':lambda:pop()*.34,'fill':lambda:fill()*.16,'ding':lambda:ding()*.2}[kind]()
    if x.ndim==1:x=np.c_[x,x]
    i=int(t*SR);j=min(L,i+len(x));fx[i:j]+=x[:j-i]
mix+=fx;mix=np.tanh(mix*1.02)*.96
sf.write(f'out/tts/{n}_mix.wav',mix,SR);print('max',np.abs(mix).max())
