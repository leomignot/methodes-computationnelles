# %% [markdown]
# # Visualisations Plotly
#
# Plotly crée des graphiques **interactifs**.
#
# **Ressources utiles :**
# - Site : https://plotly.com/python/
# - Documentation : https://plotly.com/python-api-reference/index.html
# - Express (simple) : https://plotly.com/python-api-reference/plotly.express.html
#
# **Plusieurs "niveaux" dans Plotly :**
# Des submlodules :
# - plotly.express
# - plotly.graph_objects
# - plotly.subplots
# - plotly.figure_factory
# - plotly.io

# %%
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Charger les données
DATA_URL = "https://raw.githubusercontent.com/mickaeltemporao/workshop-xai/main/data/anes2024_clean.csv"
df = pd.read_csv(DATA_URL)


# %% [markdown]
# ## 1. Histogramme : Distribution du revenu

# %%
# Appeler la fonction pour créer l'histogramme
fig_test = px.histogram(df, x="annual_income")

# Afficher le graphique
fig_test.show()

# %%
# Améliorons en allant tweaker les options avec plotly.express
fig_histo = px.histogram(
    df,
    x="annual_income",
    nbins=24,
    title="Distribution du revenu annuel",
)

fig_histo.show()

# %%
# fig_histo = px.histogram(
#     df,
#     x="annual_income",
#     nbins=24,
#     title="Distribution du revenu annuel",
# )

fig_histo.update_layout(
    xaxis_title="Revenu annuel ($ / an)",
    yaxis_title="Nombre d'individus",
    title={
        "text": "Distribution du revenu annuel",
        "x": 0.5,
        "xanchor": "center",
        "yanchor": "top",
    },
    template="plotly_white",
)

fig_histo.update_traces(marker=dict(line=dict(color="white", width=0.5)))
fig_histo.update_xaxes(tickformat="$,.0f")

fig_histo.show()

# %%
# Version améliorée : avec moyenne et médiane

# fig_histo = px.histogram(
#     df,
#     x="annual_income",
#     nbins=24,
#     title="Distribution du revenu annuel",
# )

# fig_histo.update_layout(
#     xaxis_title="Revenu annuel ($ / an)",
#     yaxis_title="Nombre d'individus",
#     title={
#         "text": "Distribution du revenu annuel",
#         "x": 0.5,
#         "xanchor": "center",
#         "yanchor": "top",
#     },
#     template="plotly_white",
# )

# fig_histo.update_traces(marker=dict(line=dict(color="white", width=0.5)))
# fig_histo.update_xaxes(tickformat="$,.0f")

# calculer la moyenne et la médiane du revenu annuel
mean_income = df["annual_income"].mean()
median_income = df["annual_income"].median()

# Ajouter les lignes pour moyenne et médiane
fig_histo.add_vline(
    x=mean_income,
    line_dash="dash",
    line_color="#dd1019",
    line_width=2,
    annotation_text=f"Moyenne : ${mean_income:,.0f}".replace(",", " "),
    annotation_position="top",  # try right, left, top, bottom, top left, etc.
    # annotation_yshift=20,  # décale vers le haut
)

fig_histo.add_vline(
    x=median_income,
    line_dash="dot",
    line_color="#1e8449",
    line_width=2,
    annotation_text=f"Médiane : ${median_income:,.0f}".replace(",", " "),
    annotation_position="top",  # try right, left, top, bottom, top left, etc.
    # annotation_yshift=-20,  # décale vers le bas
)

fig_histo.show()

# %% [markdown]
# ## 2. Nuage de points : Éducation vs Revenu

# %%
# Nuage de points simple
fig = px.scatter(
    df,
    x="education",
    y="annual_income",
    title="Éducation vs Revenu annuel",
    labels={"education": "Années d'études", "annual_income": "Revenu annuel ($ / an)"},
    color_discrete_sequence=["#0072bc"],
    opacity=0.4,
)

# # fig.update_traces(marker=dict(size=6, opacity=0.5))
# fig.update_yaxes(tickformat="$,.0f")

fig.show()

# %%
# Avec trendline (droite de régression)
fig_scatter = px.scatter(
    df,
    x="education",
    y="annual_income",
    trendline="ols",
    title="Éducation vs Revenu (avec régression OLS)",
    labels={"education": "Années d'études", "annual_income": "Revenu annuel ($ / an)"},
    color_discrete_sequence=["#0072bc"],
)

