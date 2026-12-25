-- Schéma en étoile (SQLite)
DROP TABLE IF EXISTS fait_ventes;
DROP TABLE IF EXISTS dim_produit;
DROP TABLE IF EXISTS dim_territoire;
DROP TABLE IF EXISTS dim_promotion;
DROP TABLE IF EXISTS dim_revendeur;
DROP TABLE IF EXISTS dim_client;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_produit (
    id_produit INTEGER PRIMARY KEY, ref_produit TEXT, produit TEXT, produit_en TEXT, modele TEXT,
    sous_categorie TEXT, categorie TEXT, prix_catalogue REAL, prix_revendeur REAL, cout_standard REAL);
CREATE TABLE dim_territoire (id_territoire INTEGER PRIMARY KEY, region TEXT, pays TEXT, zone TEXT);
CREATE TABLE dim_promotion (id_promotion INTEGER PRIMARY KEY, promotion TEXT, type_promotion TEXT, taux_affiche REAL);
CREATE TABLE dim_revendeur (id_revendeur INTEGER PRIMARY KEY, revendeur TEXT, type_revendeur TEXT);
CREATE TABLE dim_client (id_client INTEGER PRIMARY KEY, revenu_annuel REAL, date_premier_achat TEXT);
CREATE TABLE dim_date (date TEXT PRIMARY KEY, annee INTEGER, trimestre TEXT, num_mois INTEGER, mois TEXT, annee_mois TEXT);
CREATE TABLE fait_ventes (
    canal TEXT NOT NULL, num_commande TEXT NOT NULL, num_ligne INTEGER NOT NULL,
    date_commande TEXT NOT NULL REFERENCES dim_date(date), date_expedition TEXT,
    id_produit INTEGER NOT NULL REFERENCES dim_produit(id_produit),
    id_client INTEGER REFERENCES dim_client(id_client),
    id_revendeur INTEGER REFERENCES dim_revendeur(id_revendeur),
    id_promotion INTEGER NOT NULL REFERENCES dim_promotion(id_promotion),
    id_territoire INTEGER NOT NULL REFERENCES dim_territoire(id_territoire),
    quantite INTEGER, prix_unitaire REAL, remise REAL, cout_unitaire REAL, cout_total REAL,
    chiffre_affaires REAL, marge REAL,
    PRIMARY KEY (num_commande, num_ligne));
CREATE INDEX ix_ventes_date ON fait_ventes(date_commande);
CREATE INDEX ix_ventes_produit ON fait_ventes(id_produit);
