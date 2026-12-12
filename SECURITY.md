# Sécurité

## Signaler un problème
Merci de ne pas décrire une faille dans une fiche publique (« Issue »).
Utilisez l'onglet **Security → Report a vulnerability** de ce dépôt : le message reste privé.
Indiquez la page ou le script concerné, ce que vous avez observé et comment le reproduire.

## Ce que protège ce commun
Un site fabriqué avec cette méthode n'a ni compte, ni mot de passe, ni base de données, ni formulaire
enregistré. Les risques réels sont : une donnée extérieure qui contiendrait du code, une clé d'accès
qui fuirait, une action GitHub détournée. Les protections en place :

- **Données** : assainies à l'entrée, échappées à l'affichage, liens acceptés en http(s) seulement ;
  politique de contenu (CSP) qui interdit tout gestionnaire d'événement dans le HTML.
- **Clés** : uniquement dans les secrets GitHub ; masquées dans tout message avant écriture dans le
  bilan public ; jamais renvoyées vers un autre serveur.
- **Tâche de nuit** : droits au minimum par étape, actions épinglées sur leur empreinte, aucun
  déclenchement par une proposition extérieure, contrôle des données avant chaque publication.
- **Bibliothèques** : embarquées dans le site (aucun appel à un serveur tiers), versions et avis de
  sécurité suivis dans `references/dependances.md`.

## Le vérifier soi-même
```
python3 scripts/test_injection.py site
```
Le test piège toutes les données du site, le parcourt dans un vrai navigateur et échoue si le moindre
code s'exécute. Le détail des règles est dans `references/verification.md`, rubrique « Sécurité ».

## Ce qui dépend du porteur
Double authentification sur le compte GitHub, « Secret scanning » et « Push protection » activés,
peu de personnes autorisées à écrire, clés renouvelées si elles ont été vues ailleurs que dans les secrets.
