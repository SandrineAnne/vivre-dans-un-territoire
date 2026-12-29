# Journal des versions

## 29 décembre 2026
**Corrigé**
- Entreprises : le robot est prêt pour les nouveaux codes APE (NAF 2025), que l'Insee met les 5 et 6 janvier 2027 dans la même
  colonne que les anciens. Sans cela, les garages se seraient affichés « Réparation d'ordinateurs et de biens personnels ».
  Les deux nomenclatures sont lues ; `test_sources.py` rejoue la bascule. Relevé réel du 29 décembre : 200 garages et vendeurs
  automobiles gardés sur 200, 105 autres entreprises reclassées par l'Insee sur 5 081.

## 28 décembre 2026
**Ajouté**
- `robot/forme.py` : une source qui change de forme (colonne renommée ou vidée, catégorie disparue) est refusée, la version de la
  veille reste, la colonne est nommée et l'alerte part dès le premier passage. Avant, seul le nombre de fiches était contrôlé :
  une colonne « téléphone » renommée effaçait tous les numéros sans prévenir.
- `test_sources.py` : chaque colonne lue par le robot est renommée, puis vidée, et le résultat vérifié.

**Corrigé**
- Santé : le secteur conventionné des professionnels était lu sous un nom de colonne à la construction du site, et sous un autre
  par le robot : il manquait sur les 184 fiches du site des Loges.
- Robot : un portail peut compresser sa réponse sans qu'on le demande. Elle était illisible, elle est lue.
- Bilan : une adresse introuvable est expliquée en clair, et non plus comme une « erreur technique imprévue ».
- Entreprises : si la source cessait de dire quelles entreprises refusent la diffusion, elles auraient été affichées. Refusé désormais.

## 24 décembre 2026
**Ajouté**
- « Ce que le loyer ne dit pas » : facture d'eau et d'assainissement, taxe foncière, comparées avec toute commune de France.
- « Une journée ici » : calme et air, cantine, soleil, fermes et marchés, un moment à la fois ; détail et source à ouvrir.
- « Et vos passions ? » : 19 centres d'intérêt, les clubs, lieux et balades les plus proches.
- Population de l'Insee reprise à chaque édition (2025 : en vigueur au 1er janvier 2027), évolution sur six ans.
- Bruit à une adresse précise ; air, temps, cantine et habitants dans la fiche d'une commune.
- Robot : neuf sources de plus, une alerte par source ; programme arrêté en route signalé ; nouveautés annoncées.
- `test_quotidien.py` (35 points) ; `robot/reseau-autorise.txt`, contrôlé par `test_robot.py`.
- `references/reproduire.md` : tout ce qu'un autre territoire doit savoir (qui, accès, suivi, hébergement, Grist, coûts, droit, arrêt).
- `scripts/commencer.py` : réglages et liste de ce qui reste à faire, à partir d'un SIREN ; `scripts/test_commencer.py`.

**Corrigé**
- Grist : l'offre gratuite est passée à 3 000 appels **par mois et par compte**. Le robot ne lit plus les tables que si le document a
  changé, et la documentation annonçait encore l'ancienne limite.
- Grist : `contenus-grist.json` accepte l'adresse copiée du navigateur, y compris celle d'un espace d'équipe.
- Offres d'emploi de France Travail : accès désormais restreint, la documentation le dit.
- Accessibilité : le bouton « La nuit » était rangé à tort parmi les onglets de la journée.

**Modifié**
- Le pouvoir d'achat passe en premier dans la comparaison et dans les fiches. La carte de la nuit descend, elle reste à un geste
  (accueil, bouton « La nuit » de la journée, adresse `#nuit`).
- La liste des entreprises n'est chargée qu'à l'ouverture de « Travailler ici ».
- Une source mensuelle en panne est réessayée par la tâche du mois, et ne fait plus repasser le robot du jour.

## 23 décembre 2026
- L'accueil est vide à chaque ouverture ; rien n'est enregistré.

## 22 décembre 2026
- Comparaison « avant / après », future nuit étoilée, cadence et bilan mensuel du robot.

Avant cette date : voir l'historique du dépôt.
