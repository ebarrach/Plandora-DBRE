# Scénario 13 : Ajout d'une clé étrangère sur `plan_relation.plan_related_id`

## Modification du schéma

Nous envisageons d'ajouter une contrainte de clé étrangère reliant la colonne `plan_related_id` de la table `plan_relation` à la colonne `id` de la table `planning`. L'objectif serait de renforcer l'intégrité référentielle entre les relations et les plannings.

## Conséquences sur les requêtes SQL

L'ajout de cette contrainte pourrait affecter les opérations d'insertion et de suppression dans `plan_relation`. Une insertion serait refusée si l'identifiant référencé n'existe pas dans `planning`. De même, la suppression d'un planning pourrait être empêchée si des relations existantes le référencent, selon la règle de suppression définie.

## Éléments Java concernés

- **`PlanningRelationDAO.java`** : opérations de lecture et d'insertion des relations, notamment autour des lignes 41–44, 61–64 et 164–165.
- **`PlanningRelationDAO.java`** : opération de suppression, autour de la ligne 188.
- **`TaskDAO.java`** : suppression de relations, autour de la ligne 825.
- **`RequirementDAO.java`** : suppression de relations, autour de la ligne 983.

## Adaptations proposées

Avant d'ajouter cette contrainte, il est nécessaire de vérifier la signification des colonnes `plan_type` et `plan_related_type`. Leur présence suggère que `plan_related_id` pourrait référencer plusieurs types d'entités et pas uniquement la table `planning`. Si cette hypothèse est confirmée, une clé étrangère directe vers `planning` ne serait pas adaptée.

Dans ce cas, il serait préférable de conserver le mécanisme de relation existant et de renforcer les contrôles d'intégrité dans le code Java. Si, au contraire, tous les identifiants référencés correspondent bien à des plannings, la clé étrangère pourra être ajoutée après vérification des données existantes et adaptation des règles de suppression.

---

# Scenario 13: Adding a foreign key on `plan_relation.plan_related_id`

## Schema modification

We are considering adding a foreign key constraint linking the `plan_related_id` column of the `plan_relation` table to the `id` column of the `planning` table. The goal would be to strengthen the referential integrity between the relations and the plannings.

## Impact on SQL queries

Adding this constraint could affect the insert and delete operations in `plan_relation`. An insert would be rejected if the referenced identifier does not exist in `planning`. Likewise, deleting a planning could be prevented if existing relations reference it, depending on the defined delete rule.

## Java elements concerned

- **`PlanningRelationDAO.java`**: read and insert operations on relations, notably around lines 41–44, 61–64 and 164–165.
- **`PlanningRelationDAO.java`**: delete operation, around line 188.
- **`TaskDAO.java`**: relation deletion, around line 825.
- **`RequirementDAO.java`**: relation deletion, around line 983.

## Proposed adaptations

Before adding this constraint, it is necessary to check the meaning of the `plan_type` and `plan_related_type` columns. Their presence suggests that `plan_related_id` could reference several types of entities and not only the `planning` table. If this hypothesis is confirmed, a direct foreign key to `planning` would not be appropriate.

In that case, it would be preferable to keep the existing relation mechanism and to strengthen the integrity checks in the Java code. If, on the contrary, all the referenced identifiers do indeed correspond to plannings, the foreign key can be added after checking the existing data and adapting the delete rules.