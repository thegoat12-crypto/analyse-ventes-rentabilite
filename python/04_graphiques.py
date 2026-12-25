"""Étape 4 : graphiques de la page de présentation et maquette des deux pages Power BI."""
import logging
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)  # police absente : repli silencieux
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

RACINE = Path(__file__).resolve().parents[1]
D, F = RACINE / "donnees", RACINE / "figures"
BLEU, ORANGE, ROUGE, GRIS = "#257de0", "#f47230", "#ec4647", "#b9b9b9"
ENCRE, ENCRE2 = "#191919", "#666666"
plt.rcParams.update({"font.family": ["Liberation Sans", "Arial", "DejaVu Sans"], "font.size": 10, "text.color": ENCRE,
                     "axes.labelcolor": ENCRE2, "xtick.color": ENCRE2, "ytick.color": ENCRE2, "axes.edgecolor": "#d0d0d0",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 12,
                     "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 12})

v = pd.read_csv(D / "fait_ventes.csv", parse_dates=["date_commande"], low_memory=False)
v = v.merge(pd.read_csv(D / "dim_produit.csv"), on="id_produit").merge(pd.read_csv(D / "dim_promotion.csv"), on="id_promotion")
rev = v[v.canal == "Revendeurs"]
COULEURS = {"En ligne": BLEU, "Revendeurs": ORANGE}


def fr(x, n=1):
    return f"{x:,.{n}f}".replace(",", " ").replace(".", ",").replace("-", "−")


def parts(ax):
    s = v.groupby("canal")[["chiffre_affaires", "marge"]].sum()
    s = 100 * s / s.sum()
    gauche = [0, 0]
    for canal in ("En ligne", "Revendeurs"):
        val = s.loc[canal].tolist()
        ax.barh(["Chiffre d'affaires", "Marge"], val, left=gauche, color=COULEURS[canal], height=0.5,
                label=canal, edgecolor="white", linewidth=2)
        for i, x in enumerate(val):
            if x > 8:
                ax.text(gauche[i] + x / 2, i, f"{fr(x, 0)} %", ha="center", va="center", color="white", fontweight="bold")
            else:
                ax.text(101, i, f"{fr(x, 0)} %", va="center")
        gauche = [a + b for a, b in zip(gauche, val)]
    ax.set(xlim=(0, 108), title="Part de chaque canal")
    ax.invert_yaxis()
    ax.xaxis.set_visible(False)
    ax.spines[["bottom", "left"]].set_visible(False)
    ax.tick_params(length=0)
    ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.45, 0.02))


def mensuel(ax):
    m = v[v.date_commande.dt.year.between(2011, 2013)]
    m = m.groupby([m.date_commande.dt.to_period("M"), "canal"]).chiffre_affaires.sum().unstack(fill_value=0) / 1e6
    x = m.index.to_timestamp()
    for c in m:
        ax.plot(x, m[c], color=COULEURS[c], lw=2, label=c)
    ax.set(title="Chiffre d'affaires mensuel (M$)", ylim=(0, 5), yticks=range(6))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: fr(y, 0)))
    ax.grid(axis="y", color="#ececec", lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, ncol=2, loc="upper left")


def barres(ax, noms, vals, etiquettes, titre):
    ax.barh(noms, vals, color=[ROUGE if x < 0 else BLEU for x in vals], height=0.55)
    marge = 0.02 * (max(vals + [0]) - min(vals + [0]))
    for i, (x, e) in enumerate(zip(vals, etiquettes)):
        ax.text(x + (marge if x >= 0 else -marge), i, e, va="center", ha="left" if x >= 0 else "right")
    ax.axvline(0, color=ENCRE2, lw=0.8)
    bas, haut = min(vals + [0]), max(vals + [0])
    e = haut - bas
    ax.set(title=titre, xlim=(bas - (0.24 * e if bas < 0 else 0), haut + (0.24 * e if haut > 0 else 0.02 * e)))
    ax.invert_yaxis()
    ax.xaxis.set_visible(False)
    ax.spines[["bottom", "left"]].set_visible(False)
    ax.tick_params(length=0)


def situation(ax):
    def s(l):
        if l.id_promotion != 1:
            return "Avec remise ou promotion"
        return "Sans remise, tarif sous le coût" if l.prix_revendeur < l.cout_standard else "Sans remise, tarif au-dessus du coût"
    t = rev.groupby(rev[["id_promotion", "prix_revendeur", "cout_standard"]].apply(s, axis=1)).marge.sum().sort_values() / 1e6
    barres(ax, t.index.tolist(), t.tolist(), [f"{fr(x)} M$" for x in t], "Marge des revendeurs selon la situation")


def categories(ax):
    t = rev.groupby("categorie")[["marge", "chiffre_affaires"]].sum()
    t = (100 * t.marge / t.chiffre_affaires).sort_values(ascending=False)
    barres(ax, t.index.tolist(), t.tolist(), [f"{fr(x)} %" for x in t], "Taux de marge des revendeurs par catégorie")


