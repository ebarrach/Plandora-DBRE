# Scénario 12 : Ajout d'une colonne `priority` à la table `task`

## Modification du schéma

Dans ce scénario, nous proposons d'ajouter une colonne `priority` de type entier à la table `task`. Cette évolution permettrait d'attribuer un niveau de priorité aux tâches, afin de faciliter leur organisation et leur suivi.

## Conséquences sur les requêtes SQL

Les requêtes SQL qui récupèrent les informations des tâches devront être adaptées si l'application doit exploiter cette nouvelle colonne. Les opérations d'insertion et de mise à jour devront également prendre en compte la priorité lorsque celle-ci est renseignée par l'utilisateur.

## Éléments Java concernés

- **`TaskDAO.java`** : méthodes de lecture et de récupération des tâches, notamment autour des lignes 363–370 et 450–456.
- **`TaskDAO.java`** : méthodes de mise à jour des tâches, notamment autour des lignes 619–621.
- **`ResourceTaskDAO.java`** : requêtes qui récupèrent les tâches associées aux ressources, notamment autour des lignes 174–185.

## Adaptations proposées

Il faudra ajouter la colonne `priority` dans la base de données, avec une valeur par défaut adaptée. Les requêtes SQL devront être complétées afin de récupérer ou de modifier cette information. Les objets Java représentant les tâches devront également être enrichis avec un attribut correspondant. Si la priorité doit être modifiable dans l'application, les interfaces utilisateur devront être adaptées.

---

# Scenario 12: Adding a `priority` column to the `task` table

## Schema modification

In this scenario, we propose to add an integer `priority` column to the `task` table. This change would make it possible to assign a priority level to tasks, in order to facilitate their organization and tracking.

## Impact on SQL queries

The SQL queries that retrieve task information will have to be adapted if the application is to use this new column. The insert and update operations will also have to take the priority into account when it is provided by the user.

## Java elements concerned

- **`TaskDAO.java`**: methods for reading and retrieving tasks, notably around lines 363–370 and 450–456.
- **`TaskDAO.java`**: task update methods, notably around lines 619–621.
- **`ResourceTaskDAO.java`**: queries that retrieve the tasks associated with resources, notably around lines 174–185.

## Proposed adaptations

The `priority` column will have to be added to the database, with a suitable default value. The SQL queries will have to be completed in order to retrieve or modify this information. The Java objects representing tasks will also have to be enriched with a corresponding attribute. If the priority is to be editable in the application, the user interfaces will have to be adapted.