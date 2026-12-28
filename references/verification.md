# Vérifier avant de publier

Rien n'est publié sans les contrôles suivants. Un doute est signalé au porteur, jamais tu.

## Automatique
1. `python3 robot/verifier.py site` → « Contrôle réussi ».
2. `python3 scripts/verifier_site.py site --captures` → « OK » sur ordinateur et téléphone :
   aucune erreur JavaScript, rien de bloqué par la CSP, sauts de mise en page < 0,1,
   une adresse réelle du territoire donne un résultat.
3. `python3 scripts/audit_accessibilite.py site` → aucune non-conformité « critical » ou « serious ».
   Il passe axe-core sur les 7 rubriques, ordinateur et téléphone (320 px), thèmes clair et sombre,
   résultat d'adresse, mode enfants et version anglaise ; et contrôle en plus : défilement horizontal
   à 320 px (RGAA 10.11), texte espacé (10.12), focus visible (10.7), piège au clavier (12.9),
   animations avec « réduire les animations » (13.8), titre par rubrique (8.6), niveaux de titres (9.1).
   Reste connu et accepté : la taille des cibles tactiles des pictogrammes très proches sur la carte
   (critère WCAG 2.2, hors RGAA 4.1) ; le regroupement des pictogrammes le limite.
4. `python3 scripts/reperer_restes.py site/index.html` → plus aucun reste non voulu de l'exemple.
5. `python3 scripts/verifier_anglais.py site` → en anglais, seuls des noms propres et des libellés de données restent en français.
6. Après `appliquer_identite.py` : lire `identite-rapport.md` (contrastes ajustés, polices refusées).
7. `python3 scripts/test_injection.py site` → « Test d'injection réussi ». Il piège toutes les données
   (balises, attributs, liens « javascript: », lien envoyé à un visiteur), parcourt le site dans un vrai
   navigateur et vérifie qu'aucun code ne s'exécute ni ne s'affiche. Environ 5 minutes. À relancer après
   toute modification de `site/index.html`.

7 ter. `python3 scripts/test_robot.py DEPOT` → « Test du robot réussi » (30 s). Pannes simulées : source qui coupe, clé
   refusée, robot muet, page en ligne périmée ou tronquée, historique, bilan du mois, données annuelles anormales.
7 quater. `python3 scripts/test_sources.py DEPOT` → « Test des sources réussi » (30 s). Chaque colonne lue par le robot change
   de nom, puis se vide : la version de la veille doit rester, la colonne être nommée, l'alerte partir aussitôt. À lancer
   après toute modification d'un `maj_*.py` ou de `construire_quotidien.py`.
7 bis. `python3 scripts/test_contenus.py DEPOT` (si les contenus sont tenus dans Grist) → « Test des contenus
   réussi » : page identique quand Grist l'est, pièges écartés et signalés, rencontres et contacts appliqués.

8. `python3 scripts/verifier_recit.py site/index.html --identite outils/identite.json` → aucun cliché ;
   chaque superlatif est prouvé par une source ou retiré ; aucune phrase de commune passe-partout.
   Puis les trois tests humains de `recit.md` : voix haute, lecteur pressé, relecture par des habitants.

## Accessibilité : la partie qu'aucun outil ne vérifie (RGAA 4.1)
Un outil automatique couvre environ un tiers des critères. À faire à la main, sur ordinateur et téléphone :
- **Clavier seul** : tout le parcours (5 questions → guide → carte → adresse → fiche → mentions légales) se
  fait avec Tab, Entrée, Espace, Échap ; l'ordre de passage est logique ; la carte n'est jamais le seul
  moyen d'accéder à une information (la liste de résultats la double).
- **Lecteur d'écran** (NVDA + Firefox, VoiceOver sur iPhone) : nom des boutons, annonce des résultats,
  cartes retournables du territoire insolite (« Retourner la carte » puis réponse), visite 360°
  (le texte de l'escale suffit sans l'image).
- **Alternatives** : chaque photo porteuse d'information a un texte qui dit ce qu'elle apporte ;
  les images décoratives ont `alt=""`.
- **Zoom 200 %** et **400 %** : rien ne se chevauche, rien ne disparaît.
- **Langue** : version anglaise annoncée en anglais ; mots étrangers balisés si nécessaire.
- **Compréhension** : sigles développés, consignes de formulaire claires, messages d'erreur utiles.
- **Déclaration d'accessibilité** : obligatoire pour un site de collectivité (loi du 11 février 2005,
  art. 47). Elle indique l'état de conformité, les non-conformités, un moyen de contact et les voies de
  recours. Rédigée et publiée par le porteur (modèle sur accessibilite.numerique.gouv.fr), avec
  l'audit à l'appui ; un audit externe est recommandé avant de déclarer « totalement conforme ».

