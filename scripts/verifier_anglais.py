#!/usr/bin/env python3
"""Repère les textes restés en français dans la version anglaise, rubrique par rubrique.

    python3 verifier_anglais.py DOSSIER_SITE

À chaque texte signalé : ajouter sa traduction dans const EN (clé = texte français exact),
ou un motif dans const ENRX s'il contient des nombres ou des noms. Les noms propres et les
libellés des données officielles peuvent rester en français. Coulisses et mentions légales :
en français seulement (data-fr-seul, lang="fr"), annoncé en anglais.
"""
import asyncio, functools, http.server, socketserver, threading, sys, re, collections
SITE=sys.argv[1]
class M(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=socketserver.TCPServer(("127.0.0.1",0),functools.partial(M,directory=SITE));threading.Thread(target=s.serve_forever,daemon=True).start()
B=f"http://127.0.0.1:{s.server_address[1]}/"
FR=re.compile(r"\b(le|la|les|des|du|une|est|et|pour|dans|vous|votre|vos|sur|avec|commune|école|écoles|santé|données|mise|jour|carte|chaque|nuit|aucun|plus|où|à)\b",re.I)
async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await (await b.new_context(viewport={"width":1280,"height":900},reduced_motion="reduce")).new_page()
        err=[];pg.on("pageerror",lambda e:err.append(str(e)))
        await pg.goto(B+"#accueil");await pg.wait_for_timeout(2000)
        await pg.click("#btnLang");await pg.wait_for_timeout(1000)
        res=collections.OrderedDict()
        for v in ["accueil","visite","ma-carte","quotidien","travailler","insolite","coulisses"]:
            await pg.evaluate(f"location.hash='#{v}'");await pg.wait_for_timeout(1500)
            if v=="ma-carte":
                await pg.evaluate("""fetch('adresses.json').then(r=>r.json()).then(a=>{const s=a.s.find(x=>x[4]&&x[4].length);const c=D.communes.find(x=>x.i===a.c[s[0]]);document.querySelector('#qMap').value=s[4][0]+' '+s[1]+' '+c.n;document.querySelector('#qMap').dispatchEvent(new Event('input'))})""")
                await pg.wait_for_timeout(1500);await pg.focus("#qMap");await pg.keyboard.press("Enter");await pg.wait_for_timeout(2500)
            txt=await pg.evaluate("""(()=>{const out=[];const w=document.createTreeWalker(document.querySelector('.view:not([hidden])')||document.body,NodeFilter.SHOW_TEXT);let n;
              while(n=w.nextNode()){const t=n.nodeValue.trim();if(t.length<4)continue;const e=n.parentElement;if(!e||!e.offsetParent||e.closest("script,style,.leaflet-tile-pane,[lang=fr],[data-fr-seul],.leaflet-marker-pane"))continue;out.push(t)}return out})()""")
            fr=[t for t in txt if len(FR.findall(t))>=2]
            res[v]=(len(txt),fr)
        for v,(n,fr) in res.items():
            print(f"== {v}: {len(fr)}/{n} textes encore en français");[print("   ",t[:110]) for t in fr[:12]]
        print("erreurs JS:",err or "aucune")
        await b.close()
asyncio.run(main())
