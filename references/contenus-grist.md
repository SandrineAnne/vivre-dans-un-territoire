# Contenus tenus dans Grist : l'espace d'administration sans code

Le site reste un dossier de fichiers statiques. Ce qui doit être modifié par le porteur (textes,
rencontres, contacts, phrases des communes, histoires insolites) vit dans un document Grist, sans code.
Le robot le relit plusieurs fois par jour, contrôle chaque valeur, réécrit la page et la publie.

## Pourquoi ainsi
- **Personne n'ouvre le code pour changer une phrase.** Pas d'espace d'administration à héberger ni à
  mettre à jour, pas de compte à créer sur le site.
- **On ne peut pas casser le site depuis Grist.** Une valeur refusée (balise, lien piégé, texte trop long)
  est écartée et signalée ; le texte déjà en ligne reste. Si la page ne passe pas `verifier.py`, rien
  n'est publié. Si Grist est en panne, le site ne bouge pas : il ne dépend jamais de Grist pour s'afficher.
- **Réversible.** Les textes restent aussi dans la page ; débrancher Grist (vider `doc` dans
  `contenus-grist.json`) laisse le site tel qu'il est.

## Ce qui est branché
| Table Grist | Ce qu'elle pilote sur le site |
|---|---|
| `Textes` | Les blocs marqués `data-c="…"` dans `site/index.html` (35 blocs dans le gabarit : titres et accroches de l'accueil, clôture « Et si c'était ici ? », introductions des rubriques, encadrés de « Travailler ici », témoignages, titre et sources de l'insolite) + `accueil.mots` (mots qui défilent, séparés par « | ») |
| `Communes` | La phrase de la fiche de chaque commune (`TXT`) |
| `Rencontres` | La liste des rencontres à venir, sous l'encadré « Les rencontres des nouveaux venus » ; une rencontre disparaît le lendemain |
| `Contacts` | La liste des contacts sous « Une question ? » et le destinataire du formulaire et du bouton « Signaler une erreur » (`REFERENT_MAIL`) |
| `Insolite` | Les cartes du territoire insolite (`INS`) |

Chaque table a une colonne `Anglais` (ou `…_anglais`) : la traduction alimente la version anglaise ;
vide, la version anglaise montre le français et le bilan le signale.

Restent dans le code (structure plus lourde, rarement modifiée) : thèmes du Quotidien, visite à 360°.

## Où héberger le document Grist
Le robot lit n'importe quelle instance : seule l'adresse `serveur` de `contenus-grist.json` change.

| Porteur | Instance conseillée | À savoir |
|---|---|---|
| Commune de moins de 3 500 habitants, petit EPCI | Grist de l'ANCT (incubateur des territoires, Suite territoriale) | Communes de moins de 3 500 habitants, EPCI de moins de 15 000, ou adhérents d'une structure de mutualisation partenaire ; vérifier sur suiteterritoriale.anct.gouv.fr |
| Service de l'État | Grist interministériel (grist.numerique.gouv.fr) | Ouvert aux agents de l'État, **pas aux collectivités** |
| Département, grande collectivité qui a son instance | Grist de la collectivité | Le document reste chez elle ; ouvrir la lecture au robot (lecture publique ou clé en lecture seule) |
| Association, entente économique, prototype | Grist en ligne (docs.getgrist.com, offre gratuite) | Hébergement par la société Grist Labs : n'y mettre que des contenus publics, ce qui est le cas ici. Offre gratuite (déc. 2026) : 5 000 lignes par document, **3 000 appels d'API par mois pour tout le compte**, historique 30 jours, **deux invités gratuits par document**, dix membres par équipe ; l'offre peut changer |

### Le quota d'appels de l'offre gratuite
Depuis juillet 2026, Grist en ligne compte **3 000 appels par mois pour tout le compte** (5 000 par jour et par document auparavant).
- La tâche des contenus lance `maj_contenus.py site --si-change` : **un appel** demande la date de modification du document ; les cinq
  tables ne sont lues que si elle a bougé. La mise à jour du jour lit toujours tout (6 appels).
- Elle est programmée de 5 h à 23 h, deux fois par heure. GitHub en saute beaucoup ; s'il les honorait tous, un site ferait ≈ 1 300 appels
  par mois. **Deux sites par compte au plus** ; au-delà, un compte par site, une autre instance ou l'offre payante.
- Quota atteint : le site ne bouge pas, le bilan le dit en clair, les textes attendent le mois suivant.
- **Nom du propriétaire** : l'interface de Grist donne à tout lecteur d'un document public le nom du propriétaire de l'espace **personnel** où il
  est rangé. Utiliser un espace d'équipe au nom du porteur. Le robot ne garde que la date.
- **Passer d'un espace personnel à une équipe** : Grist ne déplace pas un document d'un site à l'autre, on le duplique (Partager → Dupliquer le
  document → Organisation ; ne pas cocher « Comme modèle »). La copie change d'identifiant, perd l'accès public et ne se lit qu'à l'adresse de
  l'équipe. Rouvrir l'accès public en lecture, comparer les tables, coller la nouvelle adresse complète dans `contenus-grist.json > doc`,
  vérifier que le site ne change pas, puis seulement retirer l'ancien.

