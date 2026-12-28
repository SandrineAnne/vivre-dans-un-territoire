#!/usr/bin/env python3
"""Écrit les tâches GitHub d'un site « Vivre dans… » : la mise à jour quotidienne (.github/workflows/mise-a-jour.yml),
la publication des contenus tenus dans Grist, qui surveille aussi le robot (contenus.yml), et le contrôle
mensuel avec son bilan (mensuel.yml).

    python3 generer_workflow.py DOSSIER_DU_DEPOT "Vivre dans …" https://compte.github.io/depot/ [--minute 41] [--heure 0]

GitHub ne garantit pas les horaires (retards de plusieurs heures, passages sautés) : la mise à jour est programmée
quatre fois par jour, à partir de --heure, et ne travaille que si c'est utile (robot/cadence.py).
Heure en temps universel (3 h UTC = 4 h en hiver à Paris). Si plusieurs sites partagent les mêmes
clés France Travail, décalez-les d'au moins 15 minutes pour ne pas être freiné par la source.
"""
import os, sys

def workflow(nom, url, cron, offres_args):
    return f'''name: Mise à jour des données et publication

# Chaque jour : relit les sources ouvertes, enregistre les données du jour, publie le site.
# GitHub ne garantit ni l'heure ni le passage d'une tâche planifiée : elle est donc programmée plusieurs fois.
# La première qui passe fait le travail ; les suivantes s'arrêtent aussitôt, ou retentent les sources en panne.
# Si une source ne répond pas, la version de la veille est gardée et le bilan de la nuit
# l'indique dans le récapitulatif de la tâche (GUIDE-GESTIONNAIRE.md). Si la panne dure deux nuits, ou tout de
# suite si la source a changé de forme (colonne renommée ou vidée), le robot ouvre
# une fiche « Données non mises à jour » (onglet Issues) : les gestionnaires qui suivent le
# dépôt (bouton Watch) la reçoivent par courriel. Elle se ferme seule quand tout est revenu.
on:
  schedule:
{cron}
  workflow_dispatch:        # bouton « Run workflow » pour lancer à la main
  push:
    branches: [main]

# Moindre privilège : aucun droit par défaut, chaque tâche reçoit seulement ce qu'il lui faut.
permissions: {{}}

concurrency:
  group: publication
  cancel-in-progress: false

jobs:
  cadence:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    permissions:
      contents: read
    outputs:
      faire: ${{{{ steps.c.outputs.faire }}}}
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1               # v7.0.1
      - id: c
        name: Faut-il mettre à jour ? (non si tout est déjà à jour aujourd'hui)
        run: python3 robot/cadence.py site jour

  maj:
    needs: cadence
    if: ${{{{ needs.cadence.outputs.faire == 'oui' }}}}
    runs-on: ubuntu-latest
    timeout-minutes: 45
    permissions:
      contents: write     # enregistrer les données du jour
      issues: write       # fiche « Données non mises à jour »
    outputs:
      alerte: ${{{{ steps.bilan.outputs.persistant }}}}
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1               # v7.0.1

      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0           # v7.1.0
        with:
          python-version: "3.12"

      - name: Vérifier que la version publiée est saine (sinon on s'arrête sans rien publier)
        run: python3 robot/verifier.py site

      - name: Ouvrir le bilan de la nuit
        run: python3 robot/journal.py site debut

      - name: Tourisme (DATAtourisme)
        id: tourisme
        continue-on-error: true
        env:
          DATATOURISME_KEY: ${{{{ secrets.DATATOURISME_KEY }}}}
        run: python3 robot/maj_tourisme.py site/data.json site/tourisme.json

      - name: France Travail (agences, entreprises, événements)
        id: francetravail
        continue-on-error: true
        env:
          FT_CLIENT_ID: ${{{{ secrets.FT_CLIENT_ID }}}}
          FT_CLIENT_SECRET: ${{{{ secrets.FT_CLIENT_SECRET }}}}
        run: python3 robot/maj_francetravail.py site/data.json

      - name: Santé (Assurance maladie, FINESS) et vérification des corrections locales
        id: sante
        continue-on-error: true
        run: python3 robot/maj_sante.py site/data.json

      - name: Vie pratique (prix des carburants, défibrillateurs)
        id: pratique
        continue-on-error: true
        run: python3 robot/maj_pratique.py site/data.json

      - name: Entreprises du territoire (répertoire SIRENE)
        id: entreprises
        continue-on-error: true
        run: python3 robot/maj_entreprises.py site/data.json site/entreprises.json

      - name: Textes, rencontres et contacts tenus dans Grist (si contenus-grist.json est rempli)
        id: contenus
        continue-on-error: true
        env:
          GRIST_KEY: ${{{{ secrets.GRIST_KEY }}}}
        run: python3 robot/maj_contenus.py site

      - name: Offres d'emploi détaillées (quand France Travail aura accordé l'accès)
        id: offres
        if: ${{{{ vars.FT_OFFRES == 'oui' }}}}
        continue-on-error: true
        env:
          FT_CLIENT_ID: ${{{{ secrets.FT_CLIENT_ID }}}}
          FT_CLIENT_SECRET: ${{{{ secrets.FT_CLIENT_SECRET }}}}
        run: python3 robot/maj_emploi.py {offres_args}

      - name: Vie quotidienne (air, eau, cantines, fermes bio ; population, taxe foncière et météo à chaque nouvelle édition)
        id: quotidien
        timeout-minutes: 20
        continue-on-error: true
        run: python3 outils/construire_quotidien.py site outils/vie.config.json --auto

      - name: Contrôle avant publication
        id: controle
        continue-on-error: true
        run: python3 robot/verifier.py site

      - name: Si le contrôle échoue, remettre la dernière version publiée (le bilan est gardé)
        if: ${{{{ steps.controle.outcome == 'failure' }}}}
        run: |
          cp site/etat.json /tmp/etat.json
          git checkout -- site/
          cp /tmp/etat.json site/etat.json
          python3 robot/journal.py site noter controle echec "Contrôle échoué : données du jour rejetées"

      - name: Contrôle réussi
        if: ${{{{ steps.controle.outcome == 'success' }}}}
        run: python3 robot/journal.py site noter controle ok

      - name: Bilan de la nuit
        id: bilan
        if: ${{{{ always() }}}}
        run: python3 robot/bilan.py site "{nom}" "{url}"

      - name: Pages par commune et plan du site (si robot/publication.json existe)
        run: |
          if [ -f robot/publication.json ]; then python3 robot/pages_indexables.py --config robot/publication.json; fi

      - name: Enregistrer les données du jour
        run: |
          git config user.name "robot-donnees"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add site/*.json site/quotidien site/index.html
          if [ -f robot/publication.json ]; then git add site/communes site/sitemap.xml site/robots.txt site/sw.js site/manifest.webmanifest site/index.html; fi
          if git diff --cached --quiet; then
            echo "Aucune donnée nouvelle."
          else
            git commit -m "Données du $(date +%F)"
            # Si quelqu'un a modifié le dépôt pendant la mise à jour : se remettre à jour, puis réessayer.
            for essai in 1 2 3; do
              git push && exit 0
              git pull --rebase -X theirs || {{ git rebase --abort; break; }}   # en cas de collision, garder les données de ce passage (les plus récentes)
              sleep $((essai * 5))
            done
            echo "Impossible d'enregistrer les données du jour : le dépôt a changé en même temps." >&2
            exit 1
          fi

      - name: Prévenir les gestionnaires (fiche « Données non mises à jour »)
        if: ${{{{ always() && steps.bilan.outcome == 'success' }}}}
        continue-on-error: true
        env:
          GH_TOKEN: ${{{{ github.token }}}}
          GH_REPO: ${{{{ github.repository }}}}
          PERSISTANT: ${{{{ steps.bilan.outputs.persistant }}}}
          TOUT_OK: ${{{{ steps.bilan.outputs.tout_ok }}}}
          SIGNATURE: ${{{{ steps.bilan.outputs.signature }}}}
        run: |
          num=$(gh issue list --label donnees-nuit --state open --json number --jq '.[0].number // empty')
          if [ "$PERSISTANT" = "oui" ]; then
            gh label create donnees-nuit --color D93F0B --description "Données non mises à jour par le robot de nuit" 2>/dev/null || true
            if [ -z "$num" ]; then
              gh issue create --title "Données non mises à jour par le robot de nuit" --label donnees-nuit --body-file /tmp/fiche.md
            else
              avant=$(gh issue view "$num" --json body --jq .body | grep -o 'signature:[^ ]*' | head -1)
              gh issue edit "$num" --body-file /tmp/fiche.md
              if [ "$avant" != "signature:$SIGNATURE" ]; then
                gh issue comment "$num" --body "La liste des données concernées a changé cette nuit : voir la description de la fiche."
              fi
            fi
          elif [ "$TOUT_OK" = "oui" ] && [ -n "$num" ]; then
            gh issue close "$num" --comment "Toutes les données sont de nouveau à jour. Fiche fermée automatiquement."
          fi

      - uses: actions/upload-pages-artifact@fc324d3547104276b827a68afc52ff2a11cc49c9  # v5.0.0
        with:
          path: site

  publier:
    needs: maj
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      pages: write
      id-token: write
    environment:
      name: github-pages
      url: ${{{{ steps.deploiement.outputs.page_url }}}}
    steps:
      - id: deploiement
        uses: actions/deploy-pages@368f82528645a54fb793d4d04e342629a3f51346           # v5.0.1

  verifier-en-ligne:       # la page que voient les visiteurs est-elle bien celle du jour ?
    needs: publier
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1               # v7.0.1
        with:
          ref: ${{{{ github.ref_name }}}}
      - run: python3 robot/cadence.py site enligne "{url}"

  alerte:
    needs: [maj, publier]
    if: ${{{{ always() && needs.maj.outputs.alerte == 'oui' }}}}
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - run: |
          echo "Une source n'est plus mise à jour (panne de deux nuits, ou changement de forme) : voir la fiche « Données non mises à jour » (onglet Issues)."
          exit 1
'''


