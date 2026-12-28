# Robot de nuit, autonomie du porteur et coûts réels

## Le robot (`.github/workflows/mise-a-jour.yml`, généré par `scripts/generer_workflow.py`)
**GitHub ne garantit pas les horaires.** Mesuré sur les deux sites en décembre 2026 : une tâche prévue à 3 h 41 part entre
9 h 30 et midi, et une tâche « chaque heure » passe toutes les 4 à 7 heures. On ne promet donc jamais une heure.
La mise à jour est programmée **quatre fois par jour** ; `robot/cadence.py` décide : la première qui passe travaille, les
suivantes s'arrêtent aussitôt, sauf si une source est en panne (nouvel essai, 4 passages par jour au plus).

À chaque mise à jour, dans l'ordre :
1. **Contrôle de départ** (`robot/verifier.py`) : si la version enregistrée est abîmée, arrêt sans rien publier. Il vaut aussi pour les modifications à la main : chaque script de `index.html` est relu par `node --check` (Node.js est présent sur les machines de GitHub), le JSON-LD est relu, la recherche d'adresse et le menu doivent être présents. Une page cassée n'est donc jamais publiée ; le message donne la ligne et un extrait, et rappelle « Revert ».
2. Ouverture du **bilan de la nuit** (`robot/journal.py` → `site/etat.json`).
3. Sources : tourisme (`maj_tourisme.py`), France Travail (`maj_francetravail.py`), santé et
   vérification des corrections locales (`maj_sante.py`), prix des carburants et défibrillateurs
   (`maj_pratique.py`, sans clé), entreprises du territoire (`maj_entreprises.py`, sans clé), offres détaillées si `FT_OFFRES=oui` (`maj_emploi.py`).
   Chaque script garde la version de la veille en cas de panne ou de **baisse anormale**, et note
   source par source : réussite, nombre d'ajouts / retraits / modifications, raison et consigne en cas d'échec.
   Compter les fiches ne suffit pas : voir « Quand une source change de forme », plus bas.
4. **Contrôle avant publication** ; s'il échoue, retour à la dernière version publiée (le bilan est gardé).
5. **Bilan** (`robot/bilan.py`) : résumé dans l'onglet Actions ; si une source échoue **deux nuits de suite**, ou **dès le premier passage si elle a changé de forme**,
   fiche « Données non mises à jour » ouverte dans l'onglet Issues (courriel aux gestionnaires qui suivent le dépôt),
   fermée automatiquement au retour à la normale.
6. Enregistrement des données du jour et publication sur GitHub Pages.
7. **Contrôle de la page en ligne** (`cadence.py … enligne`) : c'est bien la version du jour, et elle est complète.

**Reprises réseau** : toute demande est refaite 3 fois (`journal.py`), en respectant le délai demandé par la source ; une clé
refusée n'est pas réessayée. **Historique** : `etat.json > hist` garde 90 jours, affichés dans Coulisses (un carré par jour).

## Quand une source change de forme
Une colonne renommée ne fait pas baisser le nombre de fiches : 184 médecins la veille, 184 aujourd'hui, mais plus un seul
numéro de téléphone. `robot/forme.py` pose trois questions à chaque source avant de remplacer la version en ligne :

| Question | Exemple refusé |
|---|---|
| Les colonnes que le robot lit sont-elles toujours là ? | « telephone » devient « tel » |
| Un renseignement rempli la veille l'est-il encore ? | la colonne existe toujours, mais elle est vide |
| Une catégorie entière a-t-elle disparu ? | les balades à vélo ne s'appellent plus « CyclingTour » |

Si la réponse est non, la version de la veille reste, et la fiche part tout de suite en nommant la colonne : une source ne
reprend pas toute seule son ancienne forme. Les colonnes vues sont retenues dans `etat.json > formes`. Une colonne attendue
que la source n'a jamais eue ne bloque rien : le bilan la signale.

**Réparer**, pour la personne qui suit la partie technique :
1. Ouvrir la source et trouver le nouveau nom de la colonne.
2. Le remplacer dans le programme de cette source (`robot/maj_….py` ou `outils/construire_quotidien.py`) : à l'endroit où la
   colonne est lue, et dans la liste donnée à `forme.colonnes`.
3. Lancer `python3 scripts/test_sources.py DEPOT`, puis publier. La fiche se ferme au passage suivant.

