# Identité du territoire : marque, charte, singularité

Le site a deux couches qui ne se mélangent pas :

| Couche | Nature | Qui la fait | Où |
|---|---|---|---|
| **Données** | commune à tous les territoires, automatisée | `construire.py`, robot de nuit | `territoire.json`, `data.json`… |
| **Identité** | propre au territoire, jamais générée à l'aveugle | porteur + rédacteur, outillés par la skill | `identite.json`, textes de `index.html`, photos |

Les données donnent la profondeur (21 000 adresses, 1 000 lieux, mise à jour chaque nuit).
L'identité donne la raison de venir. Un site générique bien rempli ne donne envie à personne.

## 1. Chercher l'identité qui existe déjà (avant tout dessin)

Dans cet ordre, et noter ce qui est trouvé dans le compte rendu au porteur :
1. **Marque territoriale ou d'attractivité** qui couvre le territoire : régionale, départementale,
   pays / PETR, parc naturel régional, agence d'attractivité, office de tourisme (la marque
   touristique est souvent la plus aboutie). Recherche : « marque territoriale <nom> »,
   « marque d'attractivité <nom> », « guide de marque », « brand book », « devenir partenaire ».
2. **Charte graphique du porteur** (communauté de communes, syndicat, pays).
3. **Signes patrimoniaux reconnus** : labels (Petites cités de caractère, Villes et villages
   fleuris, Pays d'art et d'histoire, Plus beaux villages de France…), PNR, site UNESCO.
   Les logos de labels ne s'utilisent que selon leur règlement ; citer le label en texte suffit.
4. Vérifier le **titulaire et l'enregistrement** d'une marque sur la base publique de l'INPI
   (data.inpi.fr) : nom du déposant, classes, date.

Ce qu'il faut obtenir du titulaire (pas seulement « le logo ») :
- le **guide de marque** (couleurs en hexadécimal ou RVB, typographies, zones de protection, interdits) ;
- la **convention ou charte d'usage** : qui peut l'utiliser (souvent les partenaires adhérents),
  sur quels supports, avec quelle validation ;
- les **fichiers** : logo en SVG, polices avec leur **licence web** ;
- la **plateforme de marque** : promesse, valeurs, mots-clés, ton ;
- la **photothèque** et ses conditions (souvent réservée aux partenaires, durée limitée, crédit obligatoire).

### Pourquoi c'est un point juridique, pas cosmétique
- Une marque enregistrée ne s'utilise pas sans l'autorisation de son titulaire (Code de la
  propriété intellectuelle, art. L713-2) ; l'atteinte constitue une contrefaçon (art. L716-4).
  Une marque territoriale est souvent déposée par une région, un département ou une agence,
  pas par la communauté de communes qui porte le site.
