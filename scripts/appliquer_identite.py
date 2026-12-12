#!/usr/bin/env python3
"""Applique l'identité visuelle d'un territoire (identite.json) à site/index.html.

    python3 appliquer_identite.py identite.json ../site/index.html [--essai]

- remplace les couleurs du gabarit (variables CSS et couleurs écrites en dur) ;
- calcule le mode sombre ;
- vérifie les contrastes (RGAA / WCAG AA) et fonce ou éclaircit une couleur qui échoue, en le signalant ;
- remplace les polices si leur licence permet l'usage web et que les fichiers woff2 sont présents ;
- n'insère le logo que si un accord écrit est référencé ;
- écrit un rapport identite-rapport.md à côté de identite.json.
Bibliothèque standard uniquement. --essai : rapport seulement, page non modifiée.
"""
import colorsys, json, os, re, sys
import html as html_mod

# Couleurs du gabarit (exemple des Loges) -> rôle
GABARIT = {
    "principale": "#0b5a40",   # titres, boutons, emblème
    "secondaire": "#0c7150",   # liens, frises, survols
    "accent":     "#aa4422",   # repères, épingle, numéros
    "fond":       "#f9f6ee",   # fond de page
    "clair":      "#9ecbbf",   # vagues, aplats clairs
    "profonde":   "#084531",   # fonds sombres (bandeaux)
    "teinte":     "#e2f1ea",   # aplats très clairs (calculée)
    "pied":       "#0a3326",   # pied de page (calculée)
}
ALIAS = {"#108961": "secondaire"}   # ancienne teinte, encore écrite en dur dans les motifs SVG
VARS = {"principale": "--faience", "secondaire": "--faience2", "accent": "--brique",
        "fond": "--email", "clair": "--loire", "profonde": "--brique2", "teinte": "--azur"}
FOND_SOMBRE = "#0e1411"
POLICES_GABARIT = {"titres": "Raleway", "texte": "Open Sans"}
LATIN = ("U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,"
         "U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD")
EXT = ("U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,"
       "U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF")
LICENCES_LIBRES = ("ofl", "sil open font", "apache", "mit", "licence ouverte", "cc0", "ubuntu font", "gpl")


def rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def hexa(c):
    return "#" + "".join(f"{max(0, min(255, round(v * 255))):02x}" for v in c)


