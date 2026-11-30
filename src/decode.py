import json
def dec(s):
    v=[int(x) for x in s.split(',')]
    pts=[];y=x=0
    for i in range(0,len(v),2):
        if i==0: y,x=v[0],v[1]
        else: y+=v[i];x+=v[i+1]
        pts.append((y,x))
    return pts
def load_ways():
    out=[]
    for rec in open('data/osm_raw.txt',encoding='utf-8').read().strip().split(';'):
        c,n,o,d=rec.split('|')
        out.append(dict(c=c,n=n,o=o=='1',p=dec(d)))
    return out
def load_named():
    out=[]
    for rec in open('data/osm_named.txt',encoding='utf-8').read().strip().split(';'):
        k,n,t,d=rec.split('|')
        out.append(dict(k=k,n=n,t=t,p=dec(d)))
    return out