def modeles(ax):
    t = rev.groupby("modele").marge.sum().nsmallest(6) / 1e3
    barres(ax, t.index.tolist(), t.tolist(), [f"{fr(x, 0)} k$" for x in t], "Modèles les plus déficitaires")


def remises(ax):
    r = rev[rev.id_promotion != 1]
    g = r.assign(plein=r.quantite * r.prix_revendeur).groupby("promotion").agg(
        ca=("chiffre_affaires", "sum"), plein=("plein", "sum"), aff=("taux_affiche", "first"))
    g["reel"] = 100 * (1 - g.ca / g.plein)
    g["aff"] *= 100
    g = g.assign(e=g.plein * (1 - g.aff / 100) - g.ca).nlargest(6, "e").sort_values("reel", ascending=False)
    y = range(len(g))
    ax.hlines(y, g.aff, g.reel, color=GRIS, lw=2)
    ax.scatter(g.aff, y, color=BLEU, s=70, zorder=3, label="Taux affiché")
    ax.scatter(g.reel, y, color=ORANGE, s=70, zorder=3, label="Remise réelle")
    for i, (a, b) in enumerate(zip(g.aff, g.reel)):
        ax.text(a - 2, i, f"{fr(a, 0)} %", ha="right", va="center")
        ax.text(b + 2, i, f"{fr(b, 0)} %", ha="left", va="center")
    ax.set_yticks(list(y), g.index)
    ax.set(xlim=(-8, 90), title="Remise affichée et remise réelle")
    ax.invert_yaxis()
    ax.xaxis.set_visible(False)
    ax.spines[["bottom", "left"]].set_visible(False)
    ax.tick_params(length=0)
    ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.4, 0.02))


for nom, dessin, taille in (("01_parts_canal", parts, (8, 3)), ("02_ca_mensuel", mensuel, (9, 3.8)),
                            ("03_marge_revendeurs", situation, (9, 3)), ("04_remises", remises, (9, 4.2))):
    fig, ax = plt.subplots(figsize=taille)
    dessin(ax)
    fig.savefig(F / f"{nom}.png", dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def page(nom, titre, kpis, dessins):
    fig = plt.figure(figsize=(16, 9), facecolor="#f3f4f6")
    fig.text(0.02, 0.945, titre, fontsize=20, fontweight="bold")
    fig.text(0.98, 0.95, "Filtres : année · pays · catégorie", ha="right", color=ENCRE2, fontsize=11)
    for i, (lib, val) in enumerate(kpis):
        ax = fig.add_axes([0.02 + i * 0.2425, 0.79, 0.2325, 0.125], facecolor="white")
        ax.set(xticks=[], yticks=[])
        ax.spines[:].set_visible(False)
        ax.text(0.06, 0.68, lib, color=ENCRE2, fontsize=11, va="center")
        ax.text(0.06, 0.3, val, fontsize=22, fontweight="bold", va="center")
    for (x, y, l, h, ml), dessin in dessins:
        fond = fig.add_axes([x, y, l, h], facecolor="white")
        fond.set(xticks=[], yticks=[])
        fond.spines[:].set_visible(False)
        dessin(fig.add_axes([x + ml, y + 0.065, l - ml - 0.02, h - 0.125], facecolor="white"))
    fig.savefig(RACINE / "powerbi" / nom, dpi=110, facecolor=fig.get_facecolor())
    plt.close(fig)


ca, mg = v.chiffre_affaires.sum(), v.marge.sum()
page("maquette_page1.png", "Vue d'ensemble des ventes",
     [("Chiffre d'affaires", f"{fr(ca / 1e6)} M$"), ("Marge", f"{fr(mg / 1e6)} M$"),
      ("Taux de marge", f"{fr(100 * mg / ca)} %"), ("Commandes", fr(v.num_commande.nunique(), 0))],
     [((0.02, 0.41, 0.96, 0.36, 0.035), mensuel), ((0.02, 0.03, 0.475, 0.36, 0.105), parts),
      ((0.505, 0.03, 0.475, 0.36, 0.09), categories)])
rca, rmg = rev.chiffre_affaires.sum(), rev.marge.sum()
p = rev[rev.id_promotion != 1]
ecart = (p.quantite * p.prix_revendeur * (1 - p.taux_affiche)).sum() - p.chiffre_affaires.sum()
page("maquette_page2.png", "Rentabilité des revendeurs",
     [("CA revendeurs", f"{fr(rca / 1e6)} M$"), ("Marge revendeurs", f"{fr(rmg / 1e6)} M$"),
      ("Taux de marge", f"{fr(100 * rmg / rca)} %"), ("Écart de remise", f"{fr(ecart / 1e6)} M$")],
     [((0.02, 0.41, 0.96, 0.36, 0.20), remises), ((0.02, 0.03, 0.475, 0.36, 0.185), situation),
      ((0.505, 0.03, 0.475, 0.36, 0.14), modeles)])
print("Graphiques et maquettes créés")
