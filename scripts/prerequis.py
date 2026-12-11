#!/usr/bin/env python3
"""Vérifie ce qui est installé avant de fabriquer un site « Vivre dans… ». Rien n'est installé d'office.

    python3 prerequis.py
"""
import importlib.util, shutil, subprocess, sys

ok = True
def ligne(etat, quoi, aide=""):
    print(f"{'✓' if etat else '✗'} {quoi}" + ("" if etat else f"  →  {aide}"))

ligne(sys.version_info >= (3, 10), f"Python {sys.version.split()[0]} (3.10 ou plus)", "installer Python 3.10+")
ok &= sys.version_info >= (3, 10)
ligne(bool(shutil.which("git")), "git", "installer git")
ok &= bool(shutil.which("git"))
print("\nFacultatif (une étape est sautée, avec un message, s'il manque) :")
for mod, role, cmd in (("PIL", "Pillow : tuiles et photos", "pip install pillow"),
                       ("shapely", "shapely : contour du territoire sur la carte", "pip install shapely"),
                       ("playwright", "Playwright : vérification visuelle, audit, icônes", "pip install playwright && python3 -m playwright install chromium")):
    ligne(importlib.util.find_spec(mod) is not None, role, cmd)
node = shutil.which("node")
ligne(bool(node), "Node.js : moteur d'audit d'accessibilité axe-core", "installer Node.js puis npm i axe-core")
if node:
    try:
        r = subprocess.run(["node", "-e", "require.resolve('axe-core')"], capture_output=True)
        ligne(r.returncode == 0, "axe-core", "npm i axe-core (dans le dossier courant)")
    except OSError:
        pass
ligne(bool(shutil.which("gh")), "gh (GitHub en ligne de commande)", "facultatif : tout se fait aussi sur github.com")
sys.exit(0 if ok else 1)