Déménager : télécharger le document (menu ⋯ → Télécharger → .grist), l'importer dans la nouvelle instance,
reposer les verrous et le partage, puis changer `serveur` et `doc` dans `contenus-grist.json`. Si l'instance
n'autorise pas l'accès public en lecture, créer un compte en lecture seule et ranger sa clé dans le secret
GitHub `GRIST_KEY`.

Guide illustré à remettre aux agents et à l'installateur : `PAS-A-PAS-GRIST.md` (à la racine).

## La colonne « Contrôle » : le retour se voit dans Grist
Chaque table a une colonne calculée « Contrôle » qui applique les mêmes règles que le robot, pendant la saisie :
`✔ conforme : publié sous 24 h`, `⚠ conforme · anglais à traduire`, `⚠ vide : le site garde le texte actuel`,
`⛔ refusé : balise ou code`, `⛔ position manquante : non affichée`, `— passée : n'apparaît plus`…
Rouge pour ce qui est refusé, orange pour ce qui est à vérifier, vert pour ce qui passe. L'agent n'a pas
besoin d'aller sur GitHub. Les formules sont dans `assets/grist/contenus-schema.json` : toute règle modifiée
dans `robot/maj_contenus.py` l'est aussi là, et `scripts/test_contenus.py` doit rester vert.

## Mise en place pour un nouveau territoire
**Le plus simple : une commande.**
`python3 scripts/creer_base_contenus.py DEPOT "Vivre dans … — contenus du site"` (options `--serveur` pour une
autre instance que Grist en ligne, `--espace ID`, `--simulation` pour voir sans rien envoyer). Il demande la clé
d'API Grist (Profil → Clé d'API), ne l'écrit nulle part, puis :
1. crée le document avec les 5 tables, leurs types, la colonne « Contrôle » et ses couleurs ;
2. le remplit avec les textes actuels de la page et la liste complète des communes ;
3. nomme les pages, masque les colonnes techniques (`Cle`, `Ordre`), pose les verrous ;
4. ouvre la lecture publique et écrit `contenus-grist.json`.
Une étape que l'instance refuse (couleurs, verrous ou partage public selon les droits) est signalée avec le
geste à faire à la main ; le reste continue. Le script a été testé contre un serveur Grist simulé : à la première
création réelle sur une nouvelle instance, vérifier dans Grist les couleurs, les verrous et le partage.

**Avec le connecteur Grist d'un assistant** : `python3 scripts/contenus_vers_grist.py DEPOT` écrit
`contenus-grist/contenus.json` (et un CSV par table) ; l'assistant crée les tables d'après
`assets/grist/contenus-schema.json` (types, formules, couleurs, verrous), ajoute les lignes, puis vérifie
qu'elles reprennent la page mot pour mot (le robot lancé sur cette réponse ne doit réécrire aucun bloc).

**À la main** : importer chaque CSV comme nouvelle table, régler les types (Date, Interrupteur, Numérique,
Choix), copier les formules « Contrôle » du schéma, masquer `Cle` et `Ordre`, poser les verrous (Règles
d'accès, pour tout non-propriétaire : `-S` sur tout le document ; `Textes` : `Cle, Emplacement, Ordre` non
modifiables et ni ajout ni suppression ; `Communes` : `Commune` non modifiable et ni ajout ni suppression),
partager en lecture publique, renseigner `contenus-grist.json` (`serveur`, `doc`).

**Ensuite, dans tous les cas**
- `python3 scripts/generer_workflow.py …` : publication plusieurs fois par jour (`.github/workflows/contenus.yml`, bouton
  « Run workflow » pour publier tout de suite) et étape ajoutée au robot de nuit.
- `python3 scripts/test_contenus.py DEPOT` puis, sur GitHub, « Run workflow » sur « Contenus (Grist) et
  publication » : le récapitulatif doit dire « rien n'a changé dans Grist ».
- Inviter les éditeurs (Partager → Éditeur) ; sur Grist en ligne gratuit, deux invités par document.
- Contacts : remplacer toute adresse nominative par une adresse de service ; cocher « Reçoit les messages du site ».

## Règles
- **Aucune donnée personnelle dans Grist** : contacts = fonctions et adresses de service, jamais un nom ni une
  adresse nominative ; témoignages réels seulement avec accord écrit.
- Les textes suivent `recit.md` ; chaque fait de l'insolite a sa source (colonne `Source`).
- Ajouter un bloc modifiable : poser `data-c="rubrique.nom"` sur un élément dont le contenu est du texte simple,
  ajouter la ligne dans `Textes` (en propriétaire) et dans `scripts/outils/emplacements.json`.
- Le robot écrit en texte simple échappé (`html.escape`) et le bloc JSON avec `<`, `>`, `&` encodés ; la page
  repasse tout par `esc()` et `lienOK()`.
