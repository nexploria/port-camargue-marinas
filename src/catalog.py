import json, math, re, unicodedata
import numpy as np
from collections import defaultdict
from decode import *
W=load_ways(); N=load_named(); coef=np.load('data/affine.npy')
def plan(px,py):
    y,x=np.array([px,py,1.0])@coef; return [int(round(y)),int(round(x))]
def dist(a,b): return math.hypot((a[0]-b[0])*1.11,(a[1]-b[1])*0.806)  # metres
items=[]
def add(name,cat,pos,src,alias=(),poly=None,note=''):
    items.append(dict(n=name,c=cat,p=pos,s=src,a=list(alias),g=poly,note=note))

# ---- OSM named features grouped ----
G=defaultdict(list)
for n in N: G[n['n']].append(n)
rename={'Marines de L\'Espiguette':'L\'Espiguette','MARINE DE ESPIGUETTE':None,'Marinas Loreleï':'Lorelei','Dauphin':'Le Dauphin','Le Grand Pavois, Bâtiment D':None,
 'Les Marinas d\'Ulysse':'Ulysse I','Les Marinas d\'Ulysse II':'Ulysse II','Les Marinas du Levant':'Le Levant','Marinas d\'Hélios':'Hélios',
 'Les Rivages d\'Ulysse':'Citadines Rivages d\'Ulysse','Les Hameaux de Camargue':'Le Hameau de Camargue','Les Nautiles':'Port Nautile',
 'Les Marines de la Plage 1':'Les Marinas de la Plage I','Les Camarguaises Sud':'Les Camarguaises','Mur':None,'Port-Camargue':None,'Oui conciergerie':None,
 'Boules Camargue 2000':None,'Terrain de Pétanque':None,'Mini golf du Quai':'Mini-golf du Quai','Raquette Club Port Camargue':'Tennis – Raquette Club','Club House du RC Port Camargue':None,
 'Arpège':'Arpèges','Arpège I':'Arpèges I','Arpège II':'Arpèges II','Mehdorn':None,'Villa':None,'Park Transmed':'Transmed','Bloc Sanitaire Plaisance':None,
 'Espace Ludique Jean Lasserre':'Aire de jeux Jean Lasserre','Espace Ludique Le Trident':'Aire de jeux Le Trident','Résidence Le Catamaran':'Le Catamaran',
 'Port Camargue École de Mer':'École de voile / UCPA','Thalassothérapie & Spa Thalazur':'Thalasso Thalazur','Oustau Camarguen':'Hôtel Oustau Camarguen','Le Spinaker':'Hôtel Le Spinaker',
 'Cale de Mise à l\'Eau':'Cale de mise à l\'eau','Centre Commercial Camargue 2000':'Centre commercial Camargue 2000','Centre Commercial Plage Sud':'Centre commercial Plage Sud',
 'Centre Commercial Le Trident':'Centre commercial Le Trident','Centre Commercial La Curieuse':'Centre commercial La Curieuse','Carrefour 2000':'Supermarché Carrefour 2000'}
aliases={'Ulysse I':['Les Marinas d\'Ulysse','Marina Ulysse'],'Ulysse II':['Les Marinas d\'Ulysse II'],'Le Levant':['Les Marinas du Levant','Les Marines du Levant'],
 'Hélios':['Marinas d\'Hélios','Helios'],'L\'Espiguette':['Marines de l\'Espiguette','Marina Espiguette'],'Lorelei':['Marinas Loreleï','Loreleï'],
 'Port Nautile':['Les Nautiles','Nautile'],'Les Marinas de la Plage I':['Les Marines de la Plage'],'Les Marinas de la Plage II':['Les Marines de la Plage II'],
 'Le Hameau de Camargue':['Les Hameaux de Camargue'],'Citadines Rivages d\'Ulysse':['Les Rivages d\'Ulysse','Citadines'],'Les Naïades':['Naiades','Naïade','Marina les Naïades'],
 'Arpèges':['Arpège'],'Arpèges I':['Arpège I'],'Arpèges II':['Arpège II'],'Le Catamaran':['Résidence Le Catamaran','Catamaran'],
 'École de voile / UCPA':['UCPA','École de Mer','École de voile'],'Capitainerie':['Bureau du port','Port office','Accueil plaisance'],
 'Les Camarguaises':['Les Camarguaises Sud','Camarguaises Sud'],'Le Dauphin':['Dauphin'],'Le Saint-Louis':['Le St Louis','St Louis'],'La Santa Maria':['Santa Maria'],
 'Hôtel Le Spinaker':['Spinaker','Spinnaker'],'Le Grand Galion':['Grand Galion']}
