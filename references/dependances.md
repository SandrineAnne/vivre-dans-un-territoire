# Dépendances techniques : ce qui peut casser, quand, et quoi faire

Un site « Vivre dans… » n'a pas de serveur à administrer, mais il dépend de services et de
fichiers tenus par d'autres. Ce document les recense **tous**, avec leur probabilité de
changement, le symptôme, la détection et le remède. À relire avant de promettre une maintenance,
et à joindre à toute consultation de prestataire.

Échelle de risque : **faible** (stable depuis des années, producteur public pérenne),
**moyen** (changements ponctuels connus), **élevé** (changement attendu chaque année ou
dépendance à un tiers sans engagement).

## 1. Hébergement et automatisation (GitHub)

| Dépendance | Risque | Ce qui peut arriver | Détection | Remède |
|---|---|---|---|---|
| **Désactivation des tâches planifiées après 60 jours sans activité** (dépôts publics) | **élevé** | Le robot de nuit cesse de tourner sans bruit ; le site reste en ligne mais vieillit. On ne sait pas avec certitude si les commits du robot lui-même comptent comme « activité ». | Courriel de GitHub avant désactivation ; onglet Actions (« This scheduled workflow is disabled ») ; dans le site, la date affichée sous chaque bloc passe en orange puis rouge quand elle vieillit. | Un humain fait au moins un commit par mois (ex. relecture de `corrections.json`), ou réactive la tâche : Actions → la tâche → *Enable workflow*. Inscrire ce rituel mensuel au calendrier du référent. |
| Retards ou sauts de la planification | moyen | GitHub peut retarder ou sauter une exécution planifiée en période de forte charge. | Bilan de nuit absent ce jour-là. | Rien à faire : le passage suivant rattrape. Ne jamais promettre une mise à jour « à heure fixe ». |
| Versions des actions (`checkout` 7.0.1, `setup-python` 7.1.0, `upload-pages-artifact` 5.0.0, `deploy-pages` 5.0.1, relevées en décembre 2026), épinglées sur leur empreinte exacte | moyen | Une étiquette « v7 » peut être déplacée par un tiers, une empreinte non : c'est pourquoi on épingle. Contrepartie : les actions ne se mettent plus à jour seules, et GitHub fait évoluer leur moteur Node (précédent : abandon de Node 16 en 2024, de Node 20 en 2026). `upload-pages-artifact` ne publie pas les fichiers cachés (nom commençant par un point). | Avertissements jaunes dans l'onglet Actions, puis échec. | `.github/dependabot.yml` fait proposer les mises à jour par GitHub : une seule proposition par mois au plus, onglet « Pull requests » → « Merge », puis vérifier que la tâche suivante est verte. |
| Image `ubuntu-latest` et Python 3.12 | faible | Changement d'image système ; Python est fixé à 3.12 par `setup-python`. Le robot n'utilise que la bibliothèque standard. | Échec d'une étape. | Fixer une autre version de Python si besoin ; aucune dépendance pip à maintenir côté robot. |
| GitHub Pages : 1 Go par site, 100 Go de trafic par mois (limite souple), usage non commercial | faible | Message de GitHub si le trafic dépasse durablement (≈ 2 000 visites par jour en moyenne). | Courriel de GitHub. | Alléger la visite 360°, ou copier `site/` tel quel chez un autre hébergeur de fichiers statiques. |
| Gratuité d'Actions et de Pages pour les dépôts publics | faible à moyen | Évolution des conditions commerciales de GitHub (entreprise privée, sans engagement envers le porteur). | Annonce GitHub. | Le site est un dossier de fichiers : il se publie n'importe où ; le robot est un script Python qui tourne sur n'importe quel serveur avec une tâche planifiée. Réversibilité totale. |
| Comptes et accès | moyen | Départ de la seule personne administratrice ; perte de la double authentification. | — | Compte « organisation » au nom du porteur, **deux administrateurs minimum**, double authentification activée. |
| Secrets (clés API) | moyen | Clé expirée, révoquée ou liée au compte personnel d'un agent parti. | Bilan de nuit : « Clé d'accès absente, refusée ou expirée » ; fiche d'alerte après 2 nuits. | Créer les clés au nom du porteur (boîte fonctionnelle), noter leur date d'expiration éventuelle dans le calendrier, les remplacer dans Settings → Secrets. |

