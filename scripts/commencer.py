#!/usr/bin/env python3
"""Premier pas d'un nouveau territoire : écrit les brouillons de réglages et dit ce qu'il reste à trouver.

    python3 scripts/commencer.py DEPOT/outils SIREN [SIREN…] [--bmo dossier_de_cache]

SIREN : un ou plusieurs numéros d'intercommunalités (un bassin de vie peut en réunir plusieurs). Une commune seule
donne son code Insee (5 caractères) : le site couvre alors son intercommunalité.

Écrit dans DEPOT/outils (sans jamais remplacer un fichier existant) :
  - territoire.json     communes voisines, département, couleurs, horaires de cars et de trains trouvés ;
  - vie.config.json     bassins d'emploi du département, bruit et air quand ils sont trouvés ;
  - a-faire.md          ce qui est trouvé, ce qui reste à choisir, à demander ou à vérifier.
Avec --bmo, télécharge l'enquête nationale des métiers (≈ 10 Mo) pour donner les codes des bassins d'emploi.
Aucune clé, aucune donnée personnelle, bibliothèque standard seule."""
import datetime, json, math, os, re, sys, unicodedata, urllib.parse, urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
COULEURS = ["#108961", "#1f6fb2", "#b3541e", "#7a4fa3", "#8a6d00", "#a83262"]
# Associations agréées de surveillance de la qualité de l'air (région Insee → nom, site)
AIR = {"11": ("Airparif", "airparif.fr"), "24": ("Lig'Air", "ligair.fr"), "27": ("Atmo Bourgogne-Franche-Comté", "atmo-bfc.org"),
       "28": ("Atmo Normandie", "atmonormandie.fr"), "32": ("Atmo Hauts-de-France", "atmo-hdf.fr"), "44": ("Atmo Grand Est", "atmo-grandest.eu"),
       "52": ("Air Pays de la Loire", "airpl.org"), "53": ("Air Breizh", "airbreizh.asso.fr"), "75": ("Atmo Nouvelle-Aquitaine", "atmo-nouvelleaquitaine.org"),
       "76": ("Atmo Occitanie", "atmo-occitanie.org"), "84": ("Atmo Auvergne-Rhône-Alpes", "atmo-auvergnerhonealpes.fr"),
       "93": ("AtmoSud", "atmosud.org"), "94": ("Qualitair Corse", "qualitaircorse.org")}


def js(u, delai=90):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "vivre-dans-un-territoire"}), timeout=delai))


def essayer(quoi, fn, defaut):
    try:
        return fn()
    except Exception as e:  # noqa: BLE001 — une source muette n'arrête pas la préparation
        print(f"· ⚠ {quoi} : pas de réponse ({type(e).__name__}), à chercher à la main")
        return defaut


