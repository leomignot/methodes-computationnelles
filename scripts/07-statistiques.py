# %% [markdown]
# # Statistiques
#
# **Objectifs d'apprentissage :** 
# - Découvrir les principales bibliothèques d'analyse statistique
# - Apprendre à réaliser et interpréter des analyse bi et multivariées
#
# Cas d'application : comprendre les déterminants du revenu annuel (inégalités économiques)
#
# Inspiration :
# - Session CUSO2025 (notamment séance 5) : https://github.com/pyshs/cuso2025/tree/main
# - le dépôt de M. Temporão sur IA et explicabilité : https://github.com/mickaeltemporao/workshop-xai

# %%
import pandas as pd
import numpy as np
from scipy.stats import pearsonr, f_oneway, chi2_contingency
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf


# Charger les données
DATA_URL = "https://raw.githubusercontent.com/mickaeltemporao/workshop-xai/main/data/anes2024_clean.csv"
df = pd.read_csv(DATA_URL)

print(f"Données chargées : {len(df)} lignes, {df.shape[1]} variables")
print(f"\nVariables disponibles : {list(df.columns)}")

# %% [markdown]
# ## 1. Description des données
#
# Variables disponibles :
# - **Dépendante** : `annual_income` (revenu annuel en $ / an)
# - **Indépendantes** : `education` (années d'études), `age` (âge), `employed` (emploi, 0/1), `married` (marié, 0/1), `female` (femme, 0/1), `minority` (minorité, 0/1)

# %%
# Afficher les premières lignes
df.head()

# %%
# Dimensions et types
df.info()

# %% [markdown]
# ## 2. Analyse univariée
#
# ### Statistiques descriptives

# %%
# Résumé statistique
df.describe()

# %%
# Revenu annuel
print("Revenu annuel (annual_income) :")
print(df["annual_income"].describe())
print(f"\nMoyenne : ${df['annual_income'].mean():,.0f} / an")  # magie des fstring
print(f"Médiane : ${df['annual_income'].median():,.0f} / an")  # magie des fstring

# %%
# Années d'études
print("Éducation (education) :")
print(df["education"].describe())
print(f"\nMoyenne : {df['education'].mean():.1f} ans")  # magie des fstring

# %%
# Variables binaires : proportions
binary_vars = ["employed", "married", "female", "minority"]
for var in binary_vars:
    prop = df[var].mean()
    print(f"{var:10} : {prop:.1%} (1 = oui)")  # magie des fstring

# %% [markdown]
# ## 3. Analyse bivariée
#
# ### Quantitatif / Quantitatif : Corrélation

# %%
# Matrice de corrélation
df.corr()

# %%
# Corrélation : éducation <-> revenu
stat, p = pearsonr(df["education"], df["annual_income"])
print(f"Corrélation education vs annual_income :")
print(f"  r = {stat:.3f}")  # 3 chiffres après la virgule, f pour float
print(f"  p-value = {p:.2e}")  # 2 chiffres après la virgule, e pour exponentiel
print(f"  Significatif : {'Oui ***' if p < 0.001 else 'Non'}")

# En réalité on pourrait affiner avec ** pour p < 0.01 ou * pour p < 0.05,
# mais on va rester simple pour l'instant.

# %%
# Corrélation : âge <-> revenu
stat, p = pearsonr(df["age"], df["annual_income"])
print(f"Corrélation age vs annual_income :")
print(f"  r = {stat:.3f}")
print(f"  p-value = {p:.2e}")
print(f"  Significatif : {'Oui ***' if p < 0.001 else 'Non'}")

# %% [markdown]
# ### Quantitatif / Qualitatif : Comparaison de moyennes (ANOVA)

# %%
# NOTE : on pourrait partir sur du t-test, mais pas un cours de stat ici :)

# À la hache : l'ANOVA teste si les moyennes de plusieurs groupes sont différentes.
# Si p < 0.05, oui.

# F : Variation entre groupe / Variation dans le groupe (ie inter vs intra)
# F ≈ 1 -> similaires.

# %%
# Vous vous rappelez de .groupby ?

# %%
# Revenu selon emploi
print("Revenu annuel selon emploi :")
income_by_employed = df.groupby("employed")["annual_income"].agg(
    ["mean", "median", "count"]
)
income_by_employed.index = ["Chômage (0)", "Emploi (1)"]
print(income_by_employed)

# Test ANOVA
f_stat, p = f_oneway(
    df[df["employed"] == 0]["annual_income"], df[df["employed"] == 1]["annual_income"]
)
print(f"\nTest ANOVA F = {f_stat:.2f}, p = {p:.2e}")

# %%
# Revenu selon genre
print("Revenu annuel selon genre :")
income_by_gender = df.groupby("female")["annual_income"].agg(
    ["mean", "median", "count"]
)
income_by_gender.index = ["Homme (0)", "Femme (1)"]
print(income_by_gender)

