// 1) Accueil > Transformer les données > Gérer les paramètres > Nouveau paramètre
//    Nom : DossierDonnees   Type : Texte   Valeur : chemin du dossier « donnees », terminé par \
// 2) Pour chaque bloc : Nouvelle source > Requête vide > Éditeur avancé, coller, puis renommer la requête.
// « en-US » est indispensable : les fichiers utilisent le point décimal, même si Windows est en français.

// ===== fait_ventes =====
let
    Source = Csv.Document(File.Contents(DossierDonnees & "fait_ventes.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {
        {"canal", type text}, {"num_commande", type text}, {"num_ligne", Int64.Type},
        {"date_commande", type date}, {"date_expedition", type date},
        {"id_produit", Int64.Type}, {"id_client", Int64.Type}, {"id_revendeur", Int64.Type},
        {"id_promotion", Int64.Type}, {"id_territoire", Int64.Type}, {"quantite", Int64.Type},
        {"prix_unitaire", type number}, {"remise", type number}, {"cout_unitaire", type number},
        {"cout_total", type number}, {"chiffre_affaires", type number}, {"marge", type number}}, "en-US")
in
    Types

// ===== dim_produit =====
let
    Source = Csv.Document(File.Contents(DossierDonnees & "dim_produit.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {
        {"id_produit", Int64.Type}, {"ref_produit", type text}, {"produit", type text}, {"produit_en", type text},
        {"modele", type text}, {"sous_categorie", type text}, {"categorie", type text},
        {"prix_catalogue", type number}, {"prix_revendeur", type number}, {"cout_standard", type number}}, "en-US")
in
    Types

// ===== dim_territoire =====
let
    Source = Csv.Document(File.Contents(DossierDonnees & "dim_territoire.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {{"id_territoire", Int64.Type}, {"region", type text}, {"pays", type text}, {"zone", type text}}, "en-US")
in
    Types

// ===== dim_promotion =====
let
    Source = Csv.Document(File.Contents(DossierDonnees & "dim_promotion.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {{"id_promotion", Int64.Type}, {"promotion", type text}, {"type_promotion", type text}, {"taux_affiche", type number}}, "en-US")
in
    Types

// ===== dim_revendeur =====
let
    Source = Csv.Document(File.Contents(DossierDonnees & "dim_revendeur.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {{"id_revendeur", Int64.Type}, {"revendeur", type text}, {"type_revendeur", type text}}, "en-US")
in
    Types

// ===== dim_date =====
let
    Source = Csv.Document(File.Contents(DossierDonnees & "dim_date.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Entetes, {{"date", type date}, {"annee", Int64.Type}, {"trimestre", type text}, {"num_mois", Int64.Type}, {"mois", type text}, {"annee_mois", type text}}, "en-US")
in
    Types