svc={'Capitainerie','Yacht Club','École de voile / UCPA','Cale de mise à l\'eau','Transmed','Thalasso Thalazur','Mini-golf du Quai','Tennis – Raquette Club','Aire de jeux Jean Lasserre','Aire de jeux Le Trident'}
for name,lst in G.items():
    nn=rename.get(name,name)
    if nn is None: continue
    pts=[p for e in lst for p in e['p']]
    c=[int(round(sum(y for y,x in pts)/len(pts))),int(round(sum(x for y,x in pts)/len(pts)))]
    polys=[e['p'] for e in lst if len(e['p'])>=3]
    t=lst[0]['t']; k=lst[0]['k']
    if nn.startswith('Centre commercial') or nn.startswith('Supermarché'): cat='commerce'
    elif nn.startswith('Hôtel'): cat='hotel'
    elif nn in svc: cat='service'
    elif t in ('park','sports_centre','miniature_golf','spa'): cat='service'
    else: cat='marina'
    add(nn,cat,c,'osm',aliases.get(nn,[]),polys)
# merge Port Nautile alias check & Le Levant duplicates (Les Marines du Levant separate small bldg)
# ---- sanitaires ----
for i,e in enumerate([n for n in N if n['n']=='Bloc Sanitaire Plaisance']):
    pts=e['p']; c=[round(sum(y for y,x in pts)/len(pts)),round(sum(x for y,x in pts)/len(pts))]
    add('Sanitaires plaisanciers','service',c,'osm',['Douches','WC','Toilettes','Sanitaires'],None,'Douches / WC réservés aux plaisanciers')
# ---- points from the official plan (position approximative) ----
P=[('La Marine','marina',(1272,370),[]),("L'Eurydice",'marina',(1522,500),['Eurydice']),('Forum','marina',(1730,383),['Le Forum']),
 ('Triangle du Soleil','marina',(1840,640),[]),('Jason','marina',(1240,767),[]),('Cap Nord','marina',(1625,750),[]),
 ('Ulysse III','marina',(1745,925),[]),('Ulysse V','marina',(1705,1088),[]),('Les Goélands','marina',(1745,1035),['Goelands']),
 ('Les Marinas du Cap','marina',(1790,1100),['Marinas du Cap']),('Marinas Sud','marina',(1690,1210),['Les Marinas Sud']),
 ('Marinas Beach','marina',(1525,1225),[]),('Maeva','marina',(1450,1230),['Maéva']),('Le Foudroyant','marina',(1880,1040),[]),
 ('Hôtel Mercure','hotel',(1110,668),['Mercure']),('Brigade nautique','service',(1170,578),['Gendarmerie maritime']),
 ("Quai d'accueil",'service',(1212,522),['Accueil','Quai accueil','Ponton d\'accueil']),
 ('Carburants – Quai Bonne Espérance','service',(1517,632),['Carburant','Station carburant','Gasoil','Essence','Fuel','Quai Bonne Espérance']),
 ('Quai avitaillement','service',(1610,625),['Avitaillement']),('Club House','service',(1302,483),[]),
 ('Parc à bateaux','service',(1195,398),['Parking bateaux','Stockage bateaux']),('Office du Tourisme','service',(2025,295),['Tourisme']),
 ('Zone technique n°1','service',(1995,835),['Zone technique 1','Chantier']),('Zone technique n°2','service',(2050,712),['Zone technique 2']),
 ('Zone technique n°3','service',(1975,760),['Zone technique 3']),('Navette portuaire (Quai Escale)','service',(1268,522),['Navette','Bateau navette']),
 ('Pompe de vidange','service',(1490,600),['Vidange','Eaux noires']),
 ('Poste de secours Plage Nord','service',(1845,208),['Secours','Plage Nord']),('Poste de secours Plage Sud','service',(1062,806),['Plage Sud']),
 ('Darse 1','quai',(1980,898),[]),('Darse 2','quai',(2100,645),[]),("Quai d'honneur",'quai',(1915,455),['Quai d\'Honneur']),
 ('Quai Escale','quai',(1312,505),[]),('Quai Bougainville','quai',(1410,540),[]),('Quai Lapérouse','quai',(1690,540),['Quai Laperouse']),
 ('Quai Ulysse','quai',(1240,590),[]),('Quai Croisière','quai',(1475,1118),[]),('Quai aux Fleurs','quai',(1560,1113),[]),
 ('Quai La Frégate','quai',(1390,1095),[]),('Quai Les Caravelles','quai',(1310,1045),[]),('Plage Nord','quai',(1700,260),[]),('Plage Sud','quai',(1060,900),[]),
 ('Chenal Sud','quai',(1000,1255),[]),('Bus – arrêt Route des Marines','service',(1987,1003),['Bus','Arrêt de bus']),('Bus – arrêt Rond-point 2000','service',(2165,403),['Bus'])]
