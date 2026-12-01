# Relevé des contrôles / Execution record

Session du 1 décembre 2026. Plandora SVN r348, Git `48b257225d05295823f219b8db778930c390d48f`.

| Commande ou opération | Résultat observé |
|---|---|
| `git status --short --branch`, `git rev-parse HEAD develop`, `git ls-files planning` | Branche J3 active, Git HEAD égal à develop, arbre initial propre. Deux entrées sous planning, dont MILESTONES.md. |
| `Get-Content` et `rg -n` sur les rapports, les consignes, le DDL et les composants concernés | Trois objets utilisés. Chaînes de mapping, séquences de suppression et appel M19 relevés. Une recherche avec accolade mal interprétée par PowerShell a été remplacée par une recherche dans l’arborescence Java. |
| `python code/tools/impact/j3.py` | Premier essai arrêté sur une borne d’extrait. Correction de la conversion de l’index en numéro de ligne. Exécution finale réussie. 53 lignes d’impact, 46 occurrences source, 40 variantes liées lexicalement, 1 052 statements TAA lus, 728 IDs CSV vérifiés dans le XML. |
| Lecture et rapprochement des CSV J2 par le générateur | Recouvrements exacts consignés par paire de sources et emplacement. Couverture de l’exécuteur générique interprétée séparément. |
| Lecture XML des trois SVG par le générateur, rendu via PyMuPDF et assemblage via Pillow | Les trois SVG s’ouvrent et correspondent à l’aperçu inspecté. Le SVG est la source éditable. |
| `python code/tools/validation/reference_manifest.py` | 1 531 fichiers. Zéro manquant, supplémentaire ou changé. |
| `git diff --exit-code -- code/plandora/reference/ results/step-1/ results/step-2/` et `git status --porcelain -- code/plandora/reference/ results/step-1/ results/step-2/` | Code 0 et sortie vide. |

`source-and-query-evidence.csv` est une sortie intermédiaire conservée de la première génération. Les deux CSV distincts `source-evidence.csv` et `sqlinspect-variants.csv` sont les sorties finales à utiliser.

Les exécutions de base, migrations, tests applicatifs, relances SQLInspect et imports DB-MAIN ou Lucidchart restent hors des contrôles effectués. Les tests de migration décrits dans les fiches sont des critères prévus pour un clone isolé.
