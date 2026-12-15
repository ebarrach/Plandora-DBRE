# Scénario 5 : Renommage de la colonne `project.name`

## Modification du schéma

Nous proposons de renommer la colonne `name` de la table `project` en `title`, afin de mieux représenter le fait que cette colonne contient le titre du projet.

## Conséquences sur les requêtes SQL

Les requêtes SQL qui utilisent la colonne `project.name` ne fonctionneront plus après cette modification. Les requêtes de récupération des projets, ainsi que celles qui utilisent leur nom dans des jointures ou des affichages, devront être adaptées.

## Éléments Java concernés

- **`ProjectDAO.java`** : méthode `getList`, lignes 130–135.
- **`ProjectDAO.java`** : autres opérations de lecture et de mise à jour des projets.
- **`CategoryDAO.java`** : récupération du nom du projet associé, lignes 75–80 et 102–107.
- **`TaskDAO.java`** : requêtes de lecture faisant intervenir les projets, notamment autour des lignes 286–295.

## Adaptations proposées

Les références à `project.name` devront être remplacées par `project.title` dans les requêtes SQL. Les éventuels mappings entre les colonnes SQL et les objets Java devront également être adaptés. Il faudra enfin vérifier les composants de l'interface qui affichent le nom des projets, même s'ils ne font pas partie des DAO analysés.

---

# Scenario 5: Renaming the `project.name` column

## Schema modification

We propose to rename the `name` column of the `project` table to `title`, in order to better represent the fact that this column contains the project title.

## Impact on SQL queries

SQL queries that use the `project.name` column will no longer work after this modification. The queries for retrieving projects, as well as those that use their name in joins or displays, will have to be adapted.

## Java elements concerned

- **`ProjectDAO.java`**: `getList` method, lines 130–135.
- **`ProjectDAO.java`**: other read and update operations on projects.
- **`CategoryDAO.java`**: retrieval of the associated project name, lines 75–80 and 102–107.
- **`TaskDAO.java`**: read queries involving projects, notably around lines 286–295.

## Proposed adaptations

References to `project.name` will have to be replaced by `project.title` in the SQL queries. Any mappings between SQL columns and Java objects will also have to be adapted. Finally, the UI components that display project names will have to be checked, even if they are not part of the analyzed DAOs.