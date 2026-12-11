# Construire les données d'un territoire

## territoire.json, champ par champ

| Champ | Rôle | Exemple (les Loges) |
|---|---|---|
| `nom`, `court` | Nom officiel et forme courte (« dans … ») | « Communauté de communes des Loges », « les Loges » |
| `dep` | Code du département | `"45"` |
| `date` | Date de la photographie (affichée) | `"2026-12-11"` |
| `jour_type` | Jour de référence des horaires, **couvert par les GTFS** | `"20261215"` (un mardi) |
| `epci` | SIREN → [lettre, nom court, couleur] ; plusieurs EPCI possibles (bassin de vie) | `{"244500427": ["L","CC des Loges","#108961"]}` |
| `anneau` | Communes voisines dont on garde lycées, hôpitaux, cliniques (ex. la métropole voisine) | codes Insee |
| `finess_anneau` | Catégories gardées dans l'anneau | `["Hôpital","Clinique"]` |
| `cours_eau` | Grand cours d'eau mis en avant (facultatif) | `"la Loire"` |
| `pole_bus` | Pôle urbain pour les trajets en car : [nom, lat, lon, rayon km] | `["Orléans centre",47.9025,1.905,1.6]` |
| `gtfs`, `gtfs_prefixe` | GTFS des cars, filtre de lignes | `"departement/gtfs_cars.zip"`, `"REMI45"` |
| `trains` | GTFS train + liaisons à calculer (expressions sur les noms de gares) | aller/retour Orléans ↔ Paris Austerlitz |
| `gares_filtre` | Gares à présenter (expression régulière) | `"Orléans\|Aubrais"` |
| `ban`, `bnlc`, `loyers_fr`, `rna`, `rna_nomenclature` | Fichiers produits par `telecharger_departement.py` | chemins relatifs |
| `sources` | Adresses à renseigner à la main (GTFS, ARCEP) ou à surcharger | voir `sources.md` |
| `osm_map`, `finess_cat`, `equip_cat`, `sp_types`, `assos_cat` | Correspondances catégories source → couches du site | reprendre l'exemple |
| `robot` | Facultatif : forcer les réglages que `construire.py` calcule et écrit dans `data.json > cfg` : `centres` (cercles « La Bonne Boîte » qui couvrent toutes les communes), `controle` (seuils, par défaut 70 % de ce qui a été construit), `bassin` (code du bassin d'emploi France Travail, sinon pas de chiffres de bassin) | `{"bassin": ["BASBMO", "2420"]}` |
| `site` | Dossier du site produit, relatif à `territoire.json` | `"../site"` |

## Étapes de `construire.py`
1. `telecharger` : appels aux API (IGN, Éducation, santé, OSM, service-public, risques, eau, DPE) mis en cache dans `src/`.
2. `tuiles` : fond Plan IGN WebP z9–12 sur l'emprise (≈ 100 tuiles, < 1 Mo) dans `site/tiles/`.
3. `assembler` : `site/data.json` (communes simplifiées, écoles, équipements, couches, arrêts, lignes, trajets, trains, carte scolaire, risques, prix, associations, contour) et `site/adresses.json`.

Sans argument, les trois étapes s'enchaînent. Une source absente est signalée « absent (étape sautée) » : la rubrique sera vide, le reste fonctionne.

## Ordres de grandeur pour contrôler (territoire de 20 communes, ≈ 43 000 habitants)
21 000 adresses · 1 000 équipements · 28 écoles · 3 collèges · ≈ 180 professionnels de santé ·
≈ 20 établissements de santé · 30 à 80 arrêts de car · ≈ 1 000 associations · data.json ≈ 220 Ko.
Un chiffre très en dessous signale presque toujours un filtre ou une adresse de source à corriger.

## Après la construction
- `contour` est calculé si `shapely` est installé (sinon la carte n'estompe pas l'extérieur).
- Le bloc France Travail (`ft`) de l'ancien `data.json` est conservé, `tourisme.json` n'est pas touché ; la santé est reconstruite puis relue chaque nuit par le robot.
- Relancer `python3 robot/verifier.py site` : il doit répondre « Contrôle réussi ».