have={i['n'] for i in items}
for n,c,px,al in P:
    if n in have: continue
    add(n,c,plan(*px),'plan',al,None,'Position approximative d\'après le plan officiel')
# ---- pontoons ----
pon=defaultdict(list)
for w in W:
    if w['c']=='p' and w['n'] and len(w['n'])<=2: pon[w['n']].append(w['p'])
basin={**{k:'Avant-port (Capitainerie)' for k in 'ABXYZ'},**{k:'Bassin du Quai Escale' for k in '012345'},**{k:'Darse 2 – Môle / Quai d\'honneur' for k in 'DEFGHIJKLMNOPQRSTUVW'}}
pontoons=[]
for k,segs in sorted(pon.items()):
    main=max(segs,key=lambda s:sum(dist(s[i],s[i+1]) for i in range(len(s)-1)))
    L=sum(dist(main[i],main[i+1]) for i in range(len(main)-1))
    lines=[s for s in segs]
    mid=main[len(main)//2] if len(main)>2 else [(main[0][0]+main[-1][0])//2,(main[0][1]+main[-1][1])//2]
    pontoons.append(dict(n=k,b=basin.get(k,''),l=lines,len=round(L),m=list(mid)))
# IC pontoons (unnamed piers near L'Isle Catherine) -> label from plan
ic_plan={'IC I':(1768,1165),'IC II':(1742,1212),'IC III':(1713,1150),'IC IV':(1745,1135)}
ic_seg=[w['p'] for w in W if w['c']=='p' and not w['n'] and 1030<w['p'][0][0]<1120 and 3430<w['p'][0][1]<3540]
used=set()
for k,px in ic_plan.items():
    q=plan(*px); best=min((i for i in range(len(ic_seg)) if i not in used),key=lambda i:min(dist(q,p) for p in ic_seg[i]),default=None)
    if best is None: continue
    used.add(best); s=ic_seg[best]
    pontoons.append(dict(n=k,b='Bassin Isle Catherine (Marinas Sud)',l=[s],len=round(sum(dist(s[i],s[i+1]) for i in range(len(s)-1))),m=list(s[len(s)//2]),approx=1))
print('IC matched',len(used),'of',len(ic_seg))
# Ponton de l'Espiguette (33 catamarans, ~300 m, inauguré en 2023) : ponton flottant le long de la digue nord
# du Chenal Sud, tracé dans OSM comme simple cheminement piéton (pointillé). Vérifié sur vue satellite.
esp=[w['p'] for w in W if w['c']=='6' and set(map(tuple,w['p']))=={(1057,2041),(1044,1674)}]
if esp:
    s=esp[0]
    pontoons.append(dict(n='Espiguette',full="Ponton de l'Espiguette",b='Chenal Sud · multicoques (catamarans de 12 à 19 m)',l=[s],len=round(sum(dist(s[i],s[i+1]) for i in range(len(s)-1))),m=[round((s[0][0]+s[-1][0])/2),round((s[0][1]+s[-1][1])/2)],alias=['espiguette','catamaran','catamarans','multicoque','multicoques']))
print('Espiguette', 'ok' if esp else 'NOT FOUND')
# ---- nearest road (access) ----
roads=[w for w in W if w['c'] in '2345' and w['n'] and not w['n'].startswith('Rond')]
def segd(p,a,b):
    ax,ay=a[1]*.806,a[0]*1.11; bx,by=b[1]*.806,b[0]*1.11; px,py=p[1]*.806,p[0]*1.11
    dx,dy=bx-ax,by-ay; t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/((dx*dx+dy*dy) or 1)))
    return math.hypot(ax+t*dx-px,ay+t*dy-py)
for it in items:
    best=(1e9,None)
    for r in roads:
        for i in range(len(r['p'])-1):
            d=segd(it['p'],r['p'][i],r['p'][i+1])
            if d<best[0]: best=(d,r['n'])
    it['r']=best[1] if best[0]<140 else ''
    near=sorted(((dist(it['p'],pt['m']),pt['n']) for pt in pontoons),key=lambda x:x[0])
    it['pn']=[n for d,n in near if d<220][:4]
rn=[p for w in W if w['c'] in '23456' for p in w['p']]
for pt in pontoons:
    s0=max(pt['l'],key=len); ends=[s0[0],s0[-1]]
    root=min(ends,key=lambda e:min(dist(e,q) for q in rn)); pt['root']=list(root)
    tip=ends[1] if root is ends[0] else ends[0]; pt['tip']=list(tip)
    best=(1e9,'')
    for r in roads:
        for i in range(len(r['p'])-1):
            d=segd(root,r['p'][i],r['p'][i+1])
            if d<best[0]: best=(d,r['n'])
    pt['r']=best[1] if best[0]<120 else ''
# Espiguette : la passerelle d'accès est à l'extrémité est (vue satellite)
for pt in pontoons:
    if pt['n']=='Espiguette':
        seg=pt['l'][0]; e,o=(seg[0],seg[-1]) if seg[0][1]>seg[-1][1] else (seg[-1],seg[0]); pt['root']=list(e); pt['tip']=list(o)
        pt['pass']=1; pt['r']="À pied pour tous · en voiture : titulaires d'un pass uniquement, le matin jusqu'à 12 h"
# ---- map layers ----
land=json.load(open('data/land.json'))
rd=json.load(open('data/roads_fixed.json'))
# Voie du Chenal Sud (quai nord) : voitures avec pass uniquement (matin jusqu'à 12 h), piétons pour tous
for r in rd:
    if r[3] and tuple(r[3][0])==(1093,2890) and tuple(r[3][-1])==(1046,2063): r[1]='Voie du Chenal Sud'; r.append('pass')
rd.append(['6','Voie du Chenal Sud',0,[[1092,2899],[1093,2890]],'pass'])
rd.append(['6','Voie du Chenal Sud',0,[[1046,2063],[1057,2041]],'pass'])
assert sum(1 for r in rd if len(r)>4)==3
water=[w['p'] for w in W if w['c']=='w']
piers_other=[w['p'] for w in W if w['c']=='p' and not (w['n'] and len(w['n'])<=2)]
for it in items:
    if it['g'] is None: del it['g']
import os
berths=json.load(open('data/berths.json')) if os.path.exists('data/berths.json') else {}
data=dict(berths=berths,items=items,pontoons=pontoons,land=land,roads=rd,water=water,piers=piers_other)
s=json.dumps(data,ensure_ascii=False,separators=(',',':'))
open('data/data.json','w').write(s)
print(len(items),'items',len(pontoons),'pontoons',len(s),'bytes')
from collections import Counter; print(Counter(i['c'] for i in items))
