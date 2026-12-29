#!/usr/bin/env python3
"""Test de la forme des sources : que fait le robot quand une colonne change de nom ?

    python3 test_sources.py [DOSSIER_DU_DEPOT]

Rien n'est contacté ni publié : de fausses sources, un faux territoire, les vrais programmes du robot.
Pour chaque source, et pour CHAQUE colonne que le robot lit :
1. la colonne change de nom : refusé, la version de la veille reste, la colonne est nommée, l'alerte part dès ce passage ;
2. la colonne se vide : refusé aussi, quand le renseignement s'affiche sur le site ;
3. tout redevient normal : la source repasse au vert toute seule.
Et l'inverse : une source qui bouge un peu, ou une colonne jamais vue, ne bloque rien.
"""
import contextlib, copy, importlib, io, json, os, shutil, subprocess, sys, tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
DEP = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None
ROBOT = os.path.join(DEP, "robot") if DEP else os.path.join(ICI, "robot")
OUTILS = os.path.join(DEP, "outils") if DEP and os.path.exists(os.path.join(DEP, "outils", "construire_quotidien.py")) else ICI
sys.path[:0] = [ROBOT, OUTILS]
import journal, maj_emploi, maj_entreprises, maj_francetravail, maj_pratique, maj_sante, maj_tourisme
import construire_quotidien as Q
import time
AUJ = time.strftime("%Y-%m-%d")
os.environ.update(FT_CLIENT_ID="essai-identifiant", FT_CLIENT_SECRET="essai-secret", DATATOURISME_KEY="essai-cle")
for m in (maj_emploi, maj_entreprises, maj_francetravail, maj_pratique, maj_sante, maj_tourisme, Q):
    m.time = type("T", (), {**{k: getattr(time, k) for k in dir(time) if not k.startswith("_")}, "sleep": staticmethod(lambda s: None)})
    m.journal = journal
echecs, points = [], 0


def verifie(quoi, ok, vu=""):
    global points
    points += 1
    if not ok:
        echecs.append(quoi)
        print("✖ " + quoi + f"  (obtenu : {str(vu)[:400]})")


# ---------- faux territoire
COM = [{"i": f"990{k:02d}", "n": f"Commune {k}", "lat": 47.5 + k / 100, "lon": 2.2, "p": 1000} for k in range(1, 5)]
N = 40
SITE = tempfile.mkdtemp(prefix="test-sources-")
J = lambda n: json.load(open(os.path.join(SITE, n), encoding="utf-8"))
E_ = lambda n, v: json.dump(v, open(os.path.join(SITE, n), "w", encoding="utf-8"), ensure_ascii=False)


def zero():
    E_("data.json", {"communes": COM, "L": {}, "cfg": {"dep": "99", "centres": [["99001", 10]], "bassin": ["BASBMO", "1"]}})
    E_("etat.json", {"sources": {}})
    for n in ("tourisme.json", "entreprises.json", "emploi.json"):
        if os.path.exists(os.path.join(SITE, n)):
            os.remove(os.path.join(SITE, n))


ici = lambda k: COM[k % 4]["i"]


def change(L, colonne, comment):
    """La même liste, avec une colonne renommée ou vidée. « a>b » : colonne b de l'objet (ou de la liste d'objets) a."""
    L = copy.deepcopy(L)
    *chemin, c = colonne.split(">")

    def aller(x, ch):
        if isinstance(x, list):
            for y in x:
                aller(y, ch)
        elif isinstance(x, dict):
            if ch:
                aller(x.get(ch[0]), ch[1:])
            elif c in x:
                v = x.pop(c)
                x[c + "_nouveau" if comment == "nom" else c] = v if comment == "nom" else None
    aller(L, chemin)
    return L


def lancer(module, *args):
    """Lance le programme comme le fait la tâche de nuit (y compris la note dans le bilan)."""
    cle = {"maj_sante": "sante", "maj_tourisme": "tourisme", "maj_emploi": "offres"}.get(module.__name__)
    sys.argv = [module.__name__ + ".py", *args]
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            module.main()
        except (Exception, SystemExit) as e:
            if cle and getattr(e, "code", 1) not in (None, 0):
                journal.noter(SITE, cle, False, str(e.code) if isinstance(e, SystemExit) else type(e).__name__ + " : " + str(e))
            return
        if cle:
            journal.noter(SITE, cle, True)


