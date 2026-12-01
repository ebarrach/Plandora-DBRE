# Scénario 9 : Modification du type de `resource_task.estimated_time`

## Modification du schéma

Dans ce scénario, nous proposons de remplacer le type entier actuel de la colonne `estimated_time` de la table `resource_task` par un type décimal, par exemple `DECIMAL(12,2)`. Cette évolution permettrait de représenter des durées fractionnaires et d'améliorer la précision des estimations.

## Conséquences sur les requêtes SQL

Les requêtes SQL qui lisent ou mettent à jour cette colonne devront être vérifiées. Même si certaines instructions SQL restent syntaxiquement valides, le changement de type peut modifier le comportement des conversions et des calculs effectués sur cette valeur.

Le principal risque concerne les conversions vers des entiers, qui pourraient entraîner une perte de la partie décimale.

## Éléments Java concernés

- **`RequirementDAO.java`** : récupération des durées estimées, notamment lignes 163 et 219.
- **`ResourceTaskDAO.java`** : lectures et traitements des durées, notamment lignes 112–120, 174–185 et 621–633.
- **`ResourceTaskDAO.java`** : opérations de mise à jour des durées estimées.

## Adaptations proposées

Il faudra adapter les types utilisés dans le code Java afin de prendre en charge les valeurs décimales. Les conversions vers des entiers devront être remplacées par des conversions appropriées, telles que `BigDecimal`. Les paramètres JDBC devront également être adaptés, notamment en utilisant `setBigDecimal()` lorsque cela est nécessaire. Enfin, les calculs et les objets de transfert de données devront être vérifiés pour éviter toute perte de précision.

---

# Scenario 9: Changing the type of `resource_task.estimated_time`

## Schema modification

In this scenario, we propose to replace the current integer type of the `estimated_time` column in the `resource_task` table with a decimal type, for example `DECIMAL(12,2)`. This change would make it possible to represent fractional durations and improve the precision of estimates.

## Impact on SQL queries

The SQL queries that read or update this column will have to be checked. Even if some SQL statements remain syntactically valid, the type change can alter the behavior of conversions and calculations performed on this value.

The main risk concerns conversions to integers, which could result in a loss of the decimal part.

## Java elements concerned

- **`RequirementDAO.java`**: retrieval of estimated durations, notably lines 163 and 219.
- **`ResourceTaskDAO.java`**: reads and processing of durations, notably lines 112–120, 174–185 and 621–633.
- **`ResourceTaskDAO.java`**: update operations on estimated durations.

## Proposed adaptations

The types used in the Java code will have to be adapted to support decimal values. Conversions to integers will have to be replaced by appropriate conversions, such as `BigDecimal`. The JDBC parameters will also have to be adapted, notably by using `setBigDecimal()` when necessary. Finally, the calculations and the data transfer objects will have to be checked to avoid any loss of precision.