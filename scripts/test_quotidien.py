#!/usr/bin/env python3
"""Test des données de la vie quotidienne (construire_quotidien.py), sans réseau.

    python3 test_quotidien.py [DOSSIER_DU_DEPOT]

Une règle, un test :
Q1 un exploitant en nom propre ou non diffusible est compté, jamais nommé ; une ferme en société garde sa raison sociale
Q2 une source muette garde sa dernière version, et l'échec est rapporté
Q3 un résultat invraisemblable est refusé et rien n'est écrit
Q4 les contours de bruit : conversion Lambert 93, point dedans et dehors, contour simplifié fidèle
Q5 la population affichée est celle de l'Insee, comparée à six ans au moins
Q6 la qualité de l'air porte sur douze mois, y compris au 1er janvier et un 29 février
Q7 la météo ne compte que des années finies, et n'est refaite qu'une fois l'année close
Q9 une source annuelle sans nouvelle édition n'est pas téléchargée ; une nouvelle édition est annoncée
Q10 prix de l'eau : facture lue dans les deux formats officiels, faute de frappe écartée, service inconnu non inventé
Q8 avec un dépôt en argument : ses fichiers sont cohérents entre eux et ne contiennent aucune donnée de personne
"""
import json, os, re, sys, tempfile, time

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import construire_quotidien as Q

echecs = []


def verifie(quoi, ok, vu=""):
    print(("✔ " if ok else "✖ ") + quoi + ("" if ok else f"  (obtenu : {vu})"))
    if not ok:
        echecs.append(quoi)


# ---------- Q1
def ferme(siret, nom, **k):
    return {"siret": siret, "denominationcourante": nom, "raisonSociale": nom, "venteAnnuaire": {"venteParticuliers": True}, "categories": [], "siteWebs": k.get("web", []),
            "activites": [{"nom": "Production"}], "certificats": [{"etatCertification": k.get("etat", "ENGAGEE")}],
            "productions": [{"nom": k.get("prod", "Légumes frais n.c.a.")}],
            "adressesOperateurs": [{"codeCommune": "99001", "active": True, "typeAdresseOperateurs": ["Siège social"], "lieu": "3 rue Secrète"}]}


OPS = [ferme("11111111100011", "DUPOND Zoé"), ferme("22222222200011", "EARL DES PRES"), ferme("33333333300011", "MARTIN Paul"), ferme("44444444400011", "GAEC ARRETE", etat="ARRETEE"),
       ferme("55555555500011", "LES ECURIES DU VAL"), ferme("66666666600011", "SCEA SANS TABLE", prod="Prairie permanente"),
       ferme("77777777700011", "EARL DU LIEN", web=[{"url": "javascript:alert(1)"}, {"url": "https://ferme.exemple/"}])]
REP = {"111111111": ("1000", "O", None), "222222222": ("6598", "O", "EARL DES PRES"), "333333333": ("6598", "P", "MARTIN PAUL"), "444444444": ("6533", "O", "GAEC ARRETE"),
       "555555555": ("9220", "O", "LES ECURIES DU VAL"), "666666666": ("6597", "O", "SCEA SANS TABLE"), "777777777": ("6598", "O", "EARL DU LIEN")}


def faux_js(u):
    if "agencebio" in u:
        return {"nbTotal": len(OPS), "items": OPS}
    s = u.split("q=")[1]
    n, d, r = REP[s]
    return {"results": [{"siren": s, "etat_administratif": "A", "nature_juridique": n, "statut_diffusion": d, "nom_raison_sociale": r}]}


vrai_js, vrai_sleep = Q.js, time.sleep
Q.js, time.sleep = faux_js, lambda s: None
L, np = Q.fermes({"99001"}, {"99"})
t = json.dumps(L, ensure_ascii=False)
verifie("Q1 nom propre et non diffusible : comptés, jamais nommés", np == 2 and not re.search("dupond|zoé|martin", t, re.I), (np, t))
verifie("Q1 sociétés actives et engagées seulement, avec quelque chose à vendre", [x[0] for x in L] == ["EARL Des Pres", "EARL Du Lien"], t)
verifie("Q1 ni adresse, ni lien dangereux", "Secrète" not in t and "javascript" not in t and L[1][3] == "https://ferme.exemple/", t)
verifie("Q1 noms officiels remis en forme", Q.beau_nom("EARL LA FERME DES BRUYERES") == "EARL La Ferme des Bruyères" and Q.beau_nom("FERME DE L'AULNOY") == "Ferme de l'Aulnoy", Q.beau_nom("FERME DE L'AULNOY"))

