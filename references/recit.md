# La mise en récit du territoire : écrire comme un professionnel

L'attractivité et la mise en récit d'un territoire (en anglais *storytelling*) sont des métiers. Cette méthode ne les remplace pas :
elle donne à l'agent, au porteur ou au professionnel qui reprend le site une base solide, et elle
évite les deux défauts des sites d'attractivité : le texte qui pourrait parler de n'importe où,
et la promesse que le territoire ne tient pas.

Les règles d'écriture de `contenus.md` (nuancé, vérifié, sourcé, aucune fausse personne)
s'appliquent toujours. Ici, on cherche en plus ce qui rend le texte **vivant et singulier**.

## 1. Trouver l'axe avant d'écrire
Un bon récit tient en une phrase que seul ce territoire peut revendiquer. Pour la trouver :
1. **La singularité** : qu'est-ce qu'on ne trouve qu'ici, ou qu'ici on vit autrement ?
   Chercher dans les données (`identite.md` § 4) : un chiffre qui étonne, une géographie, un
   métier, une saison, un geste quotidien (« ici, on traverse la Loire pour aller au collège »).
2. **La tension** : tout territoire vivant a un paradoxe (forêt immense et ville à 30 minutes ;
   port industriel et plages). La tension est plus intéressante qu'une liste d'atouts.
3. **Le lecteur** : un couple qui arrive pour un emploi, des parents, un saisonnier. Écrire pour
   une personne précise, pas pour « les nouveaux arrivants ».
4. **La promesse tenable** : ce que le territoire offre vraiment, et ce qu'il demande en retour
   (« la voiture reste souvent nécessaire »). Une contrepartie honnête rend le reste crédible.
Si une marque territoriale existe, l'axe vient de sa plateforme de marque (`identite.json > ton`) :
on la décline, on ne la réinvente pas.

## 2. Les techniques
- **La scène plutôt que l'adjectif.** « Le marché du samedi s'installe sous les tilleuls de la
  place » plutôt que « un centre-bourg animé ». Montrer, ne pas qualifier.
- **Le détail juste.** Un nom de lieu, une heure, un chiffre, un objet. Un seul détail vrai
  vaut dix adjectifs. Chaque détail est vérifié et sourcé.
- **La donnée qui raconte.** Les chiffres publics deviennent des images : « 1 habitant sur 3 a
  moins de 30 ans », « la gare est à 12 minutes à vélo ». La source reste citée.
- **Les sens.** Ce qu'on voit, entend, sent, en hiver comme en été ; pas seulement les beaux jours.
- **Le rythme.** Une phrase courte après une longue. Une chute à la fin du paragraphe.
  Lire à voix haute : là où on bute, on coupe.
- **Le vocabulaire du lieu.** Les mots que les habitants emploient (lieux-dits, surnoms,
  métiers) plutôt que le jargon administratif.
- **Le vous.** On parle à la personne qui lit (le tutoiement seulement si la marque l'impose).
- **L'honnêteté comme preuve.** Dire ce qui manque est la meilleure preuve que le reste est vrai.

## 3. L'architecture du récit sur le site
Chaque partie du site joue un rôle dans l'histoire ; aucune ne répète la précédente.

| Partie | Rôle dans le récit | Ce qu'on écrit |
|---|---|---|
| Accueil (`hero`) | La promesse | L'axe en une phrase, une accroche concrète, une question au lecteur. |
| Chiffres clés | Les preuves | 3 ou 4 chiffres qui surprennent, sourcés, pas les plus flatteurs. |
| Phrase par commune (`TXT`) | Les personnages | Une phrase qui ne marche que pour cette commune : son détail juste et sa contrepartie. |
| Visite (`VISITE`) | Le voyage | Un itinéraire qui a un sens (l'eau, la forêt, l'histoire), chaque escale avec sa scène. |
| Insolite (`INS`) | L'étonnement | Des faits vérifiés qui donnent envie de les raconter à quelqu'un. |
| Quotidien (`THEMES`) | La réassurance | Les services réels, sans promesse ; ce qui est loin est dit. |
| Ce qui manque | La confiance | Les limites, et vers qui se tourner. |
| Écrire au référent | La rencontre | Le récit se termine par une personne, pas par un formulaire. |

## 4. Les six tests avant publication
1. **Test de substitution** : remplacer le nom du territoire ou de la commune par un autre.
   Si la phrase reste vraie, elle est générique : la réécrire avec un détail juste.
2. **Test du cliché** : aucun des mots usés de l'attractivité (liste dans `scripts/verifier_recit.py`,
   plus les mots « à éviter » de la marque).
3. **Test de la preuve** : chaque affirmation renvoie à une donnée, une source ou un lieu réel.
4. **Test de la voix haute** : lire le texte à voix haute ; couper là où on bute.
5. **Test du lecteur pressé** : les titres seuls racontent déjà l'histoire.
6. **Test de l'habitant** : faire relire par deux ou trois personnes qui vivent là
   (agents, élus, associations). Se reconnaissent-elles ? Qu'est-ce qui manque ou sonne faux ?

`python3 scripts/verifier_recit.py DEPOT/site/index.html [--identite outils/identite.json]`
automatise les tests 1 à 3 en partie (clichés, superlatifs, phrases de commune génériques,
trop longues ou construites toutes de la même façon). Les tests 4 à 6 restent humains.

## 5. Le carnet de récit (livrable)
Avant de réécrire les textes, remplir `outils/recit.md` et le faire valider par le porteur :
- l'axe en une phrase, la tension, le lecteur visé, la promesse tenable ;
- dix détails justes, chacun avec sa source ;
- les mots du lieu à employer, et les mots à éviter ;
- pour chaque commune : son détail juste, sa contrepartie, la source ;
- les témoignages à recueillir (questions prêtes, accord écrit de la personne), jamais inventés.

## 6. Ce que cette méthode ne fait pas
- Elle n'invente ni personne, ni citation, ni anecdote : ce qui ne se vérifie pas ne s'écrit pas.
- Elle ne remplace pas les professionnels de l'attractivité, de la communication ou du tourisme :
  quand le porteur en a, le carnet de récit leur est remis, et ils ont le dernier mot.
- Elle ne recueille pas les témoignages : elle prépare les questions et laisse des emplacements.
