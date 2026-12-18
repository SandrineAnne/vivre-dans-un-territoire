# Adapter la page et écrire les contenus

Avant d'écrire : la méthode du récit (axe, tension, détail juste, six tests) est dans `recit.md`.

## Règles d'écriture (non négociables)
- **Professionnel, nuancé, équilibré.** Chaque atout a sa contrepartie honnête quand elle existe
  (« pas de gare dans la communauté », « trouver un médecin traitant peut prendre du temps »,
  « hors des lignes de car, la voiture reste souvent nécessaire »).
- **Vérifié et sourcé.** Chaque fait insolite, chiffre ou date est vérifié par une recherche
  (sites officiels, inventaire du patrimoine, presse locale) et sa source citée sous le bloc.
  Ce qui ne se vérifie pas ne s'écrit pas.
- **Pas de superlatif invérifiable**, pas de « faites pour vous », pas de promesse
  (« une école dans presque chaque commune » plutôt que « des écoles à deux pas »).
- **Rien qui dénigre ailleurs** (« respirer enfin » sous-entend que la ville est irrespirable).
- **Pas de fausses personnes** : témoignages, ambassadeurs, portraits sont des emplacements
  « à recueillir », jamais inventés ; les questions posées incluent « ce qui manque ».
- **Le porteur parle, pas le réalisateur** : aucune mention de l'organisme qui a fabriqué le site
  (hébergement, réalisation, édition, contact). Éditeur : « à la mise en service : [porteur] ».
- Phrases courtes, vocabulaire courant, sigles développés.
- Émojis : repères visuels dans un `<span aria-hidden="true">`, jamais à la place d'un mot.

## Inventaire de ce qui est propre au territoire dans `site/index.html`
Les numéros de ligne sont ceux du gabarit (les Loges) ; chercher par le nom de la constante.

