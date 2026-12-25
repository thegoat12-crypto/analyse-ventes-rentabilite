"""Étape 2 : charger les CSV dans SQLite, exécuter sql/analyses.sql et écrire sql/resultats.md."""
import re
import sqlite3
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
DONNEES = RACINE / "donnees"


def markdown(df):
    def f(x):
        if pd.isna(x):
            return ""
        if isinstance(x, float):
            return f"{x:,.0f}".replace(",", " ") if x == int(x) and abs(x) >= 1000 else f"{x:g}"
        return str(x)
    lignes = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    return "\n".join(lignes + ["| " + " | ".join(f(x) for x in l) + " |" for l in df.itertuples(index=False)])


with sqlite3.connect(DONNEES / "ventes.db") as cx:
    cx.executescript((RACINE / "sql/schema.sql").read_text(encoding="utf-8"))
    cx.execute("PRAGMA foreign_keys = ON")
    for nom in ("dim_produit", "dim_territoire", "dim_promotion", "dim_revendeur", "dim_client", "dim_date", "fait_ventes"):
        pd.read_csv(DONNEES / f"{nom}.csv").to_sql(nom, cx, if_exists="append", index=False)
    texte = (RACINE / "sql/analyses.sql").read_text(encoding="utf-8")
    sortie = ["# Résultats des requêtes SQL", "", "Fichier généré par `python/02_base_sql.py`. Montants en dollars."]
    for titre, requete in re.findall(r"^-- (Q\d+\. .*?)\n(.*?;)\s*$", texte, re.S | re.M):
        sortie += ["", f"## {titre}", "", markdown(pd.read_sql(requete, cx))]
    (RACINE / "sql/resultats.md").write_text("\n".join(sortie) + "\n", encoding="utf-8")
print("Base et résultats SQL créés")