- Un logo est aussi une œuvre (droit d'auteur du graphiste, cédé ou non).
- **Polices** : une licence « bureautique » n'autorise pas l'usage web. Beaucoup de polices de
  marque sont commerciales (licence web à acheter, parfois au nombre de visites).
- **Marianne et le système de design de l'État (DSFR) sont réservés à l'État** : une collectivité
  ne les utilise pas pour son propre site.

**Règle de la skill** : le logo d'une marque ou du porteur n'est inséré que si un accord écrit
est référencé dans `identite.json` (`logo.accord`). Sans accord : emblème original.

### Plusieurs identités superposées
Une seule identité **mène** (en général celle du porteur, ou la marque territoriale si le porteur
en est partenaire et le souhaite). Les autres sont citées en texte (« partenaire de la marque … »),
selon leurs règles de co-marquage. Jamais deux palettes mélangées.

## 2. Trois cas, un même fichier `identite.json`

| Cas | `cas` | Couleurs | Polices | Logo | Ton |
|---|---|---|---|---|---|
| Marque territoriale utilisable | `marque` | celles du guide | celles du guide si licence web, sinon équivalent libre | seulement avec convention signée | plateforme de marque, tempérée par les règles d'écriture |
| Charte du porteur seule | `charte` | celles de la charte | idem | seulement avec accord écrit | sobre, factuel |
| Rien d'existant | `territoire` | tirées des paysages et matériaux locaux | police libre choisie pour le caractère du lieu | emblème original | à définir avec le porteur |

Exemple (`scripts/identite.exemple.json`) :
```json
{
 "nom": "Vivre dans …",
 "cas": "charte",
 "source": "Charte graphique de la CC …, version 2024, transmise par … le …",
 "couleurs": {"principale": "#0b5a40", "secondaire": "#108961", "accent": "#aa4422",
              "fond": "#f9f6ee", "clair": "#9ecbbf"},
 "polices": {"titres": {"nom": "Raleway", "licence": "SIL OFL 1.1",
                        "fichiers": ["fonts/raleway-latin-wght-normal.woff2"]},
             "texte": {"nom": "Open Sans", "licence": "SIL OFL 1.1",
                       "fichiers": ["fonts/open-sans-latin-wght-normal.woff2"]}},
 "logo": {"fichier": "", "accord": ""},
 "emblème_svg": "",
 "ton": {"promesse": "", "valeurs": [], "mots": [], "a_eviter": ["paradis", "havre de paix", "authentique"]}
}
```

Puis : `python3 scripts/appliquer_identite.py identite.json site/index.html`. Le script :
- remplace les six couleurs du gabarit partout (variables et couleurs écrites en dur, SVG compris)
  et calcule les teintes dérivées (aplats, pied de page, mode sombre) ;
- **contrôle les contrastes** (texte ≥ 4,5:1, repères ≥ 3:1, critères RGAA 3.2 et 3.3) et fonce ou
  éclaircit une couleur qui échoue, en l'écrivant dans `identite-rapport.md`. À montrer au porteur :
  les guides de marque prévoient souvent une variante « accessible » qu'il vaut mieux reprendre ;
- **refuse une police** sans licence web attestée ou sans fichiers woff2 locaux (aucun appel à un
  service de polices externe : la CSP le bloquerait et ce serait un transfert de données des visiteurs) ;
- **n'insère le logo** qu'avec un accord référencé ;
- signale les mots « à éviter » encore présents.
`--essai` produit le rapport sans toucher la page.

### Équivalents libres des polices de marque fréquentes (à faire valider par le porteur)
| Police de marque (commerciale) | Équivalent libre (OFL, sur `@fontsource`) |
|---|---|
| Gotham, Proxima Nova | Montserrat |
| Futura, Avenir | Jost, Nunito Sans |
| Helvetica, Arial (rendu) | Inter |
| Frutiger, Myriad | Source Sans 3 |
| DIN | Barlow |
| Garamond | EB Garamond |
| Gill Sans | Lato (rendu proche, pas identique) |
Récupérer les woff2 : `npm pack @fontsource-variable/<nom>` puis copier `files/*latin*-wght-normal.woff2` dans `site/fonts/`.

## 3. Cas « rien d'existant » : une identité tirée du territoire
- **Palette** : 2 à 3 couleurs prises dans le paysage et les matériaux (brique de Sologne, tuffeau,
  ardoise, eau des étangs, vigne, faïence…). On peut prélever les teintes dominantes des photos
  d'ambiance retenues, puis laisser le script régler les contrastes.
- **Motif** : la frise sous l'en-tête (`.losanges`) et l'emblème reprennent un élément du lieu
  (vagues de Loire dans l'exemple ; plans d'eau, chevrons de brique, rangs de vigne ailleurs).
  SVG simple, 2 à 3 couleurs, lisible à 42 px.
- **Police** : choisir par le caractère (humaniste pour un territoire rural chaleureux, sérif pour
  un patrimoine fort, géométrique pour un pôle industriel ou technologique), toujours libre.
- Montrer **deux propositions** au porteur ; ne rien présenter comme « la marque du territoire ».

## 4. La « signature » du territoire : ce que les données publiques révèlent

C'est ce qui relie les deux couches : comparer le territoire à son département (même source,
même méthode) fait apparaître ce qui le distingue, et donne au récit des appuis vérifiables.
Chaque indice est une **piste de rédaction**, validée par un humain, sourcée sous le texte.

| Ce qui peut distinguer | Source publique | Accès | Clé |
|---|---|---|---|
| Eau, forêt, haies, bocage | IGN BD TOPO (`plan_d_eau`, `zone_de_vegetation`, `haie`) | API WFS data.geopf.fr | non |
| Occupation du sol | OCS GE (IGN), Corine Land Cover | WFS / téléchargement | non |
| Patrimoine protégé | Monuments historiques (base Mérimée) | API data.culture.gouv.fr | non |
| Patrimoine naturel | INPN : ZNIEFF, Natura 2000, espèces | API / WFS INPN | non |
| Produits de terroir | INAO : aires des AOP/IGP par commune | data.gouv.fr | non |
| Tissu économique dominant | API Recherche d'entreprises (codes NAF, effectifs) | recherche-entreprises.api.gouv.fr | non |
| Services de proximité | Insee, Base permanente des équipements (pour 1 000 hab.) | data.gouv.fr / API Données locales | compte gratuit |
| Vie associative | RNA (domaines dominants) | déjà téléchargé | non |
| Agriculture | Agreste, recensement agricole | téléchargement | non |
| Faits et personnes liées au lieu | Wikidata (CC0), à recouper | SPARQL query.wikidata.org | non |
| Ce que le territoire met en avant | DATAtourisme (thèmes des fiches) | déjà utilisé la nuit | oui (gratuite) |
| Images | Wikimedia Commons, Panoramax | API | non |

Règles :
- un indice n'est retenu que s'il est **nettement** au-dessus ou au-dessous du département
  (sinon ce n'est pas une singularité) ;
- jamais de classement flatteur sans comparaison réelle (« le plus… ») ;
- Wikidata et les sites associatifs sont des pistes, pas des sources : recouper avec une source
  officielle (inventaire, archives, presse) ;
- l'exemple de test de la skill (CC de la Sologne des Étangs) montre l'intérêt : la carte IGN fait
  apparaître des dizaines d'étangs nommés, ce qui suggère un motif, une palette et un fil rouge
  sans rien inventer.

## 5. Le ton : la promesse de marque ne remplace pas les règles d'écriture
Une plateforme de marque est un discours de promotion. Le site, lui, renseigne quelqu'un qui va
déménager : on reprend le vocabulaire et l'esprit de la marque, pas ses superlatifs. Atouts et
contraintes restent côte à côte (voir `contenus.md`).
