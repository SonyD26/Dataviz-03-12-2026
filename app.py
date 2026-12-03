import os

import pandas as pd
import plotly.express as px
import streamlit as st

# Source : Ministère de la Culture, via data.gouv.fr
URL_DONNEES = "https://ministere-culture.s3.sbg.io.cloud.ovh.net/FREQ_MUSEES/ENTREES_ET_CATEGORIES_DE_PUBLIC.csv"
FICHIER_LOCAL = "data/ENTREES_ET_CATEGORIES_DE_PUBLIC.csv"

# Une couleur fixe par type d'entrée, utilisée dans tous les graphiques
COULEURS = {"Total": "#1f4e79", "Payant": "#e07b39", "Gratuit": "#4a9c6d"}
COULEUR_BARRE = "#1f4e79"
COULEUR_IDF = "#c0392b"

HAUTEUR = 420  # même hauteur pour tous les graphiques

st.set_page_config(page_title="Fréquentation des musées de France", layout="wide")


@st.cache_data
def charger_donnees():
    # si le fichier a été téléchargé dans data/, on l'utilise, sinon on lit en ligne
    if os.path.exists(FICHIER_LOCAL):
        df = pd.read_csv(FICHIER_LOCAL, sep=";")
    else:
        df = pd.read_csv(URL_DONNEES, sep=";")

    df = df[["nom_du_musee", "ville", "region", "departement", "annee",
             "payant", "gratuit", "total"]]
    # on enlève les lignes sans fréquentation
    df = df.dropna(subset=["total"])
    # certains musées n'ont pas de nom dans le fichier : on met la ville à la place
    df["nom_du_musee"] = df["nom_du_musee"].fillna("Nom non renseigné (" + df["ville"] + ")")
    df["nom_du_musee"] = df["nom_du_musee"].str.strip()
    df["annee"] = df["annee"].astype(int)
    return df


df = charger_donnees()

st.title("Fréquentation des musées de France")
st.write(
    "Question : comment la fréquentation des musées a-t-elle évolué et "
    "quelles différences observe-t-on entre les établissements ?"
)
st.caption("Données : Ministère de la Culture (data.gouv.fr), musées ayant l'appellation « Musée de France ».")

# Filtres 
st.sidebar.header("Filtres")

annee_min = int(df["annee"].min())
annee_max = int(df["annee"].max())
periode = st.sidebar.slider("Période", annee_min, annee_max, (annee_min, annee_max))

liste_regions = sorted(df["region"].dropna().unique())
regions = st.sidebar.multiselect("Régions (vide = toute la France)", liste_regions)

donnees = df[(df["annee"] >= periode[0]) & (df["annee"] <= periode[1])]
if regions:
    donnees = donnees[donnees["region"].isin(regions)]

if donnees.empty:
    st.warning("Aucune donnée pour ces filtres.")
    st.stop()

# 1. Évolution dans le temps
st.header("1. Évolution de la fréquentation")

par_annee = donnees.groupby("annee")[["total", "payant", "gratuit"]].sum().reset_index()
par_annee.columns = ["Année", "Total", "Payant", "Gratuit"]
nb_musees = donnees.groupby("annee")["nom_du_musee"].count()

choix_series = st.multiselect(
    "Séries à afficher", ["Total", "Payant", "Gratuit"], default=["Total", "Payant", "Gratuit"]
)

if choix_series:
    tableau_long = par_annee.melt(id_vars="Année", value_vars=choix_series,
                                  var_name="Type d'entrée", value_name="Entrées")
    fig = px.line(tableau_long, x="Année", y="Entrées", color="Type d'entrée",
                  markers=True, color_discrete_map=COULEURS, height=HAUTEUR)
    fig.update_yaxes(rangemode="tozero", title="Nombre d'entrées")
    fig.update_xaxes(dtick=1)
    # on signale la période Covid pour aider la lecture
    if periode[0] <= 2021 and periode[1] >= 2020:
        fig.add_vrect(x0=2019.5, x1=2021.5, fillcolor="grey", opacity=0.15, line_width=0,
                      annotation_text="Covid (fermetures)", annotation_position="top left")
    st.plotly_chart(fig, width="stretch")

