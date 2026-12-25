-- Analyses des ventes et de la rentabilité (SQLite 3.25 ou plus récent, pour les fonctions de fenêtre)
-- Chaque requête commence par une ligne « -- Q » : python/02_base_sql.py s'en sert pour les exécuter.

-- Q1. Quel canal rapporte réellement de l'argent ?
SELECT canal,
       COUNT(DISTINCT num_commande)                                          AS commandes,
       ROUND(SUM(chiffre_affaires))                                          AS ca,
       ROUND(SUM(marge))                                                     AS marge,
       ROUND(100.0 * SUM(marge) / SUM(chiffre_affaires), 1)                  AS taux_marge_pct,
       ROUND(100.0 * SUM(chiffre_affaires) / SUM(SUM(chiffre_affaires)) OVER (), 1) AS part_ca_pct,
       ROUND(100.0 * SUM(marge) / SUM(SUM(marge)) OVER (), 1)                AS part_marge_pct
FROM fait_ventes
GROUP BY canal;

-- Q2. Comment évoluent les ventes, à périmètre comparable (janvier à novembre) ?
WITH annuel AS (
    SELECT v.canal, d.annee, SUM(v.chiffre_affaires) AS ca, SUM(v.marge) AS marge
    FROM fait_ventes v JOIN dim_date d ON d.date = v.date_commande
    WHERE d.annee BETWEEN 2011 AND 2013 AND d.num_mois <= 11
    GROUP BY v.canal, d.annee)
SELECT canal, annee, ROUND(ca) AS ca,
       ROUND(100.0 * (ca / LAG(ca) OVER (PARTITION BY canal ORDER BY annee) - 1), 1) AS croissance_ca_pct,
       ROUND(marge) AS marge, ROUND(100.0 * marge / ca, 1) AS taux_marge_pct
FROM annuel ORDER BY canal, annee;

-- Q3. Quelles sous-catégories font le chiffre d'affaires (cumul de type Pareto) ?
WITH sc AS (
    SELECT p.categorie, p.sous_categorie, SUM(v.chiffre_affaires) AS ca, SUM(v.marge) AS marge
    FROM fait_ventes v JOIN dim_produit p USING (id_produit)
    GROUP BY p.categorie, p.sous_categorie)
SELECT categorie, sous_categorie, ROUND(ca) AS ca, ROUND(marge) AS marge,
       ROUND(100.0 * marge / ca, 1) AS taux_marge_pct,
       ROUND(100.0 * SUM(ca) OVER (ORDER BY ca DESC) / SUM(ca) OVER (), 1) AS cumul_ca_pct
FROM sc ORDER BY ca DESC LIMIT 10;

-- Q4. Chez les revendeurs, d'où viennent les pertes ?
SELECT CASE WHEN v.id_promotion <> 1 THEN 'Avec promotion ou remise sur quantité'
            WHEN p.prix_revendeur < p.cout_standard THEN 'Sans promotion, tarif inférieur au coût'
            ELSE 'Sans promotion, tarif supérieur au coût' END AS situation,
       COUNT(*) AS lignes, ROUND(SUM(v.chiffre_affaires)) AS ca, ROUND(SUM(v.marge)) AS marge,
       ROUND(100.0 * SUM(v.marge) / SUM(v.chiffre_affaires), 1) AS taux_marge_pct
FROM fait_ventes v JOIN dim_produit p USING (id_produit)
WHERE v.canal = 'Revendeurs'
GROUP BY situation ORDER BY marge;

-- Q5. Les remises réelles correspondent-elles aux taux affichés ?
SELECT pr.promotion, ROUND(100 * pr.taux_affiche) AS taux_affiche_pct,
       ROUND(100.0 * (1 - SUM(v.chiffre_affaires) / SUM(v.quantite * p.prix_revendeur)), 1) AS remise_reelle_pct,
       ROUND(SUM(v.chiffre_affaires)) AS ca, ROUND(SUM(v.marge)) AS marge,
       ROUND(SUM(v.quantite * p.prix_revendeur * (1 - pr.taux_affiche)) - SUM(v.chiffre_affaires)) AS manque_a_gagner
FROM fait_ventes v JOIN dim_promotion pr USING (id_promotion) JOIN dim_produit p USING (id_produit)
WHERE v.canal = 'Revendeurs' AND pr.id_promotion <> 1
GROUP BY pr.id_promotion ORDER BY manque_a_gagner DESC;

-- Q6. Quels modèles perdent le plus d'argent chez les revendeurs ?
SELECT p.modele, ROUND(SUM(v.chiffre_affaires)) AS ca, ROUND(SUM(v.marge)) AS marge,
       ROUND(100.0 * SUM(v.marge) / SUM(v.chiffre_affaires), 1) AS taux_marge_pct,
       RANK() OVER (ORDER BY SUM(v.marge)) AS rang_perte
FROM fait_ventes v JOIN dim_produit p USING (id_produit)
WHERE v.canal = 'Revendeurs'
GROUP BY p.modele HAVING SUM(v.marge) < 0
ORDER BY rang_perte LIMIT 10;

-- Q7. Le chiffre d'affaires revendeurs est-il concentré, et sur des clients rentables ?
WITH rev AS (
    SELECT id_revendeur, SUM(chiffre_affaires) AS ca, SUM(marge) AS marge
    FROM fait_ventes WHERE canal = 'Revendeurs' GROUP BY id_revendeur),
q AS (SELECT *, NTILE(4) OVER (ORDER BY ca DESC) AS quartile FROM rev)
SELECT quartile, COUNT(*) AS revendeurs, ROUND(SUM(ca)) AS ca,
       ROUND(100.0 * SUM(ca) / SUM(SUM(ca)) OVER (), 1) AS part_ca_pct, ROUND(SUM(marge)) AS marge,
       SUM(marge < 0) AS revendeurs_en_perte
FROM q GROUP BY quartile ORDER BY quartile;

-- Q8. Quelle part du chiffre d'affaires en ligne vient de clients qui rachètent ?
WITH cl AS (
    SELECT id_client, COUNT(DISTINCT num_commande) AS nb, SUM(chiffre_affaires) AS ca
    FROM fait_ventes WHERE canal = 'En ligne' GROUP BY id_client)
SELECT CASE WHEN nb = 1 THEN '1 commande' WHEN nb = 2 THEN '2 commandes' ELSE '3 commandes ou plus' END AS profil,
       COUNT(*) AS clients, ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS part_clients_pct,
       ROUND(100.0 * SUM(ca) / SUM(SUM(ca)) OVER (), 1) AS part_ca_pct, ROUND(SUM(ca) / COUNT(*)) AS ca_par_client
FROM cl GROUP BY profil ORDER BY profil;
