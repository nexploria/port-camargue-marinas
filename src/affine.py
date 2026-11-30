import numpy as np
from decode import *
N=load_named()
from collections import defaultdict
G=defaultdict(list)
for n in N: G[n['n']].extend(n['p'])
cen={k:(sum(y for y,x in v)/len(v),sum(x for y,x in v)/len(v)) for k,v in G.items()}
ctrl=[('Les Naïades',(1452,1048)),('Les Baronnets',(1418,1020)),('Moussaillon',(1450,990)),('Les Régates',(1368,953)),('Nirvana',(1287,918)),('Les Amarres',(1318,868)),('Le Mérou',(1415,836)),('Libeccio',(1487,826)),('Le Grand Large',(1180,1090)),('La Lagune',(1199,1168)),('La Frégate',(1325,1133)),('Les Caravelles',(1285,1073)),('La Santa Maria',(1655,1162)),("L'Isle Catherine",(1808,1184)),('Sémaphore',(1897,893)),('Le Chabian',(1156,752)),('Le Surcouf',(1500,529)),('Le Cabestan',(1584,556)),('Le Grand Galion',(1855,392)),('Le Flamant',(1810,292)),('Les Voiles I',(1925,997)),('Les Launes',(1838,1040)),('Del Sol I',(1655,800)),('Capitainerie',(1215,487)),('Le Poséidon',(1950,917)),('Les Jardins du Port',(1950,396)),('Le Beaupré',(1344,339)),('Port Lairan',(1580,1040)),('Port Ulysse',(1565,980))]
A=np.array([[px,py,1] for _,(px,py) in ctrl],float)
Y=np.array([cen[n] for n,_ in ctrl])
coef,res,_,_=np.linalg.lstsq(A,Y,rcond=None)
pred=A@coef
err=np.hypot((pred[:,0]-Y[:,0])*1.11,(pred[:,1]-Y[:,1])*0.806)
for (n,_),e in zip(ctrl,err): print(f'{n:22s} {e:6.0f} m')
print('rms',np.sqrt((err**2).mean()))
np.save('data/affine.npy',coef)
