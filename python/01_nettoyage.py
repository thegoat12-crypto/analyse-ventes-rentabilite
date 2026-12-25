"""Étape 1 : télécharger AdventureWorksDW, contrôler les données et produire un schéma en étoile.

Entrée : fichiers CSV bruts sans en-têtes (Microsoft, licence MIT).
Sortie : donnees/*.csv, prêts pour SQL, Excel et Power BI.
"""
import re
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

URL = ("https://github.com/microsoft/sql-server-samples/releases/download/"
       "adventureworks/AdventureWorksDW-data-warehouse-install-script.zip")
RACINE = Path(__file__).resolve().parents[1]
SORTIE = RACINE / "donnees"
BRUT = SORTIE / "brut"


def telecharger():
    BRUT.mkdir(parents=True, exist_ok=True)
    if (BRUT / "FactInternetSales.csv").exists():
        return
    archive = BRUT / "dw.zip"
    urllib.request.urlretrieve(URL, archive)
    with zipfile.ZipFile(archive) as z:
        z.extractall(BRUT)


def charger(table, script_sql):
    """Lit un CSV brut en reprenant les noms de colonnes du CREATE TABLE d'origine."""
    bloc = re.search(rf"CREATE TABLE \[dbo\]\.\[{table}\]\s*\((.*?)\n\)", script_sql, re.S).group(1)
    colonnes = re.findall(r"^\s*\[(\w+)\]", bloc, re.M)
    return pd.read_csv(BRUT / f"{table}.csv", sep="|", header=None, names=colonnes,
                       encoding="utf-8", quoting=3, low_memory=False)


def controler(ventes, produits):
    """Arrête le traitement si une règle de cohérence n'est pas respectée."""
    regles = {
        "ligne de commande en double": ventes.duplicated(["num_commande", "num_ligne"]).sum(),
        "montant différent de quantité x prix - remise": (
            (ventes.quantite * ventes.prix_unitaire - ventes.remise - ventes.chiffre_affaires).abs() > 0.02).sum(),
        "coût différent de quantité x coût unitaire": (
            (ventes.quantite * ventes.cout_unitaire - ventes.cout_total).abs() > 0.02).sum(),
        "montant ou quantité négatif ou nul": ((ventes.chiffre_affaires <= 0) | (ventes.quantite <= 0)).sum(),
        "expédition avant la commande": (ventes.date_expedition < ventes.date_commande).sum(),
        "produit absent de la dimension": (~ventes.id_produit.isin(produits.id_produit)).sum(),
    }
    for regle, nb in regles.items():
        print(f"  {'OK ' if nb == 0 else 'KO '} {regle} : {nb}")
    if any(regles.values()):
        raise SystemExit("Contrôles qualité non respectés")


