# Scénario 6 : Suppression de la colonne `requeriment.is_acceptance`

## Modification du schéma

Dans ce scénario, nous proposons de supprimer la colonne `is_acceptance` de la table `requeriment`. Cette colonne a été identifiée comme non utilisée dans l'analyse des accès aux données réalisée précédemment.

## Conséquences sur les requêtes SQL

Aucune utilisation directe de cette colonne n'a été identifiée dans les fichiers DAO étudiés. Sa suppression ne devrait donc pas entraîner de modification des requêtes SQL présentes dans ces fichiers.

Cependant, une utilisation indirecte ou située dans une autre partie du code source reste possible. Il convient donc de vérifier l'ensemble de l'application avant d'effectuer cette suppression.

## Éléments Java concernés

Aucune classe ni méthode DAO utilisant directement `requeriment.is_acceptance` n'a été identifiée dans les fichiers analysés.

## Adaptations proposées

Aucune adaptation des requêtes SQL des DAO fournis ne semble nécessaire. Avant la suppression définitive, il faudra toutefois vérifier les autres classes Java, les éventuelles requêtes dynamiques et les composants qui pourraient exploiter cette colonne. Si aucune dépendance supplémentaire n'est trouvée, la colonne pourra être supprimée sans modification du code DAO étudié.

---

# Scenario 6: Removing the `requeriment.is_acceptance` column

## Schema modification

In this scenario, we propose to remove the `is_acceptance` column from the `requeriment` table. This column was identified as unused in the data access analysis carried out previously.

## Impact on SQL queries

No direct use of this column was identified in the studied DAO files. Its removal should therefore not require any modification of the SQL queries present in these files.

However, indirect use or use located in another part of the source code remains possible. The entire application must therefore be checked before performing this removal.

## Java elements concerned

No DAO class or method directly using `requeriment.is_acceptance` was identified in the analyzed files.

## Proposed adaptations

No adaptation of the SQL queries in the provided DAOs appears to be necessary. Before the definitive removal, however, the other Java classes, any dynamic queries and the components that could use this column will have to be checked. If no additional dependency is found, the column can be removed without modifying the studied DAO code.