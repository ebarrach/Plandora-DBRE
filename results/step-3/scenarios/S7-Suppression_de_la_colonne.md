# Scénario 7 : Suppression de la colonne `resource.cost_per_hour`

## Modification du schéma

Nous envisageons de supprimer la colonne `cost_per_hour` de la table `resource`, car elle a été identifiée comme non utilisée dans l'analyse des accès aux données.

## Conséquences sur les requêtes SQL

Aucune utilisation directe de `resource.cost_per_hour` n'a été détectée dans les DAO fournis. Sa suppression ne devrait donc pas affecter les requêtes SQL identifiées dans ces fichiers.

Il est néanmoins important de distinguer cette colonne de `resource_capacity.cost_per_hour`, qui appartient à une autre table et qui est utilisée par l'application.

## Éléments Java concernés

- **`ResourceCapacityDAO.java`** : opérations de lecture des capacités, notamment lignes 103, 152 et 211.
- **`ResourceCapacityDAO.java`** : opérations d'insertion et de mise à jour, notamment autour des lignes 230–236 et 263.

Ces accès concernent `resource_capacity.cost_per_hour` et non la colonne proposée à la suppression.

## Adaptations proposées

Aucune adaptation des requêtes identifiées n'est nécessaire si seule la colonne `resource.cost_per_hour` est supprimée. Il faudra cependant conserver les références à `resource_capacity.cost_per_hour` afin de ne pas perturber la gestion des coûts liés aux capacités des ressources.

---

# Scenario 7: Removing the `resource.cost_per_hour` column

## Schema modification

We are considering removing the `cost_per_hour` column from the `resource` table, as it was identified as unused in the data access analysis.

## Impact on SQL queries

No direct use of `resource.cost_per_hour` was detected in the provided DAOs. Its removal should therefore not affect the SQL queries identified in these files.

It is nevertheless important to distinguish this column from `resource_capacity.cost_per_hour`, which belongs to another table and is used by the application.

## Java elements concerned

- **`ResourceCapacityDAO.java`**: capacity read operations, notably lines 103, 152 and 211.
- **`ResourceCapacityDAO.java`**: insert and update operations, notably around lines 230–236 and 263.

These accesses concern `resource_capacity.cost_per_hour` and not the column proposed for removal.

## Proposed adaptations

No adaptation of the identified queries is necessary if only the `resource.cost_per_hour` column is removed. However, the references to `resource_capacity.cost_per_hour` must be kept so as not to disrupt the management of costs related to resource capacities.