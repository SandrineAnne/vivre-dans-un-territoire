# Reproduire pour un autre territoire : tout ce qu'il faut savoir avant, pendant, après

Pour une intercommunalité, un pays, une agence d'attractivité, un syndicat mixte, un club d'entreprises, une agence
d'intérim. À lire en entier avant de décider (15 minutes). Vérifié le 24 décembre 2026 ; les offres commerciales et les
conditions d'accès changent : relire les pages citées avant de s'engager.

**En bref.** 0 € d'hébergement et de données pour un site d'intérêt général. Une à trois semaines de calendrier, dont trois à
six jours de travail réel, surtout pour les textes. Un référent qui répond : c'est le vrai coût, et ce qui fait la différence.

## 1. Est-ce pour vous ?

| Vous êtes… | Ça marche tel quel | Ce qui change pour vous |
|---|---|---|
| **Intercommunalité, pays, PETR** | Oui, c'est le cas prévu | Obligations d'un site public : accessibilité, mentions légales, marque de la collectivité |
| **Commune seule** | Le site couvre son intercommunalité ; on entre par la commune | Se mettre d'accord avec l'intercommunalité : un site pour tous vaut mieux que vingt |
| **Agence d'attractivité, office de tourisme** | Oui | Accord écrit pour chaque marque. Financée en majorité par le public, elle a les obligations d'accessibilité d'une collectivité (loi du 11 février 2005, article 47) |
| **Syndicat mixte, département, région** | Un site par bassin de vie, pas un seul grand site | Un dépôt par territoire, horaires de passage décalés, une seule équipe pour suivre les fiches d'alerte |
| **Club ou entente d'entreprises** | Oui, comme dans le Pays Giennois | Désigner qui répond aux messages ; `robot/adherents.txt` peut mettre ses offres en avant |
| **Agence d'intérim, cabinet de recrutement, promoteur** | Le code, oui ; l'hébergement et les offres, non | Voir l'encadré ci-dessous |

> **Structure privée à but commercial : cinq points à régler d'abord**
> 1. **Pas GitHub Pages** : son règlement l'interdit pour un site qui sert surtout à conclure des affaires. Prendre un hébergeur
>    de fichiers statiques (§ 6). GitHub Actions peut rester pour le robot.
> 2. **La licence EUPL 1.2 autorise l'usage commercial, à une condition** : le site modifié et mis en ligne garde la même licence et
>    son code reste accessible. On vend un service, pas l'exclusivité.
> 3. **Les offres de France Travail** ont leur propre licence : la lire et la faire valider avant tout affichage.
> 4. **Ne jamais ressembler à un site officiel** : ni logo, ni marque, ni nom de collectivité qui le laisse croire. Dire dès
>    l'accueil qui édite le site et pourquoi.
> 5. **Rien sur les candidats** : l'outil ne recueille aucun CV. En ajouter est un autre projet (RGPD, information, durées).

**Ce que l'outil ne sait pas faire** : un territoire à cheval sur plusieurs départements demande un complément (`construire.py` lit
les fichiers d'un seul département). L'outre-mer, Paris, Lyon et Marseille n'ont pas été essayés. Un site de tourisme ou une
bourse au logement sont d'autres métiers.

