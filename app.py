
import streamlit as st
import pandas as pd
import plotly.express as px

# =========================================
# 1. CONFIGURATION
# =========================================

st.set_page_config(
    page_title="CampusCare Dashboard",
    page_icon="🏫",
    layout="wide"
)

# =========================================
# 2. STYLE
# =========================================

st.markdown("""
<style>
.stApp {
    background-color: #F5F7FB;
}
h1 {
    color: #17365D;
}
h2, h3 {
    color: #24476A;
}
[data-testid="stMetric"] {
    background-color: white;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #E1E7EF;
}
</style>
""", unsafe_allow_html=True)

# =========================================
# 3. CHARGEMENT DU CSV
# =========================================

@st.cache_data
def charger_donnees():
    df = pd.read_csv("incidents_campuscare.csv")

    df["date_signalement"] = pd.to_datetime(
        df["date_signalement"], errors="coerce"
    )

    df["date_resolution"] = pd.to_datetime(
        df["date_resolution"], errors="coerce"
    )

    return df

try:
    df = charger_donnees()

except Exception as e:
    st.error(f"Impossible de charger le fichier CSV : {e}")
    st.stop()

# =========================================
# 4. TITRE
# =========================================

st.title("🏫 CampusCare")

st.subheader(
    "Smart Campus Incident Management System"
)

st.markdown("""
Bienvenue sur CampusCare !

Cette plateforme permet de suivre les incidents,
analyser les problèmes du campus et aider les
responsables à prendre des décisions.
""")

st.divider()

# =========================================
# 5. FILTRES
# =========================================

st.sidebar.title("🔎 FILTRES")

categories = sorted(df["categorie"].dropna().unique())
batiments = sorted(df["batiment"].dropna().unique())
statuts = sorted(df["statut"].dropna().unique())

f_categorie = st.sidebar.multiselect(
    "Catégorie",
    categories,
    default=categories
)

f_batiment = st.sidebar.multiselect(
    "Bâtiment",
    batiments,
    default=batiments
)

f_statut = st.sidebar.multiselect(
    "Statut",
    statuts,
    default=statuts
)

donnees = df[
    df["categorie"].isin(f_categorie)
    & df["batiment"].isin(f_batiment)
    & df["statut"].isin(f_statut)
].copy()

# =========================================
# 6. INDICATEURS KPI
# =========================================

st.header("📊 Indicateurs principaux")

total = len(donnees)

resolus = (donnees["statut"] == "Résolu").sum()

en_cours = (donnees["statut"] == "En cours").sum()

nouveaux = (donnees["statut"] == "Nouveau").sum()

taux = resolus / total * 100 if total else 0

k1, k2, k3, k4 = st.columns(4)

k1.metric("Total incidents", total)

k2.metric("Résolus", int(resolus))

k3.metric("En cours", int(en_cours))

k4.metric("Taux de résolution", f"{taux:.1f}%")

st.divider()

# =========================================
# 7. ANALYSE PAR CATEGORIE
# =========================================

st.header("📈 Analyse des incidents")

if not donnees.empty:

    gauche, droite = st.columns(2)

    with gauche:

        categorie_data = (
            donnees["categorie"]
            .value_counts()
            .rename_axis("Catégorie")
            .reset_index(name="Nombre")
        )

        fig1 = px.bar(
            categorie_data,
            x="Catégorie",
            y="Nombre",
            color="Catégorie",
            title="Incidents par catégorie",
            text="Nombre"
        )

        st.plotly_chart(fig1, use_container_width=True)

    # =====================================
    # 8. ANALYSE DES STATUTS
    # =====================================

    with droite:

        statut_data = (
            donnees["statut"]
            .value_counts()
            .rename_axis("Statut")
            .reset_index(name="Nombre")
        )

        fig2 = px.pie(
            statut_data,
            names="Statut",
            values="Nombre",
            hole=0.45,
            title="Répartition des statuts"
        )

        st.plotly_chart(fig2, use_container_width=True)

    # =====================================
    # 9. ANALYSE DES BATIMENTS
    # =====================================

    gauche, droite = st.columns(2)

    with gauche:

        batiment_data = (
            donnees["batiment"]
            .value_counts()
            .rename_axis("Bâtiment")
            .reset_index(name="Nombre")
        )

        fig3 = px.bar(
            batiment_data,
            x="Bâtiment",
            y="Nombre",
            color="Nombre",
            title="Incidents par bâtiment",
            text="Nombre"
        )

        st.plotly_chart(fig3, use_container_width=True)

    # =====================================
    # 10. ANALYSE DES SCORES
    # =====================================

    with droite:

        fig4 = px.histogram(
            donnees,
            x="score",
            nbins=10,
            title="Distribution des scores",
            labels={"score": "Score de priorité"}
        )

        st.plotly_chart(fig4, use_container_width=True)

else:
    st.warning("Aucun incident ne correspond aux filtres.")

st.divider()

# =========================================
# 11. CLASSEMENT DES PRIORITES
# =========================================

st.header("🚨 Classement des incidents prioritaires")

if not donnees.empty:

    classement = donnees.sort_values(
        "score", ascending=False
    )

    st.dataframe(
        classement[
            ["id", "titre", "categorie", "batiment",
             "urgence", "impact", "gravite", "score", "statut"]
        ],
        use_container_width=True,
        hide_index=True
    )

    premier = classement.iloc[0]

    st.info(
        f"Incident avec le score le plus élevé : "
        f"{premier['titre']} | "
        f"Score : {premier['score']} | "
        f"Bâtiment : {premier['batiment']}"
    )

st.divider()

# =========================================
# 12. EVOLUTION TEMPORELLE
# =========================================

st.header("📅 Évolution des signalements")

if not donnees.empty:

    temporel = donnees.dropna(
        subset=["date_signalement"]
    ).copy()

    temporel["Date"] = (
        temporel["date_signalement"].dt.date
    )

    temporel = (
        temporel.groupby("Date")
        .size()
        .reset_index(name="Nombre")
    )

    fig5 = px.line(
        temporel,
        x="Date",
        y="Nombre",
        markers=True,
        title="Évolution quotidienne des incidents"
    )

    st.plotly_chart(fig5, use_container_width=True)

st.divider()

# =========================================
# 13. TABLEAU DETAILLE
# =========================================

st.header("📋 Base de données complète")

st.dataframe(
    donnees,
    use_container_width=True,
    hide_index=True
)

# =========================================
# 14. EXPORTATION CSV
# =========================================

csv = donnees.to_csv(
    index=False
).encode("utf-8-sig")

st.download_button(
    "📥 Télécharger les données filtrées",
    data=csv,
    file_name="CampusCare_Incidents.csv",
    mime="text/csv"
)

# =========================================
# 15. PIED DE PAGE
# =========================================

st.divider()

st.markdown(
    "**CampusCare** | Smart Campus Management"
)

st.caption(
    "Incident Analysis • Data Visualization • Smart Decision Support"
)