# ---------- Q4
lo, la = Q.vers_wgs(684803.14, 6740450.71)              # Adon (45), coordonnées de la Base adresse nationale
verifie("Q4 Lambert 93 vers longitude et latitude, au mètre près", abs(lo - 2.797135) < 2e-5 and abs(la - 47.764274) < 2e-5, (lo, la))
C = [[(0, 0), (100, 0), (100, 100), (0, 100), (0, 0)], [(40, 40), (60, 40), (60, 60), (40, 60), (40, 40)]]
verifie("Q4 point dedans, dehors, dans un trou", Q.dedans(10, 10, C) and not Q.dedans(150, 10, C) and not Q.dedans(50, 50, C))
rond = [(100 * Q.math.cos(k / 60 * Q.math.pi), 100 * Q.math.sin(k / 60 * Q.math.pi)) for k in range(120)]
rond.append(rond[0])
S = Q.simplifier(rond, 4)
aire = lambda P: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:]))) / 2
verifie("Q4 contour simplifié : fermé, plus léger, même surface à 6 % près", S[0] == S[-1] and len(S) < 40 and abs(aire(S) / aire(rond) - 1) < .06, (len(S), aire(S) / aire(rond)))

# ---------- Q6 (dates aux bornes)
vrai_strftime, vrai_time = time.strftime, time.time


def au(jour):
    s = time.mktime(time.strptime(jour + " 12", "%Y-%m-%d %H"))
    time.time = lambda: s
    time.strftime = lambda f, t=None: vrai_strftime(f, t if t is not None else time.localtime(s))


for jour in ("2027-01-01", "2028-02-29", "2026-12-31"):
    au(jour)
    base = time.time()
    feats = [{"properties": {"date_ech": vrai_strftime("%Y-%m-%dT00:00:00", time.localtime(base - k * 86400)), "code_qual": 3 if k % 4 == 0 else 2}} for k in range(-2, 800)]
    Q.js = lambda u: {"features": feats}
    a = Q.air({"wfs": "https://x", "couche": "c", "nom": "Test", "ref": ["1", "Ref"]}, {"99001", "99002"})
    verifie(f"Q6 air au {jour} : douze mois, un jour sur quatre", a["c"] == {"99001": 25, "99002": 25} and a["ref"] == ["Ref", 25], a)
Q.js = lambda u: {"features": feats[:100]}
try:
    Q.air({"wfs": "https://x", "couche": "c", "nom": "Test", "ref": ["1", "Ref"]}, {"99001"})
    verifie("Q6 trop peu de jours mesurés : rien n'est affiché", False)
except (ValueError, TypeError):
    verifie("Q6 trop peu de jours mesurés : rien n'est affiché", True)

# ---------- Q7 : lecture d'une station
def lignes(annees, douze=12):
    t = "NUM_POSTE;LAT;LON;AAAAMM;INST;NBJRR1;NBJTX30;NBJGELEE\n"
    for a in annees:
        for m in range(1, douze + 1):
            t += f"99001001;47;2;{a}{m:02d};{0 if a == 2026 else 10000};10;2;4\n"
    return Q.gzip.compress(t.encode())


vrai_octets = Q.octets
Q.octets = lambda u, *a, **k: lignes(range(2015, 2027))
L, der = Q.une_station(["x"], 2025)
verifie("Q7 l'année en cours, déjà en douze lignes, n'est pas comptée", der == 2025 and L[0][3] == 2000, (der, L))

# ---------- Q10
def classeur(noms):
    b = io.BytesIO()
    with Q.zipfile.ZipFile(b, "w") as z:
        for n, t in noms.items():
            z.writestr(n, t)
    return b.getvalue()


import io
NS = 'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"'
cel = lambda v, r=1: f'<table:table-cell table:number-columns-repeated="{r}"' + (f' office:value-type="float" office:value="{v}"/>' if isinstance(v, (int, float)) else f'><text:p>{v}</text:p></table:table-cell>')
rang = lambda L: "<table:table-row>" + "".join(cel(*x) if isinstance(x, tuple) else cel(x) for x in L) + "</table:table-row>"
ods = classeur({"content.xml": f'<office:doc {NS}><table:table table:name="Autre">{rang(["piège"])}</table:table><table:table table:name="Prix">{rang(["Id", "vide", "vide", "Prix"])}{rang([7, ("", 2), 2.5])}{rang([8, ("", 2), 1.25])}</table:table></office:doc>'})
R_ = list(Q.lire_ods(ods, "Prix"))
verifie("Q10 classeur ODS : bonne feuille, cellules répétées, nombres", R_ == [["Id", "vide", "vide", "Prix"], ["7", "", "", "2.5"], ["8", "", "", "1.25"]], R_)


