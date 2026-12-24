#!/usr/bin/env python3
"""Audit d'accessibilité (RGAA 4.1 / WCAG 2.1 AA) d'un site « Vivre dans… ».

    python3 audit_accessibilite.py DOSSIER_SITE [--axe chemin/vers/axe.min.js] [--rapport audit.md]

Partie automatique seulement (≈ 30 à 40 % des critères RGAA) :
- axe-core sur chaque rubrique, ordinateur et téléphone, thème clair et sombre, et sur les états
  ouverts (résultat d'adresse, mode enfants, version anglaise, fenêtres) ;
- contrôles propres au RGAA qu'axe ne fait pas ou mal : défilement horizontal à 320 px (critère 10.11),
  espacement du texte augmenté (10.12), focus visible au clavier (10.7), piège au clavier (12.9),
  animations coupées avec « réduire les animations » (13.8), titre de page par rubrique (8.6),
  hiérarchie des titres (9.1), langue des passages anglais (8.7).
Le reste (pertinence des alternatives, lecteurs d'écran, ordre de lecture, compréhension) se vérifie
à la main : voir references/verification.md.
axe-core : `npm i axe-core` (licence MPL-2.0), ou --axe pour un fichier déjà présent.
"""
import asyncio, functools, http.server, json, os, socketserver, sys, threading

SITE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else sys.exit(__doc__)
def opt(nom, defaut):
    return sys.argv[sys.argv.index(nom) + 1] if nom in sys.argv else defaut
AXE = opt("--axe", next((p for p in ("node_modules/axe-core/axe.min.js", "/tmp/axe/node_modules/axe-core/axe.min.js")
                         if os.path.exists(p)), ""))
RAPPORT = opt("--rapport", "audit-accessibilite.md")
VUES = ["accueil", "visite", "ma-carte", "quotidien", "travailler", "insolite", "coulisses"]
REGLES = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]


def serveur():
    class Muet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    s = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Muet, directory=SITE))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]


async def axe(pg, ou, constats):
    await pg.add_script_tag(path=AXE)
    r = await pg.evaluate("""async r => { const x = await axe.run(document, {runOnly: {type: 'tag', values: r},
        resultTypes: ['violations']}); return x.violations.map(v => ({id: v.id, impact: v.impact, aide: v.help,
        url: v.helpUrl, n: v.nodes.length, ex: v.nodes.slice(0, 3).map(n => n.target.join(' ') + ' — ' +
        (n.failureSummary || '').split('\\n').slice(1, 2).join(''))}))}""", REGLES)
    for v in r:
        k = v["id"]
        if k == "target-size":   # critère WCAG 2.2 (2.5.8), hors RGAA 4.1 : signalé sans bloquer
            v["impact"] = "minor"; v["aide"] += " (WCAG 2.2, hors RGAA 4.1 : à améliorer, non bloquant)"
        c = constats.setdefault(k, {**v, "ou": []})
        c["ou"].append(f"{ou} ({v['n']})")


async def maison(pg, ou, constats, telephone):
    def noter(cle, texte):
        constats.setdefault(cle, {"id": cle, "impact": "serious", "aide": texte, "url": "", "n": 1, "ex": [], "ou": []})["ou"].append(ou)
    if telephone:
        large = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
        if large > 2:
            noter("rgaa-10.11", f"Défilement horizontal à 320 px ({large} px de trop)")
    titres = await pg.evaluate("""[...document.querySelectorAll('main h1,main h2,main h3,main h4,section h1,section h2,section h3,section h4')]
        .filter(h => h.offsetParent).map(h => +h.tagName[1])""")
    for a, b in zip(titres, titres[1:]):
        if b > a + 1:
            noter("rgaa-9.1", f"Saut de niveau de titre (h{a} → h{b})")
            break