def nu(t):
    return "".join(c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn").lower()


def km(a, b):
    x = math.radians(b[0] - a[0]) * math.cos(math.radians((a[1] + b[1]) / 2))
    return 6371 * math.hypot(x, math.radians(b[1] - a[1]))


def horaires(tous, region, deps, epcis):
    """Jeux d'horaires (GTFS) dont la zone couvre le territoire, du plus local au plus large."""
    R = []
    for d in tous:
        if d.get("type") != "public-transit":
            continue
        for z in d.get("covered_area") or []:
            t, i = z.get("type"), z.get("insee")
            rang = 0 if t == "epci" and i in epcis else 1 if t == "departement" and i in deps else 2 if t == "region" and i == region else 3 if t == "pays" or z.get("nom") == "France" else None
            G = [r for r in d.get("resources") or [] if r.get("format") == "GTFS" and r.get("url")]
            if rang is not None and G:
                g = max(G, key=lambda r: (r.get("metadata") or {}).get("end_date") or "")
                R.append((rang, d["title"], g["url"], (g.get("metadata") or {}).get("end_date") or "", d.get("licence") or "", d.get("page_url") or ""))
                break
    return sorted(R)


def ecrire(chemin, contenu):
    if os.path.exists(chemin):
        chemin += ".nouveau"
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(contenu if isinstance(contenu, str) else json.dumps(contenu, ensure_ascii=False, indent=1) + "\n")
    print("écrit :", chemin)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cache = sys.argv[sys.argv.index("--bmo") + 1] if "--bmo" in sys.argv[:-1] else None
    args = [a for a in args if a != cache]
    if len(args) < 2:
        sys.exit(__doc__)
    sortie, codes = args[0], args[1:]
    geo = "https://geo.api.gouv.fr/"
    E = []
    for c in codes:
        if re.fullmatch(r"\d[0-9AB]\d{3}", c):
            c = js(f"{geo}communes/{c}?fields=codeEpci").get("codeEpci") or sys.exit(f"La commune {c} n'appartient à aucune intercommunalité.")
        if not re.fullmatch(r"\d{9}", c):
            sys.exit(f"« {c} » n'est ni un SIREN (9 chiffres) ni un code Insee (5 caractères).")
        E.append(js(f"{geo}epcis/{c}?fields=nom,codesDepartements,codesRegions,population"))
    deps, regions = sorted({d for e in E for d in e["codesDepartements"]}), sorted({r for e in E for r in e["codesRegions"]})
    C = [c for e in E for c in js(f"{geo}epcis/{e['code']}/communes?fields=nom,code,centre,population,codeDepartement")]
    pt = lambda c: c["centre"]["coordinates"]
    dedans, compte = {c["code"] for c in C}, {}
    for c in C:
        compte[c["codeDepartement"]] = compte.get(c["codeDepartement"], 0) + 1
    dep = max(compte, key=compte.get)
    nom_dep = js(f"{geo}departements/{dep}?fields=nom")["nom"]
    # Toute la France : la ville où l'on va peut être dans le département d'à côté.
    F = [(min(km(pt(c), pt(x)) for x in C), c) for c in js(f"{geo}communes?fields=nom,code,centre,population,codeDepartement", 180)
         if c["code"] not in dedans and c.get("centre") and (c.get("population") or 0) >= 3000 and abs(pt(c)[1] - pt(C[0])[1]) < 1.5 and abs(pt(c)[0] - pt(C[0])[0]) < 2]
    poles = sorted((c for d, c in F if d <= 25), key=lambda c: -c["population"])
    V = [c for d, c in F if d <= 15 and c["codeDepartement"] == dep]
    faire, trouve = [], []

    T = json.load(open(os.path.join(ICI, "territoire.exemple.json"), encoding="utf-8"))
    mardi = datetime.date.today() + datetime.timedelta(days=(1 - datetime.date.today().weekday()) % 7 or 7)
    T.update(_lisez_moi="Brouillon écrit par commencer.py : relire chaque ligne (references/construction.md).",
             nom=" et ".join(e["nom"] for e in E), court=re.sub(r"^(CC|CA|CU)\s+(du |de la |de l'|des |de |d')?", "", E[0]["nom"]),
             dep=dep, date=datetime.date.today().isoformat(), jour_type=mardi.strftime("%Y%m%d"),
             epci={e["code"]: [chr(65 + k), e["nom"], COULEURS[k % len(COULEURS)]] for k, e in enumerate(E)},
             anneau=[c["code"] for c in V], cours_eau="", gtfs_prefixe="", gares_filtre="", trains={"gtfs": "departement/gtfs_trains.zip", "liaisons": {}})
    T.pop("pole_bus", None)
    if poles:
        p = poles[0]
        T["pole_bus"] = [p["nom"], round(pt(p)[1], 4), round(pt(p)[0], 4), 1.6]
        trouve.append(f"Ville voisine proposée comme pôle : **{p['nom']}** ({p['population']} habitants, `pole_bus`), la plus peuplée à moins de 25 km. La remplacer si les habitants vont surtout ailleurs"
                      + (f" ; suivantes : {', '.join(c['nom'] for c in poles[1:4])}." if len(poles) > 1 else "."))
    else:
        faire.append("Aucune ville de plus de 3 000 habitants à moins de 25 km : choisir le pôle à la main (`pole_bus`).")
    faire.append(f"Vérifier `court` (« {T['court']} »), `jour_type` (mardi {mardi:%d/%m/%Y} : il faut un mardi **hors vacances scolaires** et couvert par les horaires), `cours_eau`, `gares_filtre` et `trains.liaisons`.")
    if len(compte) > 1:
        faire.append(f"Territoire sur plusieurs départements ({', '.join(f'{d} : {n} communes' for d, n in sorted(compte.items()))}). `construire.py` lit les fichiers d'**un seul** département (`dep` = {dep}) : "
                     "adresses, écoles et loyers des autres communes sont à compléter. À chiffrer avant de commencer.")

    G = essayer("horaires (transport.data.gouv.fr)", lambda: horaires(js("https://transport.data.gouv.fr/api/datasets", 180), regions[0], deps, {e["code"] for e in E}), [])
    ferre = [g for g in G if re.search(r"\bter\b|sncf|ferroviaire|train", nu(g[1]))]
    cars = [g for g in G if g not in ferre and g[0] <= 2 and not re.search(r"vols|avion|bateau|maritime|navette|covoiturage", nu(g[1]))]
    regional = next((g for g in cars if re.search(r"interurbain|regional|scolaire|cars?\b", nu(g[1])) and "agregat" not in nu(g[1])), cars[0] if cars else None)
    src = {"_lisez_moi": T["sources"]["_lisez_moi"]}
    if regional:
        src["gtfs"] = regional[2]
        trouve.append(f"Cars : **{regional[1]}** (valable jusqu'au {regional[3] or '?'}, licence {regional[4]}). Autres jeux : " + (" ; ".join(f"[{g[1]}]({g[5]})" for g in cars if g is not regional) or "aucun") + ".")
    else:
        faire.append("Aucun horaire de car trouvé : demander le GTFS à la région (autorité organisatrice). Sans lui, pas de temps de trajet en car.")
    if ferre:
        src["gtfs_trains"] = ferre[0][2]
        trouve.append(f"Trains : **{ferre[0][1]}** (valable jusqu'au {ferre[0][3] or '?'}).")
    else:
        faire.append("Aucun horaire de train trouvé sur transport.data.gouv.fr.")
    T["sources"] = src

    vie = {"dans": "dans " + T["court"], "bassins": {}}
    if cache:
        def bassins():
            sys.path.insert(0, ICI)
            import construire_vie as v
            os.makedirs(cache, exist_ok=True)
            it = v.lire_xlsx(v.telecharger("bmo", cache))
            h = next(x for x in it if "Nom métier BMO" in x)
            b = next(k for k, x in enumerate(h) if re.fullmatch(r"BE\d\d", str(x)))
            n, d = next(k for k, x in enumerate(h) if re.fullmatch(r"NOMBE\d\d", str(x))), next(k for k, x in enumerate(h) if str(x) == "Dept")
            return dict(sorted({(str(r[b]), str(r[n]).title()) for r in it if len(r) > max(b, n, d) and str(r[d]).zfill(2) in deps}))
        vie["bassins"] = essayer("bassins d'emploi", bassins, {})
    if vie["bassins"]:
        faire.append("`vie.config.json > bassins` contient **tous** les bassins d'emploi du département : ne garder que celui ou ceux du territoire.")
    else:
        faire.append("Bassins d'emploi à renseigner dans `vie.config.json` : relancer avec `--bmo /tmp/cache`, ou lire la colonne « BE » de l'enquête Besoins en main-d'œuvre.")
    faire.append(f"Relire `vie.config.json > dans` (« {vie['dans']} ») : la phrase doit être française.")

    B = essayer("bruit (data.gouv.fr)", lambda: js("https://www.data.gouv.fr/api/1/datasets/?page_size=30&q=" + urllib.parse.quote("classement sonore " + nom_dep))["data"], [])
    mot = re.compile(r"(?<![\w-])" + re.escape(nu(nom_dep)) + r"(?![\w-])")   # « Ain » n'est pas « Maine-et-Loire »
    B = [d for d in B if "sonore" in nu(d["title"]) and (mot.search(nu(d["title"])) or mot.search(nu((d.get("organization") or {}).get("name"))))]
    if B:
        trouve.append("Bruit des grands axes, à brancher dans `vie.config.json > bruit` (il faut un fichier shapefile zippé, une adresse pour les routes, une pour le rail) :\n"
                      + "\n".join(f"  - [{d['title']}]({d['page']}) · formats : {', '.join(sorted({(r.get('format') or '?').split(' (')[0] for r in d['resources']}))}" for d in B[:6]))
    else:
        faire.append(f"Classement sonore : rien trouvé sur data.gouv.fr pour « {nom_dep} ». Le demander à la direction départementale des territoires, ou s'en passer (la ligne « bruit » disparaît seule).")
    if regions[0] in AIR:
        faire.append(f"Qualité de l'air : demander à **{AIR[regions[0]][0]}** ({AIR[regions[0]][1]}) l'adresse de son service WFS des indices par commune, à mettre dans `vie.config.json > air`. Facultatif.")
    faire += ["Demander **le jour même**, au nom du porteur, les accès DATAtourisme et France Travail (`references/reproduire.md`, « Les accès »).",
              "Recopier l'identité (marque, charte, logo) seulement avec l'accord écrit de son titulaire (`references/identite.md`)."]

    pop = sum(c.get("population") or 0 for c in C)
    os.makedirs(sortie, exist_ok=True)
    ecrire(os.path.join(sortie, "territoire.json"), T)
    ecrire(os.path.join(sortie, "vie.config.json"), vie)
    ecrire(os.path.join(sortie, "a-faire.md"), f"# {T['nom']} : premiers pas\n\n{len(C)} communes, environ {pop} habitants, département {dep} ({nom_dep}). Brouillon du {datetime.date.today():%d/%m/%Y}.\n\n"
           "## Trouvé, à confirmer\n\n" + "\n".join("- " + x for x in trouve) + "\n\n## À faire ou à demander\n\n" + "\n".join("- [ ] " + x for x in faire)
           + "\n\n## Ensuite\n\n`python3 outils/telecharger_departement.py outils/territoire.json --associations`, puis `references/reproduire.md`.\n")


if __name__ == "__main__":
    main()
