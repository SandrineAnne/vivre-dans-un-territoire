#!/usr/bin/env python3
"""Test du robot : ce qu'il fait quand les choses se passent mal.

    python3 test_robot.py DOSSIER_DU_DEPOT

Rien n'est publié : tout se passe sur une copie temporaire et un faux serveur local. Vérifie que
1. une source qui coupe deux fois est relue (et une clé refusée n'est pas réessayée pour rien) ;
2. le robot travaille une fois par jour, retente seulement en cas de panne, et s'arrête après 4 passages ;
3. un robot muet depuis plus de 36 heures est signalé ;
4. l'historique garde une ligne par jour, 90 jours au plus ;
5. une page en ligne périmée ou tronquée est détectée ;
6. le bilan du mois annonce les pannes, les jours sans passage et les éditions à reprendre ;
7. un résultat annuel anormal est refusé ;
8. un programme arrêté en route (plantage, délai dépassé) déclenche une alerte, même s'il n'a rien pu dire ;
9. une nouvelle édition reprise est annoncée une seule fois, dans le bilan du jour et celui du mois ;
10. une réponse compressée sans l'avoir demandé est lue quand même ;
11. aucune adresse n'est contactée sans être déclarée dans robot/reseau-autorise.txt.
"""
import datetime, gzip, http.server, importlib.util, json, os, shutil, subprocess, sys, tempfile, threading, urllib.error, urllib.request

if len(sys.argv) < 2:
    sys.exit(__doc__)
DEP = os.path.abspath(sys.argv[1])
TMP = tempfile.mkdtemp(prefix="test-robot-")
shutil.copytree(os.path.join(DEP, "robot"), os.path.join(TMP, "robot"))
SITE = os.path.join(TMP, "site")
os.makedirs(SITE)
sys.path.insert(0, os.path.join(TMP, "robot"))
import journal, cadence, bilan_mensuel
echecs = []


def verifie(quoi, ok, vu=""):
    print(("✔ " if ok else "✖ ") + quoi + ("" if ok else f"  (obtenu : {vu})"))
    if not ok:
        echecs.append(quoi)


# ---------- faux serveur
class F(http.server.BaseHTTPRequestHandler):
    n, page, etat = {}, "", {}

    def do_GET(self):
        c = self.path.split("?")[0]
        F.n[c] = F.n.get(c, 0) + 1
        code, corps = 200, b"{}"
        if c == "/capricieuse":
            code = 503 if F.n[c] < 3 else 200
        elif c == "/morte":
            code = 503
        elif c == "/cle":
            code = 401
        elif c in ("/plie", "/fichier.csv.gz"):
            corps = gzip.compress(b'{"nom": "\xc3\xa9t\xc3\xa9"}')
        elif c == "/etat.json":
            corps = json.dumps(F.etat).encode()
        elif c == "/":
            corps = F.page.encode()
        self.send_response(code)
        if c in ("/plie", "/fichier.csv.gz"):
            self.send_header("Content-Encoding", "gzip")
        self.end_headers()
        self.wfile.write(corps)

    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), F)
threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f"http://127.0.0.1:{srv.server_address[1]}"
journal.time.sleep = lambda s: None          # pas d'attente réelle pendant le test
urllib.request._opener._reste = 120


def code(u):
    try:
        return urllib.request.urlopen(u, timeout=5).status
    except urllib.error.HTTPError as e:
        return e.code


verifie("une source qui coupe deux fois est relue", code(B + "/capricieuse") == 200, F.n)
verifie("une source en panne est abandonnée après 3 essais", code(B + "/morte") == 503 and F.n["/morte"] == 3, F.n)
verifie("une clé refusée n'est pas réessayée", code(B + "/cle") == 401 and F.n["/cle"] == 1, F.n)

with urllib.request.urlopen(B + "/plie", timeout=5) as r:
    plie = (r.status, json.load(r))
verifie("une réponse compressée sans l'avoir demandé est lue", plie == (200, {"nom": "été"}), plie)
verifie("un fichier compressé est laissé tel quel", urllib.request.urlopen(B + "/fichier.csv.gz", timeout=5).read()[:2] == b"\x1f\x8b")