def faux_eau(u, *a, **k):
    ac = "_AC" in u
    if "2026" in u:
        raise Q.urllib.error.HTTPError(u, 404, "absent", {}, None)
    if "Composition" in u:
        h = ["Code INSEE de la commune adhérente", "Identifiant SISPEA de l'entité de gestion à laquelle la commune adhère", "Collecte" if ac else "Distribution"]
        L = [h] + [[f"{c:05d}", 1 + c % 9000, "Oui"] for c in range(1001, 36001)] + ([] if ac else [["99001", 1, "Oui"], ["99002", 2, "Oui"], ["99002", 99999, "Oui"]])
        x = "".join("<row>" + "".join(f'<c r="{"ABC"[k]}1" t="inlineStr"><is><t>{v}</t></is></c>' for k, v in enumerate(r)) + "</row>" for r in L)
        return classeur({"x.xlsx": classeur({"xl/worksheets/sheet1.xml": f'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>{x}</sheetData></worksheet>'})})
    return b"AC" if ac else b"AEP"


def faux_ods(b, f):
    yield ["Id SISPEA de l'entité de gestion", "D204.0" if b == b"AC" else "D102.0"]
    for k in range(1, 9001):
        yield [str(k), "210" if k == 5 else "3.0" if b == b"AC" else "2.1"]       # 210 € : virgule oubliée


Q.octets, vrai_ods, Q.lire_ods = faux_eau, Q.lire_ods, faux_ods
au("2026-12-24")
e = Q.eau()
verifie("Q10 prix du m³, eau et assainissement", e["01001"][:2] == [2.1, 3.0], e.get("01001"))
verifie("Q10 pas de réseau collectif : 0, et non « inconnu »", e["99001"] == [2.1, 0, 2026], e.get("99001"))
verifie("Q10 un des services inconnu : pas de prix inventé", e["99002"][0] is None, e.get("99002"))
verifie("Q10 faute de frappe écartée", e["01004"][0] is None or e["01004"][0] < 12)
Q.octets, Q.lire_ods = vrai_octets, vrai_ods

# ---------- assemblage : Q2, Q3, Q5, Q7, Q9
CODES = [f"{d:02d}{n:03d}" for d in range(1, 96) for n in range(1, 381)][:35000] + ["99001", "99002"]
ST = [[f"S{k}", 45 + k / 100, 2.0, 1900 + k if k % 5 == 0 else None, 110, 20, 30] for k in range(400)]
appels = []


def monter(pop=(1000, 900), edition=2025, eau=2.0, **pannes):
    def ou(cle, v, ed=None):
        def f(*a):
            if cle in pannes:
                raise ValueError("source muette")
            if ed is not None and a and a[-1] == ed:
                raise Q.Inchange
            appels.append(cle)
            return v
        return f
    Q.population = ou("population", (edition, {c: pop for c in CODES}), edition)
    Q.taxe = ou("taxe", (2025, {c: [40.0, None] for c in CODES}), 2025)
    Q.etes = ou("etes", ("https://x/1", {c: [5, 3, 7] for c in CODES}), "https://x/1")
    Q.stations = lambda finie: ou("meteo", (finie, ST))()
    Q.centres = lambda: {c: (45 + i % 400 / 100, 2.0) for i, c in enumerate(CODES)}
    Q.eau = ou("eau", {c: [eau, 1.5, 2026] for c in CODES})
    Q.cantines = ou("cantines", (2024, {"99001": [["e", 100, 1, 1, 20, 40]]}))
    Q.fermes = ou("fermes", ([["EARL Test", "99001", ["légumes"], ""]], 3))


site = tempfile.mkdtemp(prefix="test-quotidien-")
json.dump({"communes": [{"i": "99001", "n": "Un", "p": 990}, {"i": "99002", "n": "Deux", "p": 1010}]}, open(os.path.join(site, "data.json"), "w"))
lire = lambda n: json.load(open(os.path.join(site, n), encoding="utf-8"))
suivi, dits = {}, []
noter = lambda k, ok, m, n: suivi.__setitem__(k, ok)


def passer(jour, auto=True):
    au(jour)
    appels.clear(), suivi.clear(), dits.clear()
    return Q.fabriquer(site, {}, site, auto, False, noter, dits.append)