def etat(cle):
    return J("etat.json")["sources"].get(cle) or {}


def epreuve(nom, cle, passer, lire, source, colonnes, affichees=()):
    """source : la fausse source, dans l'ordre normal. passer(source) lance le vrai programme ; lire() rend ce que le site affiche."""
    zero()
    passer(source)
    verifie(f"{nom} : premier passage", etat(cle).get("ok") is True and lire(), etat(cle))
    formes = J("etat.json").get("formes") or {}
    verifie(f"{nom} : aucune colonne attendue n'est inconnue", not any(f.get("jamais") for f in formes.values()), formes)
    bon = lire()
    passer(source)
    verifie(f"{nom} : rien n'a changé, rien ne bloque", etat(cle).get("ok") is True and lire() == bon, etat(cle))
    for comment, liste in (("nom", colonnes), ("vide", affichees)):
        for c in liste:
            dit = f"{nom}, « {c} » " + ("renommée" if comment == "nom" else "vidée")
            passer(source)                      # chaque cas part d'une version saine
            passer(change(source, c, comment))
            s = etat(cle)
            verifie(f"{dit} : refusée", s.get("ok") is False and s.get("forme") is True, s)
            verifie(f"{dit} : la version de la veille reste", lire() == bon)
            verifie(f"{dit} : expliquée en clair", "a changé de forme" in (s.get("raison") or "") and (comment == "vide" or c.split(">")[-1] in s["raison"] or "«" in s["raison"] or "disparu" in s["raison"]), s.get("raison"))
    if colonnes:
        v = subprocess.run([sys.executable, os.path.join(ROBOT, "bilan.py"), SITE, "Essai", "https://exemple.fr/"], capture_output=True, text=True, env={**os.environ, "GITHUB_OUTPUT": os.path.join(SITE, "sortie")})
        verifie(f"{nom} : l'alerte part dès le premier passage", "persistant=oui" in open(os.path.join(SITE, "sortie")).read(), v.stdout + v.stderr)
        os.remove(os.path.join(SITE, "sortie"))
    passer(source)
    verifie(f"{nom} : retour à la normale", etat(cle).get("ok") is True and "forme" not in etat(cle) and lire() == bon, etat(cle))


# ---------- santé
PS = [{"nom": f"NOM{k}", "code_commune": ici(k), "libelle_profession": "Infirmier" if k % 2 else "Médecin généraliste", "coordonnees": {"lat": 47.5, "lon": 2.2}, "adresse": f"{k} RUE X 45000 VILLE",
       "adresse3": f"{k} RUE X", "code_postal": "45000", "convention": "Secteur 1", "telephone": f"02 00 00 00 {k:02d}"} for k in range(N)]
FI = [{"com_code": ici(k), "rslongue": f"LIEU {k}", "rs": f"LIEU {k}", "libcategetab": sorted(maj_sante.CAT)[0], "coord": {"lat": 47.5, "lon": 2.2}, "numvoie": k, "typvoie": "RUE", "voie": "X",
       "address": f"{k} RUE X", "ligneacheminement": "45000 VILLE", "telephone": "0200000000"} for k in range(N)]


def sante(S):
    maj_sante.ods = lambda ds, where: S["ps"] if "professionnels" in ds else S["fi"]
    lancer(maj_sante, os.path.join(SITE, "data.json"))


epreuve("Santé", "sante", sante, lambda: {k: J("data.json")["L"].get(k) for k in ("ps", "finess")}, {"ps": PS, "fi": FI},
        ["ps>" + c for c in ("nom", "code_commune", "libelle_profession", "coordonnees", "adresse3", "code_postal", "convention", "telephone")]
        + ["fi>" + c for c in ("com_code", "rslongue", "libcategetab", "coord", "numvoie", "typvoie", "voie", "address", "telephone")],
        ["ps>telephone", "fi>telephone"])
sante({"ps": PS, "fi": FI})
moins = copy.deepcopy(PS)
for x in moins[:8]:
    x["telephone"] = None
