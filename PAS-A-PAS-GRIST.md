# Pas à pas : faire vivre son site « Vivre dans… » avec Grist

Ce guide est fait pour des personnes qui **ne sont pas informaticiennes**. Pas de code, pas de jargon :
on clique, on écrit, on regarde la couleur.

- **Partie 1 — Au quotidien** (les agents qui mettent à jour le site) : 5 minutes pour être à l'aise.
- **Partie 2 — Mise en place** (la personne qui installe, une seule fois) : 15 minutes.

> **À retenir avant tout** : vous ne pouvez pas casser le site. Si une saisie ne convient pas, le robot
> l'écarte et le site garde l'ancien texte. Vous pouvez essayer sans crainte.

---

## Partie 1 — Au quotidien

### Ce qu'il vous faut
- Un ordinateur avec un navigateur (Firefox, Edge, Chrome…).
- Une **invitation** reçue par courriel de Grist (« … vous a invité à collaborer »). Pas d'invitation ?
  Demandez-la à la personne qui gère le site.
- C'est tout. Pas de logiciel à installer.

### Étape 1 — Ouvrir le document
1. Dans le courriel d'invitation, cliquez sur **Ouvrir le document**.
2. La première fois, Grist vous demande de créer un compte (gratuit) : avec votre adresse professionnelle,
   ou avec votre compte Microsoft ou Google.
3. Ajoutez la page à vos favoris : c'est votre « espace d'administration » du site.

### Étape 2 — Se repérer
![Le document Grist : les pages à gauche, et dans la page « Textes du site » les colonnes Emplacement, Texte, Contrôle et Anglais](docs/pas-a-pas/01-textes.webp)