DEPENDABOT = """# Les actions GitHub de la tâche de nuit sont épinglées sur une empreinte précise (sécurité).
# Ce fichier demande à GitHub de proposer leurs mises à jour : une seule proposition par mois au plus,
# dans l'onglet « Pull requests ». Il suffit de cliquer sur « Merge » ; le site se republie tout seul.
version: 2
updates:
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "monthly"
    groups:
      actions:
        patterns: ["*"]
    open-pull-requests-limit: 1
"""


CONTENUS = """name: Contenus (Grist) et publication

# Plusieurs fois par jour : relit le document Grist des contenus (textes, rencontres, contacts, insolite),
# contrôle chaque valeur et republie le site si quelque chose a changé. Une valeur refusée est
# écartée (le texte déjà en ligne reste) et signalée dans le récapitulatif. Si la page ne passe pas
# le contrôle, rien n'est publié. Bouton « Run workflow » pour publier tout de suite.
# Demandée deux fois par heure ; GitHub en saute beaucoup : en pratique, un passage toutes les 4 à 7 heures.
# Un seul appel à Grist tant que le document n'a pas changé (offre gratuite : 3 000 appels par mois et par compte).
# Cette tâche surveille aussi le robot de mise à jour : s'il se tait 36 heures, une fiche prévient les gestionnaires.
on:
  schedule:
    - cron: "MINUTE,MINUT2 4-21 * * *"   # de 5 h à 23 h environ, heure de Paris
  workflow_dispatch:

permissions: {}

concurrency:
  group: publication
  cancel-in-progress: false

jobs:
  contenus:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: write
      issues: write       # fiche « Le robot ne passe plus »
    outputs:
      change: ${{ steps.enreg.outputs.change }}
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1               # v7.0.1

      - name: Le robot de mise à jour est-il passé depuis moins de 36 heures ?
        id: garde
        continue-on-error: true
        run: python3 robot/cadence.py site garde

      - name: Prévenir les gestionnaires si le robot se tait (fiche fermée toute seule ensuite)
        if: ${{ steps.garde.outputs.alerte != '' }}
        continue-on-error: true
        env:
          GH_TOKEN: ${{ github.token }}
          GH_REPO: ${{ github.repository }}
          ALERTE: ${{ steps.garde.outputs.alerte }}
        run: |
          num=$(gh issue list --label robot-silencieux --state open --json number --jq '.[0].number // empty')
          if [ "$ALERTE" = "oui" ] && [ -z "$num" ]; then
            gh label create robot-silencieux --color B60205 --description "Le robot de mise à jour ne passe plus" 2>/dev/null || true
            gh issue create --title "Le robot de mise à jour ne passe plus" --label robot-silencieux --body-file /tmp/garde.md
          elif [ "$ALERTE" = "non" ] && [ -n "$num" ]; then
            gh issue close "$num" --comment "Le robot est repassé. Fiche fermée automatiquement."
          fi

      - name: Rien à faire si aucun document Grist n'est branché
        id: branche
        run: |
          if python3 -c "import json,sys; sys.exit(0 if (json.load(open('contenus-grist.json')).get('doc') or '').strip() else 1)" 2>/dev/null; then
            echo "oui=oui" >> "$GITHUB_OUTPUT"
          else
            echo "Aucun document Grist branché (contenus-grist.json) : rien à faire."
          fi

      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0           # v7.1.0
        if: ${{ steps.branche.outputs.oui == 'oui' }}
        with:
          python-version: "3.12"

      - name: Lire les contenus dans Grist
        id: grist
        if: ${{ steps.branche.outputs.oui == 'oui' }}
        continue-on-error: true
        env:
          GRIST_KEY: ${{ secrets.GRIST_KEY }}
        run: python3 robot/maj_contenus.py site --si-change

      - name: Contrôle avant publication
        id: controle
        if: ${{ steps.branche.outputs.oui == 'oui' }}
        continue-on-error: true
        run: python3 robot/verifier.py site

      - name: Si le contrôle échoue, ne rien publier (le bilan est gardé)
        if: ${{ steps.controle.outcome == 'failure' }}
        run: |
          cp site/etat.json /tmp/etat.json
          git checkout -- site/
          cp /tmp/etat.json site/etat.json
          python3 robot/journal.py site noter contenus echec "Contrôle échoué : textes venus de Grist écartés"

      - name: Enregistrer
        id: enreg
        if: ${{ steps.branche.outputs.oui == 'oui' }}
        run: |
          git config user.name "robot-donnees"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          if git diff --quiet -- site/index.html; then
            echo "change=non" >> "$GITHUB_OUTPUT"
            # un échec de lecture est gardé dans le bilan ; sinon rien à enregistrer
            if [ "${{ steps.grist.outcome }}" != "failure" ] && [ "${{ steps.controle.outcome }}" != "failure" ]; then exit 0; fi
            git add site/etat.json
            git diff --cached --quiet && exit 0
            git commit -m "Contenus : lecture de Grist en échec"
          else
            echo "change=oui" >> "$GITHUB_OUTPUT"
            git add site/index.html site/etat.json
            git commit -m "Contenus mis à jour depuis Grist"
          fi
          for essai in 1 2 3; do
            git push && exit 0
            git pull --rebase -X theirs || { git rebase --abort; break; }   # en cas de collision, garder les données de ce passage (les plus récentes)
            sleep $((essai * 5))
          done
          echo "Impossible d'enregistrer : le dépôt a changé en même temps." >&2
          exit 1

      - uses: actions/upload-pages-artifact@fc324d3547104276b827a68afc52ff2a11cc49c9  # v5.0.0
        if: ${{ steps.enreg.outputs.change == 'oui' }}
        with:
          path: site

  publier:
    needs: contenus
    if: ${{ needs.contenus.outputs.change == 'oui' }}
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      pages: write
      id-token: write
    environment:
      name: github-pages
      url: ${{ steps.deploiement.outputs.page_url }}
    steps:
      - id: deploiement
        uses: actions/deploy-pages@368f82528645a54fb793d4d04e342629a3f51346           # v5.0.1
"""

