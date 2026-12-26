# Plandora-DBRE · Index technique

Branche `feature/finalize-dbre`, créée depuis `develop` à `20d94594f7d7942bef85c50494fb53cc38b1c457`. L’arbre initial était propre. La référence obligatoire est SVN r348. Les fichiers suivis préexistants, y compris les résultats des collègues et les exports SQLInspect, ont les mêmes octets Git au contrôle final. Les compléments de mission sont ajoutés dans les emplacements ci-dessous. Le dossier [état chiffré](technical-counts.json) centralise les comptages reproductibles.

| Exigence | Existant et preuve | Lacune initiale | Action et contrôle | État technique |
|---|---|---|---|---|
| J1 · application et PS/LS/CS | [J1](step-1/J1-report.md), inventaire, mapping, trois pages draw.io | Taille et évaluation documentée de redécouverte | 1 348 assertions J1 rejouées, comptage des sources et comparaison des clés ordonnées avec le DDL | [Contrôlé](step-1/completion/README.md) |
| J1 · découverte FK | [FK J1](step-1/foreign-keys/foreign_keys.csv), [I1/I2](step-1/foreign-keys/inferred_links.csv), [H1–H3](step-1/logical-schema/hypotheses.csv) | Mesures sans fuite de vérité | Prédiction par égalités et PK, évaluation ultérieure du DDL, 24 TP, 16 FP, 15 FN | [Précision et rappel](step-1/completion/fk-rediscovery-metrics.json) |
| J2 · provenance et LSS 24 | [SQLInspect](step-2/statistics/J2_1_SQLInspect_report.md), [analyse complémentaire](step-2/complementary/J2_2_AI_approach_report_EN.md), [revue manuelle](step-2/complementary/manual/J2_2_manual_report.md), [LSS historique](step-2/statistics/J2_3_report.md) | Attribution de variantes, recouvrements et SQL dynamique | 503/215 avec TAA, 510/221 par texte, rapprochements ancrés et comparaison du LSS | [Consolidé, couverture runtime ouverte](step-2/completion/README.md) |
| J3 · dix évolutions distinctes | [Synthèse de trois](step-3/J3-report.md), [synthèse de dix](step-3/Step3_rapport.md), S1–S13 | Un doublon et une matrice initiale sur seulement trois scénarios | Dix retenus, S13 rattaché à S3, S6/S7 en réserve, contrôle de 1 253 lignes et des ancres Java | [Registre et matrice](step-3/completion/README.md) |
| J4 · qualités, défauts et recommandations | [Schéma](step-4/schema-quality/J4_1_schema_quality.md), [code](step-4/code-quality/J4_2_code_quality_report.md), [priorités](step-4/recommendations/J4_3_recommendations.md) | Portée des comptages, transaction et conclusions trop générales | Relecture des flux, conditions et dénominateurs. Comptage par fichier et analyse conditionnelle de l’ordre des suppressions | [Vérifié statiquement](step-4/technical-review.md) |
| Bonus A · ≥3 versions | [Provenance r348](../legal/PROVENANCE.md) | Sources anciennes et récentes à acquérir | Exports officiels r120/r250/r350 et référence r348, empreintes et 11 différences DDL | [Comparaison livrée sur DDL et six DAO](bonus-a/README.md) |
| Bonus B · J2 à 33 tables | Exports J2 existants du schéma global | Extension à définir, analyser et rapprocher | 83 DDL, 33 analysées, 50 dehors, neuf tables confirmées en Java et dans les exports, LSS et frontières | [Livré, validation pédagogique en attente](bonus-b/README.md) |

## Reproduction et exécutions observées

Outils utilisés : Git 2.45.1.windows.1, SVN 1.14.5, Python 3.12.10, PyMuPDF 1.26.4 et Pillow 13.0.0 pour l’environnement de rendu. Le rendu de cette mission a utilisé PyMuPDF. SQLInspect 0.4.2 est la version rapportée par J2. Les exports de cette version ont été lus et rapprochés.