# ---------- cadence
now = datetime.datetime(2027, 1, 15, 8, 0, tzinfo=datetime.timezone.utc)
ok, ko = {"vu": True, "ok": True}, {"vu": True, "ok": False, "lib": "X"}
verifie("premier passage du jour : au travail", cadence.decider_jour({"nuit": "2027-01-14T09:00Z"}, now)[0])
verifie("déjà fait aujourd'hui : rien à faire", not cadence.decider_jour({"nuit": "2027-01-15T01:00Z", "sources": {"a": ok}}, now)[0])
verifie("une source en panne : nouvel essai", cadence.decider_jour({"nuit": "2027-01-15T01:00Z", "passages": 2, "sources": {"a": ok, "b": ko}}, now)[0])
verifie("pas plus de 4 passages par jour", not cadence.decider_jour({"nuit": "2027-01-15T01:00Z", "passages": 4, "sources": {"b": ko}}, now)[0])
verifie("contrôle du mois une seule fois", cadence.decider_mois({"mensuel": "2026-12"}, now)[0] and not cadence.decider_mois({"mensuel": "2027-01"}, now)[0])


def lancer(*a, **env):
    return subprocess.run([sys.executable, os.path.join(TMP, "robot", "cadence.py"), SITE, *a], capture_output=True, text=True, env={**os.environ, "GITHUB_EVENT_NAME": "schedule", **env})


def etat(E):
    json.dump(E, open(os.path.join(SITE, "etat.json"), "w"))


vieux = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=50)).strftime("%Y-%m-%dT%H:%MZ")
frais = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
etat({"nuit": vieux, "sources": {}})
verifie("robot muet depuis 50 heures : alerte", "alerte=oui" in lancer("garde").stdout)
etat({"nuit": frais, "sources": {}})
verifie("robot passé aujourd'hui : pas d'alerte", "alerte=non" in lancer("garde").stdout)
verifie("bouton « Run workflow » : toujours au travail", "faire=oui" in lancer("jour", GITHUB_EVENT_NAME="workflow_dispatch").stdout)

# ---------- page en ligne
cadence.time.sleep = lambda s: None


def enligne():
    sys.argv = ["cadence.py", SITE, "enligne", B]
    try:
        cadence.main()
        return True
    except SystemExit:
        return False


import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    F.etat, F.page = {"nuit": frais}, '<html><input id="qHero"></html>'
    bonne = enligne()
    F.etat = {"nuit": vieux}
    perimee = enligne()
    F.etat, F.page = {"nuit": frais}, '<html><input id="qHero">'
    tronquee = enligne()
verifie("page en ligne à jour : reconnue", bonne)
verifie("page en ligne périmée : détectée", not perimee)
verifie("page en ligne tronquée : détectée", not tronquee)

# ---------- historique et bilan
E = {"nuit": "2027-01-15T09:00Z", "sources": {"a": {"vu": True, "ok": True, "lib": "A", "chg": {"ajouts": 2, "retraits": 1, "modifs": 0}}, "b": {"vu": True, "ok": False, "lib": "Source B", "raison": "En panne.", "consigne": "Attendre."}},
     "hist": [{"j": f"2026-{m:02d}-{d:02d}", "ok": 2, "ko": [], "chg": 1} for m in (9, 10, 11, 12) for d in range(1, 29)],
     "editions": [{"lib": "Loyers", "utilise": "2025", "nouvelle": "2026"}]}
etat(E)
journal.historiser(SITE); H = journal.historiser(SITE)["hist"]
verifie("historique : 90 jours au plus, une ligne par jour", len(H) == 90 and H[-1] == {"j": "2027-01-15", "ok": 1, "ko": ["b"], "chg": 3}, (len(H), H[-1]))
t = bilan_mensuel.texte(journal.lire(SITE), "Test", "https://exemple.fr/", [])
verifie("bilan du mois : panne, jours sans passage, édition à reprendre", "30 jours sur 31" in t and "sans passage" in t and "Source B" in t and "nouvelle édition (2026)" in t, t[:600])

