# Scénario 10 : Séparation des informations de profil de la table `tool_user`

## Modification du schéma

Nous proposons de séparer les informations personnelles des utilisateurs dans une nouvelle table appelée `user_profile`. La table `tool_user` conserverait les informations nécessaires à l'identification et à l'authentification des utilisateurs, tandis que `user_profile` contiendrait les informations complémentaires telles que le nom, l'adresse e-mail et le numéro de téléphone.

## Conséquences sur les requêtes SQL

Cette séparation modifierait la structure des requêtes qui récupèrent les informations complètes d'un utilisateur. Les requêtes qui accèdent actuellement à plusieurs attributs de `tool_user` devraient désormais effectuer une jointure entre `tool_user` et `user_profile`.

Les opérations d'insertion et de mise à jour devraient également être adaptées pour répartir les données entre les deux tables.

## Éléments Java concernés

- **`RequirementDAO.java`** : requêtes faisant intervenir les utilisateurs, notamment lignes 245–255, 322–331 et 501–508.
- **`ResourceTaskDAO.java`** : lectures des ressources et utilisateurs, notamment autour des lignes 112–120 et 174–185.
- **`TaskHistoryDAO.java`** : lectures des informations utilisateur associées à l'historique.

## Adaptations proposées

Il faudra créer la table `user_profile`, ajouter une clé étrangère vers `tool_user` et migrer les informations existantes. Les requêtes SQL devront ensuite être modifiées pour récupérer les informations réparties dans les deux tables. Les méthodes Java responsables de la lecture, de l'insertion et de la mise à jour des utilisateurs devront également être adaptées.

---

# Scenario 10: Separating profile information from the `tool_user` table

## Schema modification

We propose to separate users' personal information into a new table called `user_profile`. The `tool_user` table would keep the information needed to identify and authenticate users, while `user_profile` would contain the additional information such as the name, email address and phone number.

## Impact on SQL queries

This separation would change the structure of the queries that retrieve the complete information of a user. The queries that currently access several attributes of `tool_user` would now have to perform a join between `tool_user` and `user_profile`.

The insert and update operations would also have to be adapted to distribute the data between the two tables.

## Java elements concerned

- **`RequirementDAO.java`**: queries involving users, notably lines 245–255, 322–331 and 501–508.
- **`ResourceTaskDAO.java`**: reads of resources and users, notably around lines 112–120 and 174–185.
- **`TaskHistoryDAO.java`**: reads of user information associated with the history.

## Proposed adaptations

The `user_profile` table will have to be created, a foreign key to `tool_user` will have to be added and the existing information will have to be migrated. The SQL queries will then have to be modified to retrieve the information distributed across the two tables. The Java methods responsible for reading, inserting and updating users will also have to be adapted.