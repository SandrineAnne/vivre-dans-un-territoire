#!/usr/bin/env python3
"""Relecture du récit d'un site « Vivre dans… » (voir references/recit.md).

Signale, sans rien modifier :
  - les clichés de l'attractivité et les mots « à éviter » de la marque ;
  - les superlatifs à prouver ;
  - les phrases de commune (const TXT) génériques, trop longues, sans contrepartie,
    ou toutes construites de la même façon.

Usage : python3 scripts/verifier_recit.py site/index.html [--identite outils/identite.json] [--strict]
Code de sortie 0, sauf avec --strict si un cliché est trouvé.
"""
import json, re, sys, unicodedata
from collections import Counter

CLICHES = [
    "écrin de verdure", "cadre de vie privilégié", "cadre de vie exceptionnel", "cadre de vie idyllique",
    "idéalement situé", "idéalement située", "idéalement placé", "havre de paix", "poumon vert",
    "art de vivre", "douceur de vivre", "il fait bon vivre", "où il fait bon vivre", "bien-vivre",
    "riche patrimoine", "patrimoine riche", "terre de contrastes", "terre d'accueil",
    "véritable pépite", "pépite", "joyau", "trésors cachés", "trésor caché", "mille et une",
    "entre tradition et modernité", "nature préservée", "paradis", "petit coin de paradis",
    "à découvrir absolument", "ne manquez pas", "vous séduira", "vous charmera", "faites pour vous",
    "fait pour vous", "carte postale", "hors du temps", "respirer enfin", "loin du stress",
    "territoire dynamique", "commune dynamique", "ville dynamique",
]
A_PROUVER = [
    "unique", "exceptionnel", "exceptionnelle", "incomparable", "idéal", "idéale", "parfait", "parfaite",
    "incontournable", "incontournables", "magnifique", "magnifiques", "sublime", "sublimes",
    "authentique", "authentiques", "le plus beau", "la plus belle", "les plus beaux", "les plus belles",
    "le meilleur", "la meilleure", "à deux pas", "à quelques pas", "au cœur de", "dynamique",
]
# Termes établis où le mot n'est pas un superlatif
EXCEPTIONS = re.compile(r"(guichet|sens|taille|tarif|numéro|interlocuteur|parent|permis|document|billet|ticket)s?\s+uniques?"
                        r"|uniques? en (France|Europe|son genre)", re.I)
NUANCE = re.compile(r"\b(mais|pas de|pas d'|sans|reste|restent|moins|peu|hors|loin|plutôt|attention|"
                    r"compter|nécessaire|limité|limitée|rare|rares|seulement|encore)\b", re.I)


