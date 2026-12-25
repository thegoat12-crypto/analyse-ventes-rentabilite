"""Étape 3 : construire le classeur Excel. Les calculs sont des formules, pas des valeurs copiées."""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L

RACINE = Path(__file__).resolve().parents[1]
D = RACINE / "donnees"
POLICE = "Arial"
BLEU, ORANGE = "257DE0", "F47230"
ENTETE = PatternFill("solid", fgColor="0F4A96")
JAUNE = PatternFill("solid", fgColor="FFFF00")
MONTANT, PCT = '#,##0;(#,##0);"-"', '0.0%;(0.0%);"-"'

v = pd.read_csv(D / "fait_ventes.csv", parse_dates=["date_commande"], low_memory=False)
v = (v.merge(pd.read_csv(D / "dim_produit.csv"), on="id_produit")
      .merge(pd.read_csv(D / "dim_territoire.csv"), on="id_territoire")
      .merge(pd.read_csv(D / "dim_promotion.csv"), on="id_promotion"))
# Écart entre la remise affichée et la remise réelle (voir la requête Q5)
v["ecart_remise"] = (v.quantite * v.prix_revendeur * (1 - v.taux_affiche) - v.chiffre_affaires).where(v.id_promotion != 1, 0)
v["annee"], v["mois"] = v.date_commande.dt.year, v.date_commande.dt.month
base = (v.groupby(["annee", "mois", "canal", "categorie", "pays"], as_index=False)
          [["quantite", "chiffre_affaires", "cout_total", "ecart_remise"]].sum().round(2))

wb = Workbook()
lm, syn, cat, pay, men, sim, don = [wb.active] + [wb.create_sheet(n) for n in
    ("Synthèse", "Catégories", "Pays", "Mensuel", "Simulation", "Données")]
lm.title = "Lisez-moi"


def titre(ws, texte, note=None):
    ws["A1"] = texte
    ws["A1"].font = Font(name=POLICE, size=14, bold=True)
    if note:
        ws["A2"] = note
        ws["A2"].font = Font(name=POLICE, size=10, italic=True, color="666666")
    ws.sheet_view.showGridLines = False


def entetes(ws, ligne, noms):
    for j, n in enumerate(noms, 1):
        c = ws.cell(ligne, j, n)
        c.font = Font(name=POLICE, size=10, bold=True, color="FFFFFF")
        c.fill = ENTETE
        c.alignment = Alignment(horizontal="left" if j == 1 else "center", vertical="center", wrap_text=True)
    ws.row_dimensions[ligne].height = 32


def ecrire(ws, cellule, val, fmt=None, gras=False, couleur="000000"):
    c = ws[cellule]
    c.value = val
    c.font = Font(name=POLICE, size=10, bold=gras, color=couleur)
    if fmt:
        c.number_format = fmt
    return c


def finir(g):
    g.roundedCorners = False
    for o in (g.legend, g.title, g.x_axis.title, g.y_axis.title):
        if o is not None:
            o.overlay = False
    g.x_axis.delete = g.y_axis.delete = False
    if g.legend:
        g.legend.position = "b"


# --- Données
noms = ["Année", "Mois", "Canal", "Catégorie", "Pays", "Quantité", "CA ($)", "Coût ($)", "Écart de remise ($)"]
for j, n in enumerate(noms, 1):
    don.cell(1, j, n).font = Font(name=POLICE, size=10, bold=True, color="FFFFFF")
    don.cell(1, j).fill = ENTETE
for i, l in enumerate(base.itertuples(index=False), 2):
    for j, x in enumerate(l, 1):
        c = don.cell(i, j, x)
        c.font = Font(name=POLICE, size=10)
        if j >= 6:
            c.number_format = "#,##0"
fin = len(base) + 1
don.freeze_panes, don.auto_filter.ref = "A2", f"A1:I{fin}"
P = {k: f"Données!${c}$2:${c}${fin}" for k, c in
     dict(an="A", mois="B", canal="C", cat="D", pays="E", q="F", ca="G", cout="H", ecart="I").items()}


def som(mesure, **filtres):
    return f"SUMIFS({P[mesure]}," + ",".join(f"{P[k]},{r}" for k, r in filtres.items()) + ")"


# --- Synthèse
titre(syn, "Ventes et rentabilité par canal", "Montants en dollars. 2010 et 2014 sont partielles ; en 2013, les ventes revendeurs s'arrêtent en novembre.")
entetes(syn, 4, ["Canal", "CA", "Coût", "Marge", "Taux de marge", "Part du CA", "Part de la marge"])
for r, n in ((5, "En ligne"), (6, "Revendeurs")):
    ecrire(syn, f"A{r}", n)
    ecrire(syn, f"B{r}", "=" + som("ca", canal=f"$A{r}"), MONTANT, couleur="008000")
    ecrire(syn, f"C{r}", "=" + som("cout", canal=f"$A{r}"), MONTANT, couleur="008000")
ecrire(syn, "A7", "Total", gras=True)
for c in "BC":
    ecrire(syn, f"{c}7", f"=SUM({c}5:{c}6)", MONTANT, True)