MENSUEL = """name: Contrôle du mois et bilan

# Une fois par mois : reprend les données annuelles de la comparaison (nuit, garde d'enfants, métiers), cherche les
# nouvelles éditions des autres sources, puis envoie le bilan du mois (fiche dans l'onglet Issues, reçue par courriel).
# Programmée quatre jours de suite : la première qui passe fait le travail.
on:
  schedule:
    - cron: "MINUTE 6 2-5 * *"
  workflow_dispatch:

permissions: {}

concurrency:
  group: publication
  cancel-in-progress: false

jobs:
  mois:
    runs-on: ubuntu-latest
    timeout-minutes: 40
    permissions:
      contents: write
      issues: write
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1               # v7.0.1

      - name: Le contrôle de ce mois est-il déjà fait ?
        id: c
        run: python3 robot/cadence.py site mois

      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0           # v7.1.0
        if: ${{ steps.c.outputs.faire == 'oui' }}
        with:
          python-version: "3.12"

      - name: Données annuelles de la comparaison et recherche de nouvelles éditions
        if: ${{ steps.c.outputs.faire == 'oui' }}
        continue-on-error: true
        run: python3 outils/construire_vie.py site outils/vie.config.json --auto

      - name: Contrôle avant enregistrement
        id: controle
        if: ${{ steps.c.outputs.faire == 'oui' }}
        continue-on-error: true
        run: python3 robot/verifier.py site

      - name: Si le contrôle échoue, garder les données du mois dernier
        if: ${{ steps.controle.outcome == 'failure' }}
        run: |
          cp site/etat.json /tmp/etat.json
          git checkout -- site/
          cp /tmp/etat.json site/etat.json
          python3 robot/journal.py site noter vie echec "Contrôle échoué : données du mois rejetées"

      - name: Bilan du mois
        id: bilan
        if: ${{ steps.c.outputs.faire == 'oui' }}
        run: python3 robot/bilan_mensuel.py site "NOMSITE" "URLSITE"

      - name: Enregistrer (publié au passage suivant du robot)
        if: ${{ steps.c.outputs.faire == 'oui' }}
        run: |
          git config user.name "robot-donnees"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add site/*.json
          git diff --cached --quiet && exit 0
          git commit -m "Contrôle du mois : données annuelles et éditions"
          for essai in 1 2 3; do
            git push && exit 0
            git pull --rebase -X theirs || { git rebase --abort; break; }
            sleep $((essai * 5))
          done
          echo "Impossible d'enregistrer : le dépôt a changé en même temps." >&2
          exit 1

      - name: Envoyer le bilan (fiche ouverte puis fermée, reste consultable)
        if: ${{ steps.c.outputs.faire == 'oui' && steps.bilan.outcome == 'success' }}
        env:
          GH_TOKEN: ${{ github.token }}
          GH_REPO: ${{ github.repository }}
          MOIS: ${{ steps.bilan.outputs.mois }}
        run: |
          gh label create bilan-mensuel --color 0E8A16 --description "Bilan mensuel du robot" 2>/dev/null || true
          deja=$(gh issue list --label bilan-mensuel --state all --limit 5 --json number,title --jq '.[] | select(.title == "Bilan des données, '"$MOIS"'") | .number' | head -1)
          if [ -n "$deja" ]; then
            gh issue comment "$deja" --body-file /tmp/mois.md      # nouvel essai du même mois : on complète la même fiche
          else
            u=$(gh issue create --title "Bilan des données, $MOIS" --label bilan-mensuel --body-file /tmp/mois.md)
            gh issue close "$u"
          fi
"""