sante({"ps": moins[:-3], "fi": FI})
verifie("Santé : trois départs et huit numéros retirés, c'est la vie normale", etat("sante").get("ok") is True and len(J("data.json")["L"]["ps"]) == N - 3, etat("sante"))
zero()
sante({"ps": change(PS, "convention", "nom"), "fi": FI})
f = (J("etat.json").get("formes") or {}).get("professionnels de santé") or {}
verifie("Santé : colonne jamais vue au premier passage : acceptée, mais signalée", etat("sante").get("ok") is True and f.get("jamais") == ["convention"], f)
b = subprocess.run([sys.executable, os.path.join(ROBOT, "bilan.py"), SITE, "Essai", "https://exemple.fr/"], capture_output=True, text=True).stdout
verifie("Santé : le bilan nomme la colonne jamais vue", "jamais vues" in b and "convention" in b, b)

# ---------- vie pratique
prix = {x: v for c in maj_pratique.CARBURANTS for x, v in (("Prix " + c, "1.75"), (f"Prix {c} mis à jour le", AUJ + "T08:00:00"))}
CA = [{"id": k, "latitude": 4750000 + k * 100, "longitude": 220000, "Adresse": f"{k} route", "Ville": "VILLE", "Automate 24-24 (oui/non)": "Oui", **prix} for k in range(N)]
DA = [{"c_com_insee": ici(k), "c_lat_coor1": 47.5 + k / 1000, "c_long_coor1": 2.2, "c_nom": f"Salle {k}", "c_acc": "Extérieur" if k % 2 else "Intérieur", "c_acc_lib": "t", "c_acc_complt": "près de l'entrée",
       "c_dispo_horaires": "24/24, 7/7 ; 24/7", "c_etat_fonct": "En fonctionnement", "c_doublon": "f"} for k in range(N)]


def pratique(S):
    maj_pratique.lignes = lambda r, f, max_pages=60: S["ca"] if r == maj_pratique.CARBU else [x for x in S["da"] if x["c_com_insee"] == f["c_com_insee__exact"]]
    lancer(maj_pratique, os.path.join(SITE, "data.json"))


L_ = lambda k: lambda: J("data.json")["L"].get(k)
epreuve("Carburants", "carbu", pratique, L_("carbu"), {"ca": CA, "da": DA}, ["ca>" + c for c in CA[0]], ["ca>Adresse", "ca>Ville", "ca>Automate 24-24 (oui/non)", "ca>Prix Gazole", "ca>Prix E85"])
epreuve("Défibrillateurs", "dae", pratique, L_("dae"), {"ca": CA, "da": DA}, ["da>" + c for c in DA[0] if c != "c_com_insee"], ["da>c_nom", "da>c_acc", "da>c_dispo_horaires"])
zero()
pratique({"ca": CA, "da": DA})
pratique({"ca": change(CA, "Prix Gazole", "nom"), "da": DA})
verifie("Vie pratique : une source changée ne bloque pas l'autre", etat("carbu").get("ok") is False and etat("dae").get("ok") is True)

# ---------- entreprises
EN = [{"nom_complet": f"SOCIETE {k}", "nature_juridique": "5710", "statut_diffusion": "O", "activite_principale": "10.71C", "matching_etablissements": [
    {"siret": f"{k:014d}", "commune": ici(k), "etat_administratif": "A", "statut_diffusion_etablissement": "O", "activite_principale": "10.71C" if k % 2 else "43.21A", "liste_enseignes": [f"ENSEIGNE {k}"],
     "tranche_effectif_salarie": "11", "latitude": "47.5", "longitude": "2.2"}]} for k in range(2 * N)]


def entreprises(S):
    def get(url):
        c = url.split("code_commune=")[1][:5]
        return {"total_pages": 1, "results": [x for k, x in enumerate(S) if ici(k) == c]}
    maj_entreprises.get = get
    lancer(maj_entreprises, os.path.join(SITE, "data.json"), os.path.join(SITE, "entreprises.json"))


epreuve("Entreprises", "entr", entreprises, lambda: J("entreprises.json")["e"], EN, list(EN[0]) + ["matching_etablissements>" + c for c in EN[0]["matching_etablissements"][0]],
        ["matching_etablissements>liste_enseignes", "matching_etablissements>tranche_effectif_salarie", "matching_etablissements>latitude"])
zero()
entreprises(change(EN, "statut_diffusion", "nom"))
verifie("Entreprises : sans la colonne « diffusion », rien n'est affiché, même au premier passage", etat("entr").get("ok") is False and not os.path.exists(os.path.join(SITE, "entreprises.json")), etat("entr"))

