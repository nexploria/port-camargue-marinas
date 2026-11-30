import json, math
from decode import *
from shapely.geometry import LineString, Polygon, box, Point, MultiPolygon
from shapely.ops import split, linemerge, unary_union
W=load_ways(); N=load_named()
# coastline chain
segs=[w['p'] for w in W if w['c']=='c' and w['p'][0]!=w['p'][-1]]
line=linemerge([LineString([(x,y) for y,x in s]) for s in segs])
print('merged', line.geom_type)
Y0,Y1,X0,X1=700,2900,1500,5400
bb=box(X0,Y0,X1,Y1)
parts=split(bb,line)
# land test points: building centroids
bpts=[Point(sum(x for y,x in n['p'])/len(n['p']),sum(y for y,x in n['p'])/len(n['p'])) for n in N if n['k']=='b']
land=[]
for g in parts.geoms:
    k=sum(1 for p in bpts if g.contains(p))
    print('face area',int(g.area),'bldg',k)
    if k>0: land.append(g)
# island ring
isl=[w['p'] for w in W if w['c']=='c' and w['p'][0]==w['p'][-1]]
for s in isl: land.append(Polygon([(x,y) for y,x in s]))
L=unary_union(land).simplify(1.5)
polys=list(L.geoms) if L.geom_type=='MultiPolygon' else [L]
def ring(r): return [[int(round(y)),int(round(x))] for x,y in r.coords][:-1]
landrings=[]
for p in polys:
    landrings.append([ring(p.exterior)]+[ring(i) for i in p.interiors])
print('land polys',len(landrings),[len(r[0]) for r in landrings])
json.dump(landrings,open('data/land.json','w'))