async def main():
    if not AXE:
        sys.exit("axe-core introuvable : npm i axe-core, ou --axe chemin/axe.min.js")
    from playwright.async_api import async_playwright
    port = serveur(); base = f"http://127.0.0.1:{port}/"
    constats, erreurs = {}, []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for nom, taille, mobile in (("ordinateur", {"width": 1366, "height": 860}, False),
                                    ("téléphone", {"width": 320, "height": 700}, True)):
            for theme in ("light", "dark"):
                ctx = await b.new_context(viewport=taille, is_mobile=mobile, has_touch=mobile, color_scheme=theme,
                                          reduced_motion="reduce")
                pg = await ctx.new_page()
                pg.on("pageerror", lambda e: erreurs.append(str(e)))
                await pg.goto(base + "#accueil"); await pg.wait_for_timeout(1500)
                for v in VUES:
                    await pg.evaluate(f"location.hash='#{v}'"); await pg.wait_for_timeout(900)
                    ou = f"{v}, {nom}, {'sombre' if theme == 'dark' else 'clair'}"
                    await axe(pg, ou, constats)
                    await maison(pg, ou, constats, mobile)
                    t = await pg.title()
                    constats.setdefault("_titres", {"liste": set()})["liste"].add(t)
                if True:
                    # états ouverts : résultat d'adresse, enfants, anglais (thèmes clair et sombre)
                    c = await pg.evaluate("D.communes[0].i")          # comparaison « avant / après » et nuit étoilée
                    await pg.evaluate(f"location.hash='#accueil?o=91477&p={c}&ici={c}&f=famille&a=53130&g=marche.photo.nage'"); await pg.wait_for_timeout(2500)
                    await pg.evaluate("document.querySelectorAll('#vie details').forEach(d=>d.open=true);const t=document.querySelectorAll('#jour [role=tab]');if(t.length)t[t.length-1].click()"); await pg.wait_for_timeout(300)
                    if await pg.evaluate("!!document.querySelector('#vie:not([hidden])')"):
                        await pg.evaluate("document.querySelector('#nuit').scrollIntoView({behavior:'instant'})"); await pg.wait_for_timeout(700)
                        await axe(pg, f"comparaison et nuit, {nom}, {theme}", constats); await maison(pg, f"comparaison et nuit, {nom}, {theme}", constats, nom == "téléphone")
                    await pg.evaluate("location.hash='#ma-carte'"); await pg.wait_for_timeout(1200)
                    adr = await pg.evaluate("""fetch('adresses.json').then(r=>r.json()).then(a=>{const s=a.s.find(x=>x[4]&&x[4].length);
                        const ci=a.c[s[0]];const c=D.communes.find(x=>x.i===ci)||{n:''};return (s[4][0]+' '+s[1]+' '+c.n).trim()})""")
                    await pg.fill("#qMap", adr); await pg.wait_for_timeout(900); await pg.keyboard.press("Enter")
                    await pg.wait_for_timeout(1500); await axe(pg, f"résultat d'adresse, {nom}, {theme}", constats)
                    for sel, et in (("#btnLang", "version anglaise"), ("[data-go-enf]", "mode enfants")):
                        if await pg.locator(sel).count():
                            await pg.evaluate("location.hash='#accueil'"); await pg.wait_for_timeout(600)
                            try:
                                await pg.locator(sel).first.click(timeout=3000); await pg.wait_for_timeout(1200)
                                await axe(pg, f"{et}, {nom}, {theme}", constats)
                                if et == "mode enfants":   # le mode enfants avec un résultat d'adresse
                                    await pg.evaluate("location.hash='#ma-carte'"); await pg.wait_for_timeout(900)
                                    await pg.fill("#qMap", adr); await pg.wait_for_timeout(900); await pg.keyboard.press("Enter")
                                    await pg.wait_for_timeout(1500); await axe(pg, f"mode enfants + adresse, {nom}, {theme}", constats)
                                if et == "version anglaise":
                                    lang = await pg.evaluate("document.documentElement.lang")
                                    if lang != "en":
                                        constats.setdefault("rgaa-8.7", {"id": "rgaa-8.7", "impact": "serious", "aide":
                                            f"Version anglaise affichée mais lang=\"{lang}\"", "url": "", "n": 1, "ex": [], "ou": []})["ou"].append(nom)
                                    await pg.locator(sel).first.click(timeout=3000); await pg.wait_for_timeout(600)
                            except Exception as e:
                                erreurs.append(f"{et} : {e}".split("\n")[0])
                if theme == "light":
                    # clavier : focus visible et pas de piège
                    await pg.goto(base + "#accueil"); await pg.wait_for_timeout(1200)
                    invisibles, vus = [], []
                    for i in range(60):
                        await pg.keyboard.press("Tab")
                        info = await pg.evaluate("""(()=>{const e=document.activeElement;if(!e||e===document.body)return null;
                            const s=getComputedStyle(e);const r=e.getBoundingClientRect();
                            const vis=(s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0)||s.boxShadow!=='none';
                            return {t:(e.tagName+(e.id?'#'+e.id:'')+' '+(e.textContent||e.getAttribute('aria-label')||'').trim().slice(0,30)),vis,w:r.width}})()""")
                        if not info:
                            continue
                        vus.append(info["t"])
                        if not info["vis"] and info["w"] > 0:
                            invisibles.append(info["t"])
                    if invisibles:
                        constats.setdefault("rgaa-10.7", {"id": "rgaa-10.7", "impact": "serious",
                            "aide": "Prise de focus non visible au clavier", "url": "", "n": len(set(invisibles)),
                            "ex": sorted(set(invisibles))[:6], "ou": []})["ou"].append(nom)
                    if len(vus) > 20 and len(set(vus[-15:])) <= 2:
                        constats.setdefault("rgaa-12.9", {"id": "rgaa-12.9", "impact": "critical", "aide": "Piège au clavier",
                            "url": "", "n": 1, "ex": vus[-3:], "ou": []})["ou"].append(nom)
                    # espacement du texte (10.12)
                    await pg.add_style_tag(content="*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}p{margin-bottom:2em!important}")
                    await pg.wait_for_timeout(500)
                    coupe = await pg.evaluate("""[...document.querySelectorAll('button,.btn,.chip,h1,h2,h3')].filter(e=>e.offsetParent&&
                        getComputedStyle(e).overflow==='hidden'&&e.scrollHeight>e.clientHeight+2).map(e=>e.textContent.trim().slice(0,30)).slice(0,6)""")
                    if coupe:
                        constats.setdefault("rgaa-10.12", {"id": "rgaa-10.12", "impact": "moderate", "aide":
                            "Texte coupé quand l'espacement est augmenté", "url": "", "n": len(coupe), "ex": coupe, "ou": []})["ou"].append(nom)
                    # animations avec « réduire les animations »
                    anim = await pg.evaluate("""document.getAnimations().filter(a=>a.playState==='running'&&
                        (a.effect&&a.effect.getTiming().iterations===Infinity)).length""")
                    if anim:
                        constats.setdefault("rgaa-13.8", {"id": "rgaa-13.8", "impact": "serious", "aide":
                            f"{anim} animation(s) en boucle malgré « réduire les animations »", "url": "", "n": anim, "ex": [], "ou": []})["ou"].append(nom)
                await ctx.close()
        await b.close()
    titres = constats.pop("_titres")["liste"]
    ordre = {"critical": 0, "serious": 1, "moderate": 2, "minor": 3}
    L = ["# Audit d'accessibilité automatique (RGAA 4.1 / WCAG 2.1 AA)", "",
         f"Site : `{SITE}` — moteur axe-core + contrôles RGAA complémentaires.", "",
         f"**{len(constats)} type(s) de non-conformité détecté(s).** Un audit automatique ne suffit pas "
         "à déclarer une conformité : voir la partie manuelle dans references/verification.md.", ""]
    for c in sorted(constats.values(), key=lambda c: (ordre.get(c["impact"], 9), c["id"])):
        L.append(f"- **[{c['impact']}] {c['id']}** — {c['aide']}  ")
        L.append(f"  où : {', '.join(c['ou'][:6])}{' …' if len(c['ou']) > 6 else ''}  ")
        for e in c["ex"][:3]:
            L.append(f"  ex. : `{e}`  ")
    L += ["", f"Titres de page rencontrés : {len(titres)} ({'un par rubrique' if len(titres) >= len(VUES) else 'à vérifier : le titre doit changer avec la rubrique, critère 8.6'})"]
    if erreurs:
        L += ["", "Erreurs pendant l'audit : " + " | ".join(sorted(set(erreurs))[:5])]
    open(RAPPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    sys.exit(1 if any(c["impact"] in ("critical", "serious") for c in constats.values()) else 0)


asyncio.run(main())
