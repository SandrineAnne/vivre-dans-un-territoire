#!/usr/bin/env python3
"""
Repère dans la page ce qui parle encore du territoire d'exemple (les Loges, Loiret) ou contient
des réglages à remplir, pour être sûr de tout avoir adapté.

    python3 reperer_restes.py site/index.html [mot_en_plus …]

Affiche chaque ligne concernée avec son numéro. Objectif : zéro ligne, sauf ce que vous gardez
volontairement (par exemple un réseau régional de cars commun aux deux territoires).
"""
import re, sys

EXEMPLE = [
    # territoire d'exemple et ses 20 communes
    "Loges", "CCL", "cc-loges", "Loiret", "Orléans", "Aubrais", "Bouzy-la-Forêt", "Combreux", "Darvoy", "Donnery", "Fay-aux-Loges",
    "Férolles", "Germigny", "Ingrannes", "Jargeau", "Ouvrouer", "Saint-Denis-de-l'Hôtel", "Saint-Martin-d'Abbat", "Sandillon",
    "Seichebrières", "Sigloy", "Sully-la-Chapelle", "Sury-aux-Bois", "Tigy", "Vienne-en-Val", "Vitry-aux-Loges", "Châteauneuf",
    # repères, faits et lieux propres à l'exemple
    "Genevoix", "andouille", "Arnodin", "transbordeur", "canal d'Orléans", "forêt d'Orléans", "Jeanne d'Arc", "Rémi", "REMI45",
    "Martroy", "rhododendron", "étang de la Vallée", "Loire à Vélo", "Panthéon",
]
A_REMPLIR = [r'REFERENT_MAIL\s*=\s*""', r"AAAA", r"https://…"]

p = sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__)
mots = EXEMPLE + sys.argv[2:]
motif = re.compile("|".join(re.escape(m) for m in mots), re.I)
reste = 0
for n, l in enumerate(open(p, encoding="utf-8"), 1):
    t = [m.group(0) for m in motif.finditer(l)]
    v = [a for a in A_REMPLIR if re.search(a, l)]
    if t or v:
        reste += 1
        extrait = l.strip()
        if len(extrait) > 160:
            i = max(0, (motif.search(l).start() if t else 0) - 60); extrait = "…" + l[i:i + 150].strip() + "…"
        print(f"{n:>5} | {', '.join(sorted(set(t + v)))} | {extrait}")
print(f"\n{reste} ligne(s) à vérifier." if reste else "\nAucun reste du territoire d'exemple.")