for r in (5, 6, 7):
    ecrire(syn, f"D{r}", f"=B{r}-C{r}", MONTANT, r == 7)
    ecrire(syn, f"E{r}", f"=IF(B{r}=0,0,D{r}/B{r})", PCT, r == 7)
    ecrire(syn, f"F{r}", f"=B{r}/B$7", PCT, r == 7)
    ecrire(syn, f"G{r}", f"=D{r}/D$7", PCT, r == 7)
entetes(syn, 10, ["Année", "CA en ligne", "CA revendeurs", "Marge en ligne", "Marge revendeurs", "Taux en ligne", "Taux revendeurs"])
for r, an in enumerate(range(2010, 2015), 11):
    ecrire(syn, f"A{r}", an, "0").alignment = Alignment(horizontal="left")
    for c, m, k in (("B", "D", 5), ("C", "E", 6)):
        ecrire(syn, f"{c}{r}", "=" + som("ca", canal=f"$A${k}", an=f"$A{r}"), MONTANT, couleur="008000")
        ecrire(syn, f"{m}{r}", f"={c}{r}-" + som("cout", canal=f"$A${k}", an=f"$A{r}"), MONTANT, couleur="008000")
    ecrire(syn, f"F{r}", f"=IF(B{r}=0,0,D{r}/B{r})", PCT)
    ecrire(syn, f"G{r}", f"=IF(C{r}=0,0,E{r}/C{r})", PCT)
g = BarChart()
g.type, g.title, g.height, g.width = "col", "Part du CA et part de la marge par canal", 8, 17
g.add_data(Reference(syn, min_col=6, max_col=7, min_row=4, max_row=6), titles_from_data=True)
g.set_categories(Reference(syn, min_col=1, min_row=5, max_row=6))
for s, c in zip(g.series, (BLEU, ORANGE)):
    s.graphicalProperties.solidFill = c
g.y_axis.number_format, g.y_axis.scaling.min, g.y_axis.scaling.max = "0%", 0, 1
finir(g)
syn.add_chart(g, "A18")

# --- Catégories et pays
for ws, cle, valeurs, t in ((cat, "cat", ["Vélos", "Composants", "Vêtements", "Accessoires"], "Rentabilité par catégorie"),
                            (pay, "pays", sorted(base.pays.unique()), "Rentabilité par pays")):
    titre(ws, t, "Montants en dollars, toutes années confondues.")
    entetes(ws, 4, ["Catégorie" if cle == "cat" else "Pays", "CA en ligne", "Marge en ligne", "Taux en ligne",
                    "CA revendeurs", "Marge revendeurs", "Taux revendeurs", "CA total", "Marge totale", "Taux total"])
    n = 5 + len(valeurs)
    for r, x in enumerate(valeurs, 5):
        ecrire(ws, f"A{r}", x)
        for c, m, canal in (("B", "C", '"En ligne"'), ("E", "F", '"Revendeurs"')):
            f = {cle: f"$A{r}", "canal": canal}
            ecrire(ws, f"{c}{r}", "=" + som("ca", **f), MONTANT, couleur="008000")
            ecrire(ws, f"{m}{r}", f"={c}{r}-" + som("cout", **f), MONTANT, couleur="008000")
    ecrire(ws, f"A{n}", "Total", gras=True)
    for c in "BCEF":
        ecrire(ws, f"{c}{n}", f"=SUM({c}5:{c}{n-1})", MONTANT, True)
    for r in range(5, n + 1):
        ecrire(ws, f"H{r}", f"=B{r}+E{r}", MONTANT, r == n)
        ecrire(ws, f"I{r}", f"=C{r}+F{r}", MONTANT, r == n)
        for t_, a, b in (("D", "C", "B"), ("G", "F", "E"), ("J", "I", "H")):
            ecrire(ws, f"{t_}{r}", f"=IF({b}{r}=0,0,{a}{r}/{b}{r})", PCT, r == n)

# --- Mensuel
titre(men, "Chiffre d'affaires mensuel par canal", "Montants en dollars. Les revendeurs n'ont aucune commande certains mois de 2011, ni après novembre 2013.")
entetes(men, 4, ["Mois", "Année", "N° du mois", "En ligne", "Revendeurs", "Total", "Moyenne mobile 3 mois"])
mois = [(a, m) for a in (2011, 2012, 2013) for m in range(1, 13)]
for r, (a, m) in enumerate(mois, 5):
    ecrire(men, f"B{r}", a, "0")
    ecrire(men, f"C{r}", m, "0")
    ecrire(men, f"A{r}", f'=B{r}&"-"&TEXT(C{r},"00")')
    for c, canal in (("D", '"En ligne"'), ("E", '"Revendeurs"')):
        ecrire(men, f"{c}{r}", "=" + som("ca", canal=canal, an=f"$B{r}", mois=f"$C{r}"), MONTANT, couleur="008000")
    ecrire(men, f"F{r}", f"=D{r}+E{r}", MONTANT)
    if r >= 7:
        ecrire(men, f"G{r}", f"=AVERAGE(F{r-2}:F{r})", MONTANT)
