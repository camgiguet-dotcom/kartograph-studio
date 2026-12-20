"""validate.py stories/queue/x.json ... : vérifie tout avant l'envoi"""
import json,sys,os
DE={f['properties']['name'] for f in json.load(open('assets/geo/de.json'))['features']};W={f['properties']['ADMIN'] for f in json.load(open('assets/geo/world.json'))['features']}
cred={c[0] for c in json.load(open('assets/food/CREDITS.json'))};bad=0
for p in sys.argv[1:]:
    e=[];d=json.load(open(p));S=d['scenes'];world=d.get('mode')=='world';N=sum(len(s['items']) for s in S)
    for k in('title','caption','outro','voice','rate','min'):
        if k not in d:e.append('manque '+k)
    if d.get('voice')!='de-DE-ConradNeural' or d.get('rate')!='+6%' or d.get('min')!=61.5:e.append('voice/rate/min doivent être ceux du modèle')
    if d.get('caption','').count('#')!=5:e.append('caption : exactement 5 hashtags')
    if not 40<=N<=50:e.append(f'{N} éléments, il en faut 40 à 50')
    if world and S[-1].get('geo')!='Germany':e.append('monde : Deutschland en DERNIER')
    import re as _r
    if _r.search(r'schlösser|burgen|wahrzeichen|monumente|naturorte|tiere jedes',d.get('title','').lower()):e.append('sujet interdit (voir GUIDE)')
    # OUBLI VOLONTAIRE (règle Camille 2026-12-07) : sur le 2e ou 3e lieu, il manque un élément évident
    o=d.get('oubli') or {}
    if not o.get('lieu') or not o.get('manque'):e.append('manque "oubli": {"lieu":..., "manque":...} (oubli volontaire sur le 2e ou 3e lieu)')
    else:
        pos=[i for i,s in enumerate(S) if o['lieu'] in (s['land'],s.get('geo'))]
        if not pos or pos[0] not in (1,2):e.append('oubli : le lieu doit être le 2e ou le 3e de la vidéo')
        elif any(o['manque'].lower() in t.lower() for t,k in S[pos[0]]['items']):e.append('oubli : "'+o['manque']+'" ne doit PAS être dans la liste de '+o['lieu'])
    # jamais deux fois la MÊME vidéo (même mot-sujet) ; un thème déjà fait peut revenir sous un autre angle
    # mot-sujet + échelle (Land/Bundesland) + « Teil N » : une suite « Teil 2 » d'un sujet qui a cartonné est permise (stats 2026-12-15)
    def sujet(t):
        t=t.lower();m=_r.search(r'teil (\w+)',t);w=t.split(' jedes')[0].split()[-1] if ' jedes' in t else t
        return (w,'bundesland' in t,m.group(1) if m else '1')
    if not p.startswith('stories/done'):
        for q in os.listdir('stories/done'):
            try:dt=json.load(open('stories/done/'+q))['title']
            except Exception:continue
            if sujet(dt)==sujet(d.get('title','')):e.append('même vidéo déjà faite : '+dt+' (garde le thème mais change d angle)')
    # ANTI-RÉPÉTITION (Camille 2026-12-20) : « Biere und Spirituosen » reprenait 81 % de « Getränke », NRW en premier presque chaque fois, 1er lieu toujours jaune
    if not p.startswith('stories/done'):
        THEMES=[('foot','fußball|vereine|stadien|trainer|torhüter'),('boisson','bier|getränk|spirituosen|wein'),('sucre','dessert|nachspeis|süß|backwaren|kuchen|eis |schokolade|plätzchen|brot'),('plat','essen|spezialit|gericht|streetfood|saucen|käse|würste|wurst|snacks'),('sport','sportler|tennis|basketball|rennfahrer|olympia'),('musique','sänger|rapper|bands|lieder|musiker'),('ecran','serien|filme|videospiele|zeichentrick|anime|superhelden|comics|disney|bösewicht'),('marques','marken|apps|autos|unternehmen|produkte'),('personnes','persönlich|stars|promis|schauspieler|kommissare|youtuber|streamer|tiktok|komiker|erfinder|models|realit'),('tiere','rassen|hunde|katzen|pferde'),('mythen','fabelwesen|götter|krieger|grusel|legenden|spezialeinheiten'),('fetes','feste|weihnachtsm|bräuche'),('langue','wörter|dialekt|schimpf|sprüche|vornamen|nachnamen')]
        def theme(t):return next((n for n,r in THEMES if _r.search(r,t.lower())),t.lower())
        me=os.path.basename(p);H={}
        for dd in('stories/done','stories/queue'):
            for q in os.listdir(dd):
                if q.endswith('.json') and q[:1]=='2' and q<me:
                    try:H[q]=json.load(open(dd+'/'+q))
                    except Exception:pass
        H=[H[q] for q in sorted(H,reverse=True)]
        T=theme(d.get('title',''));rec=[theme(h['title']) for h in H[:5]]
        if T in rec:e.append(f'thème « {T} » déjà vu dans les 5 dernières vidéos {rec} : prends un autre thème')
        mine={t.lower() for s_ in S for t,k in s_['items']}
        for h in H:
            o_={t.lower() for s_ in h['scenes'] for t,k in s_['items']};r=len(mine&o_)/max(1,len(mine))
            if r>.2:e.append(f"{r:.0%} des éléments sont déjà dans « {h['title']} » (20 % maximum) : change de sujet ou d éléments");break
        same=[h for h in H if (h.get('mode')=='world')==world][:2 if world else 4]
        if S[0]['land'] in [h['scenes'][0]['land'] for h in same]:e.append(f"1er lieu {S[0]['land']} : déjà en ouverture des dernières vidéos du même type {[h['scenes'][0]['land'] for h in same]}, ouvre sur un autre lieu très connu pour ce sujet")
        if S[0]['color'] in [h['scenes'][0]['color'] for h in H[:3]]:e.append('couleur du 1er lieu déjà utilisée par les 3 dernières vidéos : change (c est la couverture)')
        n=_r.search(r'teil (\d+)',d.get('title','').lower())
        if n and int(n.group(1))>2:e.append('jamais de Teil 3 ou plus')
        if n and any('teil' in h['title'].lower() for h in H[:21]):e.append('une seule « Teil 2 » par semaine')
    if not world and S[0]['land']=='Bayern':e.append('Bayern jamais en premier')
    L=[]
    for i,s in enumerate(S):
        g=s.get('geo',s['land'])
        if g not in(W if world else DE):e.append('lieu inconnu '+g)
        if g in L:e.append('doublon '+g)
        L.append(g)
        if not 2<=len(s['items'])<=4:e.append(f"{s['land']} : 2 à 4 éléments")
        if i and s['color']==S[i-1]['color']:e.append('même couleur que la précédente : '+s['land'])
        if s['land']=='Bayern' and s.get('say')!='Bayern,':e.append('Bayern : "say":"Bayern,"')
        for t,k in s['items']:
            if not os.path.exists(f'assets/food/{k}.png'):e.append('photo absente '+k)
            elif k not in cred:e.append('crédit absent '+k)
            if any(c in t for c in ',.!?"0123456789&'):e.append('texte : pas de ponctuation ni chiffre : '+t)
            if len(t)>30:e.append('texte trop long : '+t)
    print(p,'OK' if not e else 'ERR '+' | '.join(e));bad|=bool(e)
sys.exit(bad)
