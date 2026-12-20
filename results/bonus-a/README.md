# Bonus A — Comparaison de révisions officielles

L’historique de [Plandora sur SourceForge](https://sourceforge.net/projects/plandora/) et le journal SVN identifient quatre états. r120 correspond à l’entrée « version 1.11.2 », r250 à un instantané intermédiaire du dépôt, r348 à la référence universitaire et r350 à une révision récente signalée par le projet. Les dates UTC exactes, chemins et SHA-256 sont au [manifeste](versions.json). Les fichiers r120, r250 et r350 ont été exportés depuis le SVN officiel vers `code/experiments/bonus-a/`. Le r348 comparé est celui du projet, dont la provenance et la normalisation Git sont documentées dans [legal/PROVENANCE.md](../../legal/PROVENANCE.md).

| SVN | Tables DDL globales | Tables des 24 présentes | Colonnes de ces tables | FK déclarées internes | Préparations lexicales dans les six fichiers DAO |
|---|---:|---:|---:|---:|---:|
| r120 | 78 | 23 | 162 | 37 | 76 |
| r250 | 83 | 24 | 173 | 38 | 77 |
| r348 | 83 | 24 | 175 | 39 | 77 |
| r350 | 83 | 24 | 175 | 39 | 77 |

La comparaison fait correspondre les objets par leurs identifiants SQL. Elle détecte apparitions, suppressions et modifications d’attributs, de tuples PK/FK et d’actions explicites. Il n’y a pas de renommage établi dans les colonnes comparées. Une table absente est signalée comme telle dans l’inventaire par révision. L’application entière est couverte par le DDL, tandis que le volet Java compare le même échantillon de six fichiers (DataAccess, Task, PlanningRelation, Project, Cost et Invoice DAO). Les compteurs de préparation, liaison et exécution sont des occurrences lexicales, commentaires inclus. Les extraits construits et leurs lignes sont disponibles séparément.

- Entre r120 et r250, `resource_task_alloc_plann` apparaît dans le périmètre et reçoit sa FK composite vers `resource_task` (`code/experiments/bonus-a/r250/mysql.sql:347,1072`). La séparation planifié/réel devient explicite et impose un second chemin à maintenir.
- Entre r250 et r348, les colonnes `approver_id` et `approved` apparaissent dans `resource_task` (`code/plandora/reference/r348/mysql.sql:290-291`). La FK vers `tool_user.id` est à la ligne 1071. L’opération Java de r348 lie l’identifiant et la décision à `ResourceTaskDAO.java:1741-1745`. La comparaison Java de compteurs reste limitée aux six fichiers déclarés.
- Les snapshots r348 et r350 ne montrent aucun delta dans les objets du périmètre selon les signatures comparées. Le journal r350 décrit un changement lié à STARTTLS. Il ne justifie pas une conclusion sur la qualité des accès à la base. L’absence de FK déclarée pour la destination dans `plan_relation` persiste dans les inventaires.

[Différences CSV](differences.csv) · [Différences JSON](differences.json) · [Statistiques](statistics.csv) · [Exemples DAO](dao-examples.csv) · [Graphique SVG](schema-evolution.svg) · [Rendu PNG](schema-evolution.png)

Les commandes exécutées figurent au [relevé de mission](../TECHNICAL-INDEX.md). Le script [acquire_history.ps1](../../code/tools/extraction/acquire_history.ps1) reprend les mêmes chemins et révisions en conservant les acquisitions déjà présentes. Il n’y a pas de nouvelle compilation ni d’exécution d’une version historique. Les sources acquises sont conservées dans leur forme exportée. La licence du projet est indiquée par [SourceForge](https://sourceforge.net/projects/plandora/) et les mentions présentes dans les fichiers acquis sont conservées.
