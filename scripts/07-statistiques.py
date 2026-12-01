# %% [markdown]
# # Statistiques
#
# **Objectifs d'apprentissage :**
# - Découvrir les principales bibliothèques d'analyse statistique
# - Apprendre à réaliser et interpréter des analyse bi et multivariées
# - Jeter un œil aux regressions (coucou V.T.) linéaires et logistiques
#
# Cas d'application : comprendre les déterminants du 1/ revenu annuel (inégalités économiques) ; 2/ vote Harris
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

# NOTE : En réalité on pourrait affiner avec ** pour p < 0.01 ou * pour p < 0.05,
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

# F : Variation entre groupes / Variation dans le groupe (ie inter vs intra)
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
# # Revenu selon minorité
# print("Revenu annuel selon statut de minorité :")
# income_by_minority = df.groupby("minority")["annual_income"].agg(
#     ["mean", "median", "count"]
# )
# income_by_minority.index = ["Majorité (0)", "Minorité (1)"]
# print(income_by_minority)

# # Test ANOVA
# f_stat, p = f_oneway(
#     df[df["minority"] == 0]["annual_income"], df[df["minority"] == 1]["annual_income"]
# )
# print(f"\nTest ANOVA F = {f_stat:.2f}, p = {p:.2e}")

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
print(
    f"Significatif : {'Oui ***' if p < 0.001 else 'Oui **' if p < 0.01 else 'Oui *' if p < 0.05 else 'Non'}"
)

# %% [markdown]
# ## 4. Regression linéaire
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
# ### Prédictions (Profils A, B, C)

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
# # Profil B : Femme, même caractéristiques que A
# profile_b = profile_a.copy()
# profile_b["female"] = 1

# pred_b = model_full.predict(profile_b).iloc[0]
# diff_ab = pred_a - pred_b

# print(f"Profil B (Femme, Majorité) : ${pred_b:,.0f} / an")
# print(f"Écart (Homme - Femme) : ${diff_ab:,.0f}")

# %%
# # Profil C : Femme + minorité
# profile_c = profile_b.copy()
# profile_c["minority"] = 1

# pred_c = model_full.predict(profile_c).iloc[0]
# diff_ac = pred_a - pred_c
# diff_bc = pred_b - pred_c

# print(f"Profil C (Femme, Minorité) : ${pred_c:,.0f} / an")
# print(f"Écart (Homme - Femme+Minorité) : ${diff_ac:,.0f}")
# print(f"Écart (Femme - Femme+Minorité) : ${diff_bc:,.0f}")

# %% [markdown]
# ## 5. Régression Logistique
#
# **Pourquoi ?**
#
# En sciences sociales et politique, beaucoup de questions importantes concernent des variables catégorielles, des **résultats binaires** ou ordinaux :
# - **Vote** : Candidat A vs B
# - Participation politique (oui/non)
# - Approbation présidentielle (d'accord/pas d'accord) -> possible cas ordinal si plus précis
# - Affiliation partisane (Dem/Rep)
#
# **Pourquoi pas une régression linéaire classique (OLS) ?**
# 1. **Prédictions nonsensiques** : OLS peut prédire probas < 0 ou > 1
# 2. **Non-linéarité** : L'effet tend à « s'aplatir » aux extrêmes (0 et 1)
# 3. **Violation d'hypothèses** : Hétéroscédasticité du résidu (Var = P*(1-P))
#
# **Solution** : Régression Logistique (GLM avec fonction logit)
# - Garantit prédictions entre 0 et 1
# - Interprétation en termes d'**Odds Ratios** (OR)
# - Courbe en S caractéristique (S-curve)

# %% [markdown]
# ### Données : ANES 2024 - Vote Presidential
#
# **Cas d'application** : Prédire le vote pour Harris vs Trump selon :
# - `ideology` : placement idéologique (1=libéral, 7=conservateur)
# - `age` : âge du répondant
# - `sex` : indicateur femme/homme
# - `educ` : niveau d'éducation (1-5)

# %%
# Charger des données avec pandas depuis une URL
data_url = "https://raw.githubusercontent.com/datamisc/ts-2024/main/data.csv"
anes_data = pd.read_csv(data_url, compression="gzip", low_memory=False)

# Sélectionner un sous ensemble de  variables et renommer
my_vars = [
    "V241043",  # intention de vote 1=Harris, 2=Trump
    "V241458x",  # age
    "V241550",  # sex 1=Male, 2=Female
    "V241465x",  # éducation 1-5
    "V241177",  # idéologie 1-7
]

