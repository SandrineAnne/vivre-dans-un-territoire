# Sources de données

Toutes ouvertes et gratuites. « Nuit » = relue chaque nuit par le robot ; « Construction » =
photographie faite par `construire.py`, à refaire 1 à 2 fois par an. Risques et remèdes :
`dependances.md`.

| Rubrique du site | Source (producteur) | Accès utilisé | Rythme | Licence |
|---|---|---|---|---|
| Recherche d'adresse | Base adresse nationale (IGN, DINUM) | `adresse.data.gouv.fr/data/ban/adresses/latest/csv/adresses-DEP.csv.gz` | Construction | Licence Ouverte 2.0 |
| Communes, contours | IGN Admin Express (Géoplateforme WFS) | `data.geopf.fr/wfs/ows` | Construction | Licence Ouverte 2.0 |
| Zones d'activité, gares, cours d'eau | IGN BD TOPO (WFS) | idem | Construction | Licence Ouverte 2.0 |
| Fond de carte | Plan IGN (WMTS) | tuiles intégrées z9–12, puis `data.geopf.fr/wmts` en direct ; vue aérienne ORTHOPHOTOS | Construction / direct | Licence Ouverte 2.0 |
| Écoles, collèges, lycées | Éducation nationale, annuaire | `data.education.gouv.fr` (`fr-en-annuaire-education`) | Construction | Licence Ouverte 2.0 |
| Collège de secteur | Éducation nationale, carte scolaire | `fr-en-carte-scolaire-colleges-publics` | Construction | Licence Ouverte 2.0 |
| Médecins, soignants | Assurance maladie, annuaire santé | miroir Opendatasoft `annuaire-des-professionnels-de-sante` | **Nuit** | Licence Ouverte 2.0 |
| Pharmacies, maisons de santé, hôpitaux, EHPAD | FINESS (ministère de la Santé) | miroir Opendatasoft `healthref-france-finess` | **Nuit** | Licence Ouverte 2.0 |
| Services publics, horaires | Annuaire de l'administration (DILA) | `api-lannuaire.service-public.fr` | Construction | Licence Ouverte 2.0 |
| Commerces, sport, culture, loisirs, bornes, défibrillateurs… | OpenStreetMap | miroirs Opendatasoft `osm-france-*` | Construction | ODbL (© contributeurs OSM) |
| Cars, temps de trajet | GTFS du réseau régional | transport.data.gouv.fr (rechercher le réseau régional) → `sources.gtfs` | Construction | selon le jeu (souvent Licence Ouverte / ODbL) |
| Trains | GTFS SNCF / TER | transport.data.gouv.fr → `sources.gtfs_trains` | Construction | Licence Ouverte / ODbL selon le jeu |
| Covoiturage | Base nationale des lieux de covoiturage | lien permanent data.gouv (`…/datasets/r/4fd78dee-e122-4c0d-8bf6-ff55d79f3af1`) | Construction | Licence Ouverte 2.0 |
| Prix de vente | DVF (DGFiP), version géolocalisée | `files.data.gouv.fr/geo-dvf/latest/csv/ANNÉE/departements/DEP.csv.gz` | Construction | Licence Ouverte 2.0 |
| Loyers | « Carte des loyers » (ministère de la Transition écologique) | lien permanent de la ressource « appartements » de l'édition de l'année → `sources.loyers` | Construction (nouvelle édition chaque année) | Licence Ouverte 2.0 |
| Nouveaux habitants, région d'origine | Insee, recensement, base flux de mobilité résidentielle | `insee.fr/fr/statistiques/8998241` (CSV) ; effectifs regroupés par région, arrondis à la dizaine, rien sous 50 | `construire_vie.py`, chaque année | réutilisation libre avec mention de la source |
| Lumière la nuit | Cerema, cartographie nationale des pratiques d'éclairage nocturne (satellite VIIRS, passage vers 1 h 30) | data.gouv, jeu `683ef7d1be0f78757411a7fd` (GeoPackage, 114 Mo) ; moyenne des 12 mois | `construire_vie.py`, chaque année | Licence Ouverte 2.0 |
| Garde des moins de 3 ans | Caf (CNAF), taux de couverture | `data.caf.fr` (`txcouv_pe_epci`, sinon `txcouv_pe_com`) | `construire_vie.py`, chaque année | Licence Ouverte 2.0 |
| Métiers recherchés | France Travail, enquête Besoins en main-d'œuvre | fichier annuel « Open data BMO » | `construire_vie.py`, chaque année | voir le jeu sur data.gouv |
| Prix de l'eau et de l'assainissement | Observatoire national SISPEA (OFB) | `services.eaufrance.fr/documents/openData/SISPEA_FR_AAAA_AEP.ods` et `_AC.ods` (indicateurs D102.0 et D204.0), `serviceMembers/CompositionCommunaleServices_….zip` ; l'API Hub'Eau a été arrêtée en septembre 2026 | `construire_quotidien.py`, chaque semaine | Licence Ouverte |
| Taxe foncière | DGFiP, fiscalité locale des particuliers | `data.economie.gouv.fr`, jeu `fiscalite-locale-des-particuliers` | à chaque édition | Licence Ouverte 2.0 |
| Population | Insee, populations communales | `insee.fr/fr/statistiques/3698339` (tableur) ; évolution **sur 6 ans** (l'Insee déconseille moins, report de l'enquête 2021) | à chaque édition | Licence Ouverte |
| Soleil, pluie, chaleur, gel | Météo-France, données mensuelles des stations | data.gouv, jeu `6569b3d7d193b4daf2b43edc` (`INST` en minutes) ; années **finies** seulement, 8 au moins depuis 2015 | une fois l'année close | Licence Ouverte 2.0 |
| Jours à 35 °C ou plus vers 2050 | Météo-France pour Ecolab | data.gouv, jeu `6afcb1ed4f0a7574ec95ca49` | à chaque édition | Licence Ouverte |
| Bruit des grands axes | Préfecture (DDT), classement sonore, zones tampons | data.gouv, « Zone tampon du classement sonore… » de votre département ; croisé avec la BAN | à la demande (`--bruit`), révision tous les 5 ans | Licence Ouverte 2.0 |
| Qualité de l'air | Association régionale agréée (Lig'Air en Centre-Val de Loire) | service WFS de l'indice quotidien par commune | chaque nuit | voir le jeu |
| Cantines | Ministère de l'Agriculture, « ma cantine » | data.gouv, jeux `6482def590d4cf8cea3aa33e` (registre) et `6482ed2ee3f9ec5215b41828` (bio) | chaque nuit | Licence Ouverte |
| Fermes bio en vente directe | Agence Bio | `opendata.agencebio.org/api/gouv/operateurs` ; statut vérifié par l'API Recherche d'entreprises | chaque nuit | Licence Ouverte 2.0 |
| Animaux de nuit | GBIF | `api.gbif.org/v1/occurrence/search`, comptages seulement ; noms d'espèces affichés, **jamais les lieux** | `construire_vie.py`, chaque année | citation de GBIF.org |
| Fibre | ARCEP « Ma connexion internet », statistiques communales | `data.arcep.fr/fixe/maconnexioninternet/statistiques/last/commune/` (fichier à choisir à la main) → `sources.arcep` | Construction, facultatif | Licence Ouverte 2.0 |
| Risques | Géorisques (API GASPAR) | `georisques.gouv.fr/api/v1/gaspar/risques` | Construction | Licence Ouverte 2.0 |
| Eau du robinet | Hub'eau (qualité de l'eau distribuée) | `hubeau.eaufrance.fr/api/v1/qualite_eau_potable` | Construction | Licence Ouverte 2.0 |
| Étiquettes énergie | ADEME, DPE logements existants | `data.ademe.fr` (`dpe03existant`, agrégats) | Construction | Licence Ouverte 2.0 |
| Associations | Répertoire national des associations (ministère de l'Intérieur) | data.gouv « RNA agrégé » (`waldec.parquet`) + nomenclature WALDEC | Construction | Licence Ouverte 2.0 |
| Prix des carburants, station par station | Ministère de l'Économie (prix-carburants.gouv.fr), jeu « Prix des carburants en France – Flux instantané – v2 » | API tabulaire data.gouv `tabular-api.data.gouv.fr`, ressource `edd67f5b-46d0-4663-9de9-e5db1c880160`, filtre sur la position ; `robot/maj_pratique.py` | **Nuit** (prix masqués après 7 jours sans mise à jour) | Licence Ouverte 2.0 |
| Entreprises du territoire (toutes les sociétés) | Insee, répertoire SIRENE | API « Recherche d'entreprises » de l'État (`recherche-entreprises.api.gouv.fr`), sans clé, commune par commune ; sociétés actives (formes 5xxx et 6xxx), sans les entrepreneurs individuels, les SCI ni les unités en diffusion partielle ; les dirigeants ne sont jamais lus ; secteur tiré du code APE, ancien (NAF rév. 2) ou nouveau (NAF 2025, à partir des 5 et 6 janvier 2027) ; `robot/maj_entreprises.py` → `site/entreprises.json` | **Nuit** | Licence Ouverte 2.0 |
| Défibrillateurs accessibles au public | Géo'DAE, base nationale des défibrillateurs (ministère de la Santé) | API tabulaire data.gouv, ressource `edb6a9e1-2f16-4bbf-99e7-c3eb6b90794c`, commune par commune ; seuls ceux « en fonctionnement » et en accès libre ; `robot/maj_pratique.py` | **Nuit** (remplace la couche OpenStreetMap à la première nuit) | Licence Ouverte 2.0 |
| Sorties, balades, lieux | DATAtourisme (offices de tourisme) | `api.datatourisme.fr/v1/` (clé) | **Nuit** | Licence Ouverte 2.0 |
| Agences, entreprises qui recrutent, événements, offres | France Travail | `api.francetravail.io` (OAuth2, application validée) | **Nuit** | conditions France Travail |
| Photos | Wikimedia Commons | `scripts/photos.py commons` | Construction | CC BY / CC BY-SA (auteur cité) |
| Vues 360° | Panoramax | `scripts/photos.py panoramax` | Construction | selon l'auteur (souvent Licence Ouverte ou CC BY-SA) |

## Trouver un GTFS
transport.data.gouv.fr → rechercher le nom du réseau régional (ex. Rémi en Centre-Val de Loire,
TER, réseau départemental). Prendre la ressource GTFS (zip), vérifier ses dates de validité
(fichier `calendar.txt` ou `feed_info.txt`) et choisir `jour_type` dedans (un mardi hors vacances).
`gtfs_prefixe` filtre les lignes du réseau si le fichier mélange plusieurs réseaux
(ex. `REMI45` pour ne garder que les cars du Loiret).

## Pièges déjà rencontrés
- WFS IGN : `BBOX(geometrie,lat_min,lon_min,lat_max,lon_max)` sans `'EPSG:4326'`.
- Opendatasoft : filtre de date `session=date'2025'` ; exports volumineux par `/exports/json`.
- Annuaire santé : une ligne par créneau horaire → dédoublonner (profession, nom, adresse, commune).
- FINESS : exclure instituts de formation et écoles ; garder hôpitaux et cliniques de l'anneau voisin.
- Gares : filtrer par nom (`gares_filtre`) pour éviter qu'une halte secondaire soit présentée comme « le train pour Paris ».
- Commons : limite de requêtes (attendre et réessayer) ; écarter les portraits et les œuvres protégées.

## Ce qu'aucune donnée ouverte ne dit : renvoyer vers le bon interlocuteur
Vérifié en décembre 2026 : ces informations ne sont publiées ni en données ouvertes ni par une API ouverte.
Le robot ne peut donc pas les relire chaque nuit ; le site renvoie vers les services qui les tiennent.
- **Places en crèche et chez les assistantes maternelles** : les crèches doivent publier leurs disponibilités
  d'accueil ponctuelles sur monenfant.fr (loi ASAP du 7 décembre 2020, article 100), et les assistantes
  maternelles y indiquent leurs places. Renvoi vers https://monenfant.fr/ dans la rubrique « Écoles et enfants ».
  Piste : demander à la Caf l'ouverture de ces disponibilités, ou un accès programmatique.
- **Médecins qui prennent de nouveaux patients** : aucune donnée. Renvoi vers l'Assurance maladie (36 46) et la
  CPTS du secteur (annuaire sur sante.fr). Ne jamais publier qu'un médecin nommé accepte des patients sans son accord.
- **Logements à louer** : aucune donnée ouverte ; renvoi vers le référent logement du porteur.
