#!/usr/bin/env python3
"""Crée d'un coup le document Grist des contenus d'un site « Vivre dans… » et le branche au dépôt.

    python3 scripts/creer_base_contenus.py DOSSIER_DU_DEPOT "Vivre dans … — contenus du site"
            [--serveur https://docs.getgrist.com] [--espace ID] [--simulation]

Ce que fait le script, dans l'ordre :
  1. lit les textes actuels de la page (blocs data-c, phrases des communes, histoires insolites,
     anglais) et la liste des communes (site/data.json) ;
  2. crée le document dans Grist : 5 tables (Textes, Communes, Rencontres, Contacts, Insolite) avec
     leurs types, la colonne « Contrôle » (mêmes règles que le robot, visibles en direct), les couleurs,
     les noms de pages, les colonnes techniques masquées et les verrous (structure, emplacements, communes) ;
  3. le remplit avec les textes de la page : le robot ne changera rien au premier passage ;
  4. ouvre la lecture publique (le robot lit sans clé) ;
  5. écrit contenus-grist.json à la racine du dépôt.

La clé d'API Grist (Profil → Clé d'API) est demandée au clavier ou lue dans la variable GRIST_KEY.
Elle n'est écrite nulle part. Elle sert seulement à créer le document : le robot n'en a pas besoin.
--simulation : affiche ce qui serait fait, sans rien envoyer.
Structure de référence : assets/grist/contenus-schema.json (à modifier avec robot/maj_contenus.py).
Bibliothèque standard + Node.js (lecture de la page).
"""
import getpass, json, os, sys, urllib.error, urllib.parse, urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from contenus_vers_grist import extraire  # noqa: E402

SCHEMA = json.load(open(os.path.join(ICI, "..", "assets", "grist", "contenus-schema.json"), encoding="utf-8"))