col1, col2, col3 = st.columns(3)
derniere = par_annee.iloc[-1]
premiere = par_annee.iloc[0]
col1.metric(f"Entrées en {int(derniere['Année'])}", f"{derniere['Total']:,.0f}".replace(",", " "))
evolution = (derniere["Total"] - premiere["Total"]) / premiere["Total"] * 100
col2.metric(f"Évolution depuis {int(premiere['Année'])}", f"{evolution:+.1f} %")
col3.metric(f"Musées ayant déclaré en {int(derniere['Année'])}", int(nb_musees.iloc[-1]))

st.caption(
    "Attention : le nombre de musées qui déclarent leur fréquentation change d'une année à l'autre "
    f"(de {nb_musees.min()} à {nb_musees.max()} sur la période choisie). "
    "Une petite partie des variations peut venir de là."
)

# 2. Classement des musées
st.header("2. Les musées les plus visités")

c1, c2 = st.columns(2)
annees_dispo = sorted(donnees["annee"].unique())
annee_classement = c1.selectbox("Année", annees_dispo, index=len(annees_dispo) - 1)
nb_top = c2.slider("Nombre de musées", 5, 30, 10)

une_annee = donnees[donnees["annee"] == annee_classement]
top = une_annee.sort_values("total", ascending=False).head(nb_top)
top = top.sort_values("total")  # pour avoir le plus grand en haut du graphique

# on garde la même couleur partout, sauf l'Île-de-France mise en évidence volontairement
top["Île-de-France"] = top["region"].apply(
    lambda r: "Île-de-France" if r == "Île-de-France" else "Autres régions")
fig2 = px.bar(top, x="total", y="nom_du_musee", orientation="h", color="Île-de-France",
              color_discrete_map={"Île-de-France": COULEUR_IDF, "Autres régions": COULEUR_BARRE},
              hover_data=["ville"], height=max(HAUTEUR, nb_top * 28))
fig2.update_xaxes(rangemode="tozero", title="Nombre d'entrées")
fig2.update_yaxes(title="")
fig2.update_layout(legend_title_text="")
st.plotly_chart(fig2, width="stretch")

total_annee = une_annee["total"].sum()
part_top = top["total"].sum() / total_annee * 100
st.write(
    f"En {annee_classement}, ces {nb_top} musées représentent **{part_top:.0f} %** des entrées, "
    f"alors qu'ils ne sont que {nb_top} sur {len(une_annee)}."
)

# 3. Distribution
st.header("3. Comment se répartissent les musées ?")
st.write(
    "Le classement montre les géants. Mais la plupart des musées sont beaucoup plus petits. "
    "L'histogramme ci-dessous montre les musées de moins de 200 000 entrées."
)

seuil = 200000
petits = une_annee[une_annee["total"] < seuil]
nb_classes = st.slider("Nombre de classes de l'histogramme", 5, 60, 20)

fig3 = px.histogram(petits, x="total", nbins=nb_classes, height=HAUTEUR,
                    color_discrete_sequence=[COULEUR_BARRE])
fig3.update_xaxes(title="Nombre d'entrées dans l'année", rangemode="tozero")
fig3.update_yaxes(title="Nombre de musées")
fig3.update_layout(bargap=0.05)
st.plotly_chart(fig3, width="stretch")

mediane = une_annee["total"].median()
st.write(
    f"En {annee_classement} : médiane = **{mediane:,.0f}** entrées par musée".replace(",", " ")
    + f". {len(une_annee) - len(petits)} musées dépassent {seuil:,} entrées et ne sont pas affichés ici.".replace(",", " ")
)

#4. Comparaison entre régions
st.header("4. Les régions ont-elles retrouvé leur niveau d'avant ?")

c1, c2 = st.columns(2)
annee_ref = c1.selectbox("Année de référence", annees_dispo,
                         index=annees_dispo.index(2019) if 2019 in annees_dispo else 0)
annee_comp = c2.selectbox("Année comparée", annees_dispo, index=len(annees_dispo) - 1)

