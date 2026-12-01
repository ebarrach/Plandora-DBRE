# Scénario 8 : Renommage de la table `requeriment` en `requirement`

## Modification du schéma

Nous proposons de corriger l'orthographe du nom de la table `requeriment` en la renommant `requirement`.

## Conséquences sur les requêtes SQL

Cette modification affectera toutes les requêtes SQL qui référencent directement la table `requeriment`. Les opérations de lecture, d'insertion, de mise à jour et de suppression devront être adaptées. Les relations avec les autres tables devront également être vérifiées afin de préserver la cohérence des jointures et des clés étrangères.

## Éléments Java concernés

- **`PlanningDAO.java`** : requêtes faisant référence aux exigences, notamment autour des lignes 160 et 285.
- **`RequirementDAO.java`** : requêtes de lecture et jointures, lignes 160–172, 245–255 et 322–331.
- **`RequirementDAO.java`** : opération d'insertion, lignes 805–808.
- **`RequirementDAO.java`** : opérations de mise à jour et de suppression, notamment autour des lignes 885–887 et 992.

## Adaptations proposées

Il faudra remplacer toutes les occurrences SQL de `requeriment` par `requirement` dans les classes concernées. Les contraintes de clés étrangères et les éventuels scripts de migration devront également être mis à jour. Le nom de la classe Java `RequirementDAO` pourra être conservé, puisqu'il utilise déjà l'orthographe correcte.

---

# Scenario 8: Renaming the `requeriment` table to `requirement`

## Schema modification

We propose to correct the spelling of the `requeriment` table name by renaming it to `requirement`.

## Impact on SQL queries

This modification will affect all SQL queries that directly reference the `requeriment` table. The read, insert, update and delete operations will have to be adapted. The relationships with other tables will also have to be checked in order to preserve the consistency of joins and foreign keys.

## Java elements concerned

- **`PlanningDAO.java`**: queries referring to requirements, notably around lines 160 and 285.
- **`RequirementDAO.java`**: read queries and joins, lines 160–172, 245–255 and 322–331.
- **`RequirementDAO.java`**: insert operation, lines 805–808.
- **`RequirementDAO.java`**: update and delete operations, notably around lines 885–887 and 992.

## Proposed adaptations

All SQL occurrences of `requeriment` will have to be replaced by `requirement` in the concerned classes. The foreign key constraints and any migration scripts will also have to be updated. The Java class name `RequirementDAO` can be kept, since it already uses the correct spelling.