# ---------- programmes arrêtés en route, nouveautés
etat({"nuit": frais, "jour_passages": frais[:10], "sources": {"q_air": {"vu": True, "ok": True, "lib": "Air"}, "q_eau": {"vu": True, "ok": True, "lib": "Eau"}, "vie": {"vu": True, "ok": True}, "offres": {"vu": False}}})
journal.debut(SITE)
journal.noter(SITE, "q_air", True)
journal.manquantes(SITE)
s = journal.lire(SITE)["sources"]
verifie("programme arrêté en route : source signalée, les autres non", s["q_eau"]["ok"] is False and "arrêté" in s["q_eau"]["raison"] and s["q_air"]["ok"] and s["vie"]["ok"] and "ok" not in s["offres"], s)
journal.noter(SITE, "q_population", False, "Résultat inattendu : population absente pour X")
r = journal.lire(SITE)["sources"]["q_population"]["raison"]
verifie("donnée invraisemblable : expliquée sans parler de clé d'accès", "dernière version valide" in r and "clé" not in r.lower(), r)
for _ in range(3):
    journal.informer(SITE, "Insee : population 2026 publiée")
E9 = journal.lire(SITE)
verifie("nouveauté annoncée une seule fois", len(E9["infos"]) == 1, E9["infos"])
verifie("nouveauté dans le bilan du mois", "Insee : population 2026 publiée" in bilan_mensuel.texte(E9, "Test", "https://exemple.fr/", []))
v = subprocess.run([sys.executable, os.path.join(TMP, "robot", "bilan.py"), SITE, "Test", "https://exemple.fr/"], capture_output=True, text=True)
verifie("bilan du jour : nouveauté et panne", v.returncode == 0 and "Nouveautés reprises" in v.stdout and "Prix de l'eau" in v.stdout, v.stdout[-900:] + v.stderr[-600:])
j = datetime.datetime(2027, 1, 3, tzinfo=datetime.timezone.utc)
verifie("source mensuelle en panne : réessayée par la tâche du mois, pas par celle du jour",
        cadence.decider_mois({"mensuel": "2027-01", "sources": {"vie": {"vu": False, "ok": False}}}, j)[0] and not cadence.decider_jour({"nuit": "2027-01-03T01:00Z", "sources": {"vie": ko}}, j)[0])

# ---------- adresses déclarées
import glob, re
ICI = os.path.dirname(os.path.abspath(__file__))
liste = next(x for x in (os.path.join(DEP, "robot", "reseau-autorise.txt"), os.path.join(ICI, "robot", "reseau-autorise.txt")) if os.path.exists(x))
permis = {l.split()[0] for l in open(liste, encoding="utf-8") if l.strip() and not l.startswith("#")}
vues = set()
for f in glob.glob(os.path.join(DEP, "robot", "*.py")) + glob.glob(os.path.join(DEP, "outils", "construire_[qv]*.py")) + glob.glob(os.path.join(DEP, "outils", "vie.config.json")) + glob.glob(os.path.join(DEP, "contenus-grist.json")):
    vues |= {h.lower() for h in re.findall(r"https?://([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)", open(f, encoding="utf-8").read())}
inconnues = sorted(h for h in vues if h not in permis and "*." + h.split(".", 1)[1] not in permis and h not in ("adresse.publique", "schemas.openxmlformats.org", "www.opengis.net", "www.sitemaps.org"))   # noms de formats, jamais appelés
verifie("toute adresse contactée est déclarée, avec sa raison", not inconnues, inconnues)

# ---------- garde-fou annuel
p = next((x for x in (os.path.join(DEP, "outils", "construire_vie.py"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "construire_vie.py")) if os.path.exists(x)), None)
sp = importlib.util.spec_from_file_location("cv", p)
cv = importlib.util.module_from_spec(sp)
sp.loader.exec_module(cv)
av = {"nuit": {"c": {str(i): 1.0 for i in range(20)}}, "bmo": {"bassins": [{"tot": 1000}]}}
bon = {"nuit": {"c": {str(i): .9 for i in range(20)}}, "bmo": {"bassins": [{"tot": 900}]}, "garde": {"fr": 62}}
fou = {"nuit": {"c": {str(i): 9.0 for i in range(12)}}, "bmo": {"bassins": [{"tot": 90}]}, "garde": {"fr": 62}}
verifie("données annuelles normales acceptées, anormales refusées", not cv.anormal(av, bon) and len(cv.anormal(av, fou)) == 3, cv.anormal(av, fou))

srv.shutdown()
shutil.rmtree(TMP, ignore_errors=True)
if echecs:
    sys.exit(f"Test du robot ÉCHOUÉ : {len(echecs)} point(s).")
print("Test du robot réussi.")
