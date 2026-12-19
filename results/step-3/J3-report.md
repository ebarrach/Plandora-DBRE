# J3 — Scénarios d’évolution et analyse d’impact / Evolution scenarios and impact analysis

**Référence analysée** — Plandora SVN r348, Git `48b257225d05295823f219b8db778930c390d48f`, sur `feature/j3-impact-analysis`. Au départ la branche et `develop` pointaient sur ce commit et l’arbre de travail était propre. Le périmètre et les repères J1 concordent avec l’inventaire existant : 24 tables, 175 colonnes, 39 FK internes et 30 FK de frontière.

## Cadre pédagogique / Course scope

`planning/MILESTONES.md:3-7` donne les jalons généraux. `results/step-2/statistics/J2_3_report.md:49` annonce des scénarios *what-if*. Les documents locaux repérés ne précisent ni nombre, ni catégories obligatoires, ni méthode J3, ni intitulés ClickUp. Les trois catégories ci-dessous suivent la proposition de travail du mandat. Le registre indique le point à confirmer avec l’équipe.

## Synthèse / Comparison

| Proposition | Motivation et portée | Risque principal | Condition de décision |
|---|---|---|---|
| [S1 — Créateur / Creator](scenarios/S1-creator.md) — renommer `task.created_by` | Expliciter l’identifiant du créateur. Lectures, création et décisions de droits. | Rupture entre versions applicatives, SQL stocké et intégrations. | Valider le gain de clarté et inventorier les clients dépendants du nom. |
| [S2 — Prévisibilité / Predictability](scenarios/S2-predictability.md) — domaine 0/1 | Stabiliser l’indicateur de saisie et de reporting. | Perte de la distinction NULL/0 et écritures historiques incompatibles. | Approuver le sens de NULL, mesurer les valeurs et tester l’enforcement du moteur. |
| [S3 — Destination / Destination](scenarios/S3-destination.md) — ajouter la FK | Garantir l’existence de la destination d’un lien de planning. | Refus de suppressions, orphelins historiques et impact des verrous. | Mesurer les orphelins et répéter les suppressions, y compris hors périmètre. |

S1 et S2 touchent la même table et certains mêmes statements JDBC. Si les deux sont retenus, coordonner la fenêtre de mise en service et tester l’INSERT dans les deux configurations. S3 est étudié indépendamment. Les fiches décrivent les ordres de migration, contrôles et retours arrière. Chaque proposition reste soumise à une décision métier et à une répétition sur un clone isolé.

## Preuves et recouvrements / Evidence and overlap

Les rapports J1/J2, inventaire de schéma, registres FK/I/H, inventaire SQLInspect, XML de requêtes et de TAA, schéma JSON, relevés automatique et manuel et LSS servent de points de départ. Le LSS marque les trois colonnes utilisées (`results/step-2/logical-subschema/LSS_columns.csv:10,63-64`). J3 contrôle les références dans les sources, en conservant la révision SVN et le commit dans la matrice. Les fiches relient lectures et écritures aux paramètres, mappings et consommateurs. Les extraits à proximité d’un jeton demandent une lecture humaine lorsqu’un statement a été construit par fragments.

- Les 728 variantes SQLInspect du CSV se regroupent sur 433 paires fichier/ligne. Les identifiants sont présents dans le XML de requêtes. Les annotations TAA peuvent appartenir à l’emplacement partagé par plusieurs variantes. Une variante peut toucher plusieurs tables et une position d’exécution générique peut recevoir plusieurs SQL.
- Le rapprochement exact après normalisation des séparateurs retrouve 9 positions communes entre revue manuelle et candidats d’exécution, 3 entre revue manuelle et candidats de littéraux, 2 entre les deux familles de candidats. Les chevauchements de paires peuvent être triples. Les positions et catégories figurent dans les CSV correspondants.
- Les trois rapprochements exacts avec les positions SQLInspect donnent zéro pour ces inventaires complémentaires. Ce résultat porte sur la coordonnée source. Par exemple, le graphique de prévisibilité construit son SELECT à `PredictableTaskHighchartGadget.java:127-140` et appelle l’exécuteur à `:141` (manuel M19). Le JDBC générique se trouve dans `DbQueryDAO.java:165-176`. Ce parcours forme une chaîne de construction et d’exécution, et les éléments du parcours ne s’additionnent pas comme des exécutions indépendantes.
- Les 16 candidats d’exécution restent des observations issues du tri J2. Les entrées administrateur, notifications et SQL stocké dans les rapports peuvent référencer les objets J3 au déploiement. Aucun usage de ces colonnes n’est affirmé pour un SQL inconnu. Les données de configuration réellement présentes doivent faire l’objet d’une revue avant changement.

## Précautions héritées / Model constraints

Le DDL source déclare `cus_func_customer` vers `customer.id` seul (`mysql.sql:1153`), hors clé candidate déclarée. I1 est une jointure applicative et I2 une inférence de mapping. S3 **propose** une FK qui formaliserait I1. H1–H3 restent au registre J1. Le DDL ne garantit pas `resource_task.project_id = task.project_id` et ne démontre ni totalité ni disjonction des spécialisations. Ces limites s’appliquent aux interprétations J3.

## Livrables / Deliverables

- [Matrice d’impact](impact/impact-matrix.csv), [extraits source](impact/source-evidence.csv) et [variantes SQLInspect](impact/sqlinspect-variants.csv).
- [Synthèse des recouvrements](impact/j2-overlap.csv) et [emplacements communs](impact/j2-overlap-sites.csv).
- Schémas SVG éditables [S1](impact/S1-before-after.svg), [S2](impact/S2-before-after.svg), [S3](impact/S3-before-after.svg), et [aperçu PNG](impact/schema-preview.png).
- [Registre des incertitudes](impact/uncertainties.md) et [commandes et contrôles](impact/execution-record.md).

## ClickUp — textes à copier / Ready-to-copy descriptions

Les titres ci-dessous sont proposés en l’absence d’intitulés locaux confirmés.

| Sous-tâche proposée | FR | EN |
|---|---|---|
| J3.1 — Scénarios / Scenarios | Définir trois évolutions sur des objets utilisés dans r348. Documenter l’état initial, les règles, les hypothèses, l’état cible et les critères d’acceptation. | Define three changes to objects used in r348. Record baseline and proposed schemas, business rules, assumptions, and acceptance criteria. |
| J3.2 — Analyse d’impact / Impact analysis | Relier chaque scénario au DDL, aux accès SQL et aux consommateurs applicatifs. Vérifier les extraits et rapprocher les sources J2 par emplacement et rôle. | Trace each scenario to DDL, SQL accesses, and application consumers. Review source excerpts and reconcile J2 evidence by location and role. |
| J3.3 — Migration et validation / Migration and validation | Préparer les préconditions, l’ordre de migration, les critères d’arrêt, les tests et le retour arrière. Faire approuver les règles avant répétition sur clone. | Specify preconditions, migration sequence, stop criteria, tests, and rollback. Confirm business rules before rehearsing on an isolated clone. |
