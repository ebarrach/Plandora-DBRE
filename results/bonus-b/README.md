# Bonus B — Coûts et facturation sur 33 tables

**Analyse technique réalisée sur un périmètre proposé. Validation pédagogique en attente.** Référence Plandora SVN r348, snapshot Git `20d94594f7d7942bef85c50494fb53cc38b1c457`.

Le DDL MySQL contient **83 tables distinctes**, dont les 24 historiques, les neuf ajoutées et 50 hors périmètre élargi. Le registre comprend **39 FK dans les 24**, **4 entre les deux groupes**, **3 dans les neuf nouvelles** et **26 entre les 33 et le reste**. Une table citée dans le SQL peut rester à l’extérieur du périmètre. [24 historiques](../../method/analysis/scope-tables.txt) · [+9](scope-plus9.txt) · [Union 33](scope-33.txt) · [Inventaire +9](schema-plus9.json) · [Inventaire 33](schema-33.json) · [Frontières FK](schema-fk-boundaries.csv)

## Usages vérifiés des neuf tables

Les chemins Java ci-dessous sont relatifs à `code/plandora/reference/r348/java/com/pandora/`. Les nombres de variantes attribuées par le texte peuvent se recouper entre lignes.

| Table | Variantes SQLInspect attribuées par le texte | Exemple source, opération et rôle |
|---|---:|---|
| cost | 20 | `dao/CostDAO.java:608-615`, SELECT de coût avec planning et catégorie. |
| cost_status | 7 | `dao/CostStatusDAO.java:50-56`, SELECT avec état du workflow lié. |
| cost_installment | 14 | `dao/CostDAO.java:156-162`, UPDATE du statut et de l’approbateur. |
| cost_history | 1 | `dao/CostDAO.java:414-437`, INSERT de la photographie d’échéance. |
| expense | 9 | `dao/ExpenseDAO.java:76-84`, SELECT joignant utilisateur, projet et planning. |
| invoice | 6 | `dao/InvoiceDAO.java:160-172`, SELECT de factures et jointures de contexte. |
| invoice_status | 5 | `dao/InvoiceStatusDAO.java:20-24`, SELECT de statuts. |
| invoice_item | 4 | `dao/InvoiceDAO.java:269-273`, SELECT des lignes par identifiant de facture. |
| invoice_history | 3 | `dao/InvoiceHistoryDAO.java:39-64,79-90`, INSERT et SELECT historique. |

Les contraintes et usages applicatifs sont deux observations distinctes. Par exemple, la FK de `cost_installment.cost_id` vers `cost.id` figure dans le DDL à `:1173`. La relation de l’échéance au statut est observée dans la jointure `CostDAO.java:327-332`. Le lien de `expense` avec `planning` apparaît dans `ExpenseDAO.java:76-84` sans FK équivalente déclarée pour expense. Le registre consigne aussi les jointures vers les tables extérieures aux 33, dont `additional_field`, dans les colonnes `external_tables`.

## Unités et rapprochement

| Mesure | 24 | +9 | 33 |
|---|---:|---:|---:|
| Variantes SQLInspect, attribution TAA historique | 503 | 44 | 533 |
| Paires fichier/ligne de ces variantes TAA | 215 | 43 | 245 |
| Variantes SQLInspect, table résolue dans le texte | 510 | 48 | 540 |
| Paires fichier/ligne de ces variantes textuelles | 221 | 47 | 251 |
| Constructions Java complémentaires | 239 | 49 | 270 |
| Textes de rapports ou SQL distribués | 32 | 6 | 32 |
| Colonnes avec usage statique établi dans le LSS | 168 | 65 | 233 |

Dans les variantes textuelles, **18** identifiants couvrent les deux groupes. L’union donne 510 + 48 − 18 = 540. Les unions de positions d’exécution sont calculées sur les clés fichier/ligne. L’export SQLInspect existant couvre les neuf tables, y compris selon ses annotations TAA. Il a été réutilisé avec les IDs et les métadonnées XML. La colonne TAA brute peut déclarer des colonnes supplémentaires au niveau d’un emplacement partagé. La résolution dans le texte conserve ses propres colonnes et ambiguïtés.