df = anes_data[my_vars]
df.columns = ["vote_int", "age", "sex", "educ", "ideology"]


# Nettoyage
df = df[
    (df["age"] >= 18) & (df["ideology"].between(1, 7)) & (df["educ"].between(1, 5))
].copy()

# Recoder sex en Male/Female
df["sex"] = df["sex"].map({1: "Male", 2: "Female"})

# Échantillon deux-partis (harris vs Trump uniquement)
two_party = df[df["vote_int"].isin([1, 2])].copy()
two_party["vote_harris"] = (two_party["vote_int"] == 1).astype(int)

two_party

# %% [markdown]
# ### Modèle logistique simple : Vote ~ Idéologie
#
# **Formule** :
# ```
# log-odds(Harris) = β₀ + β₁ × idéologie
# P(Harris=1) = 1 / (1 + e^(-(β₀ + β₁ × idéologie)))
# ```
#
# **Interprétation attendue** :
# - β₁ **négatif** : idéologie > conservatism > moins de chances Harris
# - Exponentiated : OR = e^β₁ < 1 (odds multiplicateur < 1)

# %%
# Modèle logistique simple
formula_logit_simple = "vote_harris ~ ideology"
logit_model_simple = smf.logit(formula=formula_logit_simple, data=two_party).fit()

print("=" * 70)
print("RÉGRESSION LOGISTIQUE SIMPLE : Vote ~ Idéologie")
print("=" * 70)
print(logit_model_simple.summary())
print("\n")
print("=" * 30, "version summary2", "=" * 30)
print(logit_model_simple.summary2())

# %% [markdown]
# ### Odds Ratios : Interprétation intuitive
#
# Les coefficients de la régression logistique représentent les **log-odds**. On **exponentie** pour obtenir les **Odds Ratios** :
#
# **Interprétation** :
# - OR = 1.0 : Pas d'effet
# - OR > 1.0 : Augmente la probabilité
# - OR < 1.0 : Diminue la probabilité
# - Formule de % : (OR - 1) × 100% = % de changement en odds

# %%
# Calculer les Odds Ratios et les p-values
or_simple = pd.DataFrame(
    {
        "Log-Odds (β)": logit_model_simple.params,
        "Odds Ratio (e^β)": np.exp(logit_model_simple.params),
        "p-value": logit_model_simple.pvalues,
    }
)

print("\n" + "=" * 70)
print("ODDS RATIOS")
print("=" * 70)
print(or_simple.round(3))
print()
print("Interprétation de 'ideology' :")
ideo_or = np.exp(logit_model_simple.params["ideology"])
ideo_pct = (ideo_or - 1) * 100
print(
    f"  Chaque point plus conservateur (idéo+1) multiplie les odds Harris par {ideo_or:.3f}"
)
print(f"  Soit une baisse de {-ideo_pct:.2f}% de chances de voter Harris")

# %% [markdown]
# ### Prédictions : Courbe S (S-curve) de probabilités
#
# **Question** : « Quelle est la probabilité de voter Harris selon le placement idéologique ? »
#
# La courbe caractéristique en S (sigmoïde) montre :
# - **Pente maximale au milieu** : où l'idéologie compte le plus
# - **Pentes faibles aux extrêmes** : effet « plafonné »
# - **Probas toujours dans [0,1]** : contrairement à OLS

# %%
# Créer une grille de prédictions (plage idéologique : 1-7)
ideo_range = np.linspace(1, 7, 100)
pred_grid_logit = pd.DataFrame({"ideology": ideo_range})

# Générer les probabilités prédites
pred_grid_logit["prob_harris"] = logit_model_simple.predict(pred_grid_logit)

# Visualisation
fig, ax = plt.subplots(figsize=(10, 6))

ax.plot(
    pred_grid_logit["ideology"],
    pred_grid_logit["prob_harris"],
    linewidth=2.5,
    color="#2b5c8f",
    label="Probabilité prédite",
)

# Ajouter une ligne de référence à 0.5 (seuil)
ax.axhline(y=0.5, color="gray", linestyle="--", alpha=0.5, label="Seuil 50%")


ax.set_xlabel("Idéologie (1=Libéral, 7=Conservateur)")
ax.set_ylabel("P(Vote pour Harris)")
ax.set_title(
    "Courbe S : Probabilité de voter Harris selon l'idéologie (ANES 2024)",
    fontsize=13,
    fontweight="bold",
)
ax.set_ylim([0, 1])
ax.set_xlim([1, 7])
ax.grid(alpha=0.3)
ax.legend()

