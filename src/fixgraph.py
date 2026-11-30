import math, json
from decode import *
from shapely.geometry import Polygon, LineString, MultiPolygon
from shapely.ops import unary_union
W=load_ways()
land=json.load(open('data/land.json'))
LP=unary_union([Polygon([(x,y) for y,x in r[0]],[[(x,y) for y,x in h] for h in r[1:]]) for r in land]).buffer(4)
R=[dict(c=w['c'],n=w['n'],o=w['o'],p=[tuple(q) for q in w['p']]) for w in W if w['c'] in '123456']
def m(a,b): return math.hypot((a[0]-b[0])*1.11,(a[1]-b[1])*.806)
def build():
    idx={};adj={}
    for w in R:
        for a,b in zip(w['p'],w['p'][1:]):
            adj.setdefault(a,set()).add(b);adj.setdefault(b,set()).add(a)
    comp={};c=0
    for s in adj:
        if s in comp: continue
        st=[s];comp[s]=c
        while st:
            u=st.pop()
            for v in adj[u]:
                if v not in comp: comp[v]=c;st.append(v)
        c+=1
    return adj,comp
added=0
for it in range(6):
    adj,comp=build()
    dead=[n for n in adj if len(adj[n])==1]
    cand=[]
    for d in dead:
        best=None
        for wi,w in enumerate(R):
            for k in range(len(w['p'])-1):
                a,b=w['p'][k],w['p'][k+1]
                if comp.get(a)==comp[d]: continue
                ax,ay=a[1]*.806,a[0]*1.11;bx,by=b[1]*.806,b[0]*1.11;px,py=d[1]*.806,d[0]*1.11
                dx,dy=bx-ax,by-ay;L2=dx*dx+dy*dy or 1;t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L2))
                dist=math.hypot(ax+t*dx-px,ay+t*dy-py)
                if best is None or dist<best[0]: best=(dist,wi,k,t)
        if best and best[0]<=60: cand.append((best[0],d,best))
    cand.sort()
    done=set();n0=added
    for dist,d,(dd,wi,k,t) in cand:
        if comp[d] in done: continue
        w=R[wi];a,b=w['p'][k],w['p'][k+1]
        if t<0.02: q=a
        elif t>0.98: q=b
        else:
            q=(round(a[0]+t*(b[0]-a[0])),round(a[1]+t*(b[1]-a[1])))
        if not LineString([(d[1],d[0]),(q[1],q[0])]).within(LP): continue
        if q not in (a,b): w['p'].insert(k+1,q)
        dw=[x for x in R if d in (x['p'][0],x['p'][-1])][0]
        car=dw['c'] in '1234' and w['c'] in '1234'
        R.append(dict(c='4' if car else '6',n='',o=False,p=[d,q]))
        done.add(comp[d]);added+=1
    adj,comp=build()
    sizes={}
    for n,c in comp.items(): sizes[c]=sizes.get(c,0)+1
    print('iter',it,'added',added-n0,'components',len(sizes),'largest',max(sizes.values()),'of',len(comp))
    if added==n0: break
json.dump([[w['c'],w['n'],1 if w['o'] else 0,[list(p) for p in w['p']]] for w in R],open('data/roads_fixed.json','w'))
