#!/usr/bin/env python3
"""Teste commencer.py sans réseau : réponses simulées des services publics.  python3 scripts/test_commencer.py"""
import contextlib, io, json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commencer as m

com = lambda c, n, lon, lat, p, d="01": {"code": c, "nom": n, "population": p, "codeDepartement": d, "centre": {"coordinates": [lon, lat]}}
DED = [com("01001", "Petit-Bourg", 4.90, 46.40, 900), com("01002", "Autre-Bourg", 4.95, 46.42, 4000)]
gtfs = lambda titre, zone, url: {"type": "public-transit", "title": titre, "licence": "lov2", "page_url": "https://x/" + url, "covered_area": [zone],
                                 "resources": [{"format": "GTFS", "url": "https://x/" + url, "metadata": {"end_date": "2027-07-01"}}]}


def faux(muet=(), bi=False):
    def js(u, delai=0):
        if any(x in u for x in muet):
            raise OSError("muet")
        if "/epcis/200000001/communes" in u:
            return DED + ([com("71002", "Outre-Saône", 4.88, 46.41, 500, "71")] if bi else [])
        if "/epcis/200000001?" in u:
            return {"nom": "CC du Val", "code": "200000001", "codesDepartements": ["01"], "codesRegions": ["84"], "population": 4900}
        if "/communes/01001" in u:
            return {"codeEpci": "200000001"}
        if "/departements/01" in u:
            return {"nom": "Ain"}
        if "/communes?" in u:
            return DED + [com("71270", "Mâcon", 4.83, 46.31, 35000, "71"), com("01053", "Voisine", 5.0, 46.3, 5000), com("69123", "Lyon", 4.83, 45.76, 500000, "69")]
        if "transport.data" in u:
            return [gtfs("Réseau interurbain régional", {"type": "region", "insee": "84"}, "cars"), gtfs("Réseau SNCF TGV et TER", {"type": "pays", "nom": "France"}, "trains"),
                    gtfs("Réseau interurbain breton", {"type": "region", "insee": "53"}, "bzh")]
        if "data.gouv.fr/api/1/datasets" in u:
            return {"data": [{"title": t, "page": "https://x", "resources": [], "organization": {"name": "DDT"}} for t in ("Classement sonore du Maine-et-Loire", "Classement sonore de l'Ain")]}
        raise AssertionError("adresse imprévue : " + u)
    return js


def lancer(d, code="200000001", **k):
    m.js = faux(**k)
    sys.argv = ["commencer.py", d, code]
    with contextlib.redirect_stdout(io.StringIO()):
        m.main()
    lire = lambda f: open(os.path.join(d, f), encoding="utf-8").read()
    return json.loads(lire("territoire.json")), lire("a-faire.md")


def main():
    R = []
    dire = lambda ok, t: R.append((bool(ok), t))
    with tempfile.TemporaryDirectory() as t:
        T, A = lancer(os.path.join(t, "a"))
        dire(T["pole_bus"][0] == "Mâcon", "le pôle peut être dans le département voisin")
        dire("Lyon" not in A, "une ville trop loin n'est pas proposée")
        dire(T["anneau"] == ["01053"], "l'anneau reste dans le département des fichiers")
        dire(T["sources"]["gtfs"].endswith("/cars") and T["sources"]["gtfs_trains"].endswith("/trains"), "cars et trains du bon territoire")
        dire("de l'Ain" in A and "Maine" not in A, "« Ain » n'est pas confondu avec « Maine-et-Loire »")
        dire(T["court"] == "Val" and T["dep"] == "01", "nom court et département")
        dire("Loges" not in T["nom"] and "REMI45" not in json.dumps(T) and "Orléans" not in json.dumps(T["trains"]), "aucun reste de l'exemple dans les réglages")
        json.dump({"garde": 1}, open(os.path.join(t, "a", "territoire.json"), "w"))
        T2, _ = lancer(os.path.join(t, "a"))
        dire(T2 == {"garde": 1} and os.path.exists(os.path.join(t, "a", "territoire.json.nouveau")), "un réglage déjà écrit n'est jamais remplacé")
        dire(lancer(os.path.join(t, "b"), code="01001")[0]["epci"].get("200000001"), "un code de commune mène à son intercommunalité")
        dire("plusieurs départements" in lancer(os.path.join(t, "c"), bi=True)[1], "un territoire sur deux départements est signalé")
        T3, A3 = lancer(os.path.join(t, "d"), muet=("transport.data", "data.gouv.fr/api/1"))
        dire("Aucun horaire de car" in A3 and "rien trouvé" in A3 and "gtfs" not in T3["sources"], "une source muette n'arrête rien et se voit dans la liste")
        try:
            lancer(os.path.join(t, "e"), code="bidon"); dire(False, "un code absurde est refusé")
        except SystemExit:
            dire(True, "un code absurde est refusé")
    for ok, x in R:
        print("✔" if ok else "✖", x)
    if not all(ok for ok, _ in R):
        sys.exit("Test de commencer.py ÉCHOUÉ.")
    print("Test de commencer.py réussi.")


if __name__ == "__main__":
    main()