# L'Insee remplace les codes d'activité les 5 et 6 janvier 2027, dans la même colonne : (ancien code, nouveau code, ce qui s'affiche avant, après)
AUTO, ORDI = ("G", "Commerce et réparation automobile"), ("S", "Réparation d'ordinateurs et de biens personnels")
NAF = [("45.20A", "95.31G", AUTO, AUTO), ("45.20B", "95.31H", AUTO, AUTO), ("45.11Z", "47.81Y", AUTO, AUTO), ("45.31Z", "46.72Y", AUTO, AUTO), ("45.32Z", "47.82Y", AUTO, AUTO), ("45.40Z", "95.32Y", AUTO, AUTO),
       ("95.11Z", "95.10Y", ORDI, ORDI), ("10.71C", "10.71H", ("C", "Industries alimentaires"), ("C", "Industries alimentaires")), ("41.10A", "68.12Y", ("F", "Construction de bâtiments"), ("L", "Activités immobilières"))]


def codes(rang):
    S = copy.deepcopy(EN)
    for k, u in enumerate(S):
        u["activite_principale"] = u["matching_etablissements"][0]["activite_principale"] = NAF[k % len(NAF)][rang]
    return S


def affiches():
    return {r[0]: (r[2], r[3]) for r in J("entreprises.json")["e"]}


zero()
entreprises(codes(0))
verifie("Entreprises : anciens codes d'activité (NAF rév. 2)", affiches() == {f"SOCIETE {k}": NAF[k % len(NAF)][2] for k in range(len(EN))}, affiches())
entreprises(codes(1))
verifie("Entreprises : bascule de la nomenclature (NAF 2025), un garage reste un garage", etat("entr").get("ok") is True and affiches() == {f"SOCIETE {k}": NAF[k % len(NAF)][3] for k in range(len(EN))}, (etat("entr"), affiches()))

# ---------- France Travail
OF = [{"id": f"A{k}", "intitule": f"Poste {k}", "lieuTravail": {"commune": ici(k), "latitude": 47.5, "longitude": 2.2}, "entreprise": {"nom": f"Employeur {k}"}, "typeContrat": "CDI", "dateCreation": AUJ + "T08:00:00Z",
       "secteurActiviteLibelle": "Boulangerie"} for k in range(N)]


def offres(S):
    maj_emploi.jeton = lambda *a: "jeton"
    maj_emploi.chercher = lambda t, p: S if p["range"].startswith("0-") else []
    lancer(maj_emploi, os.path.join(SITE, "data.json"), os.path.join(SITE, "emploi.json"))


epreuve("Offres d'emploi", "offres", offres, lambda: J("emploi.json")["of"], OF, list(OF[0]), ["intitule", "entreprise", "typeContrat", "dateCreation", "secteurActiviteLibelle", "entreprise>nom"])
AG = [{"libelleEtendu": f"Agence {k}", "adressePrincipale": {"communeImplantation": "99001", "gpsLat": 47.5, "gpsLon": 2.2, "ligne4": f"{k} RUE", "ligne6": "99000 VILLE"}} for k in range(7)]
BB = [{"siret": f"{k:014d}", "citycode": ici(k), "headcount_min": 20, "headcount_max": 49, "company_name": f"SOCIETE {k}", "office_name": f"SITE {k}", "naf_label": "Boulangerie", "hiring_potential": 50.0 + k,
       "location": {"lat": 47.5, "lon": 2.2}, "is_high_potential": True} for k in range(N)]
EV = [{"dateEvenement": AUJ, "titre": f"Forum {k}", "ville": "Ville", "codeInsee": "99001", "latitude": 47.5, "longitude": 2.2, "urlDetailEvenement": "https://exemple.fr/1", "type": "Forum", "modalites": []} for k in range(N)]
VA = [{"codePeriode": "2026T2", "libPeriode": "2e trimestre 2026", "codeNomenclature": c, "valeurPrincipaleNombre": 100, "listeValeurParCaract": [{"codeCaract": "CDI", "pourcentage": 40.0}]}
      for c in ("PE", "TOFF-CUMUL12MOIS", "PE-CUMUL12MOIS")]


def ft(S):
    maj_francetravail.jeton = lambda *a: "jeton"
    maj_francetravail.appel = lambda t, p, body=None: (S["ag"] if "agences" in p else {"items": S["bb"] if "granddomain=A" in p else [], "hits": len(S["bb"])} if "labonneboite" in p
                                                       else {"content": S["ev"]} if "evenements" in p else {"listeValeursParPeriode": S["va"]})
    lancer(maj_francetravail, os.path.join(SITE, "data.json"))


