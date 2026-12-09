"""Moteur carte. usage : render.py story.json nom sortie.mp4 [--still t1,t2] [--events] [--part n]"""
import sys,json,math,numpy as np,cv2,subprocess,os,bisect
from PIL import Image,ImageDraw,ImageFont,ImageFilter
st=json.load(open(sys.argv[1]));name=sys.argv[2];SC=json.load(open(f'out/tts/{name}.json'));OUT=SC.pop() if SC[-1].get('outro') else None;FF=os.environ.get('FF','.venv/bin/ffmpeg');MAC=sys.platform=='darwin';K=float(os.environ.get('K','2'));W,H,FPS=int(1080*K),int(1920*K),int(os.environ.get('FPS','60'));cv2.setNumThreads(1)
FY=800*K                       # hauteur à l'écran du point visé
Z=9
def merc(lon,lat):
    n=2**Z*256;return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def load(f):
    d=json.load(open(f));return d['features']
def rings(g):
    P=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']];return [np.array([merc(x[0],max(-80,min(80,x[1]))) for x in r]) for p in P for r in p]
DE={f['properties']['name']:rings(f['geometry']) for f in load('assets/geo/de.json')}
WORLD=st.get('mode')=='world'
world=[(f['properties'].get('ADMIN'),rings(f['geometry'])) for f in load('assets/geo/world.json') if WORLD or f['properties'].get('ADMIN') in('Germany','Poland','Denmark','Netherlands','Belgium','Luxembourg','France','Switzerland','Austria','Czechia','Italy','Slovenia','Hungary','Slovakia','Sweden','Norway','United Kingdom')]
if WORLD:
    DE={}
    for n,rs in world:DE.setdefault(n,[]).extend(rs)