reg = donnees.groupby(["region", "annee"])["total"].sum().unstack()
if annee_ref in reg.columns and annee_comp in reg.columns:
    variation = ((reg[annee_comp] - reg[annee_ref]) / reg[annee_ref] * 100).dropna()
    # on enlève les régions avec très peu d'entrées (variations en % peu fiables)
    variation = variation[reg[annee_ref] > 50000]
    variation = variation.sort_values().reset_index()
    variation.columns = ["Région", "Variation (%)"]
    variation["Sens"] = variation["Variation (%)"].apply(lambda v: "Hausse" if v >= 0 else "Baisse")

    fig4 = px.bar(variation, x="Variation (%)", y="Région", orientation="h", color="Sens",
                  color_discrete_map={"Hausse": "#2c7bb6", "Baisse": "#d7191c"}, height=HAUTEUR + 100)
    fig4.add_vline(x=0, line_color="black", line_width=1.5)  # ligne zéro bien visible
    fig4.update_yaxes(title="")
    fig4.update_layout(legend_title_text="")
    st.plotly_chart(fig4, width="stretch")
    st.caption(f"Variation des entrées entre {annee_ref} et {annee_comp}. "
               "Les régions avec moins de 50 000 entrées l'année de référence ne sont pas affichées.")
else:
    st.info("Choisissez deux années présentes dans la période sélectionnée.")

# 5. Suivre un musée
st.header("5. Suivre un ou plusieurs musées")

liste_musees = sorted(donnees["nom_du_musee"].unique())
par_defaut = [m for m in ["musée du Louvre", "musée d'Orsay"] if m in liste_musees]
musees = st.multiselect("Choisir des musées", liste_musees, default=par_defaut)

if musees:
    sel = donnees[donnees["nom_du_musee"].isin(musees)]
    fig5 = px.line(sel, x="annee", y="total", color="nom_du_musee", markers=True, height=HAUTEUR)
    fig5.update_yaxes(rangemode="tozero", title="Nombre d'entrées")
    fig5.update_xaxes(dtick=1, title="Année")
    fig5.update_layout(legend_title_text="")
    st.plotly_chart(fig5, width="stretch")

# 6. Conclusion 
st.header("6. Ce qu'on retient")
st.caption("Chiffres calculés sur toute la France, de 2014 à 2024 (sans filtre).")

st.write(
    "**Une fréquentation stable, cassée par le Covid, puis un record.** "
    "Entre 2014 et 2019, les musées reçoivent entre 59 et 66 millions d'entrées par an. "
    "En 2020, avec les fermetures, on tombe à 24 millions (-64 % par rapport à 2019). "
    "La reprise arrive en 2022, et en 2024 on atteint 71 millions d'entrées, soit environ 8 % de plus qu'en 2019."
)
st.write(
    "**Quelques musées font l'essentiel des entrées.** "
    "En 2024, le Louvre et Versailles font à eux seuls près d'un quart des entrées de tous les musées de France, "
    "et les 10 premiers en font environ 45 %, alors qu'il y a plus de 1 000 musées."
)
st.write(
    "**L'Île-de-France domine.** "
    "Elle représente environ 59 % des entrées en 2024, avec seulement 11 % des musées."
)
st.write(
    "**Le musée « typique » est petit.** "
    "La moitié des musées reçoit moins de 10 600 visiteurs par an. "
    "La moyenne n'a donc pas beaucoup de sens : elle est tirée vers le haut par quelques géants."
)
st.write(
    "**La reprise ne vient pas du plus grand.** "
    "Le Louvre n'a pas retrouvé son niveau de 2019 (9,5 millions en 2019, 8,7 millions en 2024), "
    "alors que le total national l'a dépassé : la hausse vient donc d'autres musées. Selon les régions, la situation "
    "est très différente : la Bretagne (+21 %) et la Normandie (+15 %) progressent fortement, "
    "alors que la Nouvelle-Aquitaine reste en dessous de son niveau de 2019 (-14 %)."
)
st.write(
    "**Réponse à la question :** la fréquentation a été stable puis très touchée par le Covid, avant de dépasser "
    "son niveau d'avant crise. Mais les différences entre établissements sont énormes : une poignée de grands "
    "musées parisiens concentre une grande partie des visiteurs, alors que la majorité des musées sont petits. "
    "Après le Covid, toutes les régions n'ont pas repris au même rythme, et le Louvre lui-même reste sous son niveau de 2019."
)
st.caption(
    "Limite : le nombre de musées qui déclarent leur fréquentation varie selon les années (1 170 en 2014, "
    "1 039 en 2024), ce qui peut expliquer une petite partie des variations."
)

with st.expander("Voir les données filtrées"):
    st.dataframe(donnees)