FT = {"ag": AG, "bb": BB, "ev": EV, "va": VA}
F_ = lambda k: lambda: (J("data.json").get("ft") or {}).get(k)
epreuve("Agences France Travail", "ft_ag", ft, F_("ag"), FT, ["ag>libelleEtendu"], ["ag>libelleEtendu"])
epreuve("Entreprises qui recrutent", "ft_lbb", ft, F_("lbb"), FT, ["bb>" + c for c in ("siret", "company_name", "office_name", "naf_label", "headcount_max", "location", "hiring_potential")], ["bb>office_name", "bb>naf_label"])
epreuve("Événements emploi", "ft_ev", ft, F_("ev"), FT, ["ev>" + c for c in ("dateEvenement", "titre", "ville", "codeInsee", "longitude", "urlDetailEvenement", "type")], ["ev>ville", "ev>type"])
epreuve("Chiffres de l'emploi", "ft_off", ft, F_("off"), FT, ["va>" + c for c in ("codePeriode", "libPeriode", "codeNomenclature", "valeurPrincipaleNombre", "listeValeurParCaract")], ["va>listeValeurParCaract>pourcentage"])

# ---------- tourisme
base = lambda k, t: {"uuid": f"{t}{k}", "label": {"@fr": f"{t} {k}"}, "type": [t], "isLocatedAt": [{"geo": {"latitude": 47.5, "longitude": 2.2}, "address": [{"hasAddressCity": {"insee": ici(k)}}]}],
                     "hasContact": [{"homepage": ["https://exemple.fr/"]}]}
TO = {"ev": [{**base(k, "Event"), "takesPlaceAt": [{"startDate": AUJ, "endDate": AUJ}]} for k in range(N)], "bal": [base(k, "WalkingTour" if k % 2 else "CyclingTour") for k in range(N)],
      "poi": [base(k, "Restaurant" if k % 2 else "Castle") for k in range(N)]}


def tourisme(S):
    maj_tourisme.appel = lambda path, p, key: {"objects": S["ev" if "Event" in path else "bal" if path == "tour" else "poi"], "meta": {"total_pages": 1}}
    lancer(maj_tourisme, os.path.join(SITE, "data.json"), os.path.join(SITE, "tourisme.json"))


epreuve("Tourisme", "tourisme", tourisme, lambda: {k: J("tourisme.json").get(k) for k in ("ev", "bal", "poi")}, TO,
        [f"{k}>{c}" for k in ("ev", "bal", "poi") for c in ("uuid", "label", "type", "isLocatedAt", "hasContact")] + ["ev>takesPlaceAt"], ["bal>hasContact>homepage", "poi>hasContact>homepage"])
zero()
tourisme(TO)
velo = copy.deepcopy(TO)
for x in velo["bal"]:
    x["type"] = [t.replace("CyclingTour", "BikeTour") for t in x["type"]]
tourisme(velo)
verifie("Tourisme : balades à vélo renommées à la source, elles ne deviennent pas des balades à pied", etat("tourisme").get("ok") is False and "velo" in etat("tourisme").get("raison", ""), etat("tourisme"))

# ---------- vie quotidienne : cantines et fermes (les autres sources lisent leurs colonnes par leur nom exact, et s'arrêtent)
def csv_(L):
    return ("\n".join([";".join(L[0])] + [";".join("" if v is None else str(v) for v in x.values()) for x in L]) + "\n").encode()


REG = [{"id": k, "city_insee_code": ici(k), "sector_list": "['Ecole primaire']", "active_on_ma_cantine": "True", "daily_meal_count": 100 + k, "management_type": "direct", "production_type": "site"} for k in range(N)]
BIO = [{"canteen_id": k, "canteen_city_insee_code": ici(k), "canteen_sector_list": "['Ecole primaire']", "canteen_management_type": "direct", "canteen_production_type": "site", "teledeclaration_ratio_bio": 0.25,
        "teledeclaration_ratio_egalim_hors_bio": 0.2} for k in range(N)]
FE = [{"siret": f"{k:09d}00011", "venteAnnuaire": {"venteParticuliers": True}, "categories": [], "activites": [{"nom": "Production"}], "certificats": [{"etatCertification": "ENGAGEE"}], "productions": [{"nom": "Légumes"}],
       "adressesOperateurs": [{"codeCommune": ici(k), "active": True, "typeAdresseOperateurs": ["Siège social"]}], "siteWebs": [{"url": "https://ferme.exemple/"}]} for k in range(N)]
