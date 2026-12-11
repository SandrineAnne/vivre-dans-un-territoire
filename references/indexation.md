# Être trouvé : moteurs de recherche et assistants d'IA

## Le constat (décembre 2026)
- Les réponses générées (aperçus IA de Google, mode IA, ChatGPT, Perplexity, Claude…) répondent
  directement à une partie des questions : on clique moins. En France, Ahrefs mesure environ un quart
  de clics en moins sur les recherches qui affichent un aperçu IA.
- Ces réponses citent des sources. Pour une question comme « écoles et médecins à Tigy » ou
  « vivre près d'Orléans au calme », la source citée doit être **le site du territoire** plutôt qu'un
  agrégateur immobilier ou un forum.
- Google indique qu'il n'y a **pas de recette spéciale** pour l'IA : les règles habituelles
  (contenu utile et unique, texte réellement présent dans la page, données structurées conformes au
  texte visible, site rapide et lisible sur téléphone) valent aussi pour ses fonctions d'IA. Il
  précise que les fichiers « pour IA » (llms.txt, versions Markdown) ne sont pas utilisés par son moteur.

Sources : Google Search Central, « AI features and your website » et guide d'optimisation pour les
fonctions d'IA générative (15 mai 2026, mis à jour le 15 juin 2026) ; Ahrefs, études sur le taux de
clics des aperçus IA en France (2026).

## Ce que fait la skill (`scripts/pages_indexables.py`)
Le site principal est une application d'une seule page : sans JavaScript, un robot n'y lit presque
rien. Le script ajoute, à partir des mêmes données publiques :
1. **Une vraie page par commune** (`communes/<commune>/`) : texte, chiffres datés et sourcés
   (population, écoles, collège de secteur, santé comptée sans nommer personne, services publics,
   transports, prix, loyers, fibre, risques), bouton vers la carte pour tester une adresse.
   C'est ce que les moteurs et les assistants peuvent citer.
2. **Données structurées schema.org** (`WebSite`, `WebPage`, `City`, `AdministrativeArea`,
   coordonnées, code postal, intercommunalité), toujours identiques au texte visible.
3. **sitemap.xml**, **robots.txt**, adresse **canonique**, balises de **partage** (aperçu
   soigné quand le lien circule par messagerie ou réseau social).
4. Des **liens vers les communes lisibles sans JavaScript** dans le pied de page.
5. **Installation sur l'écran d'accueil et consultation hors ligne** (utile en visite sur le
   terrain, quand le réseau est faible) : données toujours relues sur le réseau d'abord.

Prototype non validé : sans `--ouvert`, tout reste en `noindex` et robots.txt ferme le site.
À la mise en service : relancer avec `--ouvert` et la **vraie adresse** du site.

Ce que la skill ne fait pas, volontairement :
- pas de llms.txt (sans effet démontré sur la recherche, Google dit l'ignorer ; inoffensif si le
  porteur y tient) ;
- pas de pages fabriquées en série pour « remplir » (pages sans valeur = contenu pénalisé) ;
- pas de chatbot sur le site : coût, données des visiteurs, risque d'erreur ; et l'engagement pris
  auprès de France Travail interdit de confier les offres à une IA.

## Ce que fait le porteur (une heure, une fois)
1. **Adresse à son nom** (sous-adresse du site de la collectivité) : un moteur fait plus confiance
   à `vivre.cc-exemple.fr` qu'à un compte GitHub personnel.
2. **Lien depuis le site officiel** de la collectivité (et de l'office de tourisme, des
   entreprises partenaires) : c'est le signal d'autorité le plus fort.
3. **Google Search Console** et **Bing Webmaster Tools** (les réponses de plusieurs assistants
   s'appuient sur l'index de Bing) : vérifier le site, déclarer le sitemap, suivre les recherches.
   Les apparitions dans les fonctions d'IA de Google sont comptées dans Search Console.
4. **Décider pour les robots d'IA** (dans robots.txt). Par défaut tout est ouvert : c'est une
   information publique qu'on veut voir reprise. Le porteur peut refuser l'**entraînement** des
   modèles sans refuser la **recherche** : agents de recherche (OAI-SearchBot, Claude-SearchBot,
   PerplexityBot…) autorisés, agents d'entraînement (GPTBot, ClaudeBot, Google-Extended, CCBot…)
   refusés. Vérifier les noms à jour sur la documentation de chaque éditeur avant de les écrire.
5. **Publier les données** sur data.gouv.fr (fichier des communes du site, licence ouverte) :
   les assistants et les agents puisent de plus en plus dans les jeux de données publics.

## Un site, est-ce encore utile ?
Le site garde ce qu'une réponse d'assistant ne fait pas : simuler **son** adresse (école de
secteur, trajets, risques), la carte, la visite, les rendez-vous d'accueil et le **contact humain**
(référent). Les assistants, eux, apportent la découverte. La bonne stratégie n'est pas l'un ou
l'autre : rendre les données et les pages lisibles par les machines pour être **la source citée**,
et faire du site l'endroit où l'on passe à l'action.
Mesurer : recherches et citations (Search Console), messages au référent, rencontres d'accueil,
plutôt que le seul nombre de visites.
