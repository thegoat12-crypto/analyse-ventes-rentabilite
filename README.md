# Ventes et rentabilité : où part la marge ?

Analyse de 121 253 lignes de vente d'AdventureWorks, un fabricant de vélos fictif (base de démonstration de Microsoft), de décembre 2010 à janvier 2014.

**Outils :** Python (pandas, matplotlib), SQL (SQLite), Excel, Power BI

## Résultat principal

Les revendeurs font 73 % du chiffre d'affaires, mais seulement 4 % de la marge.

![Part de chaque canal](figures/01_parts_canal.png)

| Canal | Chiffre d'affaires | Marge | Taux de marge |
|---|---|---|---|
| En ligne | 29,4 M$ | 12,1 M$ | 41,1 % |
| Revendeurs | 80,5 M$ | 0,5 M$ | 0,6 % |

## D'où vient l'écart

**1. Une partie du tarif revendeur est inférieure au coût.** Les revendeurs paient 60 % du prix catalogue. Pour certains produits, le coût dépasse ce niveau. Ces ventes, sans aucune remise, représentent 36,2 M$ de chiffre d'affaires et 1,3 M$ de perte.

**2. Les ventes avec remise perdent 1,8 M$,** pour 5,4 M$ de chiffre d'affaires.

![Marge selon la situation](figures/03_marge_revendeurs.png)

**3. Les remises réelles dépassent les taux affichés.** Une promotion affichée à 40 % revient à 80 % sur le tarif revendeur. Le prix unitaire enregistré est déjà réduit, puis la remise est appliquée une seconde fois. L'écart atteint 1,1 M$.

![Remise affichée et remise réelle](figures/04_remises.png)

## Recommandations

1. **Vérifier le calcul des remises** dans le système de facturation : l'écart peut venir d'une erreur de paramétrage ou de la façon dont la base a été construite.
2. **Revoir le tarif des produits vendus sous leur coût,** en commençant par les gammes Touring-1000, Touring-3000 et Road-250.
3. **Fixer un prix plancher** avant toute promotion destinée aux revendeurs.

La feuille *Simulation* du classeur Excel permet de tester une hausse de tarif, une perte de volume et la correction des remises.

## Contenu

| Dossier | Contenu |
|---|---|
| `python/` | Nettoyage, chargement SQL, classeur Excel, graphiques |
| `sql/` | Schéma en étoile, 8 analyses et leurs résultats |
| `excel/` | Classeur avec formules et simulation |
| `powerbi/` | Requêtes Power Query, mesures DAX, thème, maquettes et guide |
| `donnees/` | Tables nettoyées |

## Reproduire l'analyse

```bash
pip install -r requirements.txt
python python/01_nettoyage.py    # télécharge la source, contrôle et nettoie
python python/02_base_sql.py
python python/03_excel.py
python python/04_graphiques.py
```

## Préparation des données

Les données sources sont déjà cohérentes : les six contrôles automatiques ne relèvent aucune anomalie bloquante. Le travail a surtout consisté à réunir les deux canaux dans une table, réduire trois tables de produits à une seule, traduire les libellés (53 noms de produits n'ont pas de version française et restent en anglais) et retirer les données personnelles des clients.

## Limites

- L'entreprise est fictive : les conclusions illustrent une méthode.
- La marge est le chiffre d'affaires moins le coût standard. Le transport, les taxes et les frais commerciaux ne sont pas déduits.
- Les montants sont traités comme une seule devise, le dollar. Les prix en ligne sont en effet identiques au prix catalogue, quelle que soit la devise de la commande.
- Les revendeurs n'ont aucune commande en février, avril et juin 2011, ni après novembre 2013. Les évolutions annuelles sont donc comparées de janvier à novembre.

## Source

[AdventureWorksDW](https://github.com/microsoft/sql-server-samples/tree/master/samples/databases/adventure-works), Copyright (c) Microsoft Corporation, licence MIT (texte dans `donnees/LICENCE-MICROSOFT.txt`).
