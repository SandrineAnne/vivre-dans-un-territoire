# Vivre dans un territoire — un portail d'accueil prêt à l'emploi, en commun numérique

<p align="center">
<a href="https://sandrineanne.github.io/vivre-dans-les-loges/"><img src="https://sandrineanne.github.io/images/boutons/ouvrir.png" width="200" alt="Ouvrir un site d'exemple, sans compte"></a>
<a href="https://sandrineanne.github.io/ecrire/?outil=vivre"><img src="https://sandrineanne.github.io/images/boutons/aide.png" width="200" alt="Poser une question sur une carte postale"></a>
</p>

<p align="center"><b>Première visite ici ?</b> Rien à comprendre, rien à casser, pas de compte à créer. <a href="https://sandrineanne.github.io/premiere-visite/">GitHub, en deux minutes</a></p>

![Vivre dans un territoire : le portail d'accueil des nouveaux habitants, construit à partir des données publiques](docs/apercu-social.png)

Un outil **prêt à l'emploi**, ouvert et gratuit, pour qu'une intercommunalité, un pays ou un bassin
d'emploi publie son propre portail d'accueil des nouveaux habitants et salariés, **à partir des données
publiques**, sans prestataire obligatoire, sans abonnement, et en restant maître de son site.

Le code, les données, le robot quotidien, les contrôles, l'espace d'administration sans code (Grist) et la
méthode sont faits. Ce qui reste au territoire, c'est ce qu'aucun outil ne peut faire à sa place : ses textes, son identité, un référent
qui répond (voir « Prêt à l'emploi : ce qui reste à faire »).

> 🔵 **Kit à adapter.** Le site, les données et le robot sont prêts. Raconter le pays, le robot ne sait pas faire : les textes et l'identité reviennent au territoire.
>
> Un défaut, une idée ? [Écrire une carte postale](https://sandrineanne.github.io/ecrire/?outil=vivre), sans compte, ou [ouvrir un ticket](https://github.com/SandrineAnne/vivre-dans-un-territoire/issues) (compte GitHub gratuit nécessaire) : une correction peut arriver le jour même. [Ce que veut dire cet état](https://sandrineanne.github.io/#ou-en-sont-les-outils).
>
> **DSI, OPSN, intercommunalité ?** [L'installer chez soi, ou le refaire à son nom](https://sandrineanne.github.io/reprendre/#vivre).

Exemples en ligne (démonstrations, en attente de validation par les territoires concernés) :
- Vivre dans la Communauté de communes des Loges — https://sandrineanne.github.io/vivre-dans-les-loges/
- Vivre dans le Pays Giennois — https://sandrineanne.github.io/vivre-pays-giennois/

## Vous voulez le vôtre ? Lisez d'abord ceci

👉 **[Reproduire pour un autre territoire](references/reproduire.md)** : tout ce qu'une intercommunalité, une agence d'attractivité, un
syndicat, un club d'entreprises ou une agence d'intérim doit savoir avant de se lancer.

| La question | La réponse courte |
|---|---|
| **Combien ça coûte ?** | 0 € d'hébergement et de données ; 3 à 6 jours d'agent ; un référent qui répond |
| **Combien de temps ?** | Une à trois semaines de calendrier |
| **Par où commencer ?** | `python3 scripts/commencer.py DEPOT/outils SIREN` : écrit les réglages et la liste de ce qui reste à faire |
| **Qui met à jour ?** | Le robot, chaque jour ; il prévient quand une source flanche |
| **Et les textes ?** | Dans Grist, comme dans un tableur, sans code |
| **Où l'héberger ?** | GitHub Pages pour un usage non commercial ; tout hébergeur de fichiers sinon |
| **Une structure privée ?** | Oui, sous conditions : hébergement ailleurs, même licence, ne jamais passer pour un site officiel |
| **Partout en France ?** | En métropole. Horaires, bruit et air se branchent selon le département ; ce qui manque disparaît de l'écran |

## Nouveau : la question que se pose vraiment un candidat

Un futur salarié ne connaît aucune adresse ici. Il se demande ce qu'il gagne, ce qu'il perd, et si l'autre
poste ne serait pas mieux. L'accueil commence donc par trois réponses (où il vit, où serait le poste,
avec qui il viendrait) et montre **ce qui change**, sources à l'appui :

![De Palaiseau à Tigy : le loyer et la facture d'eau d'abord, puis une journée sur place](docs/comparaison.webp)

- **Son pouvoir d'achat, en premier** : le loyer commune à commune, puis « ce que le loyer ne dit pas » : la facture
  d'eau et d'assainissement d'un an, le taux de la taxe foncière.
- **Une journée ici** : le soleil avance dans le ciel, un moment et un chiffre à la fois. 7 h, le calme et l'air ; midi, la
  cantine ; 17 h, la lumière ; 19 h, les fermes et les marchés d'à côté. Le détail et la source s'ouvrent si on les demande.

![Une journée à Tigy : 7 h, midi, 17 h, 19 h](docs/journee.webp)

- **Et vos passions ?** La marche, la photo, le chant, le bénévolat… On en choisit trois, le territoire répond : les clubs,
  les lieux et les balades les plus proches. On ne déménage pas sans elles.

![Trois passions choisies, trois réponses : associations, lieux et balades autour de Tigy](docs/passions.webp)

- **Ceux qui ont fait le même chemin** : combien de personnes de sa région se sont installées ici en un an.
- **L'emploi de son conjoint**, métier par métier, et **la garde des tout-petits**.
- **Sa future nuit** : la lumière mesurée par satellite chez lui et ici. Toute l'interface passe en nuit
  étoilée ; le paysage dessiné est rural, adapté à la taille de la commune et à la présence du fleuve.
- **« À savoir avant de dire oui »** : la voiture, la gare, l'hôpital, le médecin. Le site ne cache rien.
- **« Vous hésitez avec un autre poste ? »** : les trois communes côte à côte, avec les mêmes sources, même
  quand l'autre gagne.
- Un lien à envoyer à son conjoint. Il ne contient que des codes de communes et les passions choisies ; rien n'est
  envoyé ni enregistré.

![Votre future nuit : le paysage d'ici sous le ciel de Châteauneuf-sur-Loire](docs/future-nuit.webp)

À essayer : [de Palaiseau à Tigy](https://sandrineanne.github.io/vivre-dans-les-loges/#accueil?o=91477&p=45324&ici=45324&f=famille) ·
[de Palaiseau à Gien](https://sandrineanne.github.io/vivre-pays-giennois/#accueil?o=91477&p=45155&ici=45155&f=famille) ·
[la future nuit](https://sandrineanne.github.io/vivre-dans-les-loges/#nuit)

## Le faire vivre sans savoir coder

Le site se tient tout seul : les données se mettent à jour chaque jour, contrôlées. Et ce qui doit être
écrit par le territoire (textes, dates des rencontres, contacts, phrases des communes, histoires
insolites) se modifie **dans un document Grist, comme dans un tableur**. Personne n'ouvre le code.

![Le document Grist des contenus : une ligne par bloc du site, le texte, la colonne Contrôle, l'anglais](docs/grist-contenus.webp)

- **Une ligne par bloc du site**, le texte en français, sa traduction anglaise.
- **Une colonne « Contrôle »** qui répond pendant la saisie : ✔ conforme, ⚠ à vérifier, ⛔ refusé.
- **En ligne dans la journée**, ou tout de suite avec un bouton : le robot relit le document, contrôle chaque valeur et publie.
- **Impossible de casser le site** : une saisie refusée est écartée, le texte en ligne reste ; une page
  abîmée à la main n'est jamais publiée ; une panne de Grist ne change rien à l'affichage.
- **Créé d'une commande** : `python3 scripts/creer_base_contenus.py` construit le document (tables,
  contrôles, couleurs, verrous) et le remplit avec les textes du site. Grist en ligne gratuit suffit ;
  le document se déménage vers le Grist d'une collectivité en changeant une ligne.

Exemple : [le document des contenus de « Vivre dans les Loges »](https://vivre.getgrist.com/k3Tykrvu8uwm/Vivre-dans-les-Loges-contenus-du-site)
(en lecture).

👉 **[Le pas à pas illustré](PAS-A-PAS-GRIST.md)**, pour les agents (modifier un texte, annoncer une rencontre,
lire la colonne Contrôle) et pour la personne qui installe (créer le document en 15 minutes).

## Focus : les données

C'est la valeur du commun : **41 sources publiques**, gratuites et citées, réassemblées pour répondre à
la question d'un nouvel arrivant (« si j'habite à cette adresse, qu'est-ce que j'ai autour de moi ? »).

![Le circuit des données : sources ouvertes, robot quotidien, ce que voit l'habitant, ce qu'aucune donnée ne dit](docs/donnees.png)

| Ce que l'habitant obtient | Données publiques utilisées | Fraîcheur |
|---|---|---|
| Recherche de son adresse | Base adresse nationale | à la construction |
| École la plus proche, collège de secteur, effectifs, résultats | Éducation nationale (annuaire, carte scolaire, résultats) | à la construction (chaque année) |
| Médecins, soignants, pharmacies, hôpitaux | Annuaire santé (Assurance maladie), FINESS | **chaque jour** |
| Cars, trains, temps de trajet | GTFS du réseau régional et SNCF | à la construction |
| Prix des maisons vendues, loyers | DVF (DGFiP), carte des loyers de l'État | 1 à 2 fois par an |
| **La comparaison « avant / après »** avec n'importe quelle commune de France : loyer, lumière la nuit, garde d'enfants | Carte des loyers, Cerema (satellite VIIRS), Caf | chaque année |
| **Le pouvoir d'achat au-delà du loyer** : prix de l'eau et de l'assainissement, taxe foncière, toute la France | Observatoire SISPEA (OFB), DGFiP | chaque semaine ; à chaque édition |
| **Une journée ici** : bruit des grands axes, qualité de l'air, cantines et part de bio, soleil, pluie, chaleur, étés vers 2050, fermes et marchés | Préfecture (DDT), Atmo, « ma cantine », Météo-France, Agence Bio, DATAtourisme | air, cantines, fermes : **chaque jour** ; le reste à chaque édition |
| Ses passions : clubs, lieux et balades à moins de 15 km | Répertoire national des associations, DATAtourisme, OpenStreetMap | avec leurs sources |
| Habitants et évolution sur six ans | Insee, populations communales | à chaque édition, reprise toute seule |
| Combien de personnes ont fait le même chemin | Insee, migrations résidentielles | chaque année |
| Les métiers que les employeurs du bassin peinent à recruter | France Travail, enquête Besoins en main-d'œuvre | chaque année |
| Fibre, eau du robinet, risques, étiquettes énergie | Arcep, Hub'eau, Géorisques, ADEME | à la construction |
| Services publics et horaires | Annuaire de l'administration (service-public.fr) | à la construction |
| Commerces, sport, culture, bornes, défibrillateurs | OpenStreetMap (© contributeurs, ODbL) | à la construction |
| Associations | Répertoire national des associations | à la construction |
| Sorties, balades, producteurs | DATAtourisme (offices de tourisme) | **chaque jour** |
| Agences, entreprises qui recrutent, événements emploi | France Travail (API) | **chaque jour** |
| **Offres d'emploi en cours sur le territoire** | API « Offres d'emploi v2 » de France Travail | **chaque jour, dès que France Travail accorde l'accès** ⏳ |
| Carte et vue aérienne | IGN (Plan IGN, orthophotos) | intégrée puis en direct |

> **⏳ À demander dès le premier jour : l'accès à l'API « Offres d'emploi » de France Travail.**
> C'est la donnée que les nouveaux salariés et leurs conjoints attendent le plus, et la seule qui ne
> s'ouvre pas en un clic : en décembre 2026 l'accès est **restreint** (« analyse de sécurité »), sur demande, sans garantie. Tant qu'il n'est pas
> accordé, le site l'affiche clairement (« En attente de l'accès ») et renvoie vers francetravail.fr ;
> le reste de la rubrique emploi (entreprises qui recrutent, événements, agences, chiffres du bassin)
> fonctionne déjà. Une fois l'accès obtenu, une seule variable à régler et les offres s'affichent la
> nuit suivante (intitulé, entreprise, contrat, commune, date, lien pour postuler ; aucun contact de
> recruteur, aucune offre transmise à une IA). Marche à suivre : `references/robot-et-autonomie.md`.

**Qualité, sans illusion.** Chaque jour, le robot contrôle avant de publier, refuse une baisse anormale ou une source qui a changé de forme, réessaie une source
en panne, vérifie que la page en ligne est la bonne et prévient les gestionnaires si une source échoue deux jours
de suite. La fiabilité des 30 derniers jours est visible par tous dans « Coulisses ». **Chaque mois**, un bilan d'une
page arrive par courriel : jours sans panne, changements repris, ce qu'il reste à faire, nouvelles éditions à
reprendre. Et si le robot lui-même se tait 36 heures, une fiche le signale. Une nouvelle édition (population de l'Insee,
taux de taxe foncière, année météo complète) est reprise toute seule et annoncée. Un programme arrêté en route est signalé aussi.
Quand le terrain va plus vite que la source (une pharmacie qui déménage), le référent saisit une
correction locale ; le robot vérifie chaque jour si la source officielle a rattrapé son retard.

**Ce que les données ne disent pas** : quels médecins prennent de nouveaux patients, les places libres en
crèche, les logements à louer à l'année. Le site le dit franchement et renvoie vers un référent humain.

**Rendre les données** : les erreurs repérées sont à signaler aux producteurs (annuaire santé, FINESS,
OpenStreetMap…) et le fichier des communes du site peut être republié sur data.gouv.fr. Un commun
s'enrichit dans les deux sens.

Détail des accès, licences et pièges : `references/sources.md` ; risques et entretien : `references/dependances.md`.

## En images

**Une adresse, et tout s'affiche** : école et collège de secteur, santé, trajets, prix, risques, fibre.
La carte montre le contour du territoire, des pictogrammes regroupés, le Plan IGN et la vue aérienne.

![La carte : contour du territoire, écoles, santé, transports, sur le Plan IGN](docs/carte.webp)

**Sur téléphone d'abord**, avec mode sombre et barre d'onglets en bas.

![Trois écrans sur téléphone : les trois questions de l'accueil, le loyer et la facture d'eau, une journée à Tigy](docs/telephones.webp)

**Un guide du gestionnaire, hors du site** : d'où vient chaque donnée, ce qu'il reste à tenir à la main,
les limites, les coûts réels et le suivi de chaque jour, source par source, sont dans le dépôt
(`GUIDE-GESTIONNAIRE.md`). Un site statique est entièrement public : rien de destiné aux gestionnaires
n'y est mis. Les visiteurs ne voient que les mentions légales, les sources et la date des données.

**Travailler ici** : entreprises qui recrutent et événements emploi repris chaque jour de France Travail ;
les offres d'emploi s'afficheront ici dès que l'accès à l'API sera accordé.

![La rubrique emploi : offres d'emploi en attente de l'accès à l'API, entreprises qui recrutent le plus souvent](docs/emploi.webp)

**Le territoire insolite** : des faits vérifiés et sourcés, sous forme de cartes à retourner.

![Le territoire insolite](docs/insolite.webp)

**Même code, autre identité** : la couche « données » est commune, la couche « identité » appartient au
territoire. Ici, l'essai sur la CC de la Sologne des Étangs, palette tirée de ses étangs.

![À gauche l'exemple du Loiret, à droite le même site pour la Sologne des Étangs](docs/identite.webp)

**Avec une marque de territoire forte.** Démonstration non officielle sur Lorient Agglomération, à partir
de la charte publique « Lorient Bretagne Sud » : couleurs et polices de la charte appliquées, contrastes
corrigés pour l'accessibilité et listés pour validation, ton de la marque, photos libres du territoire.
Le logo n'est pas reproduit : la skill exige l'accord écrit de son titulaire et réserve un emplacement.

![À gauche les Loges, à droite le même gabarit aux couleurs et polices de la charte Lorient Bretagne Sud](docs/identite-marque.webp)

![Ce que dit la charte, ce que la skill en a fait : couleurs ajustées, polices libres intégrées, emblème original, logo non inséré, ton éditorial](docs/identite-charte.webp)

Les données sont celles du territoire, construites en une passe : ici une adresse du port de Lorient,
avec écoles, santé, gare, commerces et prix ; puis le même site sur téléphone, en clair et en sombre.

![Analyse d'une adresse à Lorient : écoles, médecins, gare, commerces, prix, sur la carte IGN aux couleurs de la charte](docs/identite-adresse.webp)

![Trois écrans sur téléphone aux couleurs de la charte : accueil, adresse, mode sombre](docs/identite-telephones.webp)

**Un récit singulier, pas un dépliant.** La skill écrit avec les techniques des professionnels de la mise en récit : un axe et
une tension propres au territoire, la scène plutôt que l'adjectif, le détail juste, la donnée qui raconte,
et ce qui manque dit honnêtement. Un carnet de récit est validé par le territoire et ses professionnels ;
`verifier_recit.py` repère clichés, superlatifs sans preuve et phrases qui pourraient parler d'ailleurs
(`references/recit.md`).

![Ce que la méthode du récit évite et ce qu'elle écrit, ses techniques, ses six tests et le carnet de récit](docs/recit.webp)

## Comment ce commun est né

Ce portail a été fabriqué par une agente publique, en dialoguant avec un assistant d'IA, à partir de
données publiques gratuites :

- **un premier prototype en une matinée, environ 3 heures** ;
- **le commun complet en deux jours**, en parallèle d'autres dossiers : deux sites en ligne, robot de
  nuit, accessibilité, version anglaise, méthode publiée ici.

L'historique des dépôts en garde la trace, date et heure. Le temps de calcul de la machine s'y ajoute,
mais il ne coûte presque rien.

Le message est simple : un service public numérique utile peut se construire vite et à peu de frais,
et rester la propriété de la collectivité. Le temps humain doit aller là où il compte : les textes, le
contact avec les nouveaux habitants, la relecture et l'entretien.

## Prêt à l'emploi : ce qui est fait, ce qui reste à faire

| Déjà fait, pour tout territoire | Temps |
|---|---|
| Téléchargement et assemblage des données publiques, carte, pages par commune | quelques dizaines de minutes de calcul (test sur une intercommunalité de 12 communes du Loir-et-Cher) |
| Site complet, accessible, bilingue, hors ligne, robot quotidien, contrôles, bilan public | fourni |
| Méthode pas à pas, utilisable avec n'importe quel assistant d'IA ou à la main | fournie |
| Espace d'administration sans code : document Grist des textes, rencontres et contacts, créé d'une commande | 5 minutes |

| Reste au territoire (personne ne peut le faire à sa place) | Temps indicatif |
|---|---|
| Adapter et valider les textes (communes, thèmes, faits insolites, guide du gestionnaire) | 1 à 3 jours |
| Identité : couleurs, polices, accord pour le logo | quelques heures, une fois la charte obtenue |
| Nommer un référent et une boîte de contact | une décision |
| Demander les accès France Travail (offres d'emploi) et DATAtourisme | 1 heure, puis délai de validation |
| Créer le compte GitHub du territoire, reprendre le dépôt, adresse à son nom | ½ journée |
| Relecture technique par la DSI, déclaration d'accessibilité | 1 à 2 jours |

## Modifier le site sans toucher au code

Le reproche classique aux sites générés par une IA : pas d'espace d'administration, personne n'ose y toucher
quand celui qui « savait parler à la machine » est parti. Ici :

- **Les données se mettent à jour seules**, chaque jour, contrôlées, avec bilan et alerte.
- **Les textes se tiennent dans Grist**, comme un tableur : une ligne par bloc du site, une colonne pour
  l'anglais, une colonne « Contrôle » qui affiche ✔ conforme, ⚠ à vérifier ou ⛔ refusé pendant la saisie.
  Le robot relit le document plusieurs fois par jour et publie. `scripts/creer_base_contenus.py` crée le document
  (tables, contrôles, couleurs, verrous, partage) et le remplit avec les textes de la page.
- **On ne peut pas casser le site** : une saisie refusée est écartée (le texte en ligne reste), une page
  cassée à la main n'est pas publiée, une panne de Grist ne change rien à l'affichage.
- **Grist en ligne gratuit suffit** (5 000 lignes par document, 3 000 appels par mois pour tout le compte ; le robot les
  ménage ; deux éditeurs invités gratuits par document). Le document se déménage vers le Grist d'une
  collectivité ou de l'État en changeant une ligne de `contenus-grist.json`.
- **La méthode est écrite** : cette skill, lisible par n'importe quel assistant d'IA ou par un développeur.

Détail : `references/contenus-grist.md`.

## Sécurité : vérifiée, pas supposée

Le site n'a ni compte, ni mot de passe, ni base de données : il n'y a rien à voler. Le vrai risque
est qu'une donnée publique contienne un jour du code, ou qu'une clé d'accès fuite. Le commun fournit :

- **trois barrières indépendantes** contre le code injecté : données assainies à l'entrée, échappées
  à l'affichage, et politique de contenu du navigateur ;
- **un robot éprouvé** : `scripts/test_robot.py` simule les pannes (source coupée, robot muet, page périmée), et
  `scripts/test_sources.py` renomme une à une les colonnes de chaque source : rien ne s'efface en silence ;
- **un test qui le prouve** : `scripts/test_injection.py` piège les 40 000 textes du site, le parcourt
  dans un vrai navigateur et échoue si le moindre code s'exécute ;
- **un robot prudent** : clés jamais écrites ni renvoyées ailleurs, droits au minimum, actions
  épinglées, contrôle avant chaque publication ;
- **des essais rejoués à chaque modification du commun**, par GitHub : [![Essais](https://github.com/SandrineAnne/vivre-dans-un-territoire/actions/workflows/essais.yml/badge.svg)](https://github.com/SandrineAnne/vivre-dans-un-territoire/actions/workflows/essais.yml)

Détail et signalement d'un problème : [SECURITY.md](SECURITY.md).

## Ce que ça coûte vraiment

| Poste | Coût |
|---|---|
| Hébergement, robot quotidien, données, clés d'accès, bibliothèques, polices | **0 €** |
| Nom de domaine dédié (facultatif) | ≈ 10 à 15 € par an |
| Temps du territoire : mise en route | quelques jours d'agent |
| Temps du territoire : surveillance | quelques minutes par semaine, 1 à 2 jours par an (horaires, loyers, réparations) |

Repères pour lire un devis : partir de zéro représente plusieurs mois de travail d'une équipe (de l'ordre
de 70 000 à 130 000 € HT en agence) ; reprendre ce commun avec un prestataire pour la relecture, les
contenus, l'audit d'accessibilité et la transmission relève plutôt de 10 000 à 25 000 € HT ; la
maintenance réelle, de 5 000 à 10 000 € HT par an. Ordres de grandeur indicatifs, détaillés dans
`references/robot-et-autonomie.md`. Exiger dans tous les cas : un détail en jours, un code sous licence
libre appartenant à la collectivité, la réversibilité, et aucune facturation de données publiques
gratuites.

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
- une mise à jour automatique chaque jour, contrôlée avant publication, avec alerte si une source flanche ;
- **un espace d'administration sans code** : textes du site, phrases des communes, dates des rencontres,
  contacts et histoires insolites se modifient dans un document Grist ; une colonne « Contrôle » dit en direct
  ce qui sera publié ou refusé, le robot publie dans la journée, et une saisie refusée ne casse jamais le site ;
- **un filet de sécurité** : une page cassée par une modification à la main n'est jamais publiée ;
- un hébergement gratuit (GitHub Pages) que le porteur reprend seul ; coûts réels détaillés dans le guide du gestionnaire ;
- une méthode de récit de niveau professionnel (axe, tension, détail juste, scène plutôt qu'adjectif) avec
  un carnet de récit à faire valider et un contrôle des clichés, des superlatifs et des phrases passe-partout.
  L'attractivité et le récit restent des métiers : la méthode leur donne une base, elle ne les remplace pas.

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

## Projets voisins et complémentaires

Recherche faite en décembre 2026 (non exhaustive). Aucun ne réunit ce que la skill assemble : un site
**porté par le territoire** (référent, rencontres, récit, emploi du conjoint), des données relues
chaque jour avec bilan public, une identité propre et une méthode reproductible par tout assistant.

| Projet | Ce qu'il fait | Ce que la skill apporte en plus | Ce qu'on peut lui emprunter |
|---|---|---|---|
| [Livewhere](https://fr.livewhere.app) | Note chaque quartier de France métropolitaine (trajets porte à porte, prix, loyers, écoles) pour les particuliers | Un service du territoire, avec un humain qui répond ; code ouvert | Les temps de trajet porte à porte calculés sur les horaires |
| [CommuneScore](https://github.com/enorart/CommuneScore) | Site statique libre, critères au choix, Île-de-France | Tout territoire, robot quotidien, accueil | La pondération de critères par l'utilisateur |
| [C'est comment ici ?](https://cestcommentici.fr), tuveuxvivreou, Choisir sa ville, Où vivre | Fiches quartier ou commune à partir des données publiques | Porté par le territoire, récit et contacts locaux | Des indicateurs (APL médecins, projection climatique) |
| [Integreat](https://integreat-app.de/en/) (Allemagne) | Plateforme libre d'accueil des nouveaux arrivants, multilingue, utilisée par de nombreuses communes | Données publiques croisées automatiquement, analyse d'adresse | Le multilingue et le partage de contenus types entre territoires |
| [datagouv-skills](https://github.com/datagouv/datagouv-skills) et le serveur MCP data.gouv.fr | Accès des assistants d'IA aux données de data.gouv.fr | Une méthode complète pour fabriquer un service | L'accès direct aux jeux de données pendant la construction |
| [Incubateur des territoires](https://incubateur.anct.gouv.fr) (ANCT) | Services numériques libres pour les collectivités | — | Un cadre pour porter le commun à plus grande échelle |

Pour faire connaître le commun : le déclarer comme réutilisation sur data.gouv.fr, le référencer sur
code.gouv.fr, le présenter à l'Incubateur des territoires et à la communauté BlueHats.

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
references/     reproduire (par où commencer), sources, construction, identité, récit, contenus, contenus tenus dans Grist, robot et
                autonomie, indexation, vérification, dépendances
scripts/        téléchargement, construction, identité, pages par commune, contrôles, robot quotidien,
                création du document Grist des contenus (creer_base_contenus.py) et son test
assets/gabarit/ le site d'exemple complet (les Loges), son guide du gestionnaire et le modèle de README
assets/grist/   structure du document Grist des contenus (tables, contrôles, couleurs, verrous)
```

## Licence et crédits
Code : **EUPL 1.2** (licence libre européenne, compatible avec les principales licences libres).
Données : sous leurs licences d'origine (Licence Ouverte Etalab, ODbL pour OpenStreetMap,
CC BY-SA pour certaines photos), citées dans chaque site.
Captures d'écran : fonds de carte © IGN ; données © contributeurs OpenStreetMap (ODbL) ; photo d'accueil
« Bateaux de Loire à Jargeau », Roulex_45, CC BY-SA 3.0, Wikimedia Commons.
Bibliothèques : Leaflet (BSD-2), Leaflet.markercluster (MIT), Pannellum (MIT) ; polices Raleway et
Open Sans (SIL OFL) ; fonds cartographiques © IGN.

Contributions bienvenues : signaler une source qui a changé, proposer une amélioration ou partager
un nouveau territoire par une « issue » ou une demande de fusion.
