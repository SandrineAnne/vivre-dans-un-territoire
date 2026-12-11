#!/usr/bin/env python3
"""Écrit la tâche de nuit GitHub (.github/workflows/mise-a-jour.yml) d'un site « Vivre dans… ».

    python3 generer_workflow.py DOSSIER_DU_DEPOT "Vivre dans …" https://compte.github.io/depot/ [--minute 41] [--heure 3]

Heure en temps universel (3 h UTC = 4 h en hiver à Paris). Si plusieurs sites partagent les mêmes
clés France Travail, décalez-les d'au moins 15 minutes pour ne pas être freiné par la source.
"""
import os, sys

def workflow(nom, url, cron, offres_args):
    return f'''name: Mise à jour des données et publication

# Chaque nuit : relit les sources ouvertes, enregistre les données du jour, publie le site.
# Si une source ne répond pas, la version de la veille est gardée et le bilan de la nuit
# l'indique dans l'onglet « Coulisses » du site. Si la panne dure deux nuits, le robot ouvre
# une fiche « Données non mises à jour » (onglet Issues) : les gestionnaires qui suivent le
# dépôt (bouton Watch) la reçoivent par courriel. Elle se ferme seule quand tout est revenu.
on:
  schedule:
    - cron: "{cron}"
  workflow_dispatch:        # bouton « Run workflow » pour lancer à la main
  push:
    branches: [main]

permissions:
  contents: write
  pages: write
  id-token: write
  issues: write

concurrency:
  group: publication
  cancel-in-progress: false

jobs:
  maj:
    runs-on: ubuntu-latest
    outputs:
      alerte: ${{{{ steps.bilan.outputs.persistant }}}}
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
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

      - name: Offres d'emploi détaillées (quand France Travail aura accordé l'accès)
        id: offres
        if: ${{{{ vars.FT_OFFRES == 'oui' }}}}
        continue-on-error: true
        env:
          FT_CLIENT_ID: ${{{{ secrets.FT_CLIENT_ID }}}}
          FT_CLIENT_SECRET: ${{{{ secrets.FT_CLIENT_SECRET }}}}
        run: python3 robot/maj_emploi.py {offres_args}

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
          git add site/*.json
          if [ -f robot/publication.json ]; then git add site/communes site/sitemap.xml site/robots.txt site/sw.js site/manifest.webmanifest site/index.html; fi
          if git diff --cached --quiet; then
            echo "Aucune donnée nouvelle."
          else
            git commit -m "Données du $(date +%F)"
            git push
          fi

      - name: Prévenir les gestionnaires (fiche « Données non mises à jour »)
        if: ${{{{ always() && steps.bilan.outcome == 'success' }}}}
        continue-on-error: true
        env:
          GH_TOKEN: ${{{{ github.token }}}}
          GH_REPO: ${{{{ github.repository }}}}
        run: |
          num=$(gh issue list --label donnees-nuit --state open --json number --jq '.[0].number // empty')
          if [ "${{{{ steps.bilan.outputs.persistant }}}}" = "oui" ]; then
            gh label create donnees-nuit --color D93F0B --description "Données non mises à jour par le robot de nuit" 2>/dev/null || true
            if [ -z "$num" ]; then
              gh issue create --title "Données non mises à jour par le robot de nuit" --label donnees-nuit --body-file /tmp/fiche.md
            else
              avant=$(gh issue view "$num" --json body --jq .body | grep -o 'signature:[^ ]*' | head -1)
              gh issue edit "$num" --body-file /tmp/fiche.md
              if [ "$avant" != "signature:${{{{ steps.bilan.outputs.signature }}}}" ]; then
                gh issue comment "$num" --body "La liste des données concernées a changé cette nuit : voir la description de la fiche."
              fi
            fi
          elif [ "${{{{ steps.bilan.outputs.tout_ok }}}}" = "oui" ] && [ -n "$num" ]; then
            gh issue close "$num" --comment "Toutes les données sont de nouveau à jour. Fiche fermée automatiquement."
          fi

      - uses: actions/upload-pages-artifact@v3
        with:
          path: site

  publier:
    needs: maj
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{{{ steps.deploiement.outputs.page_url }}}}
    steps:
      - id: deploiement
        uses: actions/deploy-pages@v4

  alerte:
    needs: [maj, publier]
    if: ${{{{ always() && needs.maj.outputs.alerte == 'oui' }}}}
    runs-on: ubuntu-latest
    steps:
      - run: |
          echo "Une source n'est plus mise à jour depuis au moins deux nuits : voir la fiche « Données non mises à jour » (onglet Issues)."
          exit 1
'''


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    dossier, nom, url = sys.argv[1:4]
    m = sys.argv[sys.argv.index("--minute") + 1] if "--minute" in sys.argv else "41"
    h = sys.argv[sys.argv.index("--heure") + 1] if "--heure" in sys.argv else "3"
    offres = "site/data.json site/emploi.json" + (" robot/adherents.txt" if os.path.exists(os.path.join(dossier, "robot", "adherents.txt")) else "")
    os.makedirs(os.path.join(dossier, ".github", "workflows"), exist_ok=True)
    p = os.path.join(dossier, ".github", "workflows", "mise-a-jour.yml")
    open(p, "w", encoding="utf-8").write(workflow(nom, url, f"{m} {h} * * *", offres))
    print("écrit :", p)
