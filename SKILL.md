---
name: vivre-dans-un-territoire
description: Fabrique, pour une intercommunalité ou un bassin de vie français, un portail d'accueil des nouveaux habitants et salariés « Vivre dans… » (adresse → écoles, santé, transports, logement, emploi ; carte ; visite 360° ; pages par commune lisibles par les moteurs et assistants d'IA ; mise à jour de nuit), à partir de données ouvertes et d'API publiques, à l'identité du territoire (marque ou charte, contrastes et licences contrôlés), conçu selon le RGAA, hébergé gratuitement et repris en autonomie par le territoire. Utiliser pour « site d'accueil des nouveaux habitants », « attractivité, accueil des salariés », « reproduire Vivre dans la Communauté de communes des Loges », « portail territoire », ou pour faire évoluer un tel site.
license: EUPL-1.2 (code) ; données et contenus sous leurs licences d'origine
compatibility: Python 3.10+, git, compte GitHub ; facultatif Pillow, shapely, Playwright + Chromium, Node.js (audit d'accessibilité)
---

# Vivre dans un territoire

Commun numérique prêt à l'emploi : un portail d'accueil complet, construit à partir de données
publiques, que n'importe quel territoire peut reproduire, héberger gratuitement et faire vivre lui-même.
Exemple de référence dans `assets/gabarit/site/` : **Vivre dans la Communauté de communes des Loges** (20 communes, Loiret).

## Pour tout assistant, et pour les humains
Cette méthode ne dépend d'aucun fournisseur d'IA. Elle suit le format ouvert des « Agent Skills »
(dossier avec `SKILL.md`, `scripts/`, `references/`, `assets/`) et n'utilise que le terminal et
Python. Un agent qui sait lancer des commandes les lance ; un assistant de discussion donne les
commandes à une personne qui les lance ; une personne seule suit ce fichier pas à pas.
Le site produit ne contient **aucune IA** et n'en a pas besoin pour fonctionner.
Avant de commencer : `python3 scripts/prerequis.py`.

## Ce que l'on obtient
- Un site statique (ni serveur, ni base de données, ni cookie) : accueil personnalisé en 5 questions,
  analyse d'une adresse (écoles et collège de secteur, santé, commerces, cars, trains, trajets,
  risques, fibre, prix), carte (Plan IGN, vue aérienne), quotidien par thème, emploi, visite 360°,
  territoire insolite, mode enfants, version anglaise, mentions légales et sources,
  installation sur l'écran d'accueil et consultation hors ligne.
- Une page par commune, lisible par les moteurs de recherche et les assistants d'IA.
- Un **guide du gestionnaire** (`GUIDE-GESTIONNAIRE.md`, dans le dépôt, jamais sur le site) : suivi de
  chaque nuit, ce que le porteur tient à jour, limites, autonomie, tous les coûts.
- Un robot de nuit (GitHub Actions, gratuit) : tourisme, santé, emploi relus chaque nuit,
  contrôle avant publication, bilan source par source, alerte aux gestionnaires.
