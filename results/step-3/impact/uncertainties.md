# Registre des incertitudes / Uncertainty register

| ID | Portée | Inconnu et conséquence | Vérification ou décision requise |
|---|---|---|---|
| U01 | J3 | Consignes détaillées et intitulés ClickUp absents des documents locaux consultés. | Équipe ou enseignant confirme le format attendu et les titres. |
| U02 | S1–S3 | SQL configurable, SQL stocké, rapports et intégrations varient par déploiement. Les inventaires J2 donnent des chemins d’exécution, dont des cibles inconnues. | Équipe d’exploitation examine, sur une copie autorisée, la configuration, les rapports et la liste des clients externes. |
| U03 | S1 | NULL historiques, dépendances externes, chevauchement de versions, fenêtre de verrouillage inconnus. | Mesurer ces éléments sur clone et faire valider la stratégie de bascule. |
| U04 | S2 | Fréquences de NULL et valeurs hors domaine inconnues. Assimiler NULL à 0 entraîne une perte d’information. | Mesurer la distribution et obtenir une règle métier par classe de données. |
| U05 | S2 | Enforced CHECK, mode SQL et comportement des pilotes dépendent de la cible. | Tester une écriture invalide et vérifier le catalogue, les pilotes et l’éventuel dialecte HSQL. |
| U06 | S3 | Orphelins, contraintes effectives, moteur, accès concurrents et ordre de suppression réel inconnus. | Mesurer les orphelins et index, tester la suppression sous concurrence et examiner les chemins externes avant bascule. |
| U07 | S3 | Type de destination, boucles et cycles relèvent de règles métier distinctes de l’existence de la cible. | Si nécessaires, faire cadrer ces règles séparément par les responsables métier. |
| U08 | J1 hérité | H1–H3, totalité, disjonction et égalité projet affectation/tâche restent non démontrées. | Conserver ces points ouverts et exiger une preuve spécifique pour toute modification ultérieure. |
| U09 | S1–S3 | Fenêtre de restauration et données écrites pendant la transition inconnues. | Faire approuver les objectifs de reprise et réconcilier les écritures sur clone. |