def lum(h):
    def f(v):
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb(h)
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contraste(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def ajuster(h, contre, mini, sens):
    """Fonce (sens=-1) ou éclaircit (sens=+1) h jusqu'au contraste mini contre `contre`."""
    r, g, b = rgb(h)
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    for _ in range(100):
        if contraste(hexa(colorsys.hls_to_rgb(hh, l, s)), contre) >= mini:
            break
        l = max(0, min(1, l + 0.01 * sens))
    return hexa(colorsys.hls_to_rgb(hh, l, s))


def melange(a, b, t):
    ca, cb = rgb(a), rgb(b)
    return hexa(tuple(x + (y - x) * t for x, y in zip(ca, cb)))


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cfg_path, page = sys.argv[1], sys.argv[2]
    essai = "--essai" in sys.argv
    ident = json.load(open(cfg_path, encoding="utf-8"))
    html = open(page, encoding="utf-8").read()
    rap = [f"# Rapport d'identité — {ident.get('nom', '?')}", "",
           f"Cas : **{ident.get('cas', '?')}**", ""]

    # 1. Couleurs, avec contrôle de contraste
    c = dict(GABARIT)
    for k, v in (ident.get("couleurs") or {}).items():
        if k in c and re.fullmatch(r"#[0-9a-fA-F]{6}", v or ""):
            c[k] = v.lower()
        elif v:
            rap.append(f"- ⚠ couleur « {k} » ignorée (format attendu #rrggbb) : {v}")
    if "profonde" not in (ident.get("couleurs") or {}):
        c["profonde"] = melange(c["principale"], "#000000", 0.25)
    c["teinte"] = melange(c["principale"], "#ffffff", .88)   # aplats très clairs
    c["pied"] = melange(c["principale"], "#000000", .6)      # pied de page
    rap += ["## Contrastes (texte normal ≥ 4,5:1 ; repères graphiques ≥ 3:1)", ""]
    regles = [("principale", c["fond"], 4.5, "titres sur le fond"),
              ("principale", "#ffffff", 4.5, "texte blanc sur les boutons"),
              ("secondaire", c["fond"], 4.5, "liens sur le fond"),
              ("secondaire", c["teinte"], 4.5, "liens et numéros sur les aplats clairs"),
              ("principale", c["teinte"], 4.5, "titres sur les aplats clairs"),
              ("accent", c["fond"], 3.0, "repères sur le fond"),
              ("profonde", "#ffffff", 4.5, "texte blanc sur les bandeaux")]
    for role, contre, mini, usage in regles:
        avant = c[role]
        ratio = contraste(avant, contre)
        if ratio < mini:
            sens = -1 if lum(contre) > 0.2 else 1
            c[role] = ajuster(avant, contre, mini, sens)
            rap.append(f"- ⚠ {role} {avant} : {ratio:.2f}:1 pour {usage} → ajustée en **{c[role]}** "
                       f"({contraste(c[role], contre):.2f}:1). Montrer la nuance au porteur : la charte "
                       f"prévoit souvent une variante « accessible » de sa couleur.")
        else:
            rap.append(f"- ✓ {role} {avant} : {ratio:.2f}:1 pour {usage}")
    # Mode sombre : couleurs éclaircies jusqu'au contraste sur fond sombre
    sombre = {
        "principale": ajuster(melange(c["principale"], "#ffffff", .45), FOND_SOMBRE, 7, 1),
        "secondaire": ajuster(melange(c["secondaire"], "#ffffff", .35), FOND_SOMBRE, 4.5, 1),
        "accent": ajuster(melange(c["accent"], "#ffffff", .35), FOND_SOMBRE, 4.5, 1),
        "clair": melange(c["clair"], "#000000", .55),
        "profonde": melange(c["profonde"], "#000000", .3),
        "teinte": melange(c["principale"], FOND_SOMBRE, .8),
    }
    # Remplacement : variables claires, puis couleurs en dur (mêmes valeurs)
    def remplace_root(m, valeurs):
        bloc = m.group(0)
        for role, var in VARS.items():
            if role in valeurs:
                bloc = re.sub(rf"{var}:#[0-9a-fA-F]{{3,6}}", f"{var}:{valeurs[role]}", bloc)
        return bloc
    blocs = list(re.finditer(r":root\{[^}]*\}", html))
    if len(blocs) < 2:
        sys.exit("Variables :root introuvables : la page n'est plus celle du gabarit.")
    sombre_bloc = blocs[1]
    html = html[:sombre_bloc.start()] + remplace_root(sombre_bloc, sombre) + html[sombre_bloc.end():]
    clair_bloc = list(re.finditer(r":root\{[^}]*\}", html))[0]
    html = html[:clair_bloc.start()] + "§ROOT§" + html[clair_bloc.end():]
    root_clair = remplace_root(clair_bloc, c)
    # un seul passage, pour qu'une nouvelle couleur ne soit pas remplacée à son tour
    table = {v[1:].lower(): c[k][1:] for k, v in GABARIT.items() if k in c}
    for ancien, role in ALIAS.items():
        table[ancien[1:]] = c[role][1:]
    html = re.sub(r"(#|%23)(" + "|".join(table) + r")\b",
                  lambda m: m.group(1) + table[m.group(2).lower()], html, flags=re.I)
    html = html.replace("§ROOT§", root_clair)
    # voiles semi-transparents écrits en dur (photo d'accueil, ombres) : teinte sombre du gabarit -> teinte profonde du territoire
    pr = rgb(c["profonde"])
    html = re.sub(r"rgba\(8,\s*48,\s*34,", "rgba(%d,%d,%d," % tuple(round(x * 255) if x <= 1 else round(x) for x in pr), html)

    # 2. Polices
    rap += ["", "## Polices", ""]
    dossier_site = os.path.dirname(os.path.abspath(page))
    for role, ancienne in POLICES_GABARIT.items():
        p = (ident.get("polices") or {}).get(role)
        if not p or not p.get("nom"):
            rap.append(f"- {role} : {ancienne} conservée (police libre du gabarit).")
            continue
        lic = (p.get("licence") or "").lower()
        fichiers = [f for f in (p.get("fichiers") or []) if f]
        manquants = [f for f in fichiers if not os.path.exists(os.path.join(dossier_site, f))]
        libre = any(x in lic for x in LICENCES_LIBRES)
        web_ok = libre or "web" in lic
        if not web_ok:
            rap.append(f"- ⚠ {role} : « {p['nom']} » non appliquée — licence « {p.get('licence') or 'inconnue'} » "
                       f"sans droit web attesté. Demander au porteur la licence web (ou choisir la police libre "
                       f"proche indiquée dans references/identite.md). {ancienne} conservée.")
            continue
        if not fichiers or manquants:
            rap.append(f"- ⚠ {role} : fichiers woff2 absents ({', '.join(manquants) or 'aucun indiqué'}) — "
                       f"{ancienne} conservée. Les placer dans site/fonts/ (jamais de lien vers un service de polices).")
            continue
        def plage(f):   # sans plage Unicode, la dernière police déclarée l'emporte pour tous les caractères
            n = os.path.basename(f).lower()
            if "latin-ext" in n:
                return ";unicode-range:" + EXT
            if "latin" in n and len(fichiers) > 1:
                return ";unicode-range:" + LATIN
            return ""
        def graisse(f):   # fichier « variable » (wght) : toute la plage ; fichier statique (…-700-…) : sa graisse
            m = re.search(r"-(\d00)-(?:normal|italic)", os.path.basename(f))
            return m.group(1) if m and "wght" not in f else p.get("graisses", "100 900")
        faces = "".join(
            f"@font-face{{font-family:'{p['nom']}';font-style:normal;font-display:swap;"
            f"font-weight:{graisse(f)};src:url({f}) format('woff2'){plage(f)}}}" for f in fichiers)
        # retire les anciennes @font-face et préchargements de cette police
        html = re.sub(rf"@font-face\{{font-family:'{re.escape(ancienne)}';[^}}]*\}}", "", html)
        slug = ancienne.lower().replace(" ", "-")
        html = re.sub(rf'<link rel="preload" as="font"[^>]*fonts/{slug}[^>]*>', "", html)
        html = html.replace("<style>", "<style>" + faces, 1)
        html = html.replace("</title>", "</title>" + f'<link rel="preload" as="font" type="font/woff2" href="{fichiers[0]}" crossorigin>', 1)
        nv = p["nom"].replace("'", "")
        html = html.replace(f"'{ancienne}'", f"'{nv}'").replace(f'"{ancienne}"', f'"{nv}"')
        # usages CSS sans guillemets (font-family:X, font:700 1rem X,sans-serif)
        html = re.sub(rf"\b{re.escape(ancienne)}\b(?=\s*[,;}}])", f"'{nv}'", html)
        html = re.sub(rf"\b{re.escape(ancienne)}\b", nv, html)          # mentions dans le texte
        html = html.replace(f"''{nv}''", f"'{nv}'")
        rap.append(f"- ✓ {role} : « {p['nom']} » ({p.get('licence')}) appliquée.")

    # 3. Logo ou emblème
    rap += ["", "## Logo et emblème", ""]
    logo = ident.get("logo") or {}
    m = re.search(r'(<a class="logo"[^>]*>\s*)(<svg.*?</svg>)', html, flags=re.S)
    if logo.get("fichier") and logo.get("accord"):
        if os.path.exists(os.path.join(dossier_site, logo["fichier"])) and m:
            html = html[:m.start(2)] + f'<img src="{html_mod.escape(logo["fichier"], quote=True)}" alt="" width="42" height="42" style="object-fit:contain">' + html[m.end(2):]
            rap.append(f"- ✓ logo inséré ({logo['fichier']}) — accord : {logo['accord']}")
        else:
            rap.append(f"- ⚠ logo {logo['fichier']} introuvable dans site/ : emblème conservé.")
    elif logo.get("fichier"):
        rap.append("- ⚠ logo NON inséré : aucun accord écrit référencé (champ logo.accord). Emblème original conservé, recoloré.")
    elif ident.get("emblème_svg"):
        f = os.path.join(os.path.dirname(os.path.abspath(cfg_path)), ident["emblème_svg"])
        if m and os.path.exists(f):
            svg = re.sub(r"<\?xml.*?\?>", "", open(f, encoding="utf-8").read()).strip()
            # Sécurité : un SVG peut embarquer du script. On refuse tout ce qui peut en exécuter.
            if re.search(r"<\s*(script|foreignObject|iframe|object|embed|use\b[^>]*https?:)|\son\w+\s*=|javascript:|<!ENTITY", svg, flags=re.I):
                sys.exit(f"Emblème refusé ({ident['emblème_svg']}) : il contient du script ou un contenu externe. "
                         "Exportez un SVG « simple » (formes et couleurs seulement) depuis votre logiciel de dessin.")
            svg = re.sub(r"<svg", '<svg width="42" height="42" aria-hidden="true"', svg, count=1)
            html = html[:m.start(2)] + svg + html[m.end(2):]
            rap.append(f"- ✓ emblème original remplacé par {ident['emblème_svg']}")
    else:
        rap.append("- emblème du gabarit conservé et recoloré : à remplacer par un motif propre au territoire (références/identite.md).")

    # 4. Ton éditorial : rappel pour la rédaction
    ton = ident.get("ton") or {}
    if ton:
        rap += ["", "## Ton éditorial (à appliquer dans les textes)", ""]
        for k in ("promesse", "valeurs", "mots", "a_eviter", "tutoiement"):
            if ton.get(k):
                rap.append(f"- {k} : {ton[k]}")
        mots_bannis = [w for w in (ton.get("a_eviter") or []) if isinstance(w, str)]
        texte = re.sub(r"<[^>]+>", " ", html)
        trouves = [w for w in mots_bannis if re.search(rf"\b{re.escape(w)}\b", texte, flags=re.I)]
        if trouves:
            rap.append(f"- ⚠ mots à éviter encore présents dans la page : {', '.join(trouves)}")

    rap += ["", "Couleurs finales : " + ", ".join(f"{k} {v}" for k, v in c.items()),
            "Mode sombre : " + ", ".join(f"{k} {v}" for k, v in sombre.items())]
    sortie = os.path.join(os.path.dirname(os.path.abspath(cfg_path)), "identite-rapport.md")
    open(sortie, "w", encoding="utf-8").write("\n".join(rap) + "\n")
    if not essai:
        open(page, "w", encoding="utf-8").write(html)
    print("\n".join(rap))
    print(f"\nRapport : {sortie}" + (" (essai : page non modifiée)" if essai else ""))


if __name__ == "__main__":
    main()
