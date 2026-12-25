# Résultats des requêtes SQL

Fichier généré par `python/02_base_sql.py`. Montants en dollars.

## Q1. Quel canal rapporte réellement de l'argent ?

| canal | commandes | ca | marge | taux_marge_pct | part_ca_pct | part_marge_pct |
|---|---|---|---|---|---|---|
| En ligne | 27659 | 29 358 677 | 12 080 884 | 41.1 | 26.7 | 96.3 |
| Revendeurs | 3796 | 80 450 597 | 470 483 | 0.6 | 73.3 | 3.7 |

## Q2. Comment évoluent les ventes, à périmètre comparable (janvier à novembre) ?

| canal | annee | ca | croissance_ca_pct | marge | taux_marge_pct |
|---|---|---|---|---|---|
| En ligne | 2011 | 6 406 094 |  | 2 573 746 | 40.2 |
| En ligne | 2012 | 5 217 983 | -18.5 | 2 164 790 | 41.5 |
| En ligne | 2013 | 14 477 190 | 177.4 | 5 989 172 | 41.4 |
| Revendeurs | 2011 | 15 799 113 |  | -26 268 | -0.2 |
| Revendeurs | 2012 | 25 527 981 | 61.6 | 1 097 756 | 4.3 |
| Revendeurs | 2013 | 33 574 834 | 31.5 | -491 870 | -1.5 |

## Q3. Quelles sous-catégories font le chiffre d'affaires (cumul de type Pareto) ?

| categorie | sous_categorie | ca | marge | taux_marge_pct | cumul_ca_pct |
|---|---|---|---|---|---|
| Vélos | Vélo de route | 43 878 791 | 4 364 903 | 9.9 | 40 |
| Vélos | VTT | 36 445 444 | 5 932 916 | 16.3 | 73.1 |
| Vélos | Vélo de randonnée | 14 296 291 | 217 278 | 1.5 | 86.2 |
| Composants | Cadre de VTT | 4 713 672 | 487 845 | 10.3 | 90.5 |
| Composants | Cadre de vélo de route | 3 849 853 | 138 871 | 3.6 | 94 |
| Composants | Cadre de vélo de randonnée | 1 642 328 | -5 573 | -0.3 | 95.5 |
| Vêtements | Maillot | 752 259 | -92 921 | -12.4 | 96.1 |
| Composants | Roue | 679 070 | 175 340 | 25.8 | 96.8 |
| Accessoires | Casque | 484 049 | 226 407 | 46.8 | 97.2 |
| Vêtements | Cuissards | 413 523 | 155 946 | 37.7 | 97.6 |

## Q4. Chez les revendeurs, d'où viennent les pertes ?

| situation | lignes | ca | marge | taux_marge_pct |
|---|---|---|---|---|
| Avec promotion ou remise sur quantité | 3282 | 5 422 689 | -1 825 513 | -33.7 |
| Sans promotion, tarif inférieur au coût | 20022 | 36 155 791 | -1 321 099 | -3.7 |
| Sans promotion, tarif supérieur au coût | 37551 | 38 872 117 | 3 617 095 | 9.3 |

## Q5. Les remises réelles correspondent-elles aux taux affichés ?

| promotion | taux_affiche_pct | remise_reelle_pct | ca | marge | manque_a_gagner |
|---|---|---|---|---|---|
| Liquidation VTT 100 | 35 | 72.9 | 250 928 | -617 514 | 351 299 |
| Promotion “Touring-1000” | 20 | 46.7 | 581 332 | -547 905 | 290 666 |
| Promotion “Touring-3000” | 15 | 36.2 | 443 244 | -277 071 | 147 748 |
| Remise sur quantité (de 11 à 14) | 2 | 5.3 | 2 891 222 | -63 648 | 99 697 |
| Remise sur quantité (de 15 à 24) | 5 | 12.9 | 1 037 643 | -109 261 | 94 331 |
| Liquidation VTT 500 argent | 40 | 80 | 25 899 | -91 840 | 51 798 |
| Déstockage Vélo de route 650 | 30 | 65 | 49 986 | -97 973 | 49 986 |
| Remise sur quantité (de 25 à 40) | 10 | 25 | 124 149 | -21 099 | 24 830 |
| Remise sur les casques sport - 2003 | 15 | 36.2 | 9 101 | 202 | 3 034 |
| Remise sur les casques sport - 2002 | 10 | 25 | 7 449 | 621 | 1 490 |
| Remise sur quantité (de 41 à 60) | 15 | 36.2 | 1 737 | -26 | 579 |

## Q6. Quels modèles perdent le plus d'argent chez les revendeurs ?

| modele | ca | marge | taux_marge_pct | rang_perte |
|---|---|---|---|---|
| Touring-1000 | 6 723 794 | -829 643 | -12.3 | 1 |
| Touring-3000 | 2 046 508 | -338 700 | -16.6 | 2 |
| Road-250 | 9 377 458 | -336 959 | -3.6 | 3 |
| Road-650 | 7 442 142 | -303 595 | -4.1 | 4 |
| Road-350-W | 3 665 932 | -285 229 | -7.8 | 5 |
| Road-550-W | 3 668 384 | -132 890 | -3.6 | 6 |
| Mountain-100 | 8 568 958 | -107 175 | -1.3 | 7 |
| Short-Sleeve Classic Jersey | 235 030 | -75 847 | -32.3 | 8 |
| Touring-2000 | 1 681 188 | -69 252 | -4.1 | 9 |
| Road-750 | 966 080 | -64 526 | -6.7 | 10 |

## Q7. Le chiffre d'affaires revendeurs est-il concentré, et sur des clients rentables ?

| quartile | revendeurs | ca | part_ca_pct | marge | revendeurs_en_perte |
|---|---|---|---|---|---|
| 1 | 159 | 60 140 118 | 74.8 | 472 264 | 99 |
| 2 | 159 | 16 640 535 | 20.7 | -4 199 | 91 |
| 3 | 159 | 3 222 757 | 4 | -3 381 | 86 |
| 4 | 158 | 447 188 | 0.6 | 5 799 | 59 |

## Q8. Quelle part du chiffre d'affaires en ligne vient de clients qui rachètent ?

| profil | clients | part_clients_pct | part_ca_pct | ca_par_client |
|---|---|---|---|---|
| 1 commande | 11619 | 62.9 | 23 | 581 |
| 2 commandes | 5454 | 29.5 | 54.4 | 2 930 |
| 3 commandes ou plus | 1411 | 7.6 | 22.6 | 4 700 |