monter()
passer("2026-12-24", False)
q = lire("quotidien.json")
verifie("Q5 population de l'Insee reprise partout", [c["p"] for c in lire("data.json")["communes"]] == [1000, 1000] and q["c"]["99001"]["p"] == [1000, 900], q["c"]["99001"])
verifie("Q5 évolution calculée sur la population d'il y a six ans", lire("quotidien/99.json")["99001"][1] == 11.1)
verifie("Q5 toute la France, un fichier par département", len(os.listdir(os.path.join(site, "quotidien"))) == 94 and len(lire("quotidien/45.json")["45001"]) == len(Q.CHAMPS) == 13)
t0 = os.stat(os.path.join(site, "quotidien.json")).st_mtime_ns
n = passer("2026-12-25")
verifie("Q9 nuit ordinaire : seules les sources du jour sont téléchargées", sorted(appels) == ["cantines", "fermes"], appels)
verifie("Q9 chaque source a sa ligne de suivi, même sans nouveauté", suivi == {k: True for k in ("population", "taxe", "etes", "meteo", "eau", "cantines", "fermes")}, suivi)
verifie("Q2 rien de nouveau : rien n'est écrit", n == 0 and os.stat(os.path.join(site, "quotidien.json")).st_mtime_ns == t0)
passer("2027-01-01")
verifie("Q10 l'eau est relue au bout d'une semaine", "eau" in appels, appels)
verifie("Q7 le 1er janvier, l'année finie n'est pas encore demandée", "meteo" not in appels, appels)
passer("2027-01-12")
verifie("Q7 le 12 janvier, elle l'est, et la nouveauté est annoncée", "meteo" in appels and lire("quotidien.json")["an"]["meteo"] == 2026 and any("2026" in d for d in dits), (appels, dits))
monter(edition=2026, pop=(1020, 910))
passer("2027-12-20")
verifie("Q9 nouvelle population : reprise et annoncée", lire("data.json")["communes"][0]["p"] == 1020 and any("population 2026" in d for d in dits), dits)
monter(edition=2026, pop=(1020, 910), taxe=1, fermes=1, eau=2.0, cantines=1)
passer("2028-02-29")
q = lire("quotidien.json")
verifie("Q2 sources muettes : dernière version gardée", q["c"]["99001"]["tf"] == [40.0, None] and q["fermes"]["np"] == 3 and q["c"]["99001"]["ca"] and lire("quotidien/99.json")["99002"][0] == 40.0, q["an"])
verifie("Q2 l'échec est rapporté source par source", [k for k, v in suivi.items() if not v] == ["taxe", "cantines", "fermes"], suivi)
avant = open(os.path.join(site, "quotidien.json")).read()
monter(edition=2027, pop=(300, 900), eau=9.9)
passer("2028-12-20")
q = lire("quotidien.json")
verifie("Q3 population divisée par trois : refusée et signalée, le reste passe", suivi["population"] is False and suivi["taxe"] and lire("data.json")["communes"][0]["p"] == 1020, suivi)
verifie("Q3 prix de l'eau multiplié par cinq : refusé", suivi["eau"] is False and q["c"]["99001"]["eau"][0] == 2.0, suivi)
time.strftime, time.time, time.sleep, Q.js = vrai_strftime, vrai_time, vrai_sleep, vrai_js

# ---------- Q8
if len(sys.argv) > 1:
    d = os.path.join(sys.argv[1], "site")
    D, q = (json.load(open(os.path.join(d, n), encoding="utf-8")) for n in ("data.json", "quotidien.json"))
    f = Q.lire_france(d)
    ici = {c["i"] for c in D["communes"]}
    verifie("Q8 mêmes communes et mêmes populations", set(q["c"]) == ici and all(q["c"][c["i"]]["p"][0] == c["p"] for c in D["communes"]))
    verifie("Q8 toutes les communes du territoire sont comparables", all(i in f and None not in f[i][:3] + f[i][5:] for i in ici), [i for i in ici if i not in f or None in f[i][:3] + f[i][5:]][:5])
    t = json.dumps({k: q[k] for k in ("fermes", "c")}, ensure_ascii=False)
    verifie("Q8 ni téléphone, ni courriel, ni numéro d'entreprise", not re.search(r"\b0\d([ .]?\d\d){4}\b|@|\b\d{14}\b|\b\d{9}\b", t))
    verifie("Q8 bruit : part des adresses de chaque commune", not q.get("bruit") or set(q["bruit"]["c"]) == ici)

print("\n" + ("Tout est conforme." if not echecs else f"{len(echecs)} écart(s)."))
sys.exit(1 if echecs else 0)