# Test ANOVA
f_stat, p = f_oneway(
    df[df["female"] == 0]["annual_income"], df[df["female"] == 1]["annual_income"]
)
print(f"\nTest ANOVA F = {f_stat:.2f}, p = {p:.2e}")

# %%
# Revenu selon minorité
print("Revenu annuel selon statut de minorité :")
income_by_minority = df.groupby("minority")["annual_income"].agg(
    ["mean", "median", "count"]
)
income_by_minority.index = ["Majorité (0)", "Minorité (1)"]
print(income_by_minority)

# Test ANOVA
f_stat, p = f_oneway(
    df[df["minority"] == 0]["annual_income"], df[df["minority"] == 1]["annual_income"]
)
print(f"\nTest ANOVA F = {f_stat:.2f}, p = {p:.2e}")

# %% [markdown]
# ### Qualitatif / Qualitatif : Test du Chi-deux

# %%
# Tableau de contingence : emploi <-> mariage
tab = pd.crosstab(df["employed"], df["married"], margins=True)
tab.index = ["Chômage (0)", "Emploi (1)", "Total"]
tab.columns = ["Célibataire (0)", "Marié (1)", "Total"]
print("Tableau de contingence : emploi vs mariage")
display(tab)

# Proportions par colonne
print("\nProportions (en %) :")
display(
    pd.crosstab(df["employed"], df["married"], normalize="index", margins=True) * 100
)

# %%
# Test Chi-deux
stat, p, dof, expected = chi2_contingency(pd.crosstab(df["employed"], df["married"]))
print(f"Test Chi-deux : X² = {stat:.2f}, p = {p:.2e}, (ie p = {p:.5f})")
print(f"Significatif : {'Oui ***' if p < 0.001 else 'Non'}")

# %% [markdown]
# ## 4. Modèles statistiques
#
# ### Régression linéaire simple : education -> revenu

# %%
# Modèle simple : revenu ~ éducation
model_simple = smf.ols("annual_income ~ education", data=df).fit()
print(model_simple.summary())

# %%
# Interprétation
intercept = model_simple.params["Intercept"]
slope = model_simple.params["education"]
r2 = model_simple.rsquared

print(f"Intercept (constante) : ${intercept:,.0f}")
print(f"Pente (education) : ${slope:,.0f} par année supplémentaire")
print(f"R² : {r2:.3f} (explique {r2 * 100:.1f}% de la variance)")

# %% [markdown]
# ### Régression linéaire multiple : toutes les variables

# %%
# Modèle complet : 6 variables explicatives (indépendantes)
model_full = smf.ols(
    "annual_income ~ education + age + employed + married + female + minority", data=df
).fit()
print(model_full.summary())

# %%
# Résumé des coefficients
print("Coefficients estimés (toutes choses égales par ailleurs) :")
print()
for var, coef in model_full.params.items():
    if var != "Intercept":
        pval = model_full.pvalues[var]
        sig = (
            "***"
            if pval < 0.001
            else "**"
            if pval < 0.01
            else "*"
            if pval < 0.05
            else ""
        )
        print(f"{var:12} : ${coef:>8,.0f} {sig}")

print(f"\nComparaison :")
print(f"  R² simple  : {model_simple.rsquared:.3f}")
print(f"  R² complet : {model_full.rsquared:.3f}")
print(
    f"  Amélioration : +{(model_full.rsquared - model_simple.rsquared) * 100:.1f} points"
)

# %% [markdown]
# ### Prédictions : cas contrefactuels (Profils A, B, C)

# %%
# Profil A : Homme, majorité, 14 ans d'études, employé, marié, 52 ans
profile_a = pd.DataFrame(
    [
        {
            "education": 14,
            "age": 52,
            "employed": 1,
            "married": 1,
            "female": 0,
            "minority": 0,
        }
    ]
)

pred_a = model_full.predict(profile_a).iloc[0]
print(f"Profil A (Homme, Majorité) : ${pred_a:,.0f} / an")

# %%
# Profil B : Femme, même caractéristiques que A
profile_b = profile_a.copy()
profile_b["female"] = 1

pred_b = model_full.predict(profile_b).iloc[0]
diff_ab = pred_a - pred_b

print(f"Profil B (Femme, Majorité) : ${pred_b:,.0f} / an")
print(f"Écart (Homme - Femme) : ${diff_ab:,.0f}")

# %%
# Profil C : Femme + minorité
profile_c = profile_b.copy()
profile_c["minority"] = 1

pred_c = model_full.predict(profile_c).iloc[0]
diff_ac = pred_a - pred_c
diff_bc = pred_b - pred_c

print(f"Profil C (Femme, Minorité) : ${pred_c:,.0f} / an")
print(f"Écart (Homme - Femme+Minorité) : ${diff_ac:,.0f}")
print(f"Écart (Femme - Femme+Minorité) : ${diff_bc:,.0f}")