| Où | Quoi | À faire |
|---|---|---|
| `:root{…}`, `@font-face`, emblème | Couleurs, polices, logo | Ne pas modifier à la main : `appliquer_identite.py` (contrastes et licences contrôlés). |
| En-tête (`header`) | Nom du site, sous-titre | Texte du territoire. |
| Bandeau prototype (`.proto`) | « à valider par … » | Nom du porteur. |
| Accueil `section.hero` | Titre, accroche, mots qui tournent (`mots` dans le script « VIVANT »), indice | Accroche propre au territoire, nuancée. |
| `section.bandeau` (`.bphotos`) | 5 photos et légendes | `scripts/photos.py commons …` ; crédits sous chaque photo et dans les mentions légales. |
| `section.fin` (fin de l'accueil) | « Et si c'était ici ? » : photo du dernier cadre du bandeau, phrase de clôture, deux boutons | Garder une phrase honnête (ce que le site montre, et à qui demander le reste) ; la photo est reprise du bandeau, ses crédits y sont déjà. |
| Portes d'entrée (`.portes`) | 3 cartes | Libellés seulement. |
| 5 questions (`.q`, `data-q`, `data-v`) | Q3 « Où allez-vous travailler ? » : une puce par pôle d'emploi ; Q4 « Ce qui compte » | Les valeurs `data-v` de Q3 doivent exister dans `POLE` ; celles de Q4 sont lues par le calcul des communes recommandées (chercher `orleans`, `foret`, `loire`, `train`, `sansvoiture`, `campagne`, `ville`). Renommer en cohérence. |
| `const TXT` (~l. 610) | Une phrase par commune | Écrire, vérifier, nuancer (20 phrases pour l'exemple). |
| `const FORET` (~l. 611) | Communes « en forêt » (critère « La forêt et le canal ») | Remplacer par le critère paysager du territoire (ou supprimer la puce). |
| `const VISITE` (~l. 711) | 7 escales : commune, titre, texte, « plus », affiche, panorama, cadrage (`yaw`, `pitch`), auteur, licence, identifiant Panoramax, position | `scripts/photos.py panoramax` puis `panoramax-prendre` ; à défaut une photo à plat (`pano` vide). |
| `gareInfo` (~l. 951) | Trains vers le pôle et Paris | Adapter les noms des liaisons calculées (`trains` dans territoire.json). |
| `const POLE` (~l. 1060) | Coordonnées des pôles de Q3 | Une entrée par puce de Q3. |
| `const THEMES` (~l. 1135) | 7 thèmes du Quotidien, puces de texte | Réécrire avec les services réels du territoire. |
| `const ILL`, `const INS` (~l. 1179-1189) | Illustrations et faits insolites | 8 à 10 faits vérifiés, source sous chaque fait. |
| `const AVENT`, `const QUIZ` (~l. 1372-1373) | Mode enfants : 10 aventures, 5 questions | Lieux réels, questions vérifiées. |
| `REFERENT_MAIL` | Destinataire des e-mails « Écrire au référent » et « Signaler une erreur » | Boîte fonctionnelle du porteur. |
| Script « VIVANT » (`OU`, `NAV`, `CH`, `PO`) | « En ce moment dans … », émojis des choix | Nom du territoire, émojis des nouvelles puces. |
| `GUIDE-GESTIONNAIRE.md` (dans le dépôt, pas sur le site) | Suivi de chaque nuit, sources branchées, ce que le porteur tient à jour, limites, autonomie, coûts | Nom du porteur, adresse du site existant, sous-adresse, liste des sources et de ce que le porteur tient à jour. |
| Mentions légales (`dialog#mentions`) | Nature du site, éditeur, données personnelles | Porteur, sans mention du réalisateur. |
| `const EN`, `const ENRX` | Version anglaise : dictionnaire (clé = texte français exact) et motifs pour les textes calculés (nombres, dates, communes) ; traduction appliquée aussi aux textes affichés après coup | **Toute phrase française modifiée doit l'être aussi dans sa clé.** Puis `python3 scripts/verifier_anglais.py site` : seuls les noms propres et libellés des données officielles peuvent rester en français. Mentions légales : français seulement (`data-fr-seul`, `lang="fr"`), annoncé en anglais. |
| `<meta http-equiv="Content-Security-Policy">` | Sources autorisées | Ajouter un domaine seulement si le navigateur doit l'appeler. |

### Calculé automatiquement (ne pas réécrire à la main)
- Cadrage et limites de la carte, emprise des tuiles embarquées : `cadreT()` depuis les communes.
- Couleur et nom des EPCI : `data.json > cfg.epci` (depuis `territoire.json > epci`).
- `⟦NC⟧` (nombre de communes) et `⟦NA⟧` (nombre d'adresses) : remplacés à l'affichage, y compris
  dans les textes ajoutés plus tard. Les utiliser plutôt que d'écrire « 20 communes ».
- Couleurs, polices, logo ou emblème : `scripts/appliquer_identite.py` (`identite.md`).

### Encore propre à l'exemple dans le code (à adapter)
- `POLES_T` (~l. 928) : destinations proposées pour le temps de trajet quotidien.
- Fiche commune (~l. 1048) : temps vers trois pôles (`Orléans`, `Châteauneuf`, `Jargeau`).
- Libellé « arrêts Rémi » et lignes Rémi : nom du réseau régional de cars.

Puis `python3 scripts/reperer_restes.py site/index.html` : chaque ligne restante est soit
adaptée, soit gardée volontairement (ex. même réseau régional de cars).

## Photos et visite 360°
- 5 photos d'ambiance (≥ 1600 px de large, en paysage), 7 escales de visite.
- Panoramax : préférer des vues récentes, sans visage ni plaque lisible ; régler `yaw` pour que
  l'affiche à plat montre le sujet ; noter auteur et licence dans `VISITE`.
- Toujours citer : « Photo : Auteur, licence » au plus près de l'image.