fig_scatter.update_traces(
    marker=dict(size=6, opacity=0.4), line=dict(color="#dd1019", width=2.5)
)
fig_scatter.update_yaxes(tickformat="$,.0f")
fig_scatter.update_layout(hovermode="closest", height=550)

fig_scatter.show()

# %% [markdown]
# ## 3. Boîtes à moustaches : Comparaison de groupes

# %%
# Revenu par genre
df_plot = df.copy()
df_plot["gender"] = df_plot["female"].map({0: "Homme", 1: "Femme"})

fig_box = px.box(
    df_plot,
    x="gender",
    y="annual_income",
    title="Distribution du revenu par genre",
    # labels={"gender": "Genre", "annual_income": "Revenu annuel ($ / an)"},
    # color="gender",
    # color_discrete_map={"Homme": "#5DADE2", "Femme": "#F8B88B"}
)

fig_box.update_yaxes(tickformat="$,.0f")
fig_box.update_layout(showlegend=False, height=500)

fig_box.show()

# %% [markdown]
# ## 4. Diagrammes en barres : Revenus moyens par groupe

# %%
# Calculer les revenus moyens par groupe
data_summary = pd.DataFrame(
    {
        "Genre (Homme)": [df[df["female"] == 0]["annual_income"].mean()],
        "Genre (Femme)": [df[df["female"] == 1]["annual_income"].mean()],
        "Emploi (Sans emploi)": [df[df["employed"] == 0]["annual_income"].mean()],
        "Emploi (Travail)": [df[df["employed"] == 1]["annual_income"].mean()],
        "Mariage (Non)": [df[df["married"] == 0]["annual_income"].mean()],
        "Mariage (Oui)": [df[df["married"] == 1]["annual_income"].mean()],
        "Minorité (Non)": [df[df["minority"] == 0]["annual_income"].mean()],
        "Minorité (Oui)": [df[df["minority"] == 1]["annual_income"].mean()],
    }
)

fig_bar = px.bar(
    data_summary.T.reset_index().rename(columns={"index": "Groupe", 0: "Revenu moyen"}),
    x="Groupe",
    y="Revenu moyen",
    # title="Revenu annuel moyen par groupe socio-démographique",
    # labels={"Revenu moyen": "Revenu annuel moyen ($ / an)"},
    # color="Groupe",
    # color_discrete_sequence=px.colors.qualitative.Set2
)

# fig_bar.update_yaxes(tickformat="$,.0f")
# fig_bar.update_xaxes(tickangle=-45)
# fig_bar.update_layout(
#     showlegend=False,
#     height=550,
#     hovermode="x unified"
# )

fig_bar.show()

# %% [markdown]
# ## 5. Facets (mini-graphiques) : Comparaisons croisées

# %%
# Distribution du revenu : emploi ET genre
df_plot = df.copy()
df_plot["Gender"] = df_plot["female"].map({0: "Homme", 1: "Femme"})
df_plot["Employment"] = df_plot["employed"].map({0: "Sans emploi", 1: "Emploi"})

fig_facet = px.histogram(
    df_plot,
    x="annual_income",
    # nbins=20,
    facet_col="Gender",
    facet_row="Employment",
    # title="Distribution du revenu : Genre × Emploi",
    # labels={"annual_income": "Revenu annuel ($ / an)"},
    # color_discrete_sequence=["#0072bc"]
)

# fig_facet.update_xaxes(tickformat="$,.0f")
# fig_facet.update_traces(marker=dict(line=dict(color="white", width=0.5)))
# fig_facet.update_layout(height=700, showlegend=False)

fig_facet.show()

# %% [markdown]
# ## 6. Subplots avancés : avec make_subplots

# %%
# Créer une grille 2x2 de graphiques différents
fig_sub = make_subplots(
    rows=2,
    cols=2,
    subplot_titles=(
        "Revenu par Genre",
        "Revenu par Emploi",
        "Éducation vs Revenu",
        "Age vs Revenu",
    ),
    specs=[
        [{"type": "bar"}, {"type": "bar"}],
        [{"type": "scatter"}, {"type": "scatter"}],
    ],
)

# Genre (bar chart)
gender_means = df.groupby("female")["annual_income"].mean()
fig_sub.add_trace(
    go.Bar(
        x=["Homme", "Femme"],
        y=gender_means.values,
        marker_color=["#5DADE2", "#F8B88B"],
        name="Revenu moyen",
        hovertemplate="%{x}: $%{y:,.0f}<extra></extra>",
    ),
    row=1,
    col=1,
)

