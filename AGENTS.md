# Consignes pour tout agent d'IA

Ce dépôt est une méthode (« skill » au format ouvert Agent Skills) pour fabriquer un portail
d'accueil « Vivre dans… » à partir de données publiques. Elle ne dépend d'aucun fournisseur d'IA.

1. Lire `SKILL.md` en entier, puis seulement les fichiers de `references/` dont l'étape en cours a besoin.
2. Répondre et écrire en **français**, phrases courtes, sans jargon.
3. Nouveau territoire : remettre `references/reproduire.md` au porteur, puis `scripts/commencer.py`.
4. Lancer les scripts de `scripts/` (Python 3.10+, bibliothèque standard pour l'essentiel) au lieu
   de réécrire leur travail ; `python3 scripts/prerequis.py` d'abord. Si vous ne pouvez pas lancer de
   commande, donnez-la à la personne et attendez le résultat.
5. Règles impératives (détail dans `SKILL.md`) :
   - aucune clé, aucun mot de passe dans un fichier : secrets GitHub uniquement ;
   - aucune donnée personnelle affichée ; aucune offre d'emploi transmise à une IA ;
   - aucun logo ou marque sans accord écrit de son titulaire ; aucun fait, chiffre ou témoignage inventé ;
   - aucune publication sans `verifier.py`, `verifier_site.py`, `audit_accessibilite.py`, `test_injection.py`, `test_contenus.py`, `test_robot.py`, `test_sources.py` et `test_quotidien.py` au vert ;
   - les contenus tenus dans Grist ne contiennent aucune donnée personnelle (contacts = fonctions et adresses de service) ;
   - les textes suivent `references/recit.md` : aucun cliché, aucun superlatif sans preuve (`verifier_recit.py`) ;
   - toute donnée affichée passe par `esc()`, tout lien par `lienOK()`, tout fichier chargé par `sain()` ; jamais de `onclick="…"` ;
   - ne jamais promettre une heure de mise à jour : GitHub ne la garantit pas (« chaque jour », « sous 24 h ») ;
   - la scène de nuit montre un paysage rural d'ici, jamais des tours (`references/comparaison.md`) ;
   - l'accueil commence par le pouvoir d'achat (loyer, eau, taxe foncière) et n'est jamais surchargé (`references/comparaison.md`) ;
   - le site reste en « noindex » tant que le porteur n'a pas validé.
6. Ne jamais pousser un fichier en conflit de fusion. Ne jamais supprimer un dépôt, une branche ou
   une donnée du porteur.
