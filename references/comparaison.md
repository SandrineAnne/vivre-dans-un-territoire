# La comparaison « avant / après » et « votre future nuit »

## À quoi elle répond
Un candidat ne connaît aucune adresse du territoire. Sa vraie question : « qu'est-ce que je gagne, qu'est-ce que
je perds, et l'autre poste ? ». L'accueil commence donc par trois réponses (commune actuelle, commune du poste,
avec qui). La recherche d'adresse vient ensuite, pour ceux qui en ont une.

## Règles
1. **Commune à commune.** On entre par la commune du poste, puis on élargit : communes à moins de 20 minutes.
   Les distances partent de la mairie, pas du centre géométrique (sinon « aucun car » à Gien, qui en a).
2. **Honnête, même quand l'autre gagne.** Le ✓ va à la meilleure valeur, quelle que soit la commune.
   « À savoir avant de dire oui » reste affiché : voiture, gare, hôpital, médecin, garde si elle manque.
3. **Le paysage de la nuit est rural et d'ici.** Jamais de tours ni de gratte-ciel. Même paysage aux deux bouts du
   curseur, seul le ciel change. Le nombre de maisons suit la population, l'eau n'apparaît que si le fleuve
   est à moins de 1,8 km de la mairie. La note rappelle que c'est un dessin.
   **Elle se trouve en un geste** : bouton « 🌙 Votre future nuit » dans le formulaire de l'accueil, carte étoilée à côté du
   loyer dans la comparaison, adresse directe `#nuit`. Sans réponse au formulaire, la scène suit le premier écran.
4. **Chiffres prudents.** Au-delà de 100 fois moins de lumière, on écrit « plus de 100 fois » : la mesure est trop
   faible pour être précise. Une région n'est citée qu'à partir de 50 arrivées estimées.
5. **Le guide ne répond pas à la place du visiteur** : aucune situation familiale cochée d'avance ; l'âge des
   enfants n'apparaît que pour une famille.
6. **Vie privée.** Le lien partagé ne contient que des codes de communes et « seul / couple / famille ».
   Rien n'est envoyé ni enregistré : le formulaire et la comparaison sont **vides à chaque ouverture**, pour que chacun
   puisse essayer sans tomber sur les réponses du précédent. Seul un lien partagé ouvre une comparaison déjà faite.
7. **Mouvement.** Animation du ciel seulement à l'écran ; image fixe si le visiteur a demandé moins d'animations.

## Fichiers
| Fichier | Rôle |
|---|---|
| `scripts/construire_vie.py`, `scripts/vie.exemple.json` | télécharge les cinq sources, écrit `vie.json` et complète `loyers_fr.json` |
| `site/lib/vie.js`, `site/lib/vie.css` | l'interface, commune à tous les territoires (couleurs et polices lues dans la page) |
| `index.html` : `#dou` (formulaire), `#vie` (comparaison), `#nuit` (scène) | les emplacements |

Si `vie.json` manque, le formulaire et la nuit disparaissent proprement et le reste du site fonctionne.
