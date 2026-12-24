#!/usr/bin/env python3
"""Teste le robot des contenus (robot/maj_contenus.py) sur un site, sans toucher au dépôt ni à Grist.

    python3 scripts/test_contenus.py DOSSIER_DU_DEPOT

1. Réponse Grist identique à la page → aucun bloc réécrit (le document reprend exactement la page).
2. Réponse piégée (balise, lien « javascript: », emplacement et commune inconnus, position vide,
   rencontre passée) → tout est écarté et signalé, la page reste propre et passe verifier.py.
3. Rencontre à venir, contact masqué qui reçoit les messages, pastille vidée → bien appliqués.
4. Quota de Grist : document inchangé → un seul appel ; document modifié ou date inconnue → tout est relu ;
   le nom du propriétaire, présent dans la réponse de Grist, n'est jamais gardé ; quota atteint → page intacte.
"""
import json, os, re, shutil, subprocess, sys, tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from contenus_vers_grist import extraire  # noqa: E402


def bloc(page):
    return json.loads(re.search(r'<script type="application/json" id="contenus">(.*?)</script>', page, re.S).group(1))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    depot = sys.argv[1]
    d = extraire(depot)
    tmp = tempfile.mkdtemp()
    try:
        shutil.copytree(os.path.join(depot, "site"), os.path.join(tmp, "site"), ignore=shutil.ignore_patterns("tiles"))
        shutil.copytree(os.path.join(ICI, "robot"), os.path.join(tmp, "robot"), ignore=shutil.ignore_patterns("__pycache__"))
        json.dump({"serveur": "https://essai.invalid", "doc": "essai"}, open(os.path.join(tmp, "contenus-grist.json"), "w"))
        page0 = open(os.path.join(tmp, "site", "index.html"), encoding="utf-8").read()
        lance = lambda f: subprocess.run([sys.executable, "robot/maj_contenus.py", "site", "--essai", f], cwd=tmp, capture_output=True, text=True)
        echecs = []

        T = {k: d[k] for k in ("Textes", "Communes", "Insolite", "Rencontres", "Contacts")}
        json.dump(T, open(os.path.join(tmp, "a.json"), "w"), ensure_ascii=False)
        r = lance("a.json")
        if "0 bloc(s) de texte réécrit" not in r.stdout and "rien n'a changé" not in r.stdout:
            echecs.append("1. la réponse identique réécrit des blocs : " + r.stdout[:200] + r.stderr[-200:])
        page1 = open(os.path.join(tmp, "site", "index.html"), encoding="utf-8").read()
        sans_bloc = lambda p: re.sub(r'<script type="application/json" id="contenus">.*?</script>', "", p, flags=re.S)
        if sans_bloc(page0) != sans_bloc(page1):
            echecs.append("1. la page a changé hors du bloc contenus")

        P = json.loads(json.dumps(T))
        cle = next(t["Cle"] for t in P["Textes"] if t["Cle"].endswith("fin_texte") or t["Cle"].endswith("_intro"))
        for t in P["Textes"]:
            if t["Cle"] == cle:
                t["Texte"] = 'Texte piégé <img src=x onerror=alert(1)>'
            if t["Cle"].endswith("_badge"):
                t["Texte"] = ""
        P["Textes"].append({"Cle": "inconnu.bloc", "Emplacement": "Bloc inventé", "Texte": "x"})
        P["Communes"].append({"Commune": "Commune inventée", "Phrase": "x"})
        if P["Insolite"]:
            P["Insolite"][0]["Latitude"] = 0
            P["Insolite"][0]["Longitude"] = 0
        P["Rencontres"] = [{"Date": 1600000000, "Commune": "Passée"},
                           {"Date": 4102444800, "Commune": "Future", "Inscription": "javascript:alert(1)", "Lieu": "<b>salle</b>"},
                           {"Date": 4102531200, "Commune": "Future", "Heure": "18 h 30", "Inscription": "https://exemple.org/inscription"}]
        P["Contacts"] = [{"Ordre": 1, "Afficher": False, "Fonction": "Messages", "Courriel": "accueil@exemple.org", "Recoit_les_messages": True},
                         {"Ordre": 2, "Afficher": True, "Fonction": "Accueil", "Courriel": "pas-un-courriel", "Telephone": "02 38 00 00 00"}]
        json.dump(P, open(os.path.join(tmp, "b.json"), "w"), ensure_ascii=False)
        r = lance("b.json")
        page2 = open(os.path.join(tmp, "site", "index.html"), encoding="utf-8").read()
        B = bloc(page2)
        if "onerror" in page2 or "javascript:alert" in page2:
            echecs.append("2. un piège est passé dans la page")
        for attendu in ("texte refusé", "emplacement inconnu", "inconnue, ignorée", "lien d'inscription refusé"):
            if attendu not in r.stdout:
                echecs.append(f"2. avertissement attendu absent : {attendu}")
        if P["Insolite"] and len(B.get("insolite", [])) != len(P["Insolite"]) - 1:
            echecs.append("2. l'histoire sans position n'a pas été écartée")
        if [x["date"] for x in B.get("rencontres", [])] != ["2100-01-01", "2100-01-02"]:
            echecs.append("3. rencontres : " + json.dumps(B.get("rencontres")))
        if any("<" in json.dumps(x, ensure_ascii=False) for x in B.get("rencontres", [])):
            echecs.append("3. une balise a survécu dans les rencontres")
        if B.get("destinataire") != "accueil@exemple.org":
            echecs.append("3. destinataire des messages : " + str(B.get("destinataire")))
        if any("courriel" in c for c in B.get("contacts", [])):
            echecs.append("3. un courriel invalide est affiché")
        if re.search(r'data-c="[^"]*_badge"[^>]*>[^<]+<', page2):
            echecs.append("3. la pastille vidée est encore affichée")
        # 4. Grist est remplacé par une réponse simulée : on compte les appels.
        json.dump(T, open(os.path.join(tmp, "a.json"), "w"), ensure_ascii=False)
        faux = """
import io, json, sys, urllib.error, urllib.request
date, code, option = sys.argv[1:4]
sys.argv = ["maj_contenus.py", "site"] + ([option] if option != "-" else [])
sys.path.insert(0, "robot")
import maj_contenus as m
T, vus = json.load(open("a.json")), []
def ouvrir(req, *a, **k):
    vus.append(req.full_url)
    if code != "200":
        raise urllib.error.HTTPError(req.full_url, int(code), "x", {}, io.BytesIO())
    if "/tables/" in req.full_url:
        return io.BytesIO(json.dumps({"records": [{"fields": x} for x in T[req.full_url.split("/tables/")[1].split("/")[0]]]}).encode())
    return io.BytesIO(json.dumps({"updatedAt": date, "owner": {"name": "Prénom Nomtest"}}).encode())
urllib.request.urlopen = ouvrir
try:
    m.main()
except SystemExit:
    pass
print("APPELS", len(vus))
"""
        def appels(date, code="200", option="--si-change"):
            r = subprocess.run([sys.executable, "-c", faux, date, code, option], cwd=tmp, capture_output=True, text=True)
            m = re.search(r"APPELS (\d+)", r.stdout)
            return int(m.group(1)) if m else r.stderr[-300:]
        d1, d2 = "2026-12-01T10:00:00.000Z", "2026-12-02T10:00:00.000Z"
        for nom, args, attendu in (("première lecture", (d1,), 6), ("document inchangé", (d1,), 1), ("document modifié", (d2,), 6),
                                   ("mise à jour du jour, document inchangé", (d2, "200", "-"), 6), ("date absente", ("",), 6)):
            n = appels(*args)
            if n != attendu:
                echecs.append(f"4. {nom} : {n} appel(s) à Grist au lieu de {attendu}")
        if "Nomtest" in open(os.path.join(tmp, "site", "etat.json"), encoding="utf-8").read():
            echecs.append("4. le nom du propriétaire du document a été gardé dans le bilan public")
        avant = open(os.path.join(tmp, "site", "index.html"), encoding="utf-8").read()
        n = appels(d1, "429")
        E = json.load(open(os.path.join(tmp, "site", "etat.json"), encoding="utf-8"))["sources"]["contenus"]
        if n != 2 or E.get("ok") or "limite d'appels" not in E.get("raison", "") or open(os.path.join(tmp, "site", "index.html"), encoding="utf-8").read() != avant:
            echecs.append(f"4. quota atteint mal traité : {n} appels, {E}")
        v = subprocess.run([sys.executable, "robot/verifier.py", "site"], cwd=tmp, capture_output=True, text=True)
        if v.returncode:
            echecs.append("verifier.py refuse la page : " + v.stdout[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if echecs:
        print("Test des contenus ÉCHOUÉ :")
        for e in echecs:
            print(" -", e)
        sys.exit(1)
    print("Test des contenus réussi : page identique quand Grist l'est, pièges écartés et signalés, rencontres, contacts et pastille appliqués, quota de Grist ménagé.")


if __name__ == "__main__":
    main()