CODES = [f"{d:02d}{n:03d}" for d in range(1, 96) for n in range(1, 381)][:35000] + [c["i"] for c in COM]


def quotidien(S):
    def stop(*a):
        raise Q.Inchange
    premier = not os.path.exists(os.path.join(SITE, "quotidien.json"))
    Q.population = (lambda *a: (2025, {c: (1000, 900) for c in CODES})) if premier else stop
    Q.taxe = (lambda *a: (2025, {c: [40.0, None] for c in CODES})) if premier else stop
    Q.etes = (lambda *a: ("x", {c: [5, 3, 7] for c in CODES})) if premier else stop
    Q.stations = lambda finie: (finie, [[f"S{k}", 47 + k / 100, 2.0, 1900, 110, 20, 30] for k in range(5)])
    Q.centres = lambda: {c: (47.5, 2.0) for c in CODES}
    Q.eau = lambda cache=None: {c: [2.0, 1.5, 2026] for c in CODES}
    Q.ressource = lambda jeu, motif: "https://x/registre"
    Q.octets = lambda u, *a, **k: csv_(S["reg"]) if "registre" in u else csv_(S["bio"])
    Q.js = lambda u: ({"resources": [{"url": "https://x/campagne_td_2024.csv"}]} if "datasets" in u else {"nbTotal": N, "items": S["fe"]} if "agencebio" in u else
                      {"results": [{"siren": u.split("q=")[1], "etat_administratif": "A", "nature_juridique": "6598", "statut_diffusion": "O", "nom_raison_sociale": "EARL " + u.split("q=")[1]}]})
    with contextlib.redirect_stdout(io.StringIO()):
        Q.fabriquer(SITE, {}, SITE, True, False, lambda k, ok, raison, n: journal.noter(SITE, "q_" + k, ok, raison), lambda t: None)


def neuf(f):
    def g(S):
        if not J("etat.json")["sources"]:
            for n in ("quotidien.json",):
                if os.path.exists(os.path.join(SITE, n)):
                    os.remove(os.path.join(SITE, n))
            shutil.rmtree(os.path.join(SITE, "quotidien"), ignore_errors=True)
        f(S)
    return g


QS = {"reg": REG, "bio": BIO, "fe": FE}
epreuve("Cantines", "q_cantines", neuf(quotidien), lambda: {i: c["ca"] for i, c in J("quotidien.json")["c"].items()}, QS, ["reg>" + c for c in REG[0]] + ["bio>" + c for c in BIO[0]],
        ["reg>daily_meal_count", "reg>management_type", "bio>teledeclaration_ratio_bio"])
epreuve("Fermes bio", "q_fermes", neuf(quotidien), lambda: J("quotidien.json")["fermes"], QS, ["fe>" + c for c in FE[0]] + ["fe>adressesOperateurs>" + c for c in FE[0]["adressesOperateurs"][0]], ["fe>siteWebs"])
D = J("data.json")
Q0 = {"c": {c["i"]: {"tf": [40.0, 12.0], "eau": [2.0, 1.5, 2026]} for c in D["communes"] + [{"i": f"98{k:03d}"} for k in range(8)]}}
for cle, v, quoi in (("taxe", (2026, {i: [40.0, None] for i in Q0["c"]}), "taxe des ordures"), ("eau", {i: [2.0, None, 2027] for i in Q0["c"]}, "assainissement"), ("eau", {i: [None, 1.5, 2027] for i in Q0["c"]}, "prix de l'eau")):
    try:
        Q.invraisemblable(cle, v, D, Q0)
        verifie(f"Vie quotidienne : {quoi} effacé, refusé", False)
    except ValueError as e:
        verifie(f"Vie quotidienne : {quoi} effacé, refusé", "Format changé" in str(e) and quoi in str(e), e)
verifie("Un nom de colonne ne peut pas glisser de code dans la page", "<" not in (journal.noter(SITE, "q_air", False, "Format changé : <img src=x>") or J("etat.json")["sources"]["q_air"]["raison"]))

shutil.rmtree(SITE, ignore_errors=True)
print(f"{points} points contrôlés.")
if echecs:
    sys.exit(f"Test des sources ÉCHOUÉ : {len(echecs)} point(s).")
print("Test des sources réussi.")