Le [rapprochement](reconciliation.csv) relie les appels Java à des variantes exportées au même emplacement, lorsqu’un lien lexical est disponible. La [liste consolidée](consolidated-observations.csv) conserve les observations hors identité de site et texte et rattache les constructions identiques à leur représentant SQLInspect. Sur les 33, 13 constructions Java correspondant au même site et texte exporté sont rattachées. Les 829 lignes conservées représentent donc des observations, textes et variantes. Elles ne mesurent pas la fréquence d’exécution ni le nombre de requêtes sémantiquement distinctes. La complexité réutilise la définition J2.1 (JOIN + deux fois les sous-requêtes + GROUP BY + HAVING + UNION, avec classes 0–1, 2–3, ≥4). La distribution par opération, fichier, table, dynamisme et complexité figure dans le JSON. [Statistiques](statistics.json)

## Sources SQL et usage effectif

- [SQLInspect](sqlinspect-observations.csv) conserve les requêtes exportées, le call, les annotations TAA et les colonnes que le texte permet de résoudre. [Analyse Java complémentaire](complementary-java.csv) conserve les fragments complets disponibles, les plages de construction et les candidats d’exécution JDBC par receiver dans la même méthode. Les conditions et concaténations dépendant du runtime restent partielles.
- [Revue manuelle](manual-locations.csv) préserve les 61 coordonnées J2. Au point M30, `InvoiceIncomeHighchartGadget.java:120-130` construit un SELECT et le délègue. `CostCsvExportBUS.java:128-135` effectue un parcours similaire. L’exécuteur commun `DbQueryDAO.java:165-176` peut recevoir différents SQL. Un site de préparation, un appel JDBC et une construction ne sont pas trois accès indépendants.
- [Rapports et SQL distribué](report-sql.csv) comprend Expense Report et Accountability Report, dont les textes stockés à `mysql.sql:1338-1339` recoupent les ressources de rapport. Le SQL exécuté est configurable, comme l’illustre `ReportBUS.java:271`. Une ressource JRXML et une entrée de table de rapport ne prouvent pas deux exécutions. Les paramètres de rapport et les références à des tables des deux périmètres sont conservés dans le texte original. Les Jasper compilés sans source et les appels à cible inconnue sont recensés dans les limites.
- [Candidats textuels non reliés](unlinked-literal-candidates.csv) et [incertitudes d’accès](unresolved.csv) conservent les fragments SQL non appariés, les sites manuels sans reconstruction et les ressources opaques. Un exemple de faux positif lexical est le code de message `error.expense.insert` (`ExpenseAction.java:185`). Ils ne contribuent pas au LSS établi.

## Sous-schéma logique utilisé

Le [LSS 33](lss-33.csv) conserve les **240 colonnes de départ** et leur ancrage LS. Dans la méthode statique, **233 colonnes dans 33 tables** ont une preuve qualifiée. Une colonne reste candidate et six ont un usage applicatif non établi, toutes dans les 24 historiques. Un marqueur d’usage est obtenu par une variante SQLInspect avec liaison lexicale de la colonne, une construction avec lien d’exécution identifié, ou un sous-rapport référencé dans la revue J2. La liaison lexicale utilise les alias et l’unicité de la colonne dans le contexte analysé. Les alias ambigus, les opérations étoilées, les expressions de configuration et les variantes tronquées demandent davantage de preuves. Les résultats disponibles justifient un LSS statique, avec une borne de couverture pour le déploiement.

[Schéma éditable SVG](lss-33.svg) · [Rendu PNG](lss-33.png) · [Couverture par table](table-evidence.csv) · [Graphique](extension-coverage.svg)