g = LineChart()
g.title, g.height, g.width = "CA mensuel par canal ($)", 9, 22
g.add_data(Reference(men, min_col=4, max_col=5, min_row=4, max_row=40), titles_from_data=True)
g.set_categories(Reference(men, min_col=1, min_row=5, max_row=40))
for s, c in zip(g.series, (BLEU, ORANGE)):
    s.graphicalProperties.line.solidFill, s.graphicalProperties.line.width, s.smooth = c, 25000, False
g.y_axis.number_format = "#,##0"
finir(g)
men.add_chart(g, "I4")

# --- Simulation
titre(sim, "Simulation : redresser la marge des revendeurs",
      "Modifiez les cellules jaunes. Les valeurs de départ sont des hypothèses d'illustration, pas des prévisions.")
ecrire(sim, "A4", "Part des remises excessives corrigée", gras=True)
c = ecrire(sim, "B4", 1, "0%", couleur="0000FF"); c.fill = JAUNE
ecrire(sim, "C4", "100 % = la remise appliquée devient égale au taux affiché")
entetes(sim, 6, ["Catégorie", "Hausse de tarif", "Volume perdu", "CA actuel", "Coût actuel", "Marge actuelle", "Taux actuel",
                 "Remises récupérées", "CA simulé", "Coût simulé", "Marge simulée", "Taux simulé", "Gain de marge"])
for r, x in enumerate(["Vélos", "Composants", "Vêtements", "Accessoires"], 7):
    ecrire(sim, f"A{r}", x)
    for c_, val in (("B", 0.05), ("C", 0.05)):
        ecrire(sim, f"{c_}{r}", val, "0.0%", couleur="0000FF").fill = JAUNE
    f = dict(canal='"Revendeurs"', cat=f"$A{r}")
    ecrire(sim, f"D{r}", "=" + som("ca", **f), MONTANT, couleur="008000")
    ecrire(sim, f"E{r}", "=" + som("cout", **f), MONTANT, couleur="008000")
    ecrire(sim, f"H{r}", "=$B$4*" + som("ecart", **f), MONTANT, couleur="008000")
    ecrire(sim, f"I{r}", f"=(D{r}+H{r})*(1+B{r})*(1-C{r})", MONTANT)
    ecrire(sim, f"J{r}", f"=E{r}*(1-C{r})", MONTANT)
ecrire(sim, "A11", "Total", gras=True)
for c_ in "DEHIJ":
    ecrire(sim, f"{c_}11", f"=SUM({c_}7:{c_}10)", MONTANT, True)
for r in range(7, 12):
    ecrire(sim, f"F{r}", f"=D{r}-E{r}", MONTANT, r == 11)
    ecrire(sim, f"G{r}", f"=IF(D{r}=0,0,F{r}/D{r})", PCT, r == 11)
    ecrire(sim, f"K{r}", f"=I{r}-J{r}", MONTANT, r == 11)
    ecrire(sim, f"L{r}", f"=IF(I{r}=0,0,K{r}/I{r})", PCT, r == 11)
    ecrire(sim, f"M{r}", f"=K{r}-F{r}", MONTANT, r == 11)

# --- Lisez-moi
titre(lm, "Projet 1 : ventes et rentabilité d'AdventureWorks")
for r, (a, b) in enumerate([
    ("Source", "AdventureWorksDW, base de démonstration de Microsoft (licence MIT). L'entreprise est fictive."),
    ("Synthèse", "Chiffre d'affaires, marge et taux par canal et par année"),
    ("Catégories, Pays", "Comparaison des deux canaux sur chaque axe"),
    ("Mensuel", "Évolution mensuelle et moyenne mobile sur trois mois"),
    ("Simulation", "Effet d'une hausse de tarif et d'une correction des remises. Les cellules jaunes sont modifiables."),
    ("Données", "Table agrégée par mois, canal, catégorie et pays, produite par python/03_excel.py"),
    ("Marge", "Chiffre d'affaires moins coût standard des produits. Transport, taxes et frais commerciaux ne sont pas déduits."),
    ("Écart de remise", "CA attendu avec la remise affichée, moins CA enregistré"),
    ("Couleurs", "Bleu : hypothèse à saisir. Vert : lien vers une autre feuille. Noir : calcul."),
], 3):
    ecrire(lm, f"A{r}", a, gras=True).alignment = Alignment(vertical="top")
    ecrire(lm, f"B{r}", b).alignment = Alignment(wrap_text=True, vertical="top")
lm.column_dimensions["A"].width, lm.column_dimensions["B"].width = 22, 95

haut = Border(top=Side(style="thin"))
for ws, r, n in ((syn, 7, 7), (cat, 9, 10), (pay, 11, 10), (sim, 11, 13)):
    for j in range(1, n + 1):
        ws.cell(r, j).border = haut
for ws in (syn, cat, pay, men, sim, don):
    for j in range(1, ws.max_column + 1):
        ws.column_dimensions[L(j)].width = 15
sim.column_dimensions["A"].width = 38
for ws in wb:
    ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, (0 if ws is don else 1)
    ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(RACINE / "excel/analyse_ventes.xlsx")
print("Classeur créé :", len(base), "lignes de données")
