#!/usr/bin/env python3
"""
Contrôle complet d'un site « Vivre dans… » avant publication, dans un vrai navigateur.

    python3 verifier_site.py DOSSIER_SITE [--captures]

Lance un petit serveur local, puis sur ordinateur ET sur téléphone :
  - ouvre chaque rubrique et relève les erreurs JavaScript ;
  - cherche une adresse réelle du territoire et vérifie que l'analyse s'affiche ;
  - bascule en anglais ;
  - vérifie que le formulaire de l'accueil s'ouvre vide, même après un premier essai ;
  - mesure les « sauts » de mise en page pendant le défilement de l'accueil (doit rester < 0,1) ;
  - relève tout blocage par la politique de sécurité (CSP).
--captures enregistre des captures d'écran dans captures/ pour les regarder.
Nécessite : pip install playwright && playwright install chromium
"""
import asyncio, functools, http.server, json, os, socketserver, sys, threading

SITE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else sys.exit(__doc__)
CAPT = "--captures" in sys.argv
VUES = ["accueil", "visite", "ma-carte", "quotidien", "travailler", "insolite"]


def serveur():
    class Muet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    h = functools.partial(Muet, directory=SITE)
    s = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]


def une_adresse():
    A = json.load(open(os.path.join(SITE, "adresses.json"), encoding="utf-8"))
    D = json.load(open(os.path.join(SITE, "data.json"), encoding="utf-8"))
    noms = {c["i"]: c["n"] for c in D["communes"]}
    v = max(A["s"], key=lambda s: len(s[4]) if len(s) > 4 else 0)  # la voie la plus numérotée
    return f"{v[1]} {noms.get(A['c'][v[0]], '')}".strip()


async def main():
    from playwright.async_api import async_playwright
    port = serveur(); base = f"http://127.0.0.1:{port}/"
    adr = une_adresse(); bilan = []
    if CAPT:
        os.makedirs("captures", exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for nom, vp in (("ordinateur", {"width": 1366, "height": 860}), ("téléphone", {"width": 390, "height": 844})):
            pg = await b.new_page(viewport=vp); err = []; csp = []
            pg.on("pageerror", lambda e: err.append(str(e)[:160]))
            pg.on("console", lambda m: csp.append(m.text[:160]) if "Content Security Policy" in m.text else
                  err.append(m.text[:160]) if m.type == "error" and "Failed to load resource" not in m.text else None)
            await pg.add_init_script("window.__cls=0;new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__cls+=e.value}).observe({type:'layout-shift',buffered:true});")
            # 1. accueil + défilement
            await pg.goto(base + "#accueil"); await pg.wait_for_timeout(1500)
            for _ in range(25):
                await pg.mouse.wheel(0, 160); await pg.wait_for_timeout(90)
            await pg.wait_for_timeout(3500)
            cls = await pg.evaluate("window.__cls")
            # le bandeau « service indisponible » signale une erreur au démarrage, même rattrapée
            if await pg.evaluate("!!document.querySelector('.panne-totale')"):
                err.append("bandeau « service momentanément indisponible » affiché : erreur au chargement des données")
            # 2. toutes les rubriques
            for v in VUES:
                await pg.goto(base + "#" + v); await pg.wait_for_timeout(900)
                if CAPT:
                    await pg.screenshot(path=f"captures/{nom}-{v}.png")
            # 3. une adresse réelle
            await pg.goto(base + "#ma-carte"); await pg.wait_for_timeout(1200)
            champ = "#qMap"
            if await pg.locator(champ).count() and await pg.locator(champ).is_visible():
                await pg.fill(champ, adr); await pg.wait_for_timeout(1200); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(2500)
            res = (await pg.evaluate("(document.getElementById('resultats')||{}).innerText||''"))[:80].replace("\n", " ")
            # 4. anglais
            if await pg.locator("#btnLang").count():
                await pg.click("#btnLang"); await pg.wait_for_timeout(600)
            # 5. le formulaire de l'accueil s'ouvre vide, même après un premier essai sur le même appareil
            vide = True
            if await pg.locator("#douQ").count():
                await pg.goto("about:blank"); await pg.goto(base); await pg.wait_for_timeout(2000)
                if await pg.locator("#douQ").is_visible():
                    await pg.fill("#douQ", "Palaiseau"); await pg.wait_for_selector("#douL li[data-k]", timeout=15000)
                    await pg.keyboard.press("Enter"); await pg.locator("#dou button[type=submit]").click(); await pg.wait_for_timeout(1500)
                    essai = await pg.evaluate("!document.querySelector('#vie').hidden")
                    await pg.goto("about:blank"); await pg.goto(base); await pg.wait_for_timeout(2000)
                    vide = essai and await pg.evaluate("document.querySelector('#douQ').value==='' && document.querySelector('#vie').hidden && !document.querySelector('input[name=vf]:checked')")
            ok = not err and not csp and cls < 0.1 and len(res) > 10 and vide
            bilan.append(ok)
            print(f"[{'OK' if ok else 'À REVOIR'}] {nom} — erreurs JS : {err or 'aucune'} | CSP : {csp or 'rien de bloqué'} | "
                  f"sauts de mise en page : {cls:.3f} | adresse « {adr} » → {res or 'AUCUN RÉSULTAT'} | "
                  f"accueil vide à l'ouverture : {'oui' if vide else 'NON, réponses du visiteur précédent affichées'}")
            await pg.close()
        await b.close()
    sys.exit(0 if all(bilan) else 1)


asyncio.run(main())