def main():
    telecharger()
    texte = (BRUT / "instawdbdw.sql").read_bytes()
    encodage = "utf-16" if texte[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8"
    script = texte.decode(encodage, errors="replace").replace("\r", "")

    # --- Produits : un seul tableau au lieu de trois, libellés français avec repli sur l'anglais
    produits = (charger("DimProduct", script)
                .merge(charger("DimProductSubcategory", script), on="ProductSubcategoryKey")
                .merge(charger("DimProductCategory", script), on="ProductCategoryKey"))
    produits = pd.DataFrame({
        "id_produit": produits.ProductKey,
        "ref_produit": produits.ProductAlternateKey,
        "produit": produits.FrenchProductName.fillna(produits.EnglishProductName).str.strip(),
        "produit_en": produits.EnglishProductName.str.strip(),
        "modele": produits.ModelName.str.strip(),
        "sous_categorie": produits.FrenchProductSubcategoryName.str.strip(),
        "categorie": produits.EnglishProductCategoryName.map({
            "Bikes": "Vélos", "Components": "Composants",
            "Clothing": "Vêtements", "Accessories": "Accessoires"}),
        "prix_catalogue": produits.ListPrice,
        "prix_revendeur": produits.DealerPrice,
        "cout_standard": produits.StandardCost,
    }).sort_values("id_produit")

    # --- Ventes : les deux canaux dans une seule table
    morceaux = []
    for table, canal in (("FactInternetSales", "En ligne"), ("FactResellerSales", "Revendeurs")):
        f = charger(table, script)
        morceaux.append(pd.DataFrame({
            "canal": canal,
            "num_commande": f.SalesOrderNumber,
            "num_ligne": f.SalesOrderLineNumber,
            "date_commande": pd.to_datetime(f.OrderDate).dt.normalize(),
            "date_expedition": pd.to_datetime(f.ShipDate).dt.normalize(),
            "id_produit": f.ProductKey,
            "id_client": f.get("CustomerKey"),
            "id_revendeur": f.get("ResellerKey"),
            "id_promotion": f.PromotionKey,
            "id_territoire": f.SalesTerritoryKey,
            "quantite": f.OrderQuantity,
            "prix_unitaire": f.UnitPrice,
            "remise": f.DiscountAmount,
            "cout_unitaire": f.ProductStandardCost,
            "cout_total": f.TotalProductCost,
            "chiffre_affaires": f.SalesAmount,
        }))
    ventes = pd.concat(morceaux, ignore_index=True)
    ventes["marge"] = (ventes.chiffre_affaires - ventes.cout_total).round(4)
    for c in ("id_client", "id_revendeur"):
        ventes[c] = ventes[c].astype("Int64")

    print("Contrôles qualité")
    controler(ventes, produits)
    produits = produits[produits.id_produit.isin(ventes.id_produit)]

    # --- Autres dimensions
    pays = {"United States": "États-Unis", "Canada": "Canada", "France": "France",
            "Germany": "Allemagne", "Australia": "Australie", "United Kingdom": "Royaume-Uni"}
    zones = {"North America": "Amérique du Nord", "Europe": "Europe", "Pacific": "Pacifique"}
    t = charger("DimSalesTerritory", script)
    t = t[t.SalesTerritoryCountry.isin(pays)]
    territoires = pd.DataFrame({"id_territoire": t.SalesTerritoryKey, "region": t.SalesTerritoryRegion,
                                "pays": t.SalesTerritoryCountry.map(pays), "zone": t.SalesTerritoryGroup.map(zones)})

    p = charger("DimPromotion", script)
    promotions = pd.DataFrame({"id_promotion": p.PromotionKey, "promotion": p.FrenchPromotionName,
                               "type_promotion": p.FrenchPromotionType, "taux_affiche": p.DiscountPct})

    r = charger("DimReseller", script)
    revendeurs = pd.DataFrame({
        "id_revendeur": r.ResellerKey, "revendeur": r.ResellerName,
        "type_revendeur": r.BusinessType.map({"Value Added Reseller": "Revendeur à valeur ajoutée",
                                              "Warehouse": "Entrepôt", "Specialty Bike Shop": "Magasin spécialisé"})})

    # Clients : ni nom, ni adresse, ni téléphone, ni e-mail, car l'analyse n'en a pas besoin
    c = charger("DimCustomer", script)
    clients = pd.DataFrame({"id_client": c.CustomerKey, "revenu_annuel": c.YearlyIncome,
                            "date_premier_achat": pd.to_datetime(c.DateFirstPurchase)})

    jours = pd.date_range(f"{ventes.date_commande.min().year}-01-01", f"{ventes.date_commande.max().year}-12-31")
    mois = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
    dates = pd.DataFrame({"date": jours, "annee": jours.year, "trimestre": "T" + jours.quarter.astype(str),
                          "num_mois": jours.month, "mois": [mois[m - 1] for m in jours.month],
                          "annee_mois": jours.strftime("%Y-%m")})

    tables = {"fait_ventes": ventes, "dim_produit": produits, "dim_territoire": territoires,
              "dim_promotion": promotions, "dim_revendeur": revendeurs, "dim_client": clients, "dim_date": dates}
    print("Fichiers produits")
    for nom, df in tables.items():
        df.to_csv(SORTIE / f"{nom}.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
        print(f"  {nom}.csv : {len(df):,} lignes".replace(",", " "))


if __name__ == "__main__":
    main()