def sans_accent(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def textes_francais(html):
    """Texte visible et chaînes JS, sans le dictionnaire anglais (valeurs anglaises)."""
    debut = html.find("const EN={")
    if debut >= 0:
        fin = html.find("};", debut)
        html = html[:debut] + html[fin + 2:]
    html = re.sub(r"<style.*?</style>", " ", html, flags=re.S)
    return html


def chercher(texte, expr):
    motif = re.compile(r"(?<![\w-])" + re.escape(expr) + r"(?![\w-])", re.I)
    lignes = []
    for m in motif.finditer(texte):
        autour = texte[max(0, m.start() - 20):m.end() + 20]
        if expr.lower().startswith("unique") and EXCEPTIONS.search(autour) and not re.search(r"uniques? en", autour, re.I):
            continue
        n = texte.count("\n", 0, m.start()) + 1
        ctx = texte[max(0, m.start() - 50):m.end() + 50].replace("\n", " ")
        ctx = re.sub(r"<[^>]+>", " ", ctx)
        lignes.append((n, re.sub(r"\s+", " ", ctx).strip()))
    return lignes


def lire_txt(html):
    m = re.search(r"const TXT=(\{.*?\});", html, flags=re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(1))
    except ValueError:
        return {}


PASSE_PARTOUT = set("""
ville villes village villages bourg centre ville-centre commune communes communauté petite petit petites petits
grand grande grands grandes commerces commerce services service école écoles collège collèges lycée lycées
hôpital gare résidentiel résidentielle résidentiels calme calmes nature campagne verdure équipé équipée
équipés bien très proche proches proximité porte portes cœur entre avec juste ambiance vie cadre familles
familial familiale tranquille agréable agréables animé animée animés charme charmant charmante caractère
patrimoine histoire historique bord bords eau rivière forêt forêts bois boisé boisée champs agricole
plaine vallée maisons maison quartier quartiers habitants accès route routes axe axes accueil associations
sport sports loisirs santé médecin médecins pharmacie plein pleine pied situé située sein tout toute tous
toutes autour près côté plusieurs nombreux nombreuses quelques beaucoup offre offrent propose proposent
possède dispose disposent idéal joli jolie beau belle beaux belles vert verte verts vertes paisible
dynamique vivant vivante pratique pratiques nombreux espace espaces lieu lieux endroit cadre
""".split())
MOTS_OUTILS = set("""
le la les un une des du de d l au aux et ou à a en y on il elle ils elles ce cet cette ces son sa ses
leur leurs qui que quoi dont où sur sous dans par pour sans ne pas plus moins est sont été être avoir
ont mais donc car ni se s c qu n m t j comme aussi tout très
""".split())


def generique(commune, phrase):
    """Test de substitution : vrai si la phrase n'a ni nom de lieu, ni chiffre, ni mot précis.

    Un mot précis est un nom propre (autre que la commune elle-même) ou un mot qui n'est pas
    passe-partout : « faïencerie », « pont-canal », « étangs » passent ; « bourg calme et équipé » non.
    """
    reste = phrase.replace(commune, " ")
    if re.search(r"\d", reste):
        return False
    for mot in re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿŒœ'’-]+", reste):
        for m in re.split(r"['’]", mot):
            m = m.strip("-")
            if not m:
                continue
            bas = m.lower()
            if bas in MOTS_OUTILS or bas in PASSE_PARTOUT:
                continue
            if len(bas) <= 2:
                continue
            return False
    return True


def main():
    args = sys.argv[1:]
    if not args or args[0].startswith("-"):
        print(__doc__)
        return 2
    chemin = args[0]
    strict = "--strict" in args
    a_eviter = []
    if "--identite" in args:
        try:
            ident = json.load(open(args[args.index("--identite") + 1], encoding="utf-8"))
            a_eviter = [w for w in ((ident.get("ton") or {}).get("a_eviter") or []) if isinstance(w, str)]
        except (OSError, ValueError, IndexError) as e:
            print(f"(identite.json illisible : {type(e).__name__})")
    html = open(chemin, encoding="utf-8").read()
    texte = textes_francais(html)

    print("# Relecture du récit\n")
    nb_cliches = 0
    print("## Clichés et mots à éviter (à réécrire)")
    for expr in dict.fromkeys(CLICHES + a_eviter):
        for n, ctx in chercher(texte, expr):
            nb_cliches += 1
            print(f"- l. {n} « {expr} » : …{ctx}…")
    if not nb_cliches:
        print("- aucun")

    print("\n## Superlatifs et formules à prouver (garder seulement si une source le montre)")
    vus = 0
    for expr in A_PROUVER:
        for n, ctx in chercher(texte, expr):
            vus += 1
            print(f"- l. {n} « {expr} » : …{ctx}…")
    if not vus:
        print("- aucun")

    txt = lire_txt(html)
    print(f"\n## Phrases par commune ({len(txt)})")
    if txt:
        gen = [c for c, p in txt.items() if generique(c, p)]
        longues = [(c, len(p.split())) for c, p in txt.items() if len(p.split()) > 30]
        sans_nuance = [c for c, p in txt.items() if not NUANCE.search(p)]
        debuts = Counter(" ".join(sans_accent(p).lower().split()[:3]) for p in txt.values())
        repetes = [(d, k) for d, k in debuts.items() if k >= 3]
        moy = sum(len(p.split()) for p in txt.values()) / len(txt)
        print(f"- longueur moyenne : {moy:.0f} mots")
        print("- test de substitution (ni lieu, ni nom propre, ni chiffre : la phrase pourrait parler d'ailleurs) : "
              + (", ".join(gen) if gen else "toutes passent"))
        print("- trop longues (plus de 30 mots) : "
              + (", ".join(f"{c} ({k})" for c, k in longues) if longues else "aucune"))
        print(f"- sans contrepartie apparente : {len(sans_nuance)} sur {len(txt)}"
              + (" : vérifier que les contraintes réelles (transports, santé, services éloignés) sont dites"
                 " quelque part, dans la phrase, le Quotidien ou « ce qui manque »" if sans_nuance else ""))
        print("- débuts répétés (même construction 3 fois ou plus) : "
              + ("; ".join(f"« {d} … » ×{k}" for d, k in repetes) if repetes else "aucun"))
    else:
        print("- const TXT introuvable ou illisible")

    print("\nTests humains restants : voix haute, lecteur pressé, relecture par des habitants (references/recit.md § 4).")
    return 1 if (strict and nb_cliches) else 0


if __name__ == "__main__":
    sys.exit(main())
