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
7. un résultat annuel anormal est refusé.
"""
import datetime, http.server, importlib.util, json, os, shutil, subprocess, sys, tempfile, threading, urllib.error, urllib.request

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
        elif c == "/etat.json":
            corps = json.dumps(F.etat).encode()
        elif c == "/":
            corps = F.page.encode()
        self.send_response(code)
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