## 2. Sources relues chaque nuit par le robot

| Source | Accès | Risque | Ce qui peut arriver | Remède |
|---|---|---|---|---|
| **France Travail** (agences, entreprises qui recrutent, événements, offres) | OAuth2 « client credentials », application à créer et faire valider sur francetravail.io ; certaines API (offres d'emploi détaillées) sur demande et conditions | **élevé** | Refus 429 quand on appelle trop vite (constaté quand deux sites partagent la même clé) ; changement de version d'API ; conditions d'usage (ex. engagement de ne pas faire traiter les offres par une IA si on l'a déclaré). | Une application par porteur ; décaler les horaires si plusieurs sites partagent une clé ; le robot garde la veille et signale ; suivre les annonces francetravail.io. |
| **DATAtourisme** (sorties, balades, lieux) | Clé API gratuite (compte diffuseur) | moyen | Qualité inégale selon les offices de tourisme (ex. excursion lointaine rattachée à la commune de l'organisateur) ; évolution de l'API v1. | Garde-fou « baisse anormale » ; le porteur peut demander à son office de tourisme de corriger la saisie. |
| **API Recherche d'entreprises** (État, DINUM) | Sans clé, 7 appels par seconde | moyen | Changement de format ou limite plus stricte. | Le robot garde le fichier de la veille et signale ; repli possible sur le fichier SIRENE géolocalisé de data.gouv.fr. Codes APE : l'Insee passe à la NAF 2025 les 5 et 6 janvier 2027 sans changer le nom de la colonne ; `maj_entreprises.py` lit les deux. |
| **API tabulaire de data.gouv.fr** (prix des carburants, Géo'DAE) | Sans clé | moyen | Service de la DINUM qui republie les fichiers des producteurs : décalage de quelques heures possible sur les prix ; colonnes renommées si le producteur change son fichier. | Le robot garde la veille et signale ; en dernier recours, lire les fichiers des producteurs (flux du ministère de l'Économie, fichier national Géo'DAE) dans `maj_pratique.py`. |
| **Opendatasoft public** (`public.opendatasoft.com`) : annuaire santé de l'Assurance maladie, FINESS, couches OpenStreetMap | Sans clé | **élevé** | C'est un **miroir tenu par une entreprise privée**, pas le producteur : jeu renommé, figé ou retiré sans préavis ; décalage de fraîcheur possible. | Basculer sur les fichiers des producteurs (FINESS et annuaire santé sur data.gouv.fr ; OpenStreetMap via un export Geofabrik ou l'API Overpass) en adaptant `maj_sante.py` et `construire.py`. Prévoir 1 à 2 jours. |
| **Vie quotidienne** : air (WFS de l'association régionale), « ma cantine », Agence Bio, SISPEA (chaque semaine) | Sans clé | moyen | Précédent : l'API Hub'Eau du prix de l'eau a été arrêtée le 10 septembre 2026. Une adresse ou un nom de colonne peut changer. | Dernière version gardée, une alerte par source ; adresses dans `construire_quotidien.py` et `vie.config.json`, toutes listées dans `robot/reseau-autorise.txt`. |
| Population (Insee), taxe foncière (DGFiP), stations et projections (Météo-France) | Sans clé | faible | Une édition par an, cherchée chaque nuit sans rien télécharger tant qu'elle n'est pas sortie. | Reprise et annonce automatiques ; une valeur très différente est refusée et signalée. |
| **Grist en ligne** (document des contenus : textes, rencontres, contacts, insolite) | Lecture publique sans clé, ou clé en lecture seule (`GRIST_KEY`) | moyen | Offre commerciale de Grist Labs : limites de l'offre gratuite modifiables (précédent : en juillet 2026, passage de 5 000 appels par jour et par document à **3 000 par mois pour tout le compte** ; 5 000 lignes, deux invités gratuits) ; partage public retiré par erreur. | Le site ne dépend jamais de Grist pour s'afficher : seule la modification sans code s'arrête. Bilan : « document Grist n'est plus lisible ». Déménager le document (.grist) vers une autre instance (collectivité, ANCT, État) et changer `serveur` et `doc` dans `contenus-grist.json`. |

## 3. Sources lues à la construction (photographie, à refaire 1 à 2 fois par an)

| Source | Rythme du producteur | Risque | Point de vigilance |
|---|---|---|---|
| Base adresse nationale (BAN) | hebdomadaire | faible | Les rues nouvelles n'apparaissent qu'à la reconstruction. |
| IGN Géoplateforme : WFS BD TOPO (zones d'activité, gares, cours d'eau), tuiles WMTS | trimestriel | moyen | Précédent : migration complète des adresses de service en 2023-2024 (Géoportail → `data.geopf.fr`). En CQL, `BBOX(geometrie,lat_min,lon_min,lat_max,lon_max)` **sans** `'EPSG:4326'`, sinon zéro résultat. |
| Éducation nationale : annuaire, carte scolaire des collèges, indicateurs | quotidien / annuel | moyen | La carte scolaire change à la rentrée ; une commune à plusieurs collèges n'est pas sectorisée à la rue (signalé dans le journal). Filtre de date ODS : `session=date'2025'`. |
| GTFS des cars régionaux et des trains (transport.data.gouv.fr) | à chaque changement de service | **élevé** | Le calendrier d'un GTFS **expire** (souvent fin août et mi-décembre). `jour_type` doit être un jour couvert ; sinon zéro trajet. Les identifiants d'arrêts changent avec les réseaux. À refaire à chaque rentrée. |
| DVF (prix de vente) | deux fois par an, 5 ans glissants | faible | Années à décaler (`dvf_annees`). |
| Carte des loyers (ministère) | **un nouveau jeu chaque année** | **élevé** | L'adresse du fichier change chaque année : mettre à jour `sources.loyers`. Prendre le fichier « maison », pas « appartement ». Relancer ensuite `construire_vie.py`. |
| Insee (migrations), Cerema (nuit), Caf (garde), France Travail (BMO), GBIF : `construire_vie.py` | **une nouvelle édition par an** | faible | Le site lit une copie (`vie.json`, `loyers_fr.json`) : une panne ne se voit pas. Adresses et années à mettre à jour en tête du script (`SRC`). |
| ARCEP « Ma connexion internet » | trimestriel | moyen | Pas d'adresse stable du fichier communal : téléchargement manuel, facultatif. |
| Géorisques (API GASPAR), Hub'eau (qualité de l'eau), ADEME (DPE) | variable | moyen | Précédent ADEME : changement d'identifiant de jeu (DPE v2 → `dpe03existant`). Une API qui change de version casse l'étape concernée : le journal l'indique. |
| Annuaire de l'administration (service-public.fr) | quotidien | faible | Horaires et services publics. |
| Répertoire national des associations (RNA) | mensuel | faible | Fichier lourd (≈ 300 Mo) ; nomenclature disponible sous deux présentations (gérées). |
| Base nationale des lieux de covoiturage | variable | faible | Lien permanent data.gouv utilisé. |
| Wikimedia Commons, Panoramax | — | faible | Utilisés seulement à la construction : images copiées dans le site, crédits obligatoires (auteur, licence). Aucune dépendance au chargement. |

## 4. Navigateur et bibliothèques embarquées (aucun appel extérieur)

| Élément | Version embarquée | Risque | Point de vigilance |
|---|---|---|---|
| Leaflet | 1.9.4 (BSD-2) | moyen | La 2.0 change l'API : **rester sur 1.9.x** sauf projet de migration dédié. Avis de sécurité CVE-2025-69993 (avril 2026) : les bulles de carte affichent le HTML qu'on leur donne, sans correctif en 1.x. Ici le risque est écarté par l'assainissement et l'échappement des données, contrôlés par `test_injection.py`. |
| Leaflet.markercluster | 1.5.3 (MIT) | faible | Compatible Leaflet 1.x uniquement. |
| Pannellum (visite 360°) | 2.5.7 (MIT) | moyen | Version minimale : la 2.5.7 corrige la faille CVE-2026-27210 (février 2026) ; ne jamais redescendre. Projet peu actif ; nécessite WebGL. En cas de faille ou d'abandon, la visite reste lisible grâce aux affiches « à plat ». |
| Polices Raleway, Open Sans (ou celles du porteur) | fichiers woff2 (OFL 1.1) | faible | Auto-hébergées, préchargées. |
| Fonctions récentes des navigateurs (View Transitions, `color-mix`, `backdrop-filter`) | — | faible | Utilisées en amélioration progressive : le site fonctionne sans. Cible : navigateurs des trois dernières années. |
| Politique de sécurité (CSP) en balise `<meta>` | — | moyen | Toute nouvelle source appelée depuis le navigateur doit être ajoutée à la CSP, sinon elle est bloquée sans message visible. GitHub Pages ne permet pas d'en-têtes HTTP personnalisés (pas de `frame-ancestors`). |

## 5. Outils de fabrication (poste de la personne qui construit)

Python 3.10 ou plus ; bibliothèque standard pour l'essentiel ; `pyarrow` (associations),
`shapely` (contour du territoire, facultatif), `Pillow` et `numpy` (photos), `playwright` +
Chromium (tests). Aucun de ces outils n'est nécessaire au fonctionnement du site en ligne.

## 6. Obligations juridiques liées aux données

- **OpenStreetMap (ODbL)** : attribution « © contributeurs OpenStreetMap » obligatoire (présente) ;
  la base dérivée (`data.json`) est publiée et reste sous ODbL pour sa partie OSM.
- **Licence Ouverte 2.0** : citer la source et la date de mise à jour (mentions légales et pied de page du site).
- **Photos CC BY / CC BY-SA** : auteur et licence affichés près de chaque image.
- **RGPD** : aucune donnée personnelle collectée ; associations sans nom de dirigeant ;
  entreprises de 10 salariés et plus ; offres sans contact nominatif.
- **Accessibilité** : déclaration RGAA obligatoire pour un site public (à publier par le porteur).
- **Commande publique** : un appui extérieur au-delà du seuil de dispense de procédure
  (60 000 € HT pour les services depuis le 1er avril 2026, art. R2122-8 du Code de la commande
  publique) suppose une publicité ; vérifier le seuil en vigueur au moment de l'achat.

## 7. Calendrier de maintenance réaliste

| Rythme | Tâche | Qui | Durée |
|---|---|---|---|
| Chaque semaine | Lire les éventuels courriels d'alerte | Référent | 5 min |
| Chaque mois | Commit de relecture (`corrections.json`), contrôle que la tâche de nuit est active | Référent | 10 min |
| À la rentrée (septembre) | Nouveaux GTFS, carte scolaire, `jour_type`, reconstruction des données de fond | Personne à l'aise avec l'informatique ou prestataire | ½ à 1 jour |
| Chaque année | Carte des loyers (nouvelle adresse), versions des actions GitHub, relecture des textes | Idem | ½ jour |
| Quand une source change | Adapter le script concerné | Idem | 1 à 2 jours, rare |

## Ajouts : identité, accessibilité, indexation, hors ligne
| Dépendance | Risque | Ce qui peut arriver | Geste |
|---|---|---|---|
| Format Agent Skills (`SKILL.md`) et `AGENTS.md` | faible | évolution des champs facultatifs | la méthode reste lisible par un humain et par tout assistant ; seuls `name` et `description` sont exigés |
| axe-core (audit, via npm) | faible | nouvelles règles, faux positifs | mettre à jour une fois par an ; lire chaque nouvelle alerte avant de la corriger |
| Playwright + Chromium (vérifications, icônes) | moyen | version de navigateur à réinstaller | `python3 -m playwright install chromium` ; absent dans le robot : les icônes existantes sont gardées |
| Service worker (hors ligne) | moyen | un visiteur garde une ancienne version | version liée à la date des données ; « réseau d'abord » pour les pages et les données ; en cas de doute, supprimer `sw.js` et la ligne d'enregistrement : le site marche sans |
| schema.org, Open Graph | faible | types ou propriétés dépréciés | vérifier avec l'outil de test des résultats enrichis de Google une fois par an |
| Robots d'IA (noms d'agents) | moyen | nouveaux agents, changements de nom | relire la documentation des éditeurs avant de modifier `robots.txt` |
| Guide de marque, polices de marque | moyen | nouvelle charte, licence web expirée | `appliquer_identite.py` refait couleurs, polices, contrastes en une commande |
| Fichier national des loyers | moyen | encodage des accents (déjà rencontré : « Vallčres ») | le téléchargement refuse un fichier mal décodé |