plt.tight_layout()
plt.show()

# %% [markdown]
# ### Modèle logistique complet : Avec plusieurs prédicteurs
#
# Comme avec OLS, on peut ajouter des variables de contrôle (âge, genre, éducation).
# Les Odds Ratios s'interprètent « toutes choses égales par ailleurs ».

# %%
# NOTE : educ n'est en vrai pas une variable continue linéaire,
# il faudrait la passer en variable catégorielle (dummies) pour un modèle plus correct.
# Mais on va rester simple pour l'instant. (exemple avec plus bas)

# %%
# Modèle avec plusieurs prédicteurs
formula_logit_full = "vote_harris ~ ideology + age + sex + educ"
logit_model_full = smf.logit(formula=formula_logit_full, data=two_party).fit()

print("\n" + "=" * 70)
print("RÉGRESSION LOGISTIQUE COMPLÈTE : Vote ~ Idéologie + Age + Sex + Educ")
print("=" * 70)
print(logit_model_full.summary())

# Résumé avec Odds Ratios
print("\n" + "=" * 70)
print("ODDS RATIOS (Toutes choses égales par ailleurs)")
print("=" * 70)

or_full = pd.DataFrame(
    {
        "Log-Odds (β)": logit_model_full.params,
        "Odds Ratio (e^β)": np.exp(logit_model_full.params),
        "p-value": logit_model_full.pvalues,
    }
)

print(or_full.round(3))

# %% [markdown]
# ### Prédictions : profils types
#
# Quelle probabilité de voter Harris pour différents profils d'électeurs ?

# %%
# Profils d'exemple
profiles_logit = pd.DataFrame(
    [
        {
            "ideology": 2,
            "age": 35,
            "sex": "Male",
            "educ": 4,
            "name": "Homme progressiste, 35 ans, BAC+2",
        },
        {
            "ideology": 4,
            "age": 50,
            "sex": "Female",
            "educ": 3,
            "name": "Femme centriste, 50 ans, BAC",
        },
        {
            "ideology": 6,
            "age": 65,
            "sex": "Male",
            "educ": 5,
            "name": "Homme conservateur, 65 ans, licence+",
        },
    ]
)

# Prédire les probabilités
probs = logit_model_full.predict(profiles_logit)

print("\n" + "=" * 70)
print("PRÉDICTIONS : Probabilité de voter Harris pour différents profils")
print("=" * 70)
print()

for idx, row in profiles_logit.iterrows():
    prob = probs.iloc[idx]
    print(f"{row['name']:45} → P(Harris) = {prob:.1%}")

# %%
# Exemple en précisant la référence pour la variable catégorielle 'sex'
# Changeons la référence pour 'sex' à "Male" pour interpréter
# les coefficients par rapport aux hommes.

# Modèle avec plusieurs prédicteurs
formula_logit_full = (
    'vote_harris ~ ideology + age + C(sex, Treatment(reference="Male")) + C(educ)'
)
logit_model_full = smf.logit(formula=formula_logit_full, data=two_party).fit()

print("\n" + "=" * 70)
print("RÉGRESSION LOGISTIQUE COMPLÈTE : Vote ~ Idéologie + Âge + Sexe + Éducation")
print("=" * 70)
print(logit_model_full.summary())

# Résumé avec Odds Ratios
print("\n" + "=" * 70)
print("ODDS RATIOS (Toutes choses égales par ailleurs)")
print("=" * 70)

or_full = pd.DataFrame(
    {
        "Log-Odds (β)": logit_model_full.params,
        "Odds Ratio (e^β)": np.exp(logit_model_full.params),
        "p-value": logit_model_full.pvalues,
    }
)

print(or_full.round(3))

# %%
# NOTE :
# Modèle numérique : educ: 0.3445  (p = 0.000)
# 1 coefficient unique pour educ
# Assume : chaque point d'éducation = même effet (+0.3445 log-odds)
# Relation LINÉAIRE forcée

# Modèle CATÉGORIEL (C(educ))
# 4 coefficients distincts (niveau 1 = référence)
# Chaque niveau a son propre effet
# Montre l'effet NON-linéaire (et seuils significativité)

# %% [markdown]
# ## Test autre bibliothèque

# %%
# #!pip install -U pyshs

# %%
import pyshs

# %%
pyshs.regression_logistique(
    two_party,
    "vote_harris",
    ["ideology"],
)

# %%
res = pyshs.regression_logistique(
    two_party,
    "vote_harris",
    ["ideology", "age", "sex", "educ"],
)
res


# %%
print(res)