- Un dépôt que le porteur (intercommunalité, association d'entreprises…) reprend seul.

## Principes non négociables
1. **Données ouvertes uniquement**, sources citées. Aucune donnée personnelle affichée
   (associations : nom et domaine ; entreprises : 10 salariés et plus ; offres sans contact ;
   soignants comptés, jamais nommés, dans les pages par commune).
2. **Aucun service tiers au chargement** : polices, bibliothèques et tuiles de la vue d'ensemble
   auto-hébergées. Seule exception : les fonds IGN en zoom et en vue aérienne.
3. **Le porteur est autonome** : ni le réalisateur ni aucun organisme tiers n'apparaît comme
   hébergeur, éditeur ou mainteneur. Le guide du gestionnaire détaille tous les coûts.
   **Rien de destiné aux gestionnaires n'est mis sur le site** : un site statique (GitHub Pages ou autre)
   est entièrement public, un lien caché ou un mot de passe en JavaScript ne protège rien. Le site
   ne montre aux visiteurs que les mentions légales, les sources et la date des données.
4. **Récit professionnel, nuancé, équilibré** : atouts ET contraintes, faits vérifiés et sourcés,
   aucun superlatif invérifiable, rien qui dénigre un autre territoire (`references/contenus.md`).
   Un récit singulier, écrit selon les techniques de la mise en récit : axe, tension, détail juste, scène plutôt
   qu'adjectif, test de substitution (`references/recit.md`). Le récit reste un métier : quand le
   porteur a des professionnels de l'attractivité ou de la communication, ils ont le dernier mot.
5. **Jamais de clé ou de secret dans un fichier** : uniquement dans les secrets GitHub. Une clé
   vue dans une conversation se renouvelle.
6. **Accessibilité RGAA dès la fabrication** : aucune publication avec une non-conformité
   automatique grave ; mode sombre, « réduire les animations », clavier, CSP.
   **Sécurité vérifiée de la même façon** : aucune publication sans `test_injection.py` (et `test_contenus.py` si Grist est branché) au vert ;
   toute donnée affichée passe par `sain()`, `esc()` et `lienOK()` (`references/verification.md`, « Sécurité »).
7. **Deux couches séparées** : les données (communes à tous, automatisées) et l'identité
   (marque, charte, récit : propres au territoire, jamais inventées). Une marque ou un logo ne
   s'utilise qu'avec l'accord écrit de son titulaire (`references/identite.md`).
8. **Aucune offre d'emploi n'est confiée à une IA** (engagement pris auprès de France Travail).

## Déroulé
Tenir une liste des étapes et la cocher au fur et à mesure.

### 0. Cadrer (questions courtes, une seule fois)
Territoire (nom, SIREN du ou des EPCI), porteur et son référent (boîte fonctionnelle), pôle urbain
voisin qui compte au quotidien, cible (nouveaux salariés, familles…), **identité** : marque
territoriale ou d'attractivité qui couvre le territoire, charte du porteur, accords d'usage
(chercher d'abord soi-même, `references/identite.md` § 1). Le reste se décide sans demander, en
l'écrivant dans le récapitulatif.

**Le jour même, lancer les demandes d'accès qui prennent du temps** (le porteur les fait à son nom) :
compte francetravail.io et application abonnée aux API (dont **« Offres d'emploi v2 », en accès
restreint, sans garantie** : c'est la donnée la plus attendue), clé DATAtourisme. Tant que l'accès aux offres n'est pas
accordé, le site affiche « En attente de l'accès » et renvoie vers francetravail.fr.

**Décider en connaissance de cause** : `references/reproduire.md` (qui peut reprendre, accès, suivi, hébergement, Grist, coûts, droit,
arrêt). À remettre au porteur avant de commencer. Structure privée à but commercial : pas GitHub Pages, licence EUPL conservée, jamais
l'apparence d'un site officiel.

### 1. Préparer le dossier du dépôt
```
DEPOT/
  site/        ← copie de assets/gabarit/site/
  robot/       ← copie de scripts/robot/ (+ pages_indexables.py, publication.json : étape 7)
  outils/      ← construire.py, construire_vie.py, construire_quotidien.py, vie.config.json, telecharger_departement.py, photos.py, territoire.json, identite.json
  README.md    ← assets/gabarit/README.md, champs {{…}} remplis
  GUIDE-GESTIONNAIRE.md ← assets/gabarit/GUIDE-GESTIONNAIRE.md, adapté au porteur
  LICENSE      ← EUPL 1.2 (code) ; contenus et données : licences d'origine
  .gitignore   ← assets/gabarit/gitignore.txt
```

### 2. Configurer `outils/territoire.json`
`python3 scripts/commencer.py DEPOT/outils SIREN [SIREN…] --bmo /tmp/cache` écrit les brouillons de `territoire.json` et de
`vie.config.json`, cherche les horaires, le bruit, les bassins d'emploi, et dresse `a-faire.md`. Relire chaque ligne. Sinon, à la main :
Partir de `scripts/territoire.exemple.json` ; champs expliqués dans `references/construction.md`.
GTFS régionaux et TER sur transport.data.gouv.fr (`references/sources.md`).

### 3. Construire les données
```
python3 outils/telecharger_departement.py outils/territoire.json [--associations]
python3 outils/construire.py outils/territoire.json            # telecharger, tuiles, assembler
python3 outils/construire_vie.py DEPOT/site outils/vie.config.json   # comparaison « avant / après », nuit étoilée
python3 outils/construire_quotidien.py DEPOT/site outils/vie.config.json   # eau, taxe foncière, journée, population (≈ 6 min)
```
`vie.config.json` (modèle `scripts/vie.exemple.json`) : `dans` (« dans les Loges ») et `bassins` (codes et noms
des bassins d'emploi de l'enquête BMO). Facultatif, pour la journée : `bruit` (deux adresses de la DDT) et `air`
(service de l'association régionale) ; sans eux, le premier moment se réduit ou disparaît. Relancer après chaque nouveau `loyers_fr.json` : `construire_vie.py` y
ajoute deux colonnes (nuit, garde) pour toute la France. L'interface est dans `site/lib/vie.js` et
`site/lib/vie.css`, communs à tous les territoires : **aucun nom de territoire dedans, les corriger ici puis les
recopier**. Règles d'usage : `references/comparaison.md`.
Lire le journal : chaque « absent » ou nombre anormalement bas se traite avant d'aller plus loin.
`construire.py` calcule aussi les réglages du robot (cercles de recherche des entreprises, seuils de
contrôle, département) ; `territoire.json > robot` peut les forcer.

### 4. Identité du territoire
Remplir `outils/identite.json` (modèle `scripts/identite.exemple.json`) : marque territoriale,
charte du porteur seule, ou identité tirée du territoire. Puis
`python3 scripts/appliquer_identite.py outils/identite.json DEPOT/site/index.html`.
Montrer `identite-rapport.md` au porteur (contrastes ajustés, polices refusées faute de licence
web, logo non inséré faute d'accord). Chercher la « signature » du territoire dans les données
publiques (`references/identite.md` § 4) pour nourrir le récit, sans rien publier d'invérifié.

### 5. Adapter les contenus
D'abord le récit : remplir le carnet de récit `outils/recit.md` (axe, tension, lecteur, détails justes,
une ligne par commune) et le faire valider par le porteur (`references/recit.md`).
Inventaire dans `references/contenus.md` : textes des communes, pôles et choix « ce qui compte »,
thèmes, faits insolites, aventures et quiz, escales de la visite, guide du gestionnaire, mentions légales,
dictionnaire anglais. Cadrage de la carte, couleurs des EPCI, nombres de communes et d'adresses
sont calculés. Photos et vues 360° libres : `scripts/photos.py`.
Puis `python3 scripts/reperer_restes.py DEPOT/site/index.html` jusqu'à zéro reste non voulu, et
`python3 scripts/verifier_recit.py DEPOT/site/index.html --identite outils/identite.json` : aucun cliché,
chaque superlatif prouvé ou retiré, chaque phrase de commune qui ne pourrait parler que d'elle.

### 6. Robot de nuit
`python3 scripts/generer_workflow.py DEPOT "Vivre dans …" https://compte.github.io/depot/`
Trois tâches : mise à jour quotidienne (reprises, contrôle de la page en ligne), contenus Grist (surveille aussi le robot), contrôle
mensuel avec bilan aux gestionnaires. Vérifier avec `python3 scripts/test_robot.py DEPOT` et
`python3 scripts/test_quotidien.py DEPOT`, puis `python3 scripts/test_sources.py DEPOT` (chaque colonne de chaque source
change de nom : le robot doit refuser et le dire). Copier `scripts/robot/` en entier, `reseau-autorise.txt` compris.
Secrets, autonomie, coûts : `references/robot-et-autonomie.md`.

### 6 bis. Espace d'administration sans code (Grist)
Textes, rencontres, contacts, phrases des communes et histoires insolites se tiennent dans un document Grist
que le robot relit plusieurs fois par jour, contrôle et publie. Une commande crée le document complet (tables, colonne
« Contrôle » qui reprend les règles du robot, couleurs, verrous, lecture publique), le remplit avec les textes
de la page et écrit `contenus-grist.json` :
`python3 scripts/creer_base_contenus.py DEPOT "Vivre dans … — contenus du site"` (clé d'API Grist demandée
au clavier, jamais écrite). Avec le connecteur Grist d'un assistant : `assets/grist/contenus-schema.json` +
`python3 scripts/contenus_vers_grist.py DEPOT` (CSV et JSON). Puis `python3 scripts/test_contenus.py DEPOT`.
Hébergement (Grist en ligne, ANCT, État, collectivité), limites, déménagement : `references/contenus-grist.md`.
Pour les agents et l'installateur, remettre `PAS-A-PAS-GRIST.md` (pas à pas illustré, sans jargon).

### 7. Pages par commune, partage, hors ligne
`python3 scripts/pages_indexables.py DEPOT/site https://adresse/du/site/ "Nom du porteur"`
(ajouter `--ouvert` seulement à la mise en service validée ; avant, tout reste en « noindex »).
Pour que le robot les refasse chaque nuit : copier `scripts/pages_indexables.py` dans `robot/` et
écrire `robot/publication.json` (`{"site": "site", "url": "…", "porteur": "…", "ouvert": false}`).
Être repris par les moteurs et assistants : `references/indexation.md`.

### 8. Vérifier (obligatoire avant toute publication)
```
python3 DEPOT/robot/verifier.py DEPOT/site
python3 scripts/verifier_site.py DEPOT/site --captures
python3 scripts/audit_accessibilite.py DEPOT/site
```
Regarder les captures (ordinateur et téléphone), puis la partie manuelle de
`references/verification.md` (RGAA : ce qu'aucun outil ne vérifie).

### 9. Publier
Dépôt public sur le compte GitHub du porteur (ou provisoirement celui de la personne qui fabrique,
puis transfert). Settings → Pages → « GitHub Actions » ; secrets ; « Run workflow ». Vérifier
l'adresse publique, puis le premier bilan de nuit. Jamais de fichier de données en conflit de
fusion : repartir de la version distante et réappliquer.

### 10. Rendre compte
Adresse du site, ce qui reste à valider par le porteur (textes, référent, identité, photos,
déclaration d'accessibilité), limites (sources absentes, données de fond à rafraîchir), coûts
réels (`references/robot-et-autonomie.md`).

## Faire évoluer un site existant
Un texte, une rencontre, un contact : dans le document Grist du site (`references/contenus-grist.md`), sans code.
Le reste : modifier `site/index.html`, relancer les vérifications (dont `test_injection.py`), publier ; une page
cassée n'est jamais publiée (`robot/verifier.py` relit aussi les scripts de la page). Toute nouvelle source passe
par le robot (`robot/journal.py`) et par la CSP (ajouter un domaine seulement s'il est appelé
par le navigateur). Dépendances à surveiller et calendrier d'entretien : `references/dependances.md`.
