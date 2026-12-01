# 3. Analyse des scénarios d'évolution du schéma de base de données

## 3.1. Introduction

Dans cette partie, nous étudions les conséquences de plusieurs évolutions possibles du schéma de la base de données de l'application Plandora. L'objectif est d'évaluer dans quelle mesure une modification de la structure de la base de données peut affecter le fonctionnement de l'application, notamment au niveau des requêtes SQL et du code Java chargé d'accéder aux données.

Nous avons défini dix scénarios de modification portant sur différents aspects du schéma : renommage et suppression de colonnes, renommage de tables, modification de types de données, ajout de colonnes, séparation et fusion de tables, ainsi que l'ajout de contraintes d'intégrité référentielle.

Pour chaque scénario, nous présentons :

- la modification envisagée dans le schéma ;
- les conséquences sur les requêtes SQL existantes ;
- les classes, méthodes et lignes Java susceptibles d'être concernées ;
- les adaptations nécessaires afin de préserver le bon fonctionnement de l'application.

Les analyses sont réalisées à partir du fichier `mysql.sql` et des fichiers DAO Java disponibles dans le périmètre étudié. Les impacts mentionnés concernent donc les éléments identifiés dans ces sources.

## 3.2. Tableau récapitulatif des scénarios

| N° | Modification envisagée | Type d'évolution | Principal impact |
|----|------------------------|------------------|------------------|
| 1 | `planning.description` → `details` | Renommage de colonne | Requêtes de lecture et mappings |
| 2 | `project.name` → `title` | Renommage de colonne | Requêtes et affichage des projets |
| 3 | Suppression de `requeriment.is_acceptance` | Suppression de colonne | Vérification des usages indirects |
| 4 | Suppression de `resource.cost_per_hour` | Suppression de colonne | Vérification des accès aux coûts |
| 5 | `requeriment` → `requirement` | Renommage de table | Requêtes et relations entre tables |
| 6 | `estimated_time` en `DECIMAL` | Modification de type | Conversions et calculs Java |
| 7 | Séparation de `tool_user` | Scission de table | Jointures et migration des données |
| 8 | Fusion des tables d'allocation | Fusion de tables | Requêtes des DAO d'allocation |
| 9 | Ajout de `task.priority` | Ajout de colonne | Lecture et mise à jour des tâches |
| 10 | Clé étrangère sur `plan_related_id` | Ajout de contrainte | Intégrité référentielle |

## 3.3. Conclusion

L'étude des dix scénarios montre que les évolutions du schéma de la base de données peuvent avoir des conséquences différentes sur l'application Plandora, selon la nature de la modification envisagée.

Les renommages de tables et de colonnes nécessitent principalement une adaptation des requêtes SQL et des mappings entre les résultats de la base de données et les objets Java. Les suppressions de colonnes peuvent être moins coûteuses lorsque les attributs concernés ne sont pas utilisés par les DAO analysés, mais elles nécessitent une vérification globale de l'application. Les changements de type impliquent quant à eux une attention particulière aux conversions et aux traitements des données dans le code Java.

Enfin, les modifications structurelles plus importantes, telles que la séparation ou la fusion de tables, nécessitent une adaptation coordonnée du schéma, des requêtes SQL et des DAO, ainsi qu'une migration des données existantes.

Cette analyse met en évidence l'importance de maintenir une cohérence entre la structure de la base de données et le code applicatif. Toute évolution du schéma doit être accompagnée d'une analyse d'impact et de tests afin de garantir la continuité du fonctionnement de l'application.

---

# 3. Analysis of Database Schema Evolution Scenarios

## 3.1. Introduction

In this part, we study the consequences of several possible evolutions of the database schema of the Plandora application. The objective is to assess to what extent a modification of the database structure can affect the operation of the application, particularly at the level of the SQL queries and the Java code responsible for accessing the data.

We have defined ten modification scenarios covering different aspects of the schema: renaming and deleting columns, renaming tables, changing data types, adding columns, splitting and merging tables, as well as adding referential integrity constraints.

For each scenario, we present:

- the modification envisaged in the schema;
- the consequences on the existing SQL queries;
- the Java classes, methods and lines likely to be concerned;
- the adaptations required to preserve the proper functioning of the application.

The analyses are carried out based on the `mysql.sql` file and the Java DAO files available within the studied scope. The impacts mentioned therefore concern the elements identified in these sources.

## 3.2. Summary table of scenarios

| No. | Envisaged modification | Type of evolution | Main impact |
|-----|------------------------|-------------------|-------------|
| 1 | `planning.description` → `details` | Column rename | Read queries and mappings |
| 2 | `project.name` → `title` | Column rename | Queries and project display |
| 3 | Removal of `requeriment.is_acceptance` | Column removal | Verification of indirect usages |
| 4 | Removal of `resource.cost_per_hour` | Column removal | Verification of cost accesses |
| 5 | `requeriment` → `requirement` | Table rename | Queries and relationships between tables |
| 6 | `estimated_time` as `DECIMAL` | Type change | Java conversions and calculations |
| 7 | Splitting `tool_user` | Table split | Joins and data migration |
| 8 | Merging allocation tables | Table merge | Allocation DAO queries |
| 9 | Adding `task.priority` | Column addition | Task reading and updating |
| 10 | Foreign key on `plan_related_id` | Constraint addition | Referential integrity |

## 3.3. Conclusion

The study of the ten scenarios shows that database schema evolutions can have different consequences on the Plandora application, depending on the nature of the envisaged modification.

Table and column renames mainly require adapting the SQL queries and the mappings between the database results and the Java objects. Column removals can be less costly when the concerned attributes are not used by the analyzed DAOs, but they require a global verification of the application. Type changes require particular attention to conversions and data processing in the Java code.

Finally, more significant structural modifications, such as splitting or merging tables, require coordinated adaptation of the schema, the SQL queries and the DAOs, as well as migration of the existing data.

This analysis highlights the importance of maintaining consistency between the database structure and the application code. Any schema evolution must be accompanied by an impact analysis and tests to guarantee the continuity of the application's operation.