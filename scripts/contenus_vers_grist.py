#!/usr/bin/env python3
"""Prépare le document Grist des contenus d'un site « Vivre dans… » à partir de la page.

    python3 scripts/contenus_vers_grist.py DOSSIER_DU_DEPOT [DOSSIER_DE_SORTIE]

Lit site/index.html (blocs data-c, phrases des communes, histoires insolites, anglais) et
site/data.json (liste complète des communes), puis écrit dans DOSSIER_DE_SORTIE (défaut :
contenus-grist/) un fichier CSV par table : Textes.csv, Communes.csv, Insolite.csv,
Rencontres.csv (vide, avec ses colonnes) et Contacts.csv, plus contenus.json (même contenu,
pour un assistant qui crée le document par le connecteur Grist).

Dans Grist : créer un document vide, importer chaque CSV comme nouvelle table (Ajouter →
Importer depuis un fichier), garder les noms de tables et de colonnes, puis suivre
references/contenus-grist.md (types de colonnes, verrous, partage en lecture publique).
Aucune donnée personnelle : uniquement les textes déjà publiés sur le site.
Demande Node.js (déjà utilisé par robot/verifier.py).
"""
import csv, json, os, shutil, subprocess, sys

ICI = os.path.dirname(os.path.abspath(__file__))
COLONNES = {
    "Textes": ["Ordre", "Cle", "Emplacement", "Texte", "Anglais", "Conseil"],
    "Communes": ["Commune", "Phrase", "Anglais"],
    "Rencontres": ["Date", "Heure", "Commune", "Lieu", "Precisions", "Inscription"],
    "Contacts": ["Ordre", "Afficher", "Fonction", "Structure", "Telephone", "Courriel", "Site_web", "Recoit_les_messages"],
    "Insolite": ["Ordre", "Afficher", "Titre", "Lieu", "Question", "Reponse", "Texte", "Source", "Illustration",
                 "Latitude", "Longitude", "Titre_anglais", "Lieu_anglais", "Question_anglais", "Reponse_anglais", "Texte_anglais"],
}


def extraire(depot):
    """Contenus actuels de la page, au format des tables Grist (dictionnaire par table)."""
    page = os.path.join(depot, "site", "index.html")
    node = shutil.which("node")
    if not node:
        sys.exit("Node.js est nécessaire (https://nodejs.org).")
    r = subprocess.run([node, os.path.join(ICI, "outils", "extraire_contenus.js"), page, os.path.join(ICI, "outils", "emplacements.json")],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit("Lecture de la page impossible : " + r.stderr[-400:])
    d = json.loads(r.stdout)
    # toutes les communes du territoire, phrase vide si la page n'en a pas
    try:
        D = json.load(open(os.path.join(depot, "site", "data.json"), encoding="utf-8"))
        noms = [c["n"] for c in sorted(D.get("communes", []), key=lambda c: -c.get("p", 0)) if c.get("n")]
        deja = {c["Commune"]: c for c in d["Communes"]}
        d["Communes"] = [deja.get(n, {"Commune": n, "Phrase": "", "Anglais": ""}) for n in noms] or d["Communes"]
    except (OSError, ValueError):
        pass
    return d


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    depot = sys.argv[1]
    sortie = sys.argv[2] if len(sys.argv) > 2 else os.path.join(depot, "contenus-grist")
    d = extraire(depot)
    os.makedirs(sortie, exist_ok=True)
    for t, cols in COLONNES.items():
        with open(os.path.join(sortie, t + ".csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            for row in d.get(t, []):
                w.writerow(row)
    json.dump({t: d.get(t, []) for t in COLONNES} | {"_illustrations": d.get("_illustrations", [])},
              open(os.path.join(sortie, "contenus.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Écrit dans {sortie} : " + ", ".join(f"{t} ({len(d.get(t, []))})" for t in COLONNES))
    sans = sum(1 for x in d["Textes"] if x["Texte"] and not x["Anglais"] and x["Cle"] != "accueil.mots")
    if sans:
        print(f"⚠ {sans} texte(s) sans traduction anglaise : à compléter dans Grist.")
    print("Dessins disponibles pour l'insolite :", ", ".join(d.get("_illustrations", [])))


if __name__ == "__main__":
    main()