Limite : un seuil. Un renseignement présent sur moins de dix fiches (cinq ou huit pour les petites listes) n'est pas jugé
par la deuxième question, seulement par la première.

## La vie quotidienne, une alerte par source
`outils/construire_quotidien.py … --auto` tourne dans la tâche de chaque jour. Neuf lignes de suivi : air, eau, cantines, fermes,
population, taxe foncière, météo, étés 2050, bruit. Règles :
- **chaque nuit** : air, cantines, fermes ; **chaque semaine** : eau ; **à chaque nouvelle édition** : population, taxe, météo, 2050 ;
- une source muette ou une valeur invraisemblable (population à − 25 %, eau du simple au double, taxe à ± 15 points, moitié des
  fermes disparue) garde la version précédente et passe en échec : fiche et courriel après deux jours, comme les autres
  (aussitôt si une colonne a disparu) ;
- **un programme arrêté en route** (délai dépassé, plantage) est signalé aussi (`journal.manquantes`) ;
- **une nouvelle édition** est annoncée dans le bilan du jour et celui du mois (`journal.informer`) ;
- le bruit ne change que tous les cinq ans : au-delà, le bilan demande de vérifier la carte de la préfecture.
Toute adresse contactée doit figurer dans `robot/reseau-autorise.txt`, sinon `test_robot.py` échoue.

## Contrôle du mois et bilan (`.github/workflows/mensuel.yml`)
Du 2 au 5 de chaque mois, une seule fois : `outils/construire_vie.py … --auto` reprend la dernière édition de la nuit (Cerema), de
la garde (Caf) et des métiers (BMO), refuse un résultat anormal, et cherche les nouvelles éditions des loyers et des migrations,
dont l'adresse change (à reprendre à la main). `robot/bilan_mensuel.py` écrit une page simple, envoyée aux gestionnaires sous
forme de fiche (Issues, étiquette `bilan-mensuel`) ouverte puis fermée. Les données reprises sont publiées au passage suivant.

## Qui surveille le robot ?
La tâche des contenus vérifie à chaque passage que la mise à jour a eu lieu depuis moins de 36 heures ; sinon, fiche « Le
robot de mise à jour ne passe plus ». Limite : si GitHub désactive **toutes** les tâches du dépôt, aucune fiche ne part ; le site
l'indique lui-même aux visiteurs (« certaines données ne sont pas à jour ») et le bilan du mois n'arrive pas.

Plusieurs sites qui partagent les mêmes clés France Travail : horaires décalés d'au moins 15 minutes.

## Publication des contenus (`.github/workflows/contenus.yml`)
Plusieurs fois par jour (et sur « Run workflow ») : si le document Grist a changé (un appel pour le savoir : quota de 3 000 par mois),
`robot/maj_contenus.py` le relit, contrôle chaque valeur, réécrit les blocs de texte et le bloc `contenus` de la page ; `robot/verifier.py` contrôle ; la page
n'est enregistrée et publiée que si elle a changé. Rien à faire tant que `contenus-grist.json` n'a pas de `doc`.
Même groupe de publication que le robot de nuit : les deux ne se marchent jamais dessus. Détail :
`references/contenus-grist.md`.

## Secrets (Settings → Secrets and variables → Actions)
| Nom | Type | Contenu |
|---|---|---|
| `DATATOURISME_KEY` | Secret | clé DATAtourisme (compte diffuseur gratuit) |
| `FT_CLIENT_ID`, `FT_CLIENT_SECRET` | Secret | application francetravail.io au nom du porteur |
| `FT_OFFRES` | Variable | `oui` quand l'accès à l'API Offres d'emploi est accordé |
| `GRIST_KEY` | Secret, facultatif | clé d'un compte Grist en lecture seule, seulement si le document des contenus n'est pas en lecture publique |

Jamais dans un fichier.

### Activer les offres d'emploi (API « Offres d'emploi v2 »)
1. Sur francetravail.io, avec le compte du porteur : créer une application, s'abonner à l'API
   « Offres d'emploi v2 » (portée `api_offresdemploiv2 o2dsoffre`) et décrire l'usage : afficher les
   offres des communes du territoire sur un site public d'accueil, sans traitement par une IA,
   sans conservation des contacts des recruteurs. **Accès restreint** (« analyse de sécurité », fiche data.gouv.fr de décembre
   2026) : si l'API n'est pas proposée dans le catalogue, écrire à francetravail.io/contact. Ni délai ni accord garantis.