CONF_GRIST = """{
 "_lisez_moi": "Document Grist des contenus (textes, rencontres, contacts, insolite). Laisser doc vide tant qu'il n'existe pas. Le document doit être partagé en lecture publique, ou une clé en lecture seule rangée dans le secret GitHub GRIST_KEY. Voir references/contenus-grist.md.",
 "serveur": "https://docs.getgrist.com",
 "doc": ""
}
"""


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    dossier, nom, url = sys.argv[1:4]
    m = sys.argv[sys.argv.index("--minute") + 1] if "--minute" in sys.argv else "41"
    h = sys.argv[sys.argv.index("--heure") + 1] if "--heure" in sys.argv else "0"
    # Ces valeurs sont recopiées dans des commandes : on refuse tout ce qui pourrait en sortir.
    import re
    if re.search(r'["`$\\\n\r]', nom) or not re.fullmatch(r"https://[A-Za-z0-9.\-]+(/[A-Za-z0-9._~\-/]*)?", url):
        sys.exit('Nom ou adresse refusé : pas de guillemet ", d\'accent grave, de $ ni de \\ dans le nom ; adresse en https:// sans paramètre.')
    if not (m.isdigit() and h.isdigit() and int(m) < 60 and int(h) < 24):
        sys.exit("--minute attend un nombre de 0 à 59, --heure un nombre de 0 à 23.")
    offres = "site/data.json site/emploi.json" + (" robot/adherents.txt" if os.path.exists(os.path.join(dossier, "robot", "adherents.txt")) else "")
    os.makedirs(os.path.join(dossier, ".github", "workflows"), exist_ok=True)
    # Mises à jour de sécurité des actions GitHub : une proposition groupée par mois au plus, à accepter d'un clic.
    dep = os.path.join(dossier, ".github", "dependabot.yml")
    if not os.path.exists(dep):
        open(dep, "w", encoding="utf-8").write(DEPENDABOT)
    p = os.path.join(dossier, ".github", "workflows", "mise-a-jour.yml")
    open(p, "w", encoding="utf-8").write(workflow(nom, url, "\n".join(f'    - cron: "{m} {x} * * *"' for x in [(int(h) + k) % 24 for k in (0, 3, 6, 11)]), offres))
    print("écrit :", p)
    # Contenus tenus dans Grist, décalés d'un quart d'heure sur la mise à jour des données.
    pc = os.path.join(dossier, ".github", "workflows", "contenus.yml")
    open(pc, "w", encoding="utf-8").write(CONTENUS.replace("MINUTE", str(min(a := (int(m) + 15) % 60, b := (int(m) + 45) % 60))).replace("MINUT2", str(max(a, b))))
    print("écrit :", pc)
    pm = os.path.join(dossier, ".github", "workflows", "mensuel.yml")
    open(pm, "w", encoding="utf-8").write(MENSUEL.replace("MINUTE", m).replace("NOMSITE", nom).replace("URLSITE", url))
    print("écrit :", pm)
    conf = os.path.join(dossier, "contenus-grist.json")
    if not os.path.exists(conf):
        open(conf, "w", encoding="utf-8").write(CONF_GRIST)
        print("écrit :", conf)