LAND=[r for f in load('assets/geo/land.json') for r in rings(f['geometry'])]
# ---- fonds de carte
def layer(n):
    p=f'assets/tiles/{n}.png';m=json.load(open(p+'.json'));k=2**(Z-m['z']);c=f'assets/tiles/cache/{n}';os.makedirs('assets/tiles/cache',exist_ok=True)
    if not os.path.exists(c+'_ok'):
        raw=cv2.imread(p);h,w=raw.shape[:2];ox,oy=m['ox'],m['oy'];mask=np.zeros((h,w),np.uint8)
        cv2.fillPoly(mask,[np.round((r/k-[ox,oy])*16).astype(np.int32) for r in LAND],255,cv2.LINE_AA,4)
        blur=cv2.GaussianBlur(cv2.resize(raw,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),3);lm=cv2.resize(blur.mean(2).astype(np.uint8),(w,h));edge=cv2.resize(cv2.GaussianBlur(cv2.resize(mask,(w//2,h//2)),(0,0),(5/k+1)/2),(w,h))
        ref=lm[::8,::8][mask[::8,::8]<128];ref=ref.mean() if len(ref) else 60;out=np.zeros_like(raw)
        for y in range(0,h,512):
            sl=slice(y,y+512);im=raw[sl].astype(np.float32);mk=(mask[sl].astype(np.float32)/255)[...,None]
            land=255*np.power(np.clip(im*np.array([.88,1.12,1.22],np.float32)/255,0,1),.74);g=land.mean(2,keepdims=True);land=g+(land-g)*1.15
            if n=='z5':land=np.where(land>165,165+(land-165)*.4,land)
            sea=np.array([155,143,67],np.float32)+(lm[sl].astype(np.float32)[...,None]-ref)*.5
            out[sl]=np.clip(land*mk+np.clip(sea,[110,95,35],[170,160,90])*(1-mk)*(1-.25*edge[sl].astype(np.float32)[...,None]/255),0,255).astype(np.uint8)
        i=0
        while 1:
            np.save(f'{c}_{i}.npy',out);i+=1
            if min(out.shape[:2])<700:break
            out=cv2.pyrDown(out)
        open(c+'_ok','w').write(str(i))
    pyr=[np.load(f'{c}_{i}.npy',mmap_mode='r') for i in range(int(open(c+'_ok').read()))]
    return dict(pyr=pyr,k=k,ox=m['ox'],oy=m['oy'],z=m['z'])
L=[layer(n) for n in((('z5',) if WORLD else ())+('z7','z9','z10','z11_hamburg','z11_berlin','z11_bremen'))]
def view(cam):           # cam = (x,y,échelle px écran par px monde) -> affine monde->écran
    x,y,s=cam;return s,W/2-x*s,FY-y*s
def base(cam):
    s,tx,ty=view(cam);fr=np.zeros((H,W,3),np.uint8)
    for l in L:
        sl=s*l['k'];lv=0
        while sl<.6 and lv<len(l['pyr'])-1:sl*=2;lv+=1
        f=l['k']*2**lv;ss=s*f;M=np.float32([[ss,0,l['ox']*l['k']*s+tx],[0,ss,l['oy']*l['k']*s+ty]])
        im=l['pyr'][lv];
        x0,y0=M[0,2],M[1,2];x1,y1=x0+im.shape[1]*ss,y0+im.shape[0]*ss
        if x1<0 or y1<0 or x0>W or y0>H:continue
        if l['z']>9 and s<(.55 if l['z']==10 else 2.2):continue
        ax,ay=max(0,int(-x0/ss)-3),max(0,int(-y0/ss)-3);bx,by=min(im.shape[1],int((W-x0)/ss)+4),min(im.shape[0],int((H-y0)/ss)+4)
        M2=M.copy();M2[0,2]+=ax*ss;M2[1,2]+=ay*ss
        o=cv2.warpAffine(np.ascontiguousarray(im[ay:by,ax:bx]),M2,(W,H),flags=cv2.INTER_CUBIC if ss>1.2 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        if l is not L[0] and x0<-50 and y0<-50 and x1>W+50 and y1>H+50:fr=o;continue
        m=np.zeros((H,W),np.float32);a,b=max(0,int(x0)+2),max(0,int(y0)+2);c,d=min(W,int(x1)-2),min(H,int(y1)-2)
        m[b:d,a:c]=1
        if l is not L[0]:
            m=cv2.GaussianBlur(cv2.copyMakeBorder(m,60,60,60,60,cv2.BORDER_REPLICATE),(0,0),18)[60:-60,60:-60]
            q=np.zeros((H,W),np.float32);q[b:d,a:c]=1;m*=q
        fr=(fr*(1-m[...,None])+o*m[...,None]).astype(np.uint8) if l is not L[0] else np.where(m[...,None]>0,o,fr)
    return fr
def scr(r,cam):
    s,tx,ty=view(cam);return np.round((r*s+[tx,ty])*16).astype(np.int32)
def vis(rs,cam):
    s,tx,ty=view(cam);o=[]
    for r in rs:
        a=r.min(0)*s+[tx,ty];b=r.max(0)*s+[tx,ty]
        if b[0]>0 and b[1]>0 and a[0]<W and a[1]<H:
            p=scr(r,cam)
            if s<.6*K and len(p)>40:
                k=np.r_[True,np.abs(np.diff(p,axis=0)).sum(1)>6];p=p[k]
            o.append(p)
    return o
def blend(fr,m,col,a):
    m=(m.astype(np.float32)/255*a)[...,None];return (fr*(1-m)+np.array(col,np.float32)*m)
def mixc(fr,m,col,a):
    x,y,w,h=cv2.boundingRect(m)
    if w==0 or a<=0:return fr
    g=(m[y:y+h,x:x+w].astype(np.uint16)*int(a*256)//255).astype(np.uint16)[...,None];z=fr[y:y+h,x:x+w]
    fr=fr.copy() if not fr.flags.writeable else fr
    fr[y:y+h,x:x+w]=((z*(256-g)+np.array(col,np.uint16)*g)>>8).astype(np.uint8);return fr
def lines(fr,rs,cam,w,a,col=(255,255,255)):
    m=np.zeros((H,W),np.uint8);cv2.polylines(m,vis(rs,cam),True,255,int(round(w*K)),cv2.LINE_AA,4);return mixc(fr,m,col,a)
hexc=lambda h:(int(h[5:7],16),int(h[3:5],16),int(h[1:3],16))
# ---- texte
def font(p,s,b=None):
    f=ImageFont.truetype(p,s)
    if b:f.set_variation_by_axes([b])
    return f
def subimg(t):
    t=t.upper().replace('ß','SS');sz=int(82*K)
    while 1:
        f=font('assets/fonts/LuckiestGuy.ttf',sz);b=f.getbbox(t,stroke_width=int(9*K))
        if b[2]-b[0]<1000*K:break
        sz-=3
    im=Image.new('RGBA',(int(b[2]-b[0]+40*K),int(b[3]-b[1]+46*K)));d=ImageDraw.Draw(im);p=(20*K-b[0],18*K-b[1])
    d.text((p[0]+2*K,p[1]+6*K),t,font=f,fill=(0,0,0,255),stroke_width=int(9*K),stroke_fill=(0,0,0,255));d.text(p,t,font=f,fill='white',stroke_width=int(8*K),stroke_fill='black');return np.array(im)
def labimg(t):
    f=font('assets/fonts/Oswald.ttf',int(150*K),700);b=f.getbbox(t);e=int(30*K);im=Image.new('RGBA',(b[2]-b[0]+2*e,b[3]-b[1]+2*e));s=Image.new('RGBA',im.size)
    ImageDraw.Draw(s).text((e-b[0],e+6*K-b[1]),t,font=f,fill=(0,0,0,130));im=s.filter(ImageFilter.GaussianBlur(7*K));ImageDraw.Draw(im).text((e-b[0],e-b[1]),t,font=f,fill='white');return np.array(im)
def itemimg(k):
    im=Image.open(f'assets/food/{k}.png').convert('RGBA');pass
    f=min(430*K/im.width,370*K/im.height);im=im.resize((int(im.width*f),int(im.height*f)),Image.LANCZOS)
    p=int(30*K);c=Image.new('RGBA',(im.width+2*p,im.height+2*p));a=Image.new('L',c.size);a.paste(im.getchannel('A'),(p,p+int(8*K)));sh=Image.new('RGBA',c.size,(0,0,0,0));sh.putalpha(a.filter(ImageFilter.GaussianBlur(9*K)).point(lambda v:int(v*.5)));c=sh;c.alpha_composite(im,(p,p));return np.array(c)
PM={}
def paste(fr,im,cx,cy,sc=1,a=1):
    h,w=im.shape[:2];w2,h2=w*sc,h*sc
    if w2<3 or a<=0:return fr
    x0,y0=int(max(0,math.floor(cx-w2/2))),int(max(0,math.floor(cy-h2/2)));x1,y1=int(min(W,math.ceil(cx+w2/2)+1)),int(min(H,math.ceil(cy+h2/2)+1))
    if x1<=x0 or y1<=y0:return fr
    c=PM.setdefault(id(im),[])
    if not c:
        pm=im.astype(np.float32);pm[...,:3]*=pm[...,3:]/255;c.append(pm)
    lv=0;s2=sc
    while s2<.6 and lv<6 and min(c[lv].shape[:2])>8:
        if len(c)<=lv+1:c.append(cv2.pyrDown(c[lv]))
        lv+=1;s2*=2
    q=c[lv]
    M=np.float32([[w2/q.shape[1],0,cx-w2/2-x0],[0,h2/q.shape[0],cy-h2/2-y0]])
    o=cv2.warpAffine(q,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);al=o[...,3:]/255*a
    fr[y0:y1,x0:x1]=np.clip(fr[y0:y1,x0:x1]*(1-al)+o[...,2::-1]*a,0,255).astype(np.uint8);return fr
# ---- scénario caméra
def bb(rs):a=np.vstack(rs);return a.min(0),a.max(0)
GEO=lambda d:d.get('geo',d['land'])
DEb=bb(DE['Germany'] if WORLD else sum(DE.values(),[]));WIDE=((DEb[0][0]+DEb[1][0])/2,(DEb[0][1]+DEb[1][1])/2,W/((DEb[1][0]-DEb[0][0])*1.25))
OFF=[(-215,-150),(120,120),(290,-190),(-30,330)]   # zigzag des plats (px écran au plan serré)
PAN=[(-60,0),(20,0),(150,-20),(90,80)]
keys=[(0,WIDE),(.1,WIDE)];S=[]
for i,(s,d) in enumerate(zip(SC,st['scenes'])):
    main=max(DE[GEO(d)],key=lambda r:np.prod(r.max(0)-r.min(0)) if WORLD else len(r)) if WORLD or d['land'] in('Hamburg','Berlin','Bremen') else np.vstack(DE[GEO(d)])
    if d['land']=='Hamburg':main=main if True else main
    a,b=main.min(0),main.max(0);c=(a+b)/2;
    sc=max(W*1.1/(b[0]-a[0]),0);sc=min(sc,H*.62/(b[1]-a[1]));sc=max(sc,W*.8/(b[0]-a[0]))
    sc=min(sc,(.9 if WORLD else 4.2)*K)
    out=sc/2.18 if sc<2.2*K else sc/3.2
    ts=s['start'];tv=s['steps'][1][0];cw=(c[0],c[1],out)
    its=[x for x in s['steps'] if isinstance(x[2],int)]
    tin=max(ts+.45,tv-.1)
    t0=ts-.32 if i else .1;t1=ts+.25 if i else .45
    if i:keys.append((t0,keys[-1][1]))
    keys.append((t1,cw));keys.append((max(tin,t1+.12),cw))
    P=[(c[0]+PAN[k][0]*K/sc,c[1]+PAN[k][1]*K/sc,sc) for k in range(len(its))]
    zt=max(tin,t1+.12)+(.42 if i else .3);keys.append((zt,P[0]))
    for k in range(1,len(its)):
        q=its[k][0]-.1;q=max(q,keys[-1][0]+.05);keys.append((q,P[k-1]));keys.append((q+.2,P[k]))
    S.append(dict(c=c,sc=sc,fill=t1-.12,items=[(max(x[0],zt-.18) if k==0 else x[0]+.05,itemimg(d['items'][k][1]),(c[0]+OFF[k][0]*K/sc,c[1]+OFF[k][1]*K/sc)) for k,x in enumerate(its)],lab=labimg(d['land']),out=out,ti=zt,col=hexc(d['color']),rs=DE[GEO(d)],main=main))
BYE=OUT['start']-.45 if OUT else SC[-1]['end']+.25
keys+=[(BYE,keys[-1][1]),(BYE+.75,WIDE)];END=OUT['end'] if OUT else BYE;DUR=END+(.75 if OUT else .95)
for i in range(len(S)):S[i]['bye']=(SC[i+1]['start']-.32) if i+1<len(S) else BYE
subs=sorted((x[0],x[1],str(x[2])) for s in SC+([OUT] if OUT else []) for x in s['steps']);subs=[(a,subimg(b)) for a,b,_ in subs];subT=[a for a,_ in subs]
ez=lambda u:u*u*u*(u*(u*6-15)+10)
def camera(t):
    for (a,A),(b,B) in zip(keys,keys[1:]):
        if a<=t<b:
            u=ez((t-a)/(b-a));
            if A==B:return A
            s=math.exp(math.log(A[2])*(1-u)+math.log(B[2])*u)
            # déplacement lié au zoom (1/échelle) pour garder la cible stable
            v=u if abs(math.log(A[2]/B[2]))<.02 else (1/s-1/A[2])/(1/B[2]-1/A[2])
            v=v*.6+u*.4
            if WORLD:
                ds=math.hypot(A[0]-B[0],A[1]-B[1]);need=W*.9/max(ds,1)
                if need<min(A[2],B[2]):s=math.exp(math.log(s)+(math.log(need)-math.log(min(A[2],B[2])))*math.sin(math.pi*u)**2)
            return (A[0]+(B[0]-A[0])*v,A[1]+(B[1]-A[1])*v,s)
    return keys[-1][1]
QM=labimg('?');REST=[]
for n,rs in DE.items():
    if not WORLD and n not in [x['land'] for x in st['scenes']]:
        r=max(rs,key=lambda r:np.prod(r.max(0)-r.min(0)));p=cv2.moments(r.astype(np.float32).reshape(-1,1,2));o={'Brandenburg':(45*K,75*K),'Niedersachsen':(20*K,45*K)}.get(n,(0,0));REST.append(((p['m10']/p['m00']+o[0]/WIDE[2],p['m01']/p['m00']+o[1]/WIDE[2]),.8 if n not in('Bremen','Saarland') else .45))
DEall=[] if WORLD else sum(DE.values(),[]);GER=[r for n,rs in world if n=='Germany' and not WORLD for r in rs];OTH=[r for n,rs in world if WORLD or n!='Germany' for r in rs]
NOSUB=False
def frame(t):
    cam=camera(t);fr=base(cam);s,tx,ty=view(cam)
    fr=lines(fr,OTH,cam,2,.6 if WORLD else .35);fr=lines(fr,DEall,cam,2,.6)
    endfade=1-min(1,max(0,(t-END-.25)/.4))
    for i,x in enumerate(S):
        if t<x['fill']:continue
        u=min(1,(t-x['fill'])/.2);m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,vis(x['rs'],cam),255,cv2.LINE_AA,4)
        if u<1:
            q=np.zeros((H,W),np.uint8);cx,cy=x['c'][0]*s+tx,x['c'][1]*s+ty;d=np.linalg.norm((x['main'].max(0)-x['main'].min(0)))*s/2
            cv2.circle(q,(int(cx*16),int(cy*16)),int((d*u+1)*16),255,-1,cv2.LINE_AA,4);m=cv2.bitwise_and(m,q)
        by=ez(min(1,max(0,(t-x['bye']-.2)/.4)));al=(.96-.4*by)*endfade
        fr=mixc(fr,m,x['col'],al)
        fr=lines(fr,x['rs'],cam,3,min(1,u)*(.95-.4*by)*endfade)
    fr=lines(fr,GER,cam,4,.95)
    for i,x in enumerate(S):
        g=s/x['sc'];by=min(1,max(0,(t-x['bye']-.15)/.45))
        if t>x['fill'] and t<x['ti']+.2:
            a=min(1,(t-x['fill']-.05)/.15)*(1-min(1,max(0,(t-x['ti']+.15)/.25)));w=x['lab'].shape[1]
            z=min(.95*W/w*.75,.62)*s/x['out'];z=min(z,1.3)
            fr=paste(fr,x['lab'],x['c'][0]*s+tx,x['c'][1]*s+ty,z,max(0,a))
        if by<1:
            for (ti,im,p) in x['items']:
                if t>=ti:
                    u=t-ti;z=.45+.7*ez(min(1,u/.13)) if u<.13 else 1.15-.15*ez(min(1,(u-.13)/.12))
                    fr=paste(fr,im,p[0]*s+tx,p[1]*s+ty,z*g,min(1,u/.07)*(1-by))
    if OUT:   # « ? » sur chaque Land pas encore cité
        for j,(p,r) in enumerate(REST):
            u=t-(BYE+.75+j*.07)
            if u>0:fr=paste(fr,QM,p[0]*s+tx,p[1]*s+ty,r*(.45+.7*ez(min(1,u/.13)) if u<.13 else 1.15-.15*ez(min(1,(u-.13)/.12))+.06*max(0,math.sin(u*5))),min(1,u/.07)*endfade)
    k=bisect.bisect(subT,t)-1
    if 0<=k and t<END+(.15 if OUT else .5) and not NOSUB:
        u=t-subT[k];z=.75+.25*ez(min(1,u/.1));fr=paste(fr,subs[k][1],W/2,1345*K,z)
    return fr
if '--still' in sys.argv:
    T=[float(x) for x in sys.argv[sys.argv.index('--still')+1].split(',')]
    o=[cv2.resize(frame(t),(270,480),interpolation=cv2.INTER_AREA) for t in T]
    while len(o)%7:o.append(np.zeros_like(o[0]))
    cv2.imwrite(sys.argv[3],np.vstack([np.hstack(o[i:i+7]) for i in range(0,len(o),7)]));print('DUR',DUR);sys.exit()
COVT=min(S[0]['bye']-.08,S[0]['items'][-1][0]+.45)
def cover():
    global NOSUB
    NOSUB=True
    try:return frame(COVT)
    finally:NOSUB=False
if '--cover' in sys.argv:cv2.imwrite(sys.argv[sys.argv.index('--cover')+1],cover());print('COVER',COVT);sys.exit()
ev=[]
for i,x in enumerate(S):
    ev+=[(max(0,x['fill']-.02),'fill'),(x['ti']-.45,'in')]+[(y[0],'pop') for y in x['items']];ev+=[(x['bye']-.02,'out')]
    ev+=[(y[0]-.2,'pan') for y in x['items'][1:]]
ev.append((.05,'in'))
if OUT:ev+=[(BYE+.75+j*.07,'pop') for j in range(len(REST))][::2]+[(OUT['steps'][1][0],'ding'),(OUT['steps'][2][0],'ding')]
json.dump(dict(dur=DUR,ev=sorted(ev)),open(f'out/tts/{name}_events.json','w'))
if '--events' in sys.argv:print('DUR',DUR);sys.exit()
n=int(DUR*FPS);NW=int(os.environ.get('NW','5'))
if '--part' in sys.argv:
    w=int(sys.argv[-1]);A,B=n*w//NW,n*(w+1)//NW
    os.makedirs('out/parts',exist_ok=True);p=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',*(['-c:v','hevc_videotoolbox','-b:v','45M','-tag:v','hvc1'] if MAC and K>1 else ['-c:v','libx264','-preset','fast','-crf','17','-maxrate','60M','-bufsize','120M']),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'out/parts/{name}_{w}.mp4'],stdin=subprocess.PIPE)
    for i in range(A,B):
        p.stdin.write((cover() if i<2 else frame(i/FPS)).tobytes())   # 2 premières images = cover TikTok/Insta
        if (i-A)%50==0:print(w,i-A,B-A,flush=True)
    p.stdin.close();p.wait();sys.exit(p.returncode)
os.makedirs('out/parts',exist_ok=True)
if '--concat' not in sys.argv:
    subprocess.run([sys.executable,'scripts/mix.py',name],check=True)
    ps=[subprocess.Popen([sys.executable]+sys.argv+['--part',str(w)]) for w in range(NW)];assert all(q.wait()==0 for q in ps)
open(f'out/parts/{name}.txt','w').write(''.join(f"file '{name}_{w}.mp4'\n" for w in range(NW)))
subprocess.run([FF,'-v','error','-y','-f','concat','-safe','0','-i',f'out/parts/{name}.txt','-i',f'out/tts/{name}_mix.wav','-map','0:v','-map','1:a','-c:v','copy']+(['-tag:v','hvc1'] if MAC else [])+['-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',sys.argv[3]],check=True)
