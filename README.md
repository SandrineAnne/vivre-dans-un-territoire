# Vivre dans un territoire — un commun numérique pour accueillir les nouveaux habitants

Une méthode complète, ouverte et gratuite pour qu'une intercommunalité, un pays ou un bassin d'emploi
publie son propre portail d'accueil des nouveaux habitants et salariés, **à partir des données
publiques**, sans prestataire obligatoire, sans abonnement, et en restant maître de son site.

Exemples en service (prototypes) :
- Vivre dans les Loges — https://sandrineanne.github.io/vivre-dans-les-loges/
- Vivre dans le Pays Giennois — https://sandrineanne.github.io/vivre-pays-giennois/

## Pourquoi un commun
Presque tout ce qu'un nouvel arrivant veut savoir existe déjà en données ouvertes : adresses, écoles
et secteurs de collège, professionnels de santé, transports, prix de l'immobilier, loyers, fibre,
risques, services publics, tourisme, emploi. Les réassembler ne devrait pas coûter des dizaines de
milliers d'euros d'argent public à chaque territoire. Ce dépôt met en commun le code, la méthode,
les contrôles et les leçons apprises ; chaque territoire y ajoute ce qui ne se télécharge pas : son
récit, son identité, son accueil humain.

## Ce que l'on obtient
- un site statique, rapide, sans cookie, conçu selon le RGAA (audit automatique sans non-conformité grave), en français et en anglais, installable
  sur téléphone et consultable hors ligne ;
- une adresse saisie → écoles et collège de secteur, santé, cars et trains, trajets, risques, fibre, prix ;
- une carte IGN, une visite à 360°, le quotidien par thème, l'emploi, un mode enfants ;
- une page par commune, lisible par les moteurs de recherche et les assistants d'IA ;
- une mise à jour automatique chaque nuit, contrôlée avant publication, avec alerte si une source flanche ;
- un hébergement gratuit (GitHub Pages) que le porteur reprend seul ; coûts réels détaillés dans le site.

## Avec quel assistant d'IA ? Avec n'importe lequel, ou sans
La méthode est rédigée au format ouvert **Agent Skills** (`SKILL.md` + `scripts/` + `references/` +
`assets/`), lu par de nombreux agents (Claude, OpenAI Codex, Gemini CLI, GitHub Copilot, Cursor,
Mistral Vibe, Goose, OpenCode…). Le fichier `AGENTS.md` donne les règles à tout agent qui lit ce
format de consignes. Rien n'est propre à un fournisseur : uniquement du Python et un terminal.

| Vous avez… | Faire |
|---|---|
| un agent compatible Agent Skills | copier ce dossier dans son répertoire de skills, puis demander : « fabrique le site Vivre dans … pour la communauté de communes … » |
| un agent qui lit AGENTS.md | cloner ce dépôt et lui demander la même chose dedans |
| un assistant de discussion | lui joindre `SKILL.md` (et les fichiers de `references/` utiles) ; il vous donne les commandes, vous les lancez |
| pas d'IA | suivre `SKILL.md` pas à pas : chaque étape est une commande |

Le site produit, lui, ne contient aucune IA.

## Prérequis
Python 3.10+, git, un compte GitHub. Facultatif : Pillow, shapely, Playwright + Chromium, Node.js.
`python3 scripts/prerequis.py` dit ce qui manque.

## Ce qu'il faut savoir avant de se lancer
- Les dépendances techniques (sources qui changent, règles de GitHub, versions) sont listées avec leur
  niveau de risque et le geste d'entretien : `references/dependances.md`. Comptez une petite
  surveillance hebdomadaire, un geste mensuel et une demi-journée à une journée par an.
- L'identité (marque territoriale, charte, logo) ne se télécharge pas : elle s'obtient auprès de ses
  titulaires (`references/identite.md`).
- Les textes doivent être relus et validés par le territoire ; aucun témoignage n'est inventé.
- Une déclaration d'accessibilité est obligatoire pour un site de collectivité.

## Organisation du dépôt
```
SKILL.md        la méthode, étape par étape
AGENTS.md       consignes pour tout agent d'IA
references/     sources, construction, identité, contenus, robot et autonomie, indexation,
                vérification, dépendances
scripts/        téléchargement, construction, identité, pages par commune, contrôles, robot de nuit
assets/gabarit/ le site d'exemple complet (les Loges) et le modèle de README du site
```

## Licence et crédits
Code : **EUPL 1.2** (licence libre européenne, compatible avec les principales licences libres).
Données : sous leurs licences d'origine (Licence Ouverte Etalab, ODbL pour OpenStreetMap,
CC BY-SA pour certaines photos), citées dans chaque site.
Bibliothèques : Leaflet (BSD-2), Leaflet.markercluster (MIT), Pannellum (MIT) ; polices Raleway et
Open Sans (SIL OFL) ; fonds cartographiques © IGN.

Contributions bienvenues : signaler une source qui a changé, proposer une amélioration ou partager
un nouveau territoire par une « issue » ou une demande de fusion.