# Emploi (bar chart)
employment_means = df.groupby("employed")["annual_income"].mean()
fig_sub.add_trace(
    go.Bar(
        x=["Sans emploi", "Emploi"],
        y=employment_means.values,
        marker_color=["#E74C3C", "#1E8449"],
        name="Revenu moyen",
        hovertemplate="%{x}: $%{y:,.0f}<extra></extra>",
    ),
    row=1,
    col=2,
)

# Education vs Revenu (scatter)
fig_sub.add_trace(
    go.Scatter(
        x=df["education"],
        y=df["annual_income"],
        mode="markers",
        marker=dict(color="#0072bc", size=5, opacity=0.4),
        name="Foyers",
        hovertemplate="Éducation: %{x}<br>Revenu: $%{y:,.0f}<extra></extra>",
    ),
    row=2,
    col=1,
)

# Age vs Revenu (box plot par groupe d'âge)
# Créer des groupes d'âge
labels_groupe_age = ["18-25", "26-35", "36-45", "46-55", "56-65", "65+"]
df["age_group"] = pd.cut(
    df["age"], bins=[0, 25, 35, 45, 55, 65, 100], labels=labels_groupe_age
)

fig_sub.add_trace(
    go.Box(
        x=df["age_group"],
        y=df["annual_income"],
        name="Distribution de revenu",
        marker=dict(color="#dd1019"),
        boxmean="sd",  # Affiche moyenne et écart-type
        hovertemplate="Âge: %{x}<br>Revenu: $%{y:,.0f}<extra></extra>",
    ),
    row=2,
    col=2,
)
fig_sub.update_xaxes(categoryorder="array", categoryarray=labels_groupe_age)

# Mettre à jour les axes
fig_sub.update_yaxes(tickformat="$,.0f", row=1, col=1)
fig_sub.update_yaxes(tickformat="$,.0f", row=1, col=2)
fig_sub.update_yaxes(tickformat="$,.0f", row=2, col=1)
fig_sub.update_yaxes(tickformat="$,.0f", row=2, col=2)

fig_sub.update_xaxes(title_text="Genre", row=1, col=1)
fig_sub.update_xaxes(title_text="Statut", row=1, col=2)
fig_sub.update_xaxes(title_text="Années d'études", row=2, col=1)
fig_sub.update_xaxes(title_text="Âge", row=2, col=2)

fig_sub.update_yaxes(title_text="Revenu ($)", row=1, col=1)
fig_sub.update_yaxes(title_text="Revenu ($)", row=1, col=2)
fig_sub.update_yaxes(title_text="Revenu ($)", row=2, col=1)
fig_sub.update_yaxes(title_text="Revenu ($)", row=2, col=2)

fig_sub.update_layout(
    title_text="Analyse ANES 2024 : Déterminants du revenu",
    height=750,
    showlegend=False,
    hovermode="closest",
)

fig_sub.show()

# %% [markdown]
# ## 7. Exporter les graphiques
#
# ### HTML (interactif, recommandé)

# %%
# Exporter en HTML (fichier volumineux mais complètement interactif)
# fig_sub.write_html("anes_analysis_dashboard.html")
# print("Graphique sauvegardé en HTML : anes_analysis_dashboard.html")

# %% [markdown]
# ### Image statique (PNG/JPG)

# %%
# Exporter en PNG (nécessite kaleido)
# pip install -U kaleido

# try:
#     fig_sub.write_image(
#         "anes_analysis_dashboard.png",
#         width=1200,
#         height=800,
#         scale=2
#     )
#     print("Graphique sauvegardé en PNG : anes_analysis_dashboard.png")
# except ImportError:
#     print("kaleido n'est pas installé. Installez-le avec : pip install -U kaleido")

# %% [markdown]
# ## Conseils Plotly
#
# **Niveaux d'utilisation :**
#
# 1. **`plotly.express`** (simple) : `px.scatter()`, `px.bar()`, `px.histogram()`, etc.
#    - Idéal pour débuter
#    - Syntaxe proche de `seaborn`
#    - Automatise beaucoup de choses
#
# 2. **`plotly.graph_objects`** (avancé) : `go.Scatter()`, `go.Bar()`, etc.
#    - Plus de contrôle
#    - Permet des customisations détaillées
