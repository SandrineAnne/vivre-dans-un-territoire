#!/usr/bin/env python3
"""Test de sécurité : une donnée piégée peut-elle faire exécuter du code chez le visiteur ?

    python3 test_injection.py DOSSIER_SITE [--volet balises|attributs|liens|adresse]

Le site affiche des données venues de l'extérieur (sources publiques, robot de nuit). Si l'une
d'elles contenait un jour du code (une balise, un lien « javascript: »), il ne doit jamais
s'exécuter dans le navigateur du visiteur. Ce script le vérifie pour de bon :

1. il copie le site dans un dossier temporaire (le vrai site n'est pas touché) ;
2. il piège TOUTES les chaînes de texte de tous les fichiers de données, de quatre façons :
   - « balises »   : une image avec un gestionnaire d'événement ;
   - « attributs » : une sortie d'attribut avec un gestionnaire d'événement ;
   - « liens »     : des adresses « javascript: » (y compris déguisées) à la place des adresses web ;
   - « adresse »   : un lien piégé envoyé à un visiteur (paramètres de l'adresse, préférences locales) ;
3. il ouvre le site dans un vrai navigateur, parcourt les 7 rubriques en français et en anglais,
   ouvre les bulles de la carte, lance une recherche d'adresse, déplie et clique partout ;
4. il compte : le code exécuté, les balises injectées, les liens « javascript: » présents.

Résultat attendu : zéro partout. Le script sort en erreur sinon (rien ne doit alors être publié).
Dépendance : Playwright (comme verifier_site.py). Durée : environ 5 minutes.
"""
import asyncio, collections, functools, http.server, json, os, re, shutil, socketserver, sys, tempfile, threading, urllib.parse

if len(sys.argv) < 2:
    sys.exit(__doc__)
SRC = os.path.abspath(sys.argv[1])
DONNEES = ("data.json", "tourisme.json", "etat.json", "corrections.json", "adresses.json", "loyers_fr.json", "emploi.json", "vie.json", "quotidien.json")
BALISE = "\"'><img src=x data-piege=1 onerror=\"window.__piege=(window.__piege||0)+1\">"
ATTRIBUT = "\"' onpointerover=\"window.__piege=(window.__piege||0)+1\" data-piege=1 x=\""
LIENS = ["javascript:window.__piege=(window.__piege||0)+100//", "java\tscript:window.__piege=(window.__piege||0)+100//",
         "&#106;avascript:window.__piege=(window.__piege||0)+100//", " JaVaScRiPt:window.__piege=(window.__piege||0)+100//"]
# Les codes (INSEE, identifiants, dates, types) ne sont pas piégés : ils servent de clés et casseraient le site.
CODE = re.compile(r"^([a-z0-9_\-]{0,16}|[A-Z0-9]{1,10}|TAD [\d\-]+|\d[\dAB]\d{3}|\d{4}-\d\d-\d\d.*|[\d\s.+:]+)$")
GEO = {"Feature", "FeatureCollection", "Polygon", "MultiPolygon", "LineString", "MultiLineString", "Point"}
VUES = ["accueil", "visite", "ma-carte", "quotidien", "travailler", "insolite"]


