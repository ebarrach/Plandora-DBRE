# Contribuer à Plandora DBRE

Plandora DBRE est un projet universitaire réalisé à l’Université de Namur
dans le cadre du cours INFOM218.

## Proposer une modification

Pour signaler une erreur ou proposer une amélioration, ouvrez une issue
en décrivant le problème, les fichiers concernés et le résultat attendu.

Pour contribuer :

1. Créez une branche à partir de `develop`.
2. Réalisez des modifications ciblées et respectez les conventions existantes.
3. Exécutez les validations des éléments concernés.
4. Mettez à jour la documentation si nécessaire.
5. Ouvrez une pull request vers `develop`, avec une description des changements,
   des vérifications effectuées et des limites restantes.

La branche `main` ne reçoit que `develop`, par une pull request approuvée
par un autre membre de l’équipe.

## Vérifier avant de proposer

Depuis la racine du dépôt :

```sh
python -m pip install pymupdf
python -B code/tools/validation/reference_manifest.py
python -B code/tools/validation/j1_validate.py
python -B code/tools/validation/mission_validate.py --root . --results results
```

Si vous régénérez des résultats, relisez les différences et ajoutez
les commandes exécutées à [l’index technique](results/TECHNICAL-INDEX.md).

## Règles d’analyse

- Ne modifiez jamais les sources de `code/plandora/reference/`.
- Placez les essais dans `code/experiments/` et les outils dans `code/tools/`.
- Justifiez chaque constat par une révision, un chemin et des numéros de ligne.
- Distinguez les faits observés, les relations déduites et les hypothèses.
- Gardez les exports SQLInspect séparés des analyses complémentaires.
- N’indiquez une exécution, une mesure ou un test que s’il a réellement eu lieu.
- Signalez les dépendances situées hors du périmètre des 24 tables.

## Précautions

Ne publiez aucun mot de passe, jeton, donnée personnelle, volume de base
de données locale ou cache d’IDE.

## Droits et ressources externes

Toute contribution doit respecter les droits de l’UNamur et les licences
de Plandora, de ses bibliothèques et des outils utilisés.

N’ajoutez que du code et des ressources que vous êtes autorisé à fournir.
Conservez les mentions et attributions requises.