| Commande ou opération exécutée | Résultat observé |
|---|---|
| `git status --short --branch`, `git branch -vv`, `git rev-parse HEAD develop`, `git switch -c feature/finalize-dbre` | Départ propre depuis develop et création de la branche. HEAD final identique. |
| `svn ls -r <révision>`, `svn log -q -r <révision>` et `svn log --xml -r <révision>` sur le dépôt SVN officiel | DDL et Java disponibles dans les instantanés sélectionnés. Les entrées du journal donnent la révision et la date. |
| `svn export --quiet -r <révision> https://svn.code.sf.net/p/plandora/code/<chemin>@<révision> code/experiments/bonus-a/r<révision>/<chemin>` | 24 exports réussis, huit chemins pour chacune de r120, r250 et r350. Le script d’acquisition fourni reprend cette boucle. |
| `& code/tools/extraction/acquire_history.ps1 -Destination code/experiments/bonus-a` | Reprise réussie. Les acquisitions existantes ont été détectées et les entrées de journal ont été relues. |
| `python -B code/tools/extraction/mission.py --root . --output results` | Premier essai arrêté sur la sérialisation d’un chemin Windows. Converti en chemin POSIX pour les données. Générations suivantes réussies. |
| `python -B code/tools/impact/mission_j3.py --root . --results results` | 13 IDs historiques, dix scénarios retenus, 1 253 preuves structurées. |
| `python -B code/tools/validation/j1_validate.py` | 1 348 assertions réussies. Le fichier de contrôle historique réécrit est identique à sa version Git. |
| `python -B code/tools/validation/reference_manifest.py` | 1 531 fichiers. Zéro manquant, supplémentaire ou changé. |
| `python -B code/tools/validation/mission_validate.py --root . --results results --render` | 908 IDs d’observation, 240 colonnes LS/LSS, 1 253 extraits J3, dix scénarios, quatre manifestes. CSV, JSON, XML, liens de preuves et empreintes validés. Trois SVG rendus et inspectés. |
| `Get-FileHash` avant/après les deux générateurs | Empreintes identiques pour les compteurs, la matrice J3, les deltas A, les observations consolidées et le SVG LSS. |
| `python -B code/tools/extraction/mission.py --root . --output results` après correction des parenthèses de jointure, des alias de projection et du hachage LF | Code 0. Régénération des sorties d’extraction lexicale ; relecture des différences hors fins de ligne et des révisions Git. SQLInspect n’a pas été relancé : `sqlinspect-observations.csv` est une relecture lexicale de l’export existant. |
| `python -B code/tools/impact/mission_j3.py --root . --results results` (après la même correction) | 13 IDs historiques, dix scénarios retenus, 1 253 preuves structurées. Lignes de preuve en LF. |
| `python -B code/tools/validation/mission_validate.py --root . --results results` (après régénération) | Code 0 : 908 IDs d’observation, 240 colonnes LS/LSS, 1 253 extraits J3, dix scénarios, quatre manifestes. Le rendu PNG n’a pas été relancé dans cette passe. |
| `python -B code/tools/validation/j1_validate.py` et `reference_manifest.py` (après régénération) | J1 : code 0. Référence : 1 531 fichiers, zéro manquant, zéro supplémentaire, zéro modifié. |
| `git diff --exit-code`, `git diff --check`, `git status --porcelain -- code/plandora/reference/` | Code 0 et sortie vide. Les livrables et outils sont des ajouts locaux. |

Pour rejouer la partie documentaire sur le dépôt, exécuter dans l’ordre les commandes Python `mission.py`, `mission_j3.py` puis `mission_validate.py` ci-dessus. La génération prend les acquisitions SVNs déjà présentes comme entrées. Le script PowerShell d’acquisition est fourni dans `code/tools/extraction/acquire_history.ps1`. Les fichiers d’origine J2 restent des entrées en lecture.

## Décisions et contrôles ouverts

- **Bonus B.** L’équipe enseignante doit valider pédagogiquement la définition du périmètre proposé. Les neuf tables sont analysées.
- **Déploiement.** Les configurations SQL et Jasper binaires sans source demandent un inventaire autorisé des instances réelles pour établir les usages encore inconnus. Le [registre B](bonus-b/unresolved.csv) permet de cibler la vérification.
- **Évolutions.** Les fiches J3 décrivent les hypothèses, préconditions, validations et retours arrière. Sur un clone isolé, mesurer les anomalies, valider le sens des NULL et vérifier les transactions lorsque l’équipe choisit un scénario.
- **Contrôles hors session.** Les essais d’application, les requêtes sur des données vivantes, les migrations, une nouvelle extraction SQLInspect et les imports DB-MAIN/Lucidchart n’ont pas été effectués. La comparaison A du code est limitée à l’échantillon déclaré.
