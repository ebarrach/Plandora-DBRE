# Scénario 4 : Renommage de la colonne `planning.description`

## Modification du schéma

Dans ce scénario, nous envisageons de renommer la colonne `description` de la table `planning` en `details`, afin d'utiliser un nom plus explicite pour représenter le contenu descriptif d'un planning.

## Conséquences sur les requêtes SQL

Cette modification entraîne une incompatibilité avec les requêtes SQL qui utilisent actuellement la colonne `description`. Les instructions `SELECT`, `INSERT` ou `UPDATE` faisant référence à cet attribut devront être adaptées. Dans le cas contraire, MySQL renverra une erreur indiquant que la colonne n'existe pas.

## Éléments Java concernés

- **`PlanningDAO.java`** : méthode `insert` (lignes 61–63), méthode `update` (lignes 103–104).
- **`PlanningDAO.java`** : autres opérations de lecture et de manipulation des plannings.
- **`TaskDAO.java`** : requêtes de lecture associées aux tâches et aux plannings, notamment autour des lignes 363–370, 405–411, 450–456, etc.
- D'autres classes DAO sont aussi concernées mais je n'ai pas pris le tout, exemple : `ProjectDAO.java`, `PlanningRelationDAO.java`, etc.

## Adaptations proposées

Il faudra remplacer les références à `description` par `details` dans les requêtes SQL concernées. Les éventuels appels à `ResultSet.getString("description")` devront également être modifiés. Enfin, les objets Java qui représentent un planning devront être vérifiés afin de garantir la cohérence entre le nouveau nom de colonne et les attributs utilisés dans l'application.

---

# Scenario 4: Renaming the `planning.description` column

## Schema modification

In this scenario, we plan to rename the `description` column of the `planning` table to `details`, in order to use a more explicit name to represent the descriptive content of a planning.

## Impact on SQL queries

This modification causes an incompatibility with SQL queries that currently use the `description` column. The `SELECT`, `INSERT` or `UPDATE` statements referring to this attribute will have to be adapted. Otherwise, MySQL will return an error indicating that the column does not exist.

## Java elements concerned

- **`PlanningDAO.java`**: `insert` method (lines 61–63), `update` method (lines 103–104).
- **`PlanningDAO.java`**: other read and manipulation operations on plannings.
- **`TaskDAO.java`**: read queries associated with tasks and plannings, notably around lines 363–370, 405–411, 450–456, etc.
- Other DAO classes are also concerned but I did not take all of them, for example: `ProjectDAO.java`, `PlanningRelationDAO.java`, etc.

## Proposed adaptations

References to `description` will have to be replaced by `details` in the concerned SQL queries. Any calls to `ResultSet.getString("description")` will also have to be modified. Finally, the Java objects representing a planning will have to be checked to ensure consistency between the new column name and the attributes used in the application.