**Ce qui a été essayé** : deux sites complets (Loges, 20 communes ; Pays Giennois, 50 communes), une construction de
12 communes du Loir-et-Cher, la vie quotidienne sur 16 communes du Finistère (prix de l'eau : 16 sur 16), la préparation
automatique dans l'Ain, le Finistère et le Loiret.

## 2. Le chemin, étape par étape

| Quand | Quoi | Qui | Temps |
|---|---|---|---|
| Jour 1 | `python3 scripts/commencer.py DEPOT/outils SIREN --bmo /tmp/cache` : brouillons de réglages et liste `a-faire.md` | la personne qui fabrique | 10 minutes |
| Jour 1 | Demander les accès (§ 3) et les accords de marque | le porteur, à son nom | 1 heure, puis attente |
| Jour 1 ou 2 | Construire les données, l'identité (`SKILL.md`, étapes 2 à 4) | la personne qui fabrique, avec ou sans IA | ½ journée |
| Semaine 1 | Textes, communes, histoires insolites (`recit.md`) | le territoire | 1 à 3 jours |
| Semaine 1 | Robot, document Grist, contrôles (étapes 6 à 8) | la personne qui fabrique | ½ journée |
| Semaine 2 | Relecture par des habitants et des maires, sur téléphone | le territoire | 1 jour |
| Semaine 2 ou 3 | Accessibilité, mentions légales, ouverture aux moteurs de recherche | le porteur | ½ à 1 jour |

Tant que le porteur n'a pas validé, le site reste invisible des moteurs de recherche (« noindex »).

## 3. Les accès

| Accès | Coût | Délai | Sans lui |
|---|---|---|---|
| Compte GitHub « organisation » au nom du porteur, deux administrateurs | 0 € | 10 minutes | rien n'est publié |
| **DATAtourisme** (sorties, balades, producteurs) | 0 € | quelques jours | rubrique sorties vide |
| **France Travail** : agences, entreprises qui recrutent, événements | 0 € | création d'une application sur francetravail.io | rubrique emploi réduite au bassin |
| **France Travail : offres d'emploi détaillées** | 0 € | **non garanti** : la fiche de data.gouv.fr classe cette API en accès **restreint** (« analyse de sécurité »), sur demande à francetravail.io/contact | le site dit « en attente » et renvoie vers francetravail.fr |
| Document Grist des contenus | 0 € | 15 minutes | les textes se modifient dans le code |

Toutes les autres sources sont ouvertes, sans clé. Les clés vont **uniquement** dans les secrets GitHub, au nom du porteur
(boîte de service, jamais le compte d'un agent). Ne jamais bâtir le projet sur la promesse des offres d'emploi.

## 4. Les données : ce qui vient tout seul, ce qui se branche

**Rien à faire, partout en France métropolitaine** : adresses, écoles, santé, loyers, prix de vente, eau, taxe foncière, population,
météo, étés 2050, cantines, fermes bio, carburants, entreprises, associations, risques, éclairage nocturne, métiers recherchés.

**À brancher pour chaque territoire** (`commencer.py` cherche et propose) :

| Donnée | Où | Si elle manque |
|---|---|---|
| Horaires de cars et de trains | transport.data.gouv.fr ; sinon la région | pas de temps de trajet |
| Bassins d'emploi | codes de l'enquête Besoins en main-d'œuvre | pas de rubrique « emploi du conjoint » |
| Bruit des grands axes | direction départementale des territoires. Publication **inégale** : trouvée pour l'Ain, le Finistère, le Loiret, le Loir-et-Cher ; rien pour la Nièvre, le Nord, la Haute-Garonne | la ligne disparaît |
| Qualité de l'air par commune | association régionale agréée | la ligne disparaît |
| Fibre | fichier de l'Arcep, à choisir à la main | la ligne disparaît |

**Une donnée absente ne s'invente pas et ne se cache pas** : la ligne disparaît, ou le site dit qui interroger.

## 5. Le suivi : qui surveille quoi, à quel rythme

| Rythme | Ce qui se passe | Qui agit |
|---|---|---|
| **Plusieurs fois par jour** | textes, rencontres et contacts tenus dans Grist, publiés dans la journée | personne |
| **Chaque jour** | sorties, emploi, santé, carburants, entreprises, air, cantines, fermes ; contrôle, publication, vérification de la page en ligne | personne |
| **Chaque semaine** | prix de l'eau | personne |
| **Chaque mois** | nuit, garde d'enfants, métiers ; bilan d'une page par courriel | lire le bilan : 5 minutes |
| **À chaque édition** | population, taxe foncière, année météo : reprises et annoncées | lire l'annonce |
| **Rentrée et mi-décembre** | horaires de cars et de trains, dont la validité **expire** ; carte scolaire | relancer la construction : ½ journée |
| **Une fois par an** | loyers et origine des nouveaux habitants : l'adresse du fichier change | ½ journée |
| **Tous les cinq ans environ** | bruit | relancer avec `--bruit` |

GitHub ne garantit aucune heure : le robot est programmé quatre fois par jour, un seul passage travaille. Ne promettez jamais
« chaque matin à 6 h », dites « chaque jour ».

**Les alertes.** Une source en panne garde sa dernière version valide. Après deux jours d'échec, une fiche s'ouvre dans GitHub (Issues)
avec la raison et le geste à faire, puis se ferme seule. Une baisse anormale est refusée. Si le robot se tait 36 heures, une
autre tâche prévient. **Pour recevoir ces alertes par courriel, chaque gestionnaire doit cliquer sur Watch → Custom → Issues** dans le dépôt.

| Rôle | Tâche | Temps |
|---|---|---|
| **Référent accueil** (indispensable) | répond aux messages, tient rencontres et contacts, corrige les textes | selon le nombre d'arrivants |
| **Suivi technique** (agent, prestataire ou syndicat numérique) | lit les fiches, fait les reprises annuelles | 5 minutes par semaine, 1 à 2 jours par an |
| **Suppléant** pour chacun | sait où sont les accès | une heure de passation |

## 6. L'hébergement

Le site est un dossier de fichiers : ni serveur, ni base de données. Il se pose partout.

| Solution | Coût | Pour qui | À savoir |
|---|---|---|---|
| **GitHub Pages** (réglage d'origine) | 0 €, dépôt public | collectivité, association, démonstration | Usage non commercial ; 1 Go par site ; 100 Go de trafic par mois (limite souple), soit environ 2 000 visites par jour. Entreprise américaine : le site ne contient que des données publiques, mais l'adresse IP des visiteurs passe par elle ; le dire dans les mentions légales |
| **Serveur web du porteur** | déjà payé | collectivité dotée d'une DSI | Copier `site/`. Pour garder la mise à jour : le robot écrit dans le dépôt, le serveur vient y chercher les fichiers |
| **Hébergeur français de sites statiques** | quelques euros par mois en général, à vérifier | structure privée, exigence de souveraineté | Idem. HTTPS obligatoire (installation sur téléphone, usage hors ligne) |

- **Une adresse à soi** (`vivre.votre-territoire.fr`) : 0 € si vous avez déjà le nom de domaine, sinon 10 à 15 € par an. À décider
  **avant** d'imprimer un QR code.
- **Le robot sans GitHub** : ce sont des scripts Python sans bibliothèque à installer. Ils tournent sur tout ordinateur capable de lancer une tâche
  chaque jour (GitLab, serveur interne). Les fiches d'alerte sont alors à remplacer par un courriel.
- **Déménager** : `GUIDE-GESTIONNAIRE.md` du site produit et `robot-et-autonomie.md`.

## 7. Grist, l'espace d'administration

Une commande crée le document (`contenus-grist.md`). Pour les agents : `PAS-A-PAS-GRIST.md`.

| Porteur | Où l'ouvrir |
|---|---|
| Commune de moins de 3 500 habitants, EPCI de moins de 15 000, ou adhérent d'une structure de mutualisation partenaire | Suite territoriale de l'ANCT ; vérifier l'éligibilité sur suiteterritoriale.anct.gouv.fr |
| Service de l'État | grist.numerique.gouv.fr. **Il n'est pas ouvert aux collectivités** |
| Collectivité qui a son propre Grist | le sien |
| Tous les autres | Grist en ligne, offre gratuite (docs.getgrist.com), ou un Grist installé chez soi (logiciel libre) |

**Limites de l'offre gratuite** (elles ont baissé en juillet 2026) : 5 000 lignes par document, deux invités par document, dix
membres par équipe et surtout **3 000 appels par mois pour tout le compte**, documents confondus. Le robot les ménage : un appel par
passage tant que le document n'a pas changé. Même si GitHub honorait tous les passages demandés, un site resterait autour
de 1 300 appels par mois. **Deux sites par compte au plus** ; au-delà, un compte par site ou une autre instance.

- **Ouvrir le document dans un espace d'équipe au nom du porteur**, pas dans l'espace personnel d'un agent : quand un document
  personnel est public, le **nom de son propriétaire** est lisible par tous à travers l'interface de Grist.
  Déjà ouvert au mauvais endroit ? La marche à suivre est dans `contenus-grist.md` (dupliquer, rouvrir l'accès, rebrancher, puis retirer l'ancien).
- Rien que des contenus déjà publics : fonctions et adresses de service, aucun nom.
- Si Grist s'arrête, le site ne bouge pas : seules les modifications attendent.

## 8. Ce que ça coûte

| Poste | Reprendre soi-même | Avec un prestataire (ordre de grandeur) |
|---|---|---|
| Hébergement, robot, données, clés, polices, cartes | 0 € | 0 € : ne pas accepter qu'on les facture |
| Nom de domaine | 0 à 15 € par an | idem |
| Mise en route | 3 à 6 jours d'agent | 10 000 à 25 000 € HT |
| Vie courante | 5 minutes par semaine, 1 à 2 jours par an | 5 000 à 10 000 € HT par an |
| Assistant d'IA pour fabriquer (facultatif) | l'abonnement que vous avez déjà ; le site, lui, n'en utilise aucune | idem |
| Audit d'accessibilité externe (facultatif) | auto-évaluation : 1 à 2 jours | sur devis |
| **Référent accueil** | **le vrai coût**, et le vrai service rendu | non délégable |

Comment lire un devis, et quoi exiger : `robot-et-autonomie.md`, « Repères pour lire une offre ».

## 9. Le droit, sans jargon

Repères de travail, pas un avis juridique : faire relire par votre service juridique ou votre délégué à la protection des données.

- **Code** : EUPL 1.2. Usage, copie et modification libres, commerce compris ; un site modifié et mis en ligne garde la licence, les
  mentions d'auteurs et un code accessible.
- **Données** : Licence Ouverte (citer la source et la date) ; OpenStreetMap et certains horaires en **ODbL** (citer, et partager à
  l'identique une base dérivée). Le site affiche ces mentions : ne pas les retirer.
- **France Travail** : conditions propres ; **aucune offre n'est transmise à une IA** (engagement pris pour ces sites, à garder).
- **Mentions légales** : éditeur, directeur de la publication, hébergeur, adresses et téléphones (loi du 21 juin 2004, article 1-1).
- **Accessibilité** : pour un organisme public, ou privé d'intérêt général financé surtout par le public, déclaration d'accessibilité,
  schéma pluriannuel et mention « conforme / non conforme » sur l'accueil (loi du 11 février 2005, article 47). Les entreprises
  y sont soumises au-delà d'un chiffre d'affaires fixé par décret. Le contrôle automatique ne vaut pas audit.
- **Données personnelles** : le site n'en enregistre pas. Associations, sociétés et soignants suivent des règles strictes
  (`sources.md`, `SKILL.md`) : ne pas les assouplir pour « enrichir ». Le formulaire ouvre la messagerie du visiteur ; les courriels reçus,
  eux, relèvent de votre registre des traitements.
- **Marques et logos** : accord écrit, toujours. Photos : auteur et licence cités.

## 10. Durer, transmettre, arrêter

- **Deux administrateurs** et la double authentification sur GitHub ; propriétaire du Grist et des clés : le porteur.
- **Avant de quitter le projet** : transférer le dépôt (Settings → Transfer ownership) et le document Grist, refaire les clés, montrer une
  fiche d'alerte au suivant.
- **Reprendre les améliorations du commun** : `site/lib/vie.js`, `site/lib/vie.css`, `robot/` et `construire_quotidien.py`
  sont identiques partout ; ce qui est propre au territoire tient dans ses réglages et ses textes. Les recopier depuis ce dépôt, lire
  `CHANGELOG.md`, relancer les contrôles.
- **Rendre** : une source qui change, un territoire de plus, une correction : ouvrir une « issue » ou une demande de fusion.
- **Arrêter proprement** : désactiver les tâches (Actions), remplacer l'accueil par une page qui renvoie vers le référent, révoquer
  les clés, garder le dépôt en archive. Un site figé qui a l'air vivant trompe ses visiteurs.

## 11. La liste avant d'ouvrir au public

- [ ] Un référent et un suppléant, une boîte de service qui répond.
- [ ] `a-faire.md` vide ; aucun reste de l'exemple (`reperer_restes.py`).
- [ ] Textes relus par des habitants et des maires ; aucun témoignage inventé.
- [ ] Accords écrits pour les marques, les logos, les photos.
- [ ] Tous les contrôles d'`AGENTS.md` au vert ; test au clavier et sur un vrai téléphone.
- [ ] Mentions légales et déclaration d'accessibilité complètes.
- [ ] Trois jours de robot sans alerte ; chaque gestionnaire a réglé Watch → Issues et reçu un courriel d'essai.
- [ ] Dépôt, clés et document Grist au nom du porteur.
- [ ] Puis seulement : `pages_indexables.py … --ouvert`.