| Repère | Ce que c'est |
|---|---|
| **1** | **Les pages**, à gauche. Une page par sorte de contenu : Textes du site, Phrases des communes, Rencontres, Contacts, Territoire insolite. |
| **2** | **Emplacement** : où le texte apparaît sur le site (« Accueil · grand titre »…). Cette colonne est **verrouillée** : c'est elle qui relie la ligne au site. |
| **3** | **Texte** : ce que lisent les visiteurs. **C'est ici que vous écrivez.** |
| **4** | **Contrôle** : la réponse du robot, en couleur, dès que vous validez (voir l'étape 4). |
| **5** | **Anglais** : la traduction, pour la version anglaise du site. |

### Étape 3 — Modifier un texte
1. Cliquez **une fois** sur la cellule à modifier, dans la colonne **Texte**.
2. Appuyez sur la touche **Entrée** (ou double-cliquez) : le curseur apparaît dans le texte.
   > ⚠️ Si vous tapez directement sans appuyer sur Entrée, vous **remplacez tout** le texte de la cellule.
   > Pas de panique : **Ctrl + Z** annule.
3. Corrigez votre texte.
4. Appuyez sur **Entrée** pour valider (ou **Échap** pour abandonner).
5. Regardez la colonne **Contrôle** : elle se met à jour aussitôt.

Bon à savoir :
- **Texte simple seulement** : pas de gras, pas de lien, pas de retour à la ligne. Le site s'occupe de la mise en forme.
- La colonne **Longueur conseillée** donne un ordre de grandeur pour que la mise en page reste belle.
- Pensez à la colonne **Anglais** : si vous changez le français, changez aussi la traduction.

### Étape 4 — Lire la colonne « Contrôle »
![Les trois couleurs de la colonne Contrôle : vert, orange, rouge](docs/pas-a-pas/04-controle.webp)

| Message | Que faire ? |
|---|---|
| ✔ **conforme : publié sous 24 h** | Rien : c'est parfait. |
| ⚠ **conforme · anglais à traduire** | Remplir la colonne Anglais (ou demander à un collègue). En attendant, la version anglaise montre le français. |
| ⚠ **vide : le site garde le texte actuel** | Vous avez effacé le texte. Le site ne change pas. Réécrivez-le, ou Ctrl + Z. |
| ⚠ **affichée · source à préciser** (insolite) | Indiquer d'où vient l'information (lien ou référence) dans la colonne Source. |
| ⛔ **refusé : balise ou code** | Le texte contient un caractère réservé (`<`, `{{`…) ou une adresse « javascript: ». Retirez-le. |
| ⛔ **refusé : plus de … caractères** | Texte trop long : raccourcissez-le. |
| ⛔ **date manquante / position manquante** | Complétez la case vide : la ligne n'est pas publiée tant qu'elle manque. |
| — **passée : n'apparaît plus** (rencontres) | Normal : une rencontre disparaît du site le lendemain. Vous pouvez laisser la ligne. |

### Étape 5 — Annoncer une rencontre des nouveaux venus
![La page Rencontres : une ligne vide, les colonnes Date, Commune, Lien d'inscription et Contrôle](docs/pas-a-pas/02-rencontres.webp)

1. Ouvrez la page **Rencontres** et cliquez dans la **première ligne vide** (repère 1).
2. **Date** (repère 2) : double-cliquez, un calendrier s'ouvre ; ou tapez la date, par exemple `12-03-2027`.
3. **Heure** : en toutes lettres, par exemple `18 h 30`.
4. **Commune** (repère 3) : commencez à taper le nom, puis choisissez dans la liste.
5. **Lieu** et **Précisions** : une phrase courte (« Salle des fêtes », « Accueil par les élus, puis visite »).
6. **Lien d'inscription** (repère 4), facultatif : une adresse complète qui commence par `https://`.
7. Vérifiez **Contrôle** (repère 5) : « ✔ affichée sur le site ».

La rencontre apparaît sur le site, dans « Travailler ici », sous « Les rencontres des nouveaux venus ».
Elle disparaît toute seule le lendemain.

### Étape 6 — Tenir les contacts à jour
Page **Contacts**, une ligne par contact :
- **Fonction** (« Accueil des nouveaux arrivants ») et **Structure** : jamais le nom d'une personne.
- **Téléphone** et **Courriel** : ceux du **service** (standard, `accueil@…`), jamais un portable ni une adresse
  nominative. C'est une règle de protection des données personnelles : le site est public.
- **Afficher sur le site** : cliquez sur l'interrupteur pour montrer ou cacher le contact.
- **Reçoit les messages du site** : cochez **un** contact. C'est lui qui reçoit les messages du formulaire
  « Écrire au référent » et les signalements d'erreur.

### Étape 7 — Ajouter une histoire du « territoire insolite »
![La page Territoire insolite : l'interrupteur Afficher, le titre, la colonne Contrôle et les textes de la carte](docs/pas-a-pas/03-insolite.webp)

1. **Afficher sur le site** (repère 1) : l'interrupteur montre ou cache l'histoire.
2. **Titre** (repère 2) : court et intrigant.
3. **Contrôle** (repère 3) : vérifiez qu'il est vert ou orange.
4. **Question** (recto de la carte), **Réponse** et **Texte** (verso) (repère 4) : des faits vérifiés seulement.
5. **Source** : un lien `https://…` ou une référence (« Inventaire général du patrimoine »).
6. **Latitude** et **Longitude** : la position sur la carte. Pour la trouver, ouvrez
   [openstreetmap.org](https://www.openstreetmap.org), faites un **clic droit** sur le lieu, puis
   « **Afficher l'adresse** » : les deux nombres s'affichent (par exemple `47.86480, 2.21900`). Le premier
   est la latitude, le second la longitude.
7. **Dessin** : choisissez l'illustration dans la liste.

### Étape 8 — Voir le résultat sur le site
- Le robot passe **plusieurs fois par jour** : votre modification est en ligne **dans la journée**, le plus souvent en quelques heures.
- Ouvrez le site et **actualisez la page** (touche **F5**, ou **Ctrl + F5** si l'ancien texte reste affiché).
- **Pressé ?** Si vous avez un compte sur GitHub avec les droits sur le dépôt du site : onglet **Actions** →
  à gauche « **Contenus (Grist) et publication** » → bouton **Run workflow** → **Run workflow**.
  Le site est à jour une à deux minutes plus tard.

### Étape 9 — Se tromper n'est pas grave
- **Ctrl + Z** annule la dernière modification.
- **Historique du document** (menu de gauche) : toutes les versions sont gardées 30 jours ; on peut revenir
  en arrière.
- Le site garde **toujours** la dernière version valide : une erreur dans Grist ne l'abîme jamais.

### Ce que vous ne pouvez pas faire (et pourquoi)
- **Modifier la colonne Emplacement** ou le **nom d'une commune** : ils relient chaque ligne au site.
- **Ajouter ou supprimer une ligne** dans « Textes du site » et « Phrases des communes » : chaque ligne
  correspond à un bloc qui existe sur le site. Pour un nouveau bloc, demandez à la personne qui gère le site.
- **Changer la structure** (colonnes, pages) : c'est réservé aux propriétaires du document, car le robot en dépend.

### Questions fréquentes
**Le Contrôle est vert mais le site n'a pas changé.** Attendez le passage du robot (au plus une heure), puis
actualisez avec Ctrl + F5. Vérifiez aussi l'Emplacement : le texte est peut-être sur une autre page du site.

**Puis-je mettre un mot en gras ou un lien dans un texte ?** Non : texte simple seulement. Les liens ont leurs
propres colonnes (Lien d'inscription, Site web, Source).

**Combien de personnes peuvent modifier ?** Sur l'offre gratuite de Grist en ligne, deux personnes invitées par
document. Au-delà, voir avec la personne qui gère le site.

**Et si Grist est en panne ?** Le site reste en ligne, tel quel. Seules les modifications attendent.

---

## Partie 2 — Mise en place (une seule fois)

### Ce qu'il vous faut
- Le site « Vivre dans… » déjà en ligne (fabriqué avec cette méthode, dépôt sur GitHub).
- Un compte **Grist** gratuit : [docs.getgrist.com](https://docs.getgrist.com) → « S'inscrire ».
- Un **espace d'équipe** gratuit au nom du porteur : cliquez en haut à gauche sur le nom du site (il commence par « @ »), puis
  « + Créer un nouveau site d'équipe ». Dans un espace personnel, votre nom serait lisible par tous dès que le document est public.
- 15 minutes.

### Créer le document : trois chemins, choisissez le vôtre

**Chemin A — Avec un assistant d'IA relié à Grist (le plus simple)**
Si votre assistant (Claude, par exemple) a le connecteur Grist et accès à votre dépôt, copiez-lui ce message :

> Avec la méthode « vivre-dans-un-territoire », crée le document Grist des contenus de mon site
> « Vivre dans … » : lance `scripts/contenus_vers_grist.py` sur le dépôt du site, crée les tables d'après
> `assets/grist/contenus-schema.json` (types, colonne Contrôle, couleurs, verrous), ajoute les lignes,
> masque les colonnes Cle et Ordre, vérifie que le document reprend la page mot pour mot (le robot ne doit
> réécrire aucun bloc), puis renseigne `contenus-grist.json` et publie.

**Chemin B — Une commande (si vous savez ouvrir un terminal)**
1. Dans Grist, cliquez sur votre **avatar** (en haut à droite) → **Paramètres du profil** → **Clé d'API** →
   **Créer**, puis copiez la clé. Ne la collez dans aucun fichier ni aucun courriel.
2. Sur votre ordinateur (Python 3.10 ou plus, et Node.js), placez côte à côte le dossier de cette méthode et
   celui de votre site, puis, depuis le dossier de la méthode :
   ```
   python3 scripts/creer_base_contenus.py ../dossier-de-mon-site "Vivre dans … — contenus du site"
   ```
3. Collez la clé quand elle est demandée (rien ne s'affiche à l'écran : c'est normal), puis Entrée.
4. Le script raconte ce qu'il fait. Une ligne commençant par ⚠ indique un geste à faire à la main (par exemple
   « Lecture publique à ouvrir à la main ») : faites-le, c'est expliqué juste dessous.
5. Il a écrit `contenus-grist.json` dans le dossier du site : envoyez ce fichier sur GitHub (avec votre outil
   habituel, ou sur le site de GitHub : **Add file** → **Upload files**).

**Chemin C — À la main**
Importer les tableaux préparés par `scripts/contenus_vers_grist.py`, puis régler colonnes et verrous :
voir `references/contenus-grist.md`.

### Ensuite, dans tous les cas
1. **Ouvrir le document en lecture** pour le robot : dans Grist, bouton **Partager** (en haut) →
   **Gérer les utilisateurs** → **Accès public** → **Lecteur** → **Confirmer**.
   Vérification : ouvrez le lien du document dans une fenêtre de navigation privée ; il doit s'afficher.
2. **Inviter les agents** : **Partager** → **Gérer les utilisateurs** → saisir leur courriel → rôle **Éditeur**
   → **Confirmer**. Envoyez-leur la partie 1 de ce guide.
3. **Premier essai** : sur GitHub, onglet **Actions** → « Contenus (Grist) et publication » → **Run workflow**.
   Le récapitulatif doit dire « rien n'a changé dans Grist » : le document reprend exactement le site.
4. **Contacts** : remplacez toute adresse personnelle par une adresse de service et cochez « Reçoit les messages
   du site ».
5. **Test grandeur nature** : modifiez une phrase de commune, vérifiez le vert dans Contrôle, et retrouvez-la
   sur le site dans la journée.

### Liste de vérification
- [ ] Le document s'ouvre en navigation privée (lecture publique).
- [ ] « Run workflow » dit « rien n'a changé dans Grist ».
- [ ] Les agents sont invités en **Éditeur** et ont reçu ce guide.
- [ ] Aucun nom ni adresse personnelle dans Contacts.
- [ ] Une modification d'essai est arrivée sur le site.

---

*Pour aller plus loin (hébergement sur le Grist d'une collectivité, limites de l'offre gratuite, déménagement
du document) : `references/contenus-grist.md`.*
