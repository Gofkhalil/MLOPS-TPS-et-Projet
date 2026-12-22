import h2o
import pandas as pd
import shap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from h2o.automl import H2OAutoML
from sklearn.model_selection import train_test_split

# Connexion H2O
h2o.init(url='http://127.0.0.1:54321')

# Charger les donnees
df = pd.read_csv('data/transactions.csv')

tr, te = train_test_split(df, test_size=0.25, random_state=42)

htr = h2o.H2OFrame(tr)
hte = h2o.H2OFrame(te)

for f in (htr, hte):
    f['fraude'] = f['fraude'].asfactor()

# AutoML
aml = H2OAutoML(
    max_models=10,
    seed=42,
    exclude_algos=['DeepLearning'],
    sort_metric='AUC'
)

aml.train(y='fraude', training_frame=htr)

# Choisir le meilleur GBM au lieu de XGBoost
m = aml.get_best_model(algorithm='gbm')

if m is None:
    raise RuntimeError("Aucun modele GBM disponible dans AutoML")

print('Modele explique :', m.model_id)

# Importance des variables
print(
    m.varimp(use_pandas=True)[['variable', 'scaled_importance']]
    .round(3)
    .to_string(index=False)
)

# Cas de Mme Benali
cas = h2o.H2OFrame(pd.DataFrame([{
    'montant': 1800.0,
    'anciennete': 30,
    'freq_24h': 4,
    'nuit': 1
}]))

# Contributions SHAP locales
contrib = m.predict_contributions(cas).as_data_frame().round(3)

print('Mme Benali (log-cote) :', contrib.iloc[0].to_dict())

print(
    'P(fraude) =',
    round(m.predict(cas).as_data_frame()['p1'][0], 3)
)

# Contributions SHAP globales
c = m.predict_contributions(hte.drop('fraude')).as_data_frame()

X = te.drop(columns='fraude')

e = shap.Explanation(
    values=c[X.columns].values,
    base_values=c['BiasTerm'].values,
    data=X.values,
    feature_names=list(X.columns)
)

# Graphique
shap.plots.beeswarm(e, show=False)

plt.savefig(
    'reports/h2o_shap.png',
    dpi=110,
    bbox_inches='tight'
)

plt.close()

print('Graphique ecrit')