class Grist:
    def __init__(self, serveur, cle, simulation=False):
        if not serveur.startswith("https://"):
            sys.exit("Le serveur Grist doit commencer par https://")
        self.base, self.cle, self.sim = serveur.rstrip("/"), cle, simulation

    def appel(self, methode, chemin, corps=None):
        if self.sim:
            print(f"  [simulation] {methode} {chemin}" + (f"  ({len(json.dumps(corps))} octets)" if corps is not None else ""))
            return {"id": 1, "retValues": [1] * 20, "records": [], "tables": []} if methode != "GET" else {"records": []}
        donnees = json.dumps(corps).encode() if corps is not None else None
        req = urllib.request.Request(self.base + chemin, data=donnees, method=methode,
                                     headers={"Authorization": "Bearer " + self.cle, "Content-Type": "application/json",
                                              "Accept": "application/json", "User-Agent": "vivre-dans-un-territoire"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                txt = r.read().decode() or "null"
                return json.loads(txt)
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:300]
            raise RuntimeError(f"Grist a répondu {e.code} sur {methode} {chemin} : {detail}") from None

    def sql(self, doc, q):
        r = self.appel("GET", f"/api/docs/{doc}/sql?q=" + urllib.parse.quote(q))
        return [x["fields"] for x in (r or {}).get("records", [])]

    def actions(self, doc, actions):
        return (self.appel("POST", f"/api/docs/{doc}/apply", actions) or {}).get("retValues", [])


def options_widget(o):
    w = {}
    if o.get("wrap"):
        w["wrap"] = True
    if o.get("bold"):
        w["fontBold"] = True
    if o.get("format") == "hyperlink":
        w["widget"] = "HyperLink"
    if o.get("toggle") == "switch":
        w["widget"] = "Switch"
    if o.get("date_format"):
        w.update(dateFormat=o["date_format"], isCustomDateFormat=False)
    if o.get("decimals"):
        w["maxDecimals"] = o["decimals"]
    if isinstance(o.get("choices"), list):
        w["choices"] = o["choices"]
    return w


def colonnes(table, communes, illustrations):
    out = []
    for cid, o in SCHEMA["tables"][table]:
        o = dict(o)
        if o.get("choices") == "COMMUNES":
            o["choices"] = communes
        elif o.get("choices") == "ILLUSTRATIONS":
            o["choices"] = illustrations
        f = {"label": o["label"], "type": o["type"], "untieColIdFromLabel": True,
             "widgetOptions": json.dumps(options_widget(o), ensure_ascii=False)}
        if o.get("formula"):
            f.update(isFormula=True, formula=o["formula"])
        else:
            f["isFormula"] = False
        if o.get("description"):
            f["description"] = o["description"]
        out.append({"id": cid, "fields": f})
    return out


def lignes(table, d):
    garder = {c for c, _ in SCHEMA["tables"][table] if not SCHEMA_formule(table, c)}
    return [{"fields": {k: v for k, v in r.items() if k in garder}} for r in d.get(table, [])]


def SCHEMA_formule(table, col):
    return any(c == col and o.get("formula") for c, o in SCHEMA["tables"][table])


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    depot, nom = sys.argv[1], sys.argv[2]
    arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
    serveur, espace, sim = arg("--serveur", "https://docs.getgrist.com"), arg("--espace"), "--simulation" in sys.argv
    d = extraire(depot)
    communes = [c["Commune"] for c in d["Communes"]]
    print(f"Page lue : {len(d['Textes'])} textes, {len(communes)} communes, {len(d['Insolite'])} histoires insolites.")
    cle = "" if sim else (os.environ.get("GRIST_KEY") or getpass.getpass("Clé d'API Grist (Profil → Clé d'API ; rien ne s'affiche) : ")).strip()
    if not sim and not cle:
        sys.exit("Clé d'API manquante.")
    g = Grist(serveur, cle, sim)

    # 1. Espace de travail et document
    if not espace:
        orgs = g.appel("GET", "/api/orgs")
        orgs = orgs if isinstance(orgs, list) and orgs else [{"id": 0}]
        ws = g.appel("GET", f"/api/orgs/{orgs[0]['id']}/workspaces")
        espace = ws[0]["id"] if isinstance(ws, list) and ws else 0
    doc = g.appel("POST", f"/api/workspaces/{espace}/docs", {"name": nom})
    doc = doc if isinstance(doc, str) else "SIMULATION"
    print("Document créé :", doc)

    # 2. Tables, puis suppression de la table vide d'origine
    tables = [{"id": t, "columns": colonnes(t, communes, d.get("_illustrations", []))} for t in SCHEMA["tables"]]
    g.appel("POST", f"/api/docs/{doc}/tables", {"tables": tables})
    try:
        g.actions(doc, [["RemoveTable", "Table1"]])
    except RuntimeError:
        pass

    # 3. Données de la page
    for t in SCHEMA["tables"]:
        L = lignes(t, d)
        if L:
            g.appel("POST", f"/api/docs/{doc}/tables/{t}/records", {"records": L})
    print("Textes de la page recopiés.")

    # 4. Présentation : noms des pages, colonnes masquées, largeurs, couleurs du contrôle
    try:
        vues = {r["tableId"]: r["primaryViewId"] for r in g.sql(doc, "SELECT tableId, primaryViewId FROM _grist_Tables")}
        g.actions(doc, [["UpdateRecord", "_grist_Views", vues[t], {"name": n}] for t, n in SCHEMA["pages"].items() if t in vues])
        champs = g.sql(doc, "SELECT f.id AS id, c.colId AS colId, t.tableId AS tableId FROM _grist_Views_section_field f "
                            "JOIN _grist_Views_section s ON f.parentId = s.id JOIN _grist_Tables t ON s.tableRef = t.id "
                            "JOIN _grist_Tables_column c ON f.colRef = c.id WHERE s.parentId = t.primaryViewId")
        cacher = [f["id"] for f in champs if f["colId"] in SCHEMA["masquer"].get(f["tableId"], [])]
        if cacher:
            g.actions(doc, [["BulkRemoveRecord", "_grist_Views_section_field", cacher]])
        larg = [["UpdateRecord", "_grist_Views_section_field", f["id"], {"width": SCHEMA["largeurs"][f["tableId"]][f["colId"]]}]
                for f in champs if f["colId"] in SCHEMA["largeurs"].get(f["tableId"], {})]
        if larg:
            g.actions(doc, larg)
        print("Pages nommées, colonnes techniques masquées.")
    except (RuntimeError, KeyError) as e:
        print("⚠ Présentation à finir à la main (noms de pages, colonnes Cle et Ordre à masquer) :", e)
    try:
        regles = SCHEMA["couleurs_controle"]
        cols = {(r["tableId"], r["colId"]): r["id"] for r in g.sql(doc, "SELECT c.id AS id, c.colId AS colId, t.tableId AS tableId "
                                                                   "FROM _grist_Tables_column c JOIN _grist_Tables t ON c.parentId = t.id")}
        for t in SCHEMA["tables"]:
            ref = cols.get((t, "Controle"))
            if not ref:
                continue
            g.actions(doc, [["AddEmptyRule", t, 0, ref] for _ in regles])
            aides = [r["id"] for r in g.sql(doc, "SELECT c.id AS id FROM _grist_Tables_column c JOIN _grist_Tables t ON c.parentId = t.id "
                                                 f"WHERE t.tableId = '{t}' AND c.colId LIKE 'gristHelper_ConditionalRule%' ORDER BY c.id")][-len(regles):]
            g.actions(doc, [["UpdateRecord", "_grist_Tables_column", a, {"formula": r["formula"]}] for a, r in zip(aides, regles)]
                      + [["UpdateRecord", "_grist_Tables_column", ref, {"widgetOptions": json.dumps({"rulesOptions": [r["style"] for r in regles]}, ensure_ascii=False)}]])
        print("Couleurs de la colonne Contrôle posées.")
    except (RuntimeError, KeyError) as e:
        print("⚠ Couleurs de la colonne Contrôle à poser à la main (rouge ⛔, orange ⚠, vert ✔) :", e)

    # 5. Verrous
    try:
        ids = g.actions(doc, [["AddRecord", "_grist_ACLResources", None, {"tableId": v["table"], "colIds": v["colonnes"]}] for v in SCHEMA["verrous"]])
        g.actions(doc, [["AddRecord", "_grist_ACLRules", None, {"resource": rid, "aclFormula": "user.Access != OWNER",
                                                                 "permissionsText": v["droits"], "rulePos": i + 1, "memo": v["memo"]}]
                        for i, (rid, v) in enumerate(zip(ids, SCHEMA["verrous"]))])
        print("Verrous posés : structure, emplacements et communes réservés aux propriétaires.")
    except RuntimeError as e:
        print("⚠ Verrous à poser à la main (references/contenus-grist.md, étape 3) :", e)

    # 6. Lecture publique
    try:
        g.appel("PATCH", f"/api/docs/{doc}/access", {"delta": {"users": {"everyone@getgrist.com": "viewers"}}})
        print("Lecture publique ouverte : le robot lit sans clé.")
    except RuntimeError as e:
        print("⚠ Lecture publique à ouvrir à la main (Partager → Accès public : Lecteur), ou clé en lecture seule dans le secret GRIST_KEY :", e)

    # 7. Branchement du dépôt
    conf = {"_lisez_moi": "Document Grist des contenus. Lecture publique, ou clé en lecture seule dans le secret GitHub GRIST_KEY. Voir GUIDE-GESTIONNAIRE.md.",
            "serveur": serveur, "doc": doc, "nom": nom}
    if not sim:
        json.dump(conf, open(os.path.join(depot, "contenus-grist.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(("[simulation] " if sim else "") + f"contenus-grist.json écrit ({serveur}, document {doc}).")
    print("Ensuite : python3 scripts/generer_workflow.py … (publication horaire), inviter les éditeurs (2 invités gratuits par document "
          "sur Grist en ligne), puis « Run workflow » sur « Contenus (Grist) et publication » : le récapitulatif doit dire « rien n'a changé ».")


if __name__ == "__main__":
    main()
