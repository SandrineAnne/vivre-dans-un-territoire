# La comparaison « avant / après », la journée, les passions et « votre future nuit »

## À quoi elle répond
Un candidat ne connaît aucune adresse du territoire. Sa vraie question : « qu'est-ce que je gagne, qu'est-ce que
je perds, et l'autre poste ? ». L'accueil commence donc par trois réponses (commune actuelle, commune du poste,
avec qui). La recherche d'adresse vient ensuite, pour ceux qui en ont une.

## L'ordre des écrans (à ne pas bouleverser)
1. **Le pouvoir d'achat** : loyer, puis « ce que le loyer ne dit pas » (eau, assainissement, taxe foncière). Même ordre dans la
   fiche d'une commune : louer, acheter, eau, taxe foncière, et seulement ensuite le reste.
2. **Une journée ici** (`#jour`) : une seule scène, quatre moments au plus, un chiffre et une phrase à la fois.
3. **Vos passions** (`#passions`) : trois choix au plus, trois réponses courtes.
4. L'emploi du conjoint et la nuit, puis ceux qui ont fait le même chemin, la garde, « à savoir avant de dire oui », l'autre poste.

**Ne pas surcharger.** Une donnée de plus n'est pas une carte de plus : elle entre dans une scène existante, ou dans un volet
« Le détail et la source ». Une donnée absente fait disparaître son moment, jamais un « non disponible » en grand.

## Règles
1. **Commune à commune.** On entre par la commune du poste, puis on élargit : communes à moins de 20 minutes.
   Les distances partent de la mairie, pas du centre géométrique (sinon « aucun car » à Gien, qui en a).
2. **Honnête, même quand l'autre gagne.** Le ✓ va à la meilleure valeur, quelle que soit la commune.
   « À savoir avant de dire oui » reste affiché : voiture, gare, hôpital, médecin, garde si elle manque.
3. **Le paysage de la nuit est rural et d'ici.** Jamais de tours ni de gratte-ciel. Même paysage aux deux bouts du
   curseur, seul le ciel change. Le nombre de maisons suit la population, l'eau n'apparaît que si le fleuve
   est à moins de 1,8 km de la mairie. La note rappelle que c'est un dessin.
   **Elle se trouve en un geste** : bouton « 🌙 Votre future nuit » dans le formulaire de l'accueil, carte étoilée à côté du
   métier dans la comparaison, bouton « La nuit » de la journée, adresse directe `#nuit`. Sans réponse au formulaire, la scène suit le premier écran.
4. **Chiffres prudents.** Au-delà de 100 fois moins de lumière, on écrit « plus de 100 fois » : la mesure est trop
   faible pour être précise. Une région n'est citée qu'à partir de 50 arrivées estimées.
5. **Le guide ne répond pas à la place du visiteur** : aucune situation familiale cochée d'avance ; l'âge des
   enfants n'apparaît que pour une famille.
6. **Vie privée.** Le lien partagé ne contient que des codes de communes, « seul / couple / famille » et les passions choisies.
   Rien n'est envoyé ni enregistré : le formulaire et la comparaison sont **vides à chaque ouverture**, pour que chacun
   puisse essayer sans tomber sur les réponses du précédent. Seul un lien partagé ouvre une comparaison déjà faite.
7. **Mouvement.** Animation du ciel seulement à l'écran ; image fixe si le visiteur a demandé moins d'animations.

8. **Rapide.** Rien n'est chargé avant d'être utile : `quotidien/NN.json` (un département, ≈ 6 Ko) à la comparaison, la liste des
   entreprises à l'ouverture de « Travailler ici ». La scène est un dessin vectoriel de 3 Ko, animé par le navigateur.
9. **Pièges des chiffres.** Un taux de taxe foncière ne se compare pas seul (la valeur du logement change d'une ville à l'autre) :
   la phrase le dit et renvoie au dernier avis du vendeur. Un écart de soleil de moins de 50 h (100 h si la station est à plus de
   50 km) est dit « à peu près comme ». Une cantine absente du registre n'est pas une commune sans cantine. Le prix de l'eau est
   déclaré par la collectivité, souvent sans vérification. Le classement sonore ne parle que des grands axes.
10. **Fermes** : une exploitation en nom propre est comptée, jamais nommée ; les autres ont leur raison sociale et leur commune.

## Fichiers
| Fichier | Rôle |
|---|---|
| `scripts/construire_vie.py`, `scripts/vie.exemple.json` | télécharge les cinq sources, écrit `vie.json` et complète `loyers_fr.json` |
| `scripts/construire_quotidien.py` | la vie quotidienne : écrit `quotidien.json` (le territoire), `quotidien/NN.json` (la France, par département) et la population de `data.json` |
| `scripts/test_quotidien.py` | une règle, un test : dates aux bornes, sources muettes, valeurs folles, vie privée |
| `site/lib/vie.js`, `site/lib/vie.css` | l'interface, commune à tous les territoires (couleurs et polices lues dans la page) |
| `index.html` : `#dou` (formulaire), `#vie` (comparaison), `#nuit` (scène) | les emplacements |

Si `quotidien.json` manque, la journée et le budget disparaissent, le reste demeure. Si `vie.json` manque, le formulaire et la nuit disparaissent proprement et le reste du site fonctionne.
