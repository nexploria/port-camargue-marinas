# Marinas de Port Camargue

Plan interactif des marinas, résidences, pontons et services de Port Camargue (Le Grau-du-Roi).

- **Recherche** tolérante aux fautes et aux accents : « naiade », « ulysse 4 », « ponton K », « IC II », « carburant ».
- **35 pontons** répertoriés (A, B, X, Y, Z, 0 à 5, D à W, IC I à IC IV) et **160 lieux** (115 marinas et résidences, services, quais, plages).
- **Itinéraire sur le plan**, à pied ou en voiture (avec la marche depuis le stationnement), au départ de votre position GPS, de l'entrée du port, de la Capitainerie, du parking Plage Sud ou d'un point touché sur la carte.
- **Guidage vocal** via Google Maps, Waze ou Plans (Apple). Bouton « Copier GPS » pour envoyer la position à un invité.
- **Lien direct par lieu** : ajoutez `#les-naiades`, `#ponton-k`, `#capitainerie`… à l'adresse.

L'application tient en un seul fichier, `index.html`, sans serveur ni dépendance externe : la carte est vectorielle et embarquée.

## Places sur les pontons

- Recherche : « K23 », « ponton K place 23 », « IC II 5 », « 2 15 ». Lien direct : `#place-k-23`.
- Tant qu'un ponton n'a pas été relevé, la position des places est **estimée** : place 1 côté quai, impairs à gauche en regardant vers le bout, une place tous les 4 m de chaque côté.
- **Relevé terrain** : sur la fiche d'un ponton, ouvrez « Relevé terrain ». Indiquez la 1re et la dernière place, les côtés et le côté des impairs. En option, calez au GPS sur la 1re et la dernière place. Le plan se met à jour tout de suite sur l'appareil. « Exporter tous les relevés » copie un JSON à coller dans `src/data/berths.json`, puis relancez `catalog.py` et `build.py` pour publier pour tout le monde.

## Mise en ligne (GitHub Pages)

Dans **Settings → Pages**, choisissez « Deploy from a branch », la branche `main` et le dossier `/ (root)`. L'application est ensuite disponible à l'adresse `https://nexploria.github.io/port-camargue-marinas/`.

Le GPS (« Ma position ») et le fond satellite ne fonctionnent qu'une fois la page hébergée en HTTPS, ce qui est le cas sur GitHub Pages.

## Reconstruire l'application

Les sources sont dans `src/`. Il faut Python 3 (avec `shapely` et `numpy`) et Node.js.

```bash
cd src
npm install leaflet@1.9.4 --no-save   # Leaflet est intégré dans le fichier final
python3 build_data.py   # côte et polygone terrestre
python3 fixgraph.py     # graphe routier (raccords sans traverser l'eau)
python3 catalog.py      # catalogue marinas, pontons, services
python3 build.py        # écrit ../index.html
```

| Fichier | Rôle |
|---|---|
| `src/template.html` | Interface : carte Leaflet, recherche, fiches, itinéraires, GPS |
| `src/catalog.py` | Noms, alias de recherche, catégories, lieux placés d'après le plan officiel |
| `src/data/osm_raw.txt` | Routes, côte et pontons extraits d'OpenStreetMap (format compact) |
| `src/data/osm_named.txt` | Bâtiments et résidences nommés extraits d'OpenStreetMap |
| `src/data/affine.npy` | Recalage du plan officiel du port sur les coordonnées GPS (précision d'environ 25 m) |

Pour ajouter ou corriger un lieu, modifiez la liste `P` (lieux placés d'après le plan) ou les tables `rename` et `aliases` dans `src/catalog.py`, puis relancez les deux dernières commandes.

## Précision et sources

- Les marinas présentes dans OpenStreetMap sont placées sur leur bâtiment réel.
- Une quarantaine de lieux absents d'OpenStreetMap (Jason, Cap Nord, Marinas Sud, quais, pontons IC…) sont placés d'après le plan officiel du port. Leur fiche porte la mention « Position approximative ».
- Données cartographiques © les contributeurs d'[OpenStreetMap](https://www.openstreetmap.org/copyright), sous licence ODbL.