def copie_piegee(mode):
    tmp = tempfile.mkdtemp(prefix="test-injection-")
    site = os.path.join(tmp, "site")
    shutil.copytree(SRC, site, ignore=shutil.ignore_patterns("tiles", "tuiles"))
    n = collections.Counter()

    def pieger(v):
        if isinstance(v, dict):
            return {k: pieger(x) for k, x in v.items()}
        if isinstance(v, list):
            return [pieger(x) for x in v]
        if isinstance(v, str):
            if v.startswith(("http://", "https://", "www.")):
                n["adresses web"] += 1
                return LIENS[n["adresses web"] % len(LIENS)] if mode == "liens" else v + (ATTRIBUT if mode == "attributs" else BALISE)
            if mode in ("balises", "attributs") and not CODE.match(v) and v not in GEO:
                n["textes"] += 1
                return v + (ATTRIBUT if mode == "attributs" else BALISE)
        return v

    if mode != "adresse":
        for f in list(DONNEES) + ["quotidien/" + x for x in sorted(os.listdir(os.path.join(site, "quotidien"))) if x.endswith(".json")] if os.path.isdir(os.path.join(site, "quotidien")) else DONNEES:
            p = os.path.join(site, f)
            if not os.path.exists(p):
                continue
            d = json.load(open(p, encoding="utf-8"))
            if f == "etat.json":      # une source en panne, pour afficher raison, consigne et détail
                for s in (d.get("sources") or {}).values():
                    s.update(ok=False, suite=3, raison="Raison" + BALISE, consigne="Consigne" + BALISE,
                             detail="Détail" + BALISE, lib=str(s.get("lib", "x")) + BALISE)
            json.dump(pieger(d), open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return tmp, site, dict(n)


class Muet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Serveur(socketserver.TCPServer):
    def handle_error(self, request, client_address):   # connexion coupée par le navigateur : sans importance
        pass


GUET = """window.__inj={};
new MutationObserver(ms=>{for(const m of ms)for(const nd of m.addedNodes){if(nd.nodeType!==1)continue;
  const note=e=>{let p=e.parentElement,c=[];for(let i=0;p&&i<3;i++,p=p.parentElement)c.push(p.tagName.toLowerCase()+(p.id?'#'+p.id:'')+(typeof p.className==='string'&&p.className?'.'+p.className.split(' ')[0]:''));
    const k=c.join(' < ');window.__inj[k]=(window.__inj[k]||0)+1};
  if(nd.matches&&nd.matches('[data-piege]'))note(nd);nd.querySelectorAll&&nd.querySelectorAll('[data-piege]').forEach(note)}}).observe(document,{childList:true,subtree:true});"""
BULLES = """async()=>{const s=t=>new Promise(r=>setTimeout(r,t));if(typeof map==='undefined'||!map)return 0;
 document.querySelectorAll('.mapapp input[type=checkbox]').forEach(c=>{if(!c.checked)c.click()});await s(1200);
 const tous=[];map.eachLayer(l=>{if(l.getLayers)try{l.getLayers().forEach(x=>tous.push(x))}catch(e){};tous.push(l)});
 const pas=Math.max(1,Math.floor(tous.length/500));let k=0;
 for(let i=0;i<tous.length;i+=pas){const l=tous[i];try{
   for(const g of [l.getPopup&&l.getPopup(),l.getTooltip&&l.getTooltip()]){if(!g)continue;let c=g.getContent();if(typeof c==='function')c=c(l);
     const d=document.createElement('div');if(typeof c==='string')d.innerHTML=c;else if(c)d.appendChild(c.cloneNode(true));document.body.appendChild(d);k++;d.remove()}
   if(k<60&&l.fire&&l.getLatLng){l.fire('click',{latlng:l.getLatLng()});await s(15)}}catch(e){}}
 return k}"""
TOUT_OUVRIR = """async()=>{const s=t=>new Promise(r=>setTimeout(r,t));const v=document.querySelector('.view:not([hidden])');if(!v)return;
 v.querySelectorAll('details').forEach(d=>d.open=true);
 for(const el of [...v.querySelectorAll('select')].slice(0,12))for(const o of [...el.options].slice(0,4)){el.value=o.value;el.dispatchEvent(new Event('change',{bubbles:true}));await s(40)}
 for(const el of [...v.querySelectorAll('input[type=text],input[type=search],input:not([type])')].slice(0,8)){el.value='a';el.dispatchEvent(new Event('input',{bubbles:true}));await s(250)}
 for(const el of [...v.querySelectorAll('button:not([type=submit])')].slice(0,80)){try{el.click()}catch(e){};await s(30)}}"""


async def essai(pw, mode):
    tmp, site, n = copie_piegee(mode)
    srv = Serveur(("127.0.0.1", 0), functools.partial(Muet, directory=site))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/"
    nav = await pw.chromium.launch()
    ctx = await nav.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    await ctx.add_init_script(GUET + "window.print=()=>{};")
    pg = await ctx.new_page()
    pg.on("dialog", lambda d: asyncio.ensure_future(d.dismiss()))
    bulles = 0
    try:
        if mode == "adresse":
            q = urllib.parse.quote(BALISE)
            await pg.goto(base)
            cles = await pg.evaluate("Object.keys(localStorage)")
            cles = cles or ["ccl-lang", "ccl-pw", "ccl-trav", "ccl-cmp", "ccl-jour", "ccl-orig", "ccl-avent", "ccl-projet"]
            for brut in (False, True):
                await pg.evaluate("([ks,p,brut])=>ks.forEach(k=>localStorage.setItem(k,brut?p:JSON.stringify(p)))", [cles, BALISE, brut])
                for h in (f"#ma-carte?a=47.86,2.22&l={q}&enfants=1", f"#visite?e={q}", f"#{q}", f"#quotidien?x={q}", "#travailler", f"#accueil?o={q}&p={q}&ici={q}&a={q}&f={q}", "#accueil"):
                    await pg.goto(base + h); await pg.reload(); await pg.wait_for_timeout(2500)
        else:
            for langue in ("fr", "en"):
                await pg.goto(base + "#accueil"); await pg.wait_for_timeout(2500)
                if langue == "en":
                    try:
                        await pg.click("#btnLang", timeout=3000)
                    except Exception:
                        pass
                    await pg.wait_for_timeout(800)
                for v in ["accueil?comparer"] + VUES:
                    if v == "accueil?comparer":     # la comparaison « avant / après », avec un second poste
                        c = await pg.evaluate("D.communes[0].i")
                        v = f"accueil?o=91477&p={c}&ici={c}&f=famille&a=53130&g=marche.photo.nage"
                    await pg.evaluate(f"location.hash='#{v}'"); await pg.wait_for_timeout(1800)
                    if v == "ma-carte":
                        bulles += await pg.evaluate(BULLES)
                        try:
                            await pg.evaluate("analyse(D.communes[0].lat,D.communes[0].lon,D.communes[0].n)")
                            await pg.wait_for_timeout(2500)
                        except Exception:
                            pass
                    await pg.evaluate(TOUT_OUVRIR); await pg.wait_for_timeout(1000)
        execute = await pg.evaluate("window.__piege||0")
        inj = await pg.evaluate("window.__inj||{}")
        liens = await pg.evaluate("[...document.querySelectorAll('a[href]')].filter(a=>a.protocol==='javascript:').length")
    finally:
        await nav.close(); srv.shutdown(); shutil.rmtree(tmp, ignore_errors=True)
    total = sum(inj.values())
    ok = not execute and not total and not liens
    detail = f"{sum(n.values())} données piégées, {bulles} bulles ouvertes" if mode != "adresse" else "lien et préférences piégés"
    print(f"[{'OK' if ok else 'À REVOIR'}] {mode:9s} — code exécuté : {execute} | balises injectées : {total} | liens « javascript: » : {liens}  ({detail})")
    for k, v in sorted(inj.items(), key=lambda kv: -kv[1])[:6]:
        print(f"      {v:5d} × dans {k}")
    return ok


async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        res = [await essai(pw, m) for m in ([sys.argv[sys.argv.index("--volet") + 1]] if "--volet" in sys.argv else ("balises", "attributs", "liens", "adresse"))]
    if all(res):
        print("Test d'injection réussi : aucune donnée piégée ne s'exécute ni ne s'affiche comme du code.")
    else:
        print("Test d'injection ÉCHOUÉ : ne rien publier. Chaque donnée affichée doit passer par esc(), chaque lien par lienOK(),")
        print("et toute donnée chargée par sain() (voir references/verification.md, « Sécurité »).")
        sys.exit(1)


asyncio.run(main())
