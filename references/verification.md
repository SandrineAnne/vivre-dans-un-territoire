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

## Accessibilité : la partie qu'aucun outil ne vérifie (RGAA 4.1)
Un outil automatique couvre environ un tiers des critères. À faire à la main, sur ordinateur et téléphone :
- **Clavier seul** : tout le parcours (5 questions → guide → carte → adresse → fiche → Coulisses) se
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
- Coulisses : sources, état des données, coûts, porteur ; aucune mention du réalisateur.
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

## Après publication
- L'adresse publique s'ouvre ; le premier passage du robot est vert ; `etat.json` montre les sources à jour.
- En cas de conflit Git sur `site/*.json` : ne jamais pousser le fichier en conflit ; repartir de la
  version distante, réappliquer la modification, relancer `robot/verifier.py`.
