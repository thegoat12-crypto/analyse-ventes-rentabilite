# Assembler le dashboard dans Power BI Desktop

Les maquettes ont été dessinées en Python à partir des mêmes données : vos chiffres doivent être identiques.

## 1. Charger les données
1. Ouvrez Power BI Desktop, puis **Accueil > Transformer les données**.
2. Créez le paramètre `DossierDonnees` (type Texte) avec le chemin du dossier `donnees`, terminé par `\`.
3. Créez les six requêtes de `requetes_power_query.m`, en respectant leurs noms, puis **Fermer et appliquer**.

## 2. Relier les tables
Dans la vue Modèle, créez ces relations (un à plusieurs, filtre à sens unique vers `fait_ventes`) :

| Dimension | Colonne dans `fait_ventes` |
|---|---|
| `dim_date[date]` | `date_commande` |
| `dim_produit[id_produit]` | `id_produit` |
| `dim_territoire[id_territoire]` | `id_territoire` |
| `dim_promotion[id_promotion]` | `id_promotion` |
| `dim_revendeur[id_revendeur]` | `id_revendeur` |

Marquez `dim_date` comme table de dates (colonne `date`). Triez la colonne `mois` par `num_mois`.

## 3. Ajouter les calculs et le thème
- Créez les mesures de `mesures.dax`, puis la colonne calculée `Situation`, dans `fait_ventes`.
- Mettez au format pourcentage : taux de marge, parts, croissance, remise réelle et taux affiché.
- **Affichage > Thèmes > Rechercher des thèmes** : choisissez `theme.json`.

## 4. Page 1 : vue d'ensemble (`maquette_page1.png`)
- Quatre cartes : `CA`, `Marge totale`, `Taux de marge`, `Commandes`.
- Courbe : `dim_date[annee_mois]`, `CA`, légende `canal`.
- Barres empilées à 100 % : une pour `CA`, une pour `Marge totale`, légende `canal`.
- Barres : `dim_produit[categorie]` et `Taux de marge revendeurs`.
- Segments : `annee`, `pays`, `categorie`.

## 5. Page 2 : revendeurs (`maquette_page2.png`)
- Filtre de page : `canal` = Revendeurs.
- Cartes : `CA revendeurs`, `Marge revendeurs`, `Taux de marge revendeurs`, `Ecart de remise`.
- Barres groupées : `dim_promotion[promotion]`, avec `Taux affiche` et `Remise reelle`. Excluez « Aucune remise ».
- Barres : `Situation` et `Marge totale`.
- Barres : `modele` et `Marge totale`, avec un filtre N premiers sur les 6 valeurs les plus basses.

## 6. Vérifier
Sans filtre, vous devez lire : CA 109 809 274, marge 12 551 366, taux 11,4 %, 31 455 commandes, écart de remise 1 115 458.

À savoir : `Croissance CA` de 2013 compare une année revendeurs arrêtée en novembre à une année 2012 complète. Filtrez de janvier à novembre pour comparer.
