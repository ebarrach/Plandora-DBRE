# Scénario 11 : Fusion des tables `resource_task_alloc` et `resource_task_alloc_plann`

## Modification du schéma

Nous envisageons de fusionner les tables `resource_task_alloc` et `resource_task_alloc_plann` dans une seule table. Cette évolution permettrait de réduire la duplication structurelle entre les deux tables et de centraliser la gestion des allocations de ressources.

Afin de distinguer les allocations réelles des allocations planifiées, une nouvelle colonne `allocation_type` pourrait être ajoutée.

## Conséquences sur les requêtes SQL

Les requêtes SQL qui accèdent actuellement à l'une ou l'autre des deux tables devront être adaptées pour utiliser la nouvelle table commune. Les opérations de lecture, d'insertion, de mise à jour et de suppression devront tenir compte de la valeur de `allocation_type`.

## Éléments Java concernés

- **`ResourceTaskAllocDAO.java`** : méthodes de lecture et de manipulation des allocations, notamment autour des lignes 55–58, 87–96, 125–127 et 180–181.
- **`ResourceTaskAllocPlannedDAO.java`** : méthode `updateByTaskAlloc` (lignes 27–28), les lignes 51–54, 83–84.
- **`TaskDAO.java`** : opérations de suppression d'allocation, notamment autour de la ligne 817.

## Adaptations proposées

Il faudra créer la nouvelle structure de table, ajouter le champ discriminant `allocation_type` et migrer les données des deux anciennes tables. Les requêtes SQL devront être adaptées pour filtrer les allocations selon leur type. Les DAO concernés devront ensuite être modifiés afin de partager l'accès à la nouvelle table, tout en conservant la distinction entre les allocations planifiées et réelles.

---

# Scenario 11: Merging the `resource_task_alloc` and `resource_task_alloc_plann` tables

## Schema modification

We are considering merging the `resource_task_alloc` and `resource_task_alloc_plann` tables into a single table. This change would reduce the structural duplication between the two tables and centralize the management of resource allocations.

In order to distinguish actual allocations from planned allocations, a new `allocation_type` column could be added.

## Impact on SQL queries

The SQL queries that currently access either of the two tables will have to be adapted to use the new common table. The read, insert, update and delete operations will have to take into account the value of `allocation_type`.

## Java elements concerned

- **`ResourceTaskAllocDAO.java`**: methods for reading and manipulating allocations, notably around lines 55–58, 87–96, 125–127 and 180–181.
- **`ResourceTaskAllocPlannedDAO.java`**: `updateByTaskAlloc` method (lines 27–28), lines 51–54, 83–84.
- **`TaskDAO.java`**: allocation deletion operations, notably around line 817.

## Proposed adaptations

The new table structure will have to be created, the `allocation_type` discriminant field will have to be added and the data from the two old tables will have to be migrated. The SQL queries will have to be adapted to filter allocations according to their type. The concerned DAOs will then have to be modified in order to share access to the new table, while preserving the distinction between planned and actual allocations.