2. Les identifiants sont ceux de l'application (mêmes secrets `FT_CLIENT_ID` / `FT_CLIENT_SECRET`).
3. Dans GitHub : Settings → Secrets and variables → Actions → onglet **Variables** → `FT_OFFRES` = `oui`.
4. Lancer « Run workflow » : le robot écrit `site/emploi.json` et le bloc « Offres d'emploi actuelles »
   remplace l'avis d'attente. Le bilan de la nuit suit la source comme les autres.
Le robot ne garde que l'intitulé, l'entreprise, le contrat, la commune, la date et le lien vers l'offre. Une clé vue dans une conversation, un courriel ou une capture se renouvelle.

## Corrections locales
`site/corrections.json` (modifiable en ligne) : `deplacer` (adresse, lat, lon) ou `fermer`, avec date et note.
Le site les applique avec la mention « corrigé par … le … » ; le robot signale quand la source a rattrapé son retard.
Chaque lieu de la carte a un bouton « Signaler une erreur » (e-mail prérempli au référent, rien de stocké).

## Reprise en autonomie par le porteur
1. Compte « organisation » GitHub gratuit au nom du porteur, deux administrateurs, double authentification.
2. Settings → Transfer ownership du dépôt vers ce compte (site, robot, historique suivent).
3. Pages → « GitHub Actions » ; secrets ; « Run workflow ».
4. Facultatif : sous-adresse (`vivre.site-du-porteur.fr`) via Settings → Pages → Custom domain + un enregistrement DNS.
5. `REFERENT_MAIL` = boîte fonctionnelle ; **Watch → Issues** pour chaque gestionnaire.
6. Rituel mensuel (voir `dependances.md`) pour que la tâche planifiée ne soit pas désactivée.

## Coûts réels
| Poste | Coût |
|---|---|
| Hébergement (GitHub Pages), robot (GitHub Actions), compte | 0 € (dépôt public) |
| Données, clés DATAtourisme et France Travail, fonds IGN, polices, bibliothèques | 0 € |
| Adresse à soi | 0 € (sous-adresse) à ≈ 10–15 €/an (nouveau nom de domaine) |
| Mise en route par le porteur | ≈ 1 journée d'agent |
| Référent accueil (le vrai coût) | temps de réponse, rencontres, ambassadeurs |
| Surveillance | ≈ 5 min/semaine + rituel mensuel |
| Données de fond, nouveaux GTFS, carte des loyers | ½ à 1 jour par an |
| Réparation quand une source change | 1 à 2 jours, rare |
| Accessibilité (déclaration obligatoire) | auto-évaluation, ou audit externe sur devis |

## Repères pour lire une offre de prestataire
- Une agence partant de zéro compterait ≈ 110 à 160 jours (cadrage, maquettes, quinzaine de sources,
  développement, robot, contenus, tests, gestion de projet) : de l'ordre de 70 000 à 130 000 € HT.
- Reprendre ce commun : ≈ 15 à 30 jours (relecture et sécurisation du code, contenus validés,
  audit d'accessibilité, mise en ligne, transmission) : de l'ordre de 10 000 à 25 000 € HT.
- Maintenance réelle : ≈ 7 à 13 jours par an (sources qui changent, données de fond, mises à jour,
  petites évolutions) : de l'ordre de 5 000 à 10 000 € HT par an. La surveillance quotidienne et les
  corrections locales restent le travail du référent.
- Ce qui peut légitimement coûter plus : engagement de délai d'intervention, astreinte, hébergement
  souverain avec garanties, audit d'accessibilité externe, responsabilité contractuelle.
- Exiger : détail en jours, code sous licence libre et propriété du porteur, réversibilité, pas de
  facturation des données (gratuites), prise en compte de l'existant.
Ordres de grandeur indicatifs (TJM constatés 2026 : ≈ 570 €/jour pour un développeur indépendant,
+20 à 40 % en agence), à actualiser.

## Capacité
≈ 1,5 Mo par visite en moyenne (0,9 Mo accueil seul ; 3,3 Mo avec la visite 360°) : la limite souple
de 100 Go par mois de GitHub Pages correspond à ≈ 2 000 visites par jour en moyenne mensuelle.
Les fonds IGN en zoom et la vue aérienne ne comptent pas (servis par l'IGN).