## À l'œil (captures)
- Accueil sur téléphone : titre lisible, barre d'onglets en bas, rien ne déborde.
- Carte : contour du territoire, pictogrammes, vue aérienne, boutons 📍 🏠 ⛶.
- Une commune au hasard : textes justes, école et collège de secteur plausibles ; sa page
  `communes/<commune>/` dit la même chose que la carte.
- Mentions légales : porteur, sources et licences, date des données ; aucune mention du réalisateur.
- `GUIDE-GESTIONNAIRE.md` : sources, ce que le porteur tient à jour, coûts. Aucun contenu de gestion sur le site.
- Version anglaise : pas de phrase restée en français dans les rubriques principales.

## Contenus
- Chaque fait insolite a une source vérifiée ; chaque chiffre a sa date.
- Atouts et contraintes présents dans Se loger, Se soigner, Se déplacer.
- Aucun témoignage, portrait ou avis inventé. Crédits photos (auteur, licence) visibles.

## Données personnelles et sécurité
- Aucune donnée personnelle (associations sans dirigeant, entreprises ≥ 10 salariés, offres sans
  contact, soignants comptés sans nom dans les pages par commune).
- Aucune clé dans le dépôt : `grep -rIiE "client_secret|apikey|token" site robot outils` ne renvoie
  que des noms de variables.
- `REFERENT_MAIL` = boîte du porteur (pas l'adresse personnelle de la personne qui a fabriqué le site).
- `robots.txt` et balises « noindex » tant que le porteur n'a pas validé (`pages_indexables.py` sans `--ouvert`).

## Sécurité : ce qui protège le visiteur et le porteur
Le site n'a ni compte, ni mot de passe, ni base de données, ni formulaire enregistré : il n'y a rien à voler.
Le risque réel est ailleurs : qu'une donnée venue d'une source extérieure contienne du code, ou qu'une clé fuite.
Trois barrières indépendantes, chacune suffisante seule (vérifié par `test_injection.py`) :
1. **À l'entrée** : toute donnée chargée passe par `sain()` (page) et `journal.assainir()` (robot) :
   plus de balise, plus de guillemet droit, plus d'adresse « javascript: ».
2. **À l'affichage** : tout texte passe par `esc()`, tout lien issu des données par `lienOK()` (http ou https seulement).
3. **Dans le navigateur** : la politique de contenu (CSP) interdit tout gestionnaire d'événement écrit dans le HTML
   (`script-src-attr 'none'`) et tout appel vers un serveur non prévu. Ne jamais écrire `onclick="…"` dans la page :
   utiliser `addEventListener`.

Règles pour toute évolution :
- une nouvelle donnée affichée = `esc()` ; un nouveau lien = `lienOK()` ; un nouveau fichier chargé = `.then(x=>sain(x))` ;
- côté robot : clé lue par `journal.secret()`, message d'erreur passé par `journal.propre()` (le bilan `etat.json` est public),
  données écrites après `journal.assainir()`, adresse web gardée par `journal.lien()` ;
- tâche de nuit : droits au minimum par étape, actions épinglées sur leur empreinte, aucune valeur calculée collée
  dans une commande (elle passe par une variable), aucun déclencheur `pull_request` (les clés ne doivent jamais
  être accessibles à du code proposé par un inconnu) ;
- un emblème SVG fourni par le porteur est refusé s'il contient du script (`appliquer_identite.py`).

Réglages du compte GitHub, à faire une fois par le porteur (aucun script ne peut le faire à sa place) :
- double authentification sur le compte : c'est la vraie porte d'entrée du site ;
- Settings → Code security : activer « Secret scanning » et « Push protection » (gratuit sur un dépôt public),
  et « Private vulnerability reporting » ;
- Settings → Actions → General : « Allow actions created by GitHub » seulement, et droits par défaut en lecture seule ;
- peu de personnes avec le droit d'écrire dans le dépôt ; une clé vue ailleurs que dans les secrets se renouvelle.

Limites connues de l'hébergement GitHub Pages : pas d'en-têtes HTTP de sécurité réglables (la politique de contenu
est dans la page ; l'interdiction d'affichage dans un cadre n'est pas possible) ; tous les sites d'un même compte
partagent la même adresse de base, donc les mêmes préférences locales du navigateur. Un nom de domaine propre au
site règle ce second point.

## Après publication
- L'adresse publique s'ouvre ; le premier passage du robot est vert ; `etat.json` montre les sources à jour.
- En cas de conflit Git sur `site/*.json` : ne jamais pousser le fichier en conflit ; repartir de la
  version distante, réappliquer la modification, relancer `robot/verifier.py`.

## Les données de la vie quotidienne
`python3 scripts/test_quotidien.py DEPOT` : 35 points sans réseau, puis la cohérence des fichiers du dépôt. À lancer avec
`test_robot.py` avant toute publication. Cas qui ont déjà piégé : l'année en cours a ses douze lignes météo avant d'être finie ;
une virgule oubliée donne une eau à 210 € le m³ ; « population absente » n'est pas une « clé absente ».
