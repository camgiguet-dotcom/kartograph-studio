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
    # flops mesurés le 2026-12-15 (~200 vues Instagram) : ne plus les refaire
    if _r.search(r'käse|backwaren|streetfood|saucen|weihnachtsessen|tennis|torhüter|sänger|promis jedes',d.get('title','').lower()):e.append('sujet flop (stats 2026-12-15, voir GUIDE)')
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
