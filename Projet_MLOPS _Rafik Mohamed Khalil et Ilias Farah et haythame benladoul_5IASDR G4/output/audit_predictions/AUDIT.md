# Audit des prédictions de FundFlow AI — 8 décembre 2026

## Résultat et portée

204 observations indépendantes, 34 par catégorie et 34 dates communes. 96 sorties nettes et 20 sorties exceptionnelles. La MAE du ratio est de 2,904 points, le F1 de direction de 0,693 et le F1 de risque de 0,294. Les trois sorties sont simultanément justes au sens du signe et des deux classes dans 59 cas sur 204. Ce critère ne garantit aucune précision particulière sur le montant. Les catégories d’une même semaine peuvent évoluer ensemble ; ces 204 observations ne constituent pas 204 semaines indépendantes.

## Preuve d’identité et de chronologie

Django utilise http://api:8000. L’audit a demandé les prédictions à son endpoint /api/v1/lab/predict en mode historique et a reconstruit la vérité terrain par catégorie à la date exacte J+7. Chaque identifiant de version renvoyé et chaque empreinte de source ont été contrôlés. Les SHA-256 du Parquet et des trois binaires dans le conteneur coïncident avec les fichiers locaux. Une seconde inférence vectorisée sur les fichiers locaux a retrouvé les 204 ratios et chacune des 408 sorties de classification, à la tolérance numérique de 10⁻⁶. Identifiant servi : 3563a3c374bb49a4, dérivé des octets des trois fichiers. L’application charge les joblib choisis par reports/quality_gate.json. Cet identifiant n’est pas un numéro de version du registre.

Les cibles exploitables proviennent de 2 130 lignes d’apprentissage, 540 de validation puis 204 de test. Dernières dates cibles respectives : 29/12/2023, 26/12/2025 et 20/11/2026. La première observation de test date du 02/01/2026, la dernière du 13/11/2026. Les masques portent à la fois sur J et J+7. Les retards et fenêtres décalées sont calculés dans chaque catégorie. Les 29 médianes d’imputation de chacun des trois pipelines concordent avec celles du train et chaque scaler a vu 2 130 lignes. Les six seuils Q10 ont été retrouvés sur le train. Ces contrôles et le code d’ajustement étayent l’isolation du test ; un fichier joblib seul ne certifie pas tout l’historique de son entraînement.

Particularité du protocole interne FLAML : la table est ordonnée par catégorie puis par date, sans tri chronologique global avant split_type=time. Le préprocesseur est ajusté sur le train entier avant ce holdout interne. Ainsi, le score de recherche interne ne démontre pas une validation temporelle stricte par semaine. Les fenêtres externes 2024–2025 et 2026 restent postérieures au train.

## Modèles effectivement utilisés

XGBoost, recette FLAML 15 s, utilise quatre arbres, max_leaves=12, learning_rate≈0,357, subsample≈0,605 et reg_lambda≈5,031. Régression logistique : class_weight=balanced, solveur lbfgs, max_iter=2000. Forêt de risque : 250 arbres, min_samples_leaf=2, class_weight=balanced, random_state=42. Les deux seuils de décision sont 0,5. Les scores sortent de predict_proba et restent non calibrés. Versions du conteneur : scikit-learn 1.9.1, XGBoost 2.1.4, FLAML 2.8.0, SHAP 0.54.1, LIME 0.2.0.1.

Le ColumnTransformer applique l’imputation médiane avec indicateurs de valeurs manquantes, puis StandardScaler sur le bloc numérique et OneHotEncoder avec catégories inconnues ignorées sur la catégorie. Variables réellement fournies : fund_count, net_assets_mad, market_share_pct, asset_weekly_pct, asset_monthly_pct, asset_annual_pct, performance_index, performance_weekly_pct, performance_monthly_pct, performance_annual_pct, source_year, gross_flow_mad, subscription_ratio_pct, redemption_ratio_pct, net_flow_ratio_pct, assets_per_fund_mad, net_flow_ratio_lag_1, net_flow_ratio_lag_2, net_flow_ratio_lag_3, net_flow_ratio_lag_4, net_flow_mean_4, net_flow_std_4, net_flow_mean_12, net_flow_std_12, outflow_frequency_12, history_rows, month, week_of_year, missing_source_count, category. Empreintes, paramètres complets et transformateurs figurent dans [artefacts.json](artefacts.json).

Vérité terrain : flux = souscriptions(J+7) − rachats(J+7) ; ratio = 100 × flux / actifs nets(J). La conversion prédite en MAD utilise ces mêmes actifs à J. Une sortie nette correspond à un flux < 0 ; un événement rare correspond à un ratio ≤ Q10 de la catégorie. Le backtest de l’interface code strictement < pour le Q10 ; aucune ligne du test ne tombe à égalité. La lecture hybride applique en premier le seuil du risque, puis celui de direction, sinon affiche une entrée attendue. Elle ne tient pas compte du signe de XGBoost et ne représente ni un vote des trois modèles ni une probabilité.


| Catégorie | Q10 du ratio (%) |
|---|---|
| Actions | -0,274 |
| Contractuel | -11,316 |
| Diversifiés | -0,405 |
| Monétaire | -5,583 |
| Obligations court terme | -4,176 |
| Obligations moyen et long terme | -1,845 |


## Mesures et baselines

Les erreurs de ratio sont en points de pourcentage. Le biais est prédit moins observé. Dans les fichiers, les fréquences se lisent entre 0 et 1. La persistance reprend le ratio observé à J. La baseline de prévalence émet le score constant appris sur le train puis applique le seuil 0,5. La seconde baseline annonce toujours une sortie ou un événement. Les matrices de confusion ont pour lignes la vérité et pour colonnes la prédiction, dans l’ordre 0 puis 1.


| model | mae | rmse | r2 | median_abs | mae_mad | bias_mad | bias | sign_accuracy | distinct |
|---|---|---|---|---|---|---|---|---|---|
| XGBoost | 2,904 | 5,208 | 0,238 | 1,062 | 2 730 595 696,427 | 132 877 449,990 | -0,224 | 0,520 | 49 |
| persistance | 4,902 | 9,112 | -1,334 | 1,618 | 4 728 240 730,072 | -307 523 677,638 | -0,686 | 0,490 | 204 |



| task | model | tn | fp | fn | tp | accuracy | precision | recall | f1 | balanced | roc_auc | pr_auc | average_precision | brier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| direction | modèle | 55 | 53 | 17 | 79 | 0,657 | 0,598 | 0,823 | 0,693 | 0,666 | 0,738 | 0,696 | 0,699 | 0,212 |
| direction | prévalence train | 108 | 0 | 96 | 0 | 0,529 | 0,000 | 0,000 | 0,000 | 0,500 | 0,500 | 0,735 | 0,471 | 0,249 |
| direction | toujours positif | 0 | 108 | 0 | 96 | 0,471 | 0,471 | 1,000 | 0,640 | 0,500 | 0,500 | 0,735 | 0,471 | 0,529 |
| risque | modèle | 175 | 9 | 15 | 5 | 0,882 | 0,357 | 0,250 | 0,294 | 0,601 | 0,729 | 0,280 | 0,308 | 0,143 |
| risque | prévalence train | 184 | 0 | 20 | 0 | 0,902 | 0,000 | 0,000 | 0,000 | 0,500 | 0,500 | 0,549 | 0,098 | 0,088 |
| risque | toujours positif | 0 | 184 | 0 | 20 | 0,098 | 0,098 | 1,000 | 0,179 | 0,500 | 0,500 | 0,549 | 0,098 | 0,902 |


PR-AUC désigne ici l’aire trapézoïdale. AP désigne la précision moyenne pondérée par les incréments de rappel. Pour les scores constants, l’interpolation trapézoïdale peut donner une aire artificiellement élevée ; lire l’AP avec la prévalence. Dans ce jeu, chaque catégorie comporte les deux classes ; pour une classe sans prédictions positives, la précision mathématique est indéfinie, affichée à 0 par convention dans le CSV (risque Contractuel notamment). Un Brier plus faible est préférable. Pour le risque, le score constant de prévalence obtient 0,088 contre 0,143 pour la forêt.

## Classement des catégories


| category | n | outflows | events | contradictions | contradiction_rate | coherence | all_correct | mae | direction | risque | rang_mae | rang_direction | rang_risque | rang_coherence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Actions | 34 | 20 | 7 | 21 | 0,618 | 0,382 | 0,235 | 0,468 | 0,750 | 0,364 | 2 | 2 | 3 | 5 |
| Contractuel | 34 | 17 | 2 | 17 | 0,500 | 0,500 | 0,294 | 6,927 | 0,684 | 0,000 | 6 | 4 | 4 | 3 |
| Diversifiés | 34 | 9 | 1 | 18 | 0,529 | 0,471 | 0,412 | 0,371 | 0,519 | 0,000 | 1 | 6 | 4 | 4 |
| Monétaire | 34 | 15 | 3 | 15 | 0,441 | 0,559 | 0,353 | 4,992 | 0,647 | 0,400 | 5 | 5 | 2 | 2 |
| Obligations court terme | 34 | 15 | 3 | 13 | 0,382 | 0,618 | 0,412 | 3,516 | 0,722 | 0,000 | 4 | 3 | 4 | 1 |
| Obligations moyen et long terme | 34 | 20 | 4 | 30 | 0,882 | 0,118 | 0,029 | 1,147 | 0,755 | 0,500 | 3 | 1 | 1 | 6 |


Le classement utilise la MAE croissante pour le montant, le F1 positif décroissant pour chaque classification et la proportion d’accord logique pour la cohérence. Les ex æquo partagent leur rang. Un R² négatif pour Actions malgré sa petite MAE reflète une faible dispersion de la cible. La persistance y obtient une MAE de 0,376 contre 0,468 pour XGBoost. Obligations CT a le meilleur R² (0,433). La forêt manque tous les événements en Contractuel (2), Diversifiés (1) et Obligations CT (3). Sur MLT, la direction retrouve 20 sorties sur 20 mais émet 13 fausses alertes. Interpréter ces petits effectifs avec prudence.

## Contradictions et sorties répétitives

114/204 contradictions entre signe et direction, soit 55,9 %. Un trio cohérent requiert le même sens pour XGBoost et la logistique et, en cas d’alerte exceptionnelle, une direction de sortie. XGBoost annonce 160 ratios positifs sur 204 (78,4 %), contre 108 réellement positifs (52,9 %). Son biais signé moyen est pourtant de −0,224 point : la fréquence de signes positifs et la moyenne des écarts mesurent deux phénomènes différents. Les 49 vecteurs de feuilles terminales observés donnent 49 ratios distincts ; 98 lignes donnent exactement +0,261912 %. Avec quatre arbres, des entrées différentes peuvent aboutir aux mêmes feuilles. Les écarts ne signalent pas un préprocesseur oublié. Le R² d’apprentissage de 0,145 et cette discrétisation sont compatibles avec un sous-ajustement ; ils ne démontrent pas que l’ajout d’arbres améliorerait la généralisation.

La régression estime un montant continu ; la logistique pondérée optimise une décision de classe. Quelques flux de grande amplitude peuvent déplacer la moyenne sans que la classe la plus fréquente change. La règle hybride donne priorité au risque mais peut afficher une sortie avec un montant positif. Les seuils sont reproductibles ; leur optimalité économique et la calibration ne sont pas établies.

- Actions, 2026-10-23 : ratio prédit 0,262 %, logistique 0,904 (sortie), ratio observé -0,432 %. Le signe correct vient de la logistique.

- Contractuel, 2026-09-18 : ratio prédit 1,003 %, logistique 0,729 (sortie), ratio observé -4,877 %. Le signe correct vient de la logistique.

- Monétaire, 2026-10-16 : ratio prédit 0,516 %, logistique 0,643 (sortie), ratio observé 2,085 %. Le signe correct vient de XGBoost.

- Actions, 20/11/2026 : prévision +0,262 %, direction sortie (0,824). Le 27/11 manque dans le jeu figé. La copie isolée de la veille contient depuis une sortie réelle de −159 992 330,89 MAD (−0,228388 %). Ce cas prospectif reste exclu des 204 mesures.

## Sélection des exemples

Classement a posteriori : priorité aux trois réponses justes et cohérentes, puis au signe, à la direction et au risque corrects, puis à la plus petite erreur absolue de ratio. « Réussite de la régression » signifie ici signe exact, avec erreur numérique affichée séparément. Pour les cinq pires, on trie par erreur absolue de ratio décroissante. Les montants peuvent conduire à un autre ordre. Les sélections entrée, sortie et événement rare imposent la classe réelle correspondante et une détection juste.

### 20 meilleurs


| category | date | actual | pred | error | error_mad | direction_ok | risk_ok | coherent |
|---|---|---|---|---|---|---|---|---|
| Actions | 2026-01-09 | 0,254 | 0,262 | 0,008 | 6 793 150,890 | 1 | 1 | True |
| Actions | 2026-11-13 | 0,194 | 0,262 | 0,068 | 48 445 323,907 | 1 | 1 | True |
| Actions | 2026-04-10 | 0,348 | 0,262 | 0,087 | 66 412 185,788 | 1 | 1 | True |
| Diversifiés | 2026-01-16 | 0,163 | 0,262 | 0,099 | 106 029 567,418 | 1 | 1 | True |
| Diversifiés | 2026-04-03 | 0,125 | 0,262 | 0,137 | 146 259 277,633 | 1 | 1 | True |
| Diversifiés | 2026-11-13 | 0,123 | 0,262 | 0,139 | 147 409 026,455 | 1 | 1 | True |
| Actions | 2026-07-03 | 0,118 | 0,262 | 0,144 | 109 943 511,217 | 1 | 1 | True |
| Diversifiés | 2026-09-04 | 0,108 | 0,262 | 0,154 | 173 907 678,288 | 1 | 1 | True |
| Monétaire | 2026-06-12 | -1,159 | -0,996 | 0,163 | 211 494 665,481 | 1 | 1 | True |
| Diversifiés | 2026-06-19 | 0,083 | 0,262 | 0,179 | 197 646 695,688 | 1 | 1 | True |
| Diversifiés | 2026-06-05 | 0,069 | 0,262 | 0,193 | 213 039 578,235 | 1 | 1 | True |
| Diversifiés | 2026-08-28 | 0,067 | 0,262 | 0,195 | 220 986 076,479 | 1 | 1 | True |
| Obligations court terme | 2026-02-27 | -0,116 | -0,343 | 0,226 | 291 066 519,384 | 1 | 1 | True |
| Actions | 2026-08-17 | 0,021 | 0,262 | 0,241 | 188 872 432,836 | 1 | 1 | True |
| Diversifiés | 2026-04-17 | 0,010 | 0,262 | 0,252 | 283 252 092,815 | 1 | 1 | True |
| Diversifiés | 2026-07-03 | 0,004 | 0,262 | 0,258 | 286 360 478,498 | 1 | 1 | True |
| Obligations court terme | 2026-02-20 | -1,171 | -0,880 | 0,291 | 378 124 773,490 | 1 | 1 | True |
| Obligations court terme | 2026-06-12 | -1,216 | -0,880 | 0,336 | 479 526 864,744 | 1 | 1 | True |
| Diversifiés | 2026-04-10 | 0,633 | 0,262 | 0,371 | 406 858 761,725 | 1 | 1 | True |
| Obligations court terme | 2026-02-13 | 0,661 | 0,262 | 0,399 | 515 378 839,072 | 1 | 1 | True |


### Meilleur par catégorie


| category | date | actual | pred | error | error_mad | direction_ok | risk_ok | coherent |
|---|---|---|---|---|---|---|---|---|
| Actions | 2026-01-09 | 0,254 | 0,262 | 0,008 | 6 793 150,890 | 1 | 1 | True |
| Diversifiés | 2026-01-16 | 0,163 | 0,262 | 0,099 | 106 029 567,418 | 1 | 1 | True |
| Monétaire | 2026-06-12 | -1,159 | -0,996 | 0,163 | 211 494 665,481 | 1 | 1 | True |
| Obligations court terme | 2026-02-27 | -0,116 | -0,343 | 0,226 | 291 066 519,384 | 1 | 1 | True |
| Contractuel | 2026-06-12 | -0,038 | -0,781 | 0,743 | 92 709 962,967 | 1 | 1 | True |
| Obligations moyen et long terme | 2026-01-02 | 2,372 | 3,877 | 1,505 | 5 384 613 707,673 | 1 | 1 | True |


### Cinq écarts les plus grands


| category | date | actual | pred | error | error_mad | direction_ok | risk_ok | coherent |
|---|---|---|---|---|---|---|---|---|
| Contractuel | 2026-03-06 | 25,918 | -1,161 | 27,080 | 3 214 181 124,881 | 1 | 1 | False |
| Contractuel | 2026-09-11 | 21,083 | 0,597 | 20,486 | 2 646 618 975,917 | 0 | 1 | False |
| Obligations court terme | 2026-04-17 | 18,795 | -0,007 | 18,803 | 22 921 087 174,559 | 0 | 1 | True |
| Contractuel | 2026-01-30 | 18,819 | 0,083 | 18,736 | 1 772 863 914,851 | 1 | 1 | True |
| Monétaire | 2026-01-02 | 20,140 | 36,327 | 16,187 | 14 539 247 312,045 | 1 | 1 | True |


## SHAP et LIME sur les cinq premiers

Appels des méthodes de l’application sur la régression. SHAP utilise une référence historique de la catégorie, au plus 32 lignes du train ; toutes les contributions et leurs signes sont disponibles dans [explications.json](explications.json). Les poids LIME portent sur les conditions discrétisées du substitut local (500 perturbations, jusqu’à 8 termes). Ils ne sont pas des variations marginales en MAD. L’API ne retourne pas l’intercept LIME. Un R² local faible limite toute lecture des poids.

### Actions · 2026-01-09

SHAP : référence 0,290879 %, estimation 0,261912 %, résidu après somme de toutes les contributions 0 point. Les cinq premières contributions sont week_of_year -0,06342 ; net_flow_ratio_lag_3 0,04955 ; net_flow_std_4 -0,03138 ; asset_monthly_pct 0,01899 ; net_flow_ratio_lag_1 -0,00223.

Pour cette catégorie et cette date, week_of_year abaisse le ratio prévu par rapport à la référence du modèle. Cette attribution locale ne prouve pas une cause financière.

LIME : fidélité locale 0,069. Coefficients du substitut : net_flow_std_4 <= 0.13 → -0,1362 ; 4.48 < asset_annual_pct <= 12.26 → 0,1276 ; 3.41 < performance_annual_pct <= 9.08 → 0,1165 ; net_flow_ratio_lag_1 > 0.20 → -0,1164 ; week_of_year <= 12.75 → 0,0909 ; performance_index > 627.28 → 0,0894 ; net_flow_mean_12 > 0.14 → -0,0858 ; assets_per_fund_mad > 400792863.88 → -0,0748.

### Actions · 2026-11-13

SHAP : référence 0,290879 %, estimation 0,261912 %, résidu après somme de toutes les contributions 0 point. Les cinq premières contributions sont performance_annual_pct -0,08947 ; asset_annual_pct 0,08899 ; net_flow_std_4 -0,03138 ; asset_monthly_pct 0,01899 ; week_of_year -0,01387.

Pour cette catégorie et cette date, performance_annual_pct abaisse le ratio prévu par rapport à la référence du modèle. Cette attribution locale ne prouve pas une cause financière.

LIME : fidélité locale 0,109. Coefficients du substitut : asset_annual_pct <= -2.50 → 0,2154 ; performance_annual_pct <= -3.01 → -0,1754 ; net_flow_ratio_lag_2 <= -0.09 → 0,1392 ; 0.01 < net_flow_ratio_lag_1 <= 0.20 → 0,1166 ; -0.08 < net_flow_ratio_lag_3 <= 0.10 → 0,1096 ; market_share_pct > 7.89 → 0,0959 ; 0.19 < net_flow_std_4 <= 0.46 → -0,0937 ; month > 8.00 → -0,0927.

### Actions · 2026-04-10

SHAP : référence 0,290879 %, estimation 0,261912 %, résidu après somme de toutes les contributions 0 point. Les cinq premières contributions sont performance_annual_pct -0,08947 ; asset_annual_pct 0,08899 ; net_flow_std_4 -0,03138 ; asset_monthly_pct 0,01899 ; week_of_year -0,01387.

Pour cette catégorie et cette date, performance_annual_pct abaisse le ratio prévu par rapport à la référence du modèle. Cette attribution locale ne prouve pas une cause financière.

LIME : fidélité locale 0,052. Coefficients du substitut : -2.50 < asset_annual_pct <= 4.48 → 0,1175 ; 0.19 < net_flow_std_4 <= 0.46 → -0,1157 ; assets_per_fund_mad > 400792863.88 → -0,0899 ; performance_index > 627.28 → 0,0836 ; -0.08 < net_flow_ratio_lag_3 <= 0.10 → 0,0797 ; net_flow_mean_12 <= -0.06 → 0,0738 ; market_share_pct > 7.89 → 0,0558 ; 12.75 < week_of_year <= 25.00 → -0,0501.

### Diversifiés · 2026-01-16

SHAP : référence 0,210384 %, estimation 0,261912 %, résidu après somme de toutes les contributions 0 point. Les cinq premières contributions sont asset_annual_pct 0,21377 ; performance_annual_pct -0,14315 ; net_flow_mean_12 -0,09128 ; week_of_year -0,06342 ; net_flow_std_4 0,05990.

Pour cette catégorie et cette date, asset_annual_pct relève le ratio prévu par rapport à la référence du modèle. Cette attribution locale ne prouve pas une cause financière.

LIME : fidélité locale 0,183. Coefficients du substitut : net_flow_std_4 > 0.69 → 0,3946 ; -0.29 < performance_annual_pct <= 1.70 → -0,2271 ; asset_monthly_pct > 1.27 → -0,1295 ; net_flow_ratio_lag_1 > 0.73 → -0,1230 ; 0.15 < net_flow_mean_12 <= 0.39 → 0,1083 ; performance_index > 523.15 → 0,1025 ; month <= 3.00 → 0,0996 ; 4.09 < asset_annual_pct <= 18.72 → 0,0892.

### Diversifiés · 2026-04-03

SHAP : référence 0,210384 %, estimation 0,261912 %, résidu après somme de toutes les contributions 0 point. Les cinq premières contributions sont asset_annual_pct 0,21377 ; performance_annual_pct -0,14315 ; net_flow_mean_12 -0,09128 ; week_of_year -0,06342 ; net_flow_std_4 0,05990.

Pour cette catégorie et cette date, asset_annual_pct relève le ratio prévu par rapport à la référence du modèle. Cette attribution locale ne prouve pas une cause financière.

LIME : fidélité locale 0,077. Coefficients du substitut : 0.10 < asset_annual_pct <= 4.09 → 0,2174 ; performance_annual_pct <= -0.29 → -0,1644 ; 0.36 < net_flow_std_4 <= 0.69 → -0,0987 ; performance_index > 523.15 → 0,0932 ; 0.71 < net_flow_std_12 <= 1.22 → -0,0888 ; 0.48 < asset_monthly_pct <= 1.27 → 0,0863 ; 237264044.44 < gross_flow_mad <= 835686024.63 → 0,0613 ; 0.04 < subscription_ratio_pct <= 0.32 → 0,0548.

## Fiches à reproduire devant le jury

Ouvrir /lab/, choisir Historique, sélectionner tous les modèles et les champs indiqués ci-dessous. Les cinq fiches pédagogiques couvrent des comportements distincts. Le tableau des cinq meilleurs cas numériques avec les trois sorties correctes figure plus haut. Toutes les dates des fiches sont sélectionnables dans les données que Django propose.

### Trois sorties correctes — Actions, 2026-01-09

Mode Historique · SHAP · cible 2026-01-16. Attendu à l’écran : 0,216 Mds MAD (0,262 %), direction « entrée ou neutre » (score 0,062), risque 0,276, lecture « entrée nette attendue ». Observé : 208 904 900,35 MAD (0,254 %), entrée ou neutre, classe de risque 0. Écart : 0,008249 point, soit 6 793 150,89 MAD. À dire : « La prévision est proche de l’entrée observée et les deux classifieurs indiquent correctement une absence de sortie et de risque exceptionnel. »

À montrer : la référence SHAP vaut 0,291 % ; la contribution principale est week_of_year (-0,063 point).

### Plus petite erreur numérique — Actions, 2026-07-10

Mode Historique · SHAP · cible 2026-07-17. Attendu à l’écran : 0,196 Mds MAD (0,262 %), direction « sortie » (score 0,751), risque 0,377, lecture « sortie nette attendue ». Observé : 199 617 540,45 MAD (0,267 %), entrée ou neutre, classe de risque 0. Écart : 0,004676 point, soit 3 501 274,86 MAD. À dire : « Le montant est très proche du réel, mais la direction annoncée est incorrecte. Une bonne précision en montant ne valide pas le classifieur. »

À montrer : la référence SHAP vaut 0,291 % ; la contribution principale est performance_annual_pct (-0,089 point).

### Sortie exceptionnelle détectée — Monétaire, 2026-09-25

Mode Historique · SHAP · cible 2026-10-02. Attendu à l’écran : -0,481 Mds MAD (-0,340 %), direction « sortie » (score 0,614), risque 0,549, lecture « sortie exceptionnelle potentielle ». Observé : -17 592 708 146,72 MAD (-12,419 %), sortie, classe de risque 1. Écart : 12,079312 point, soit 17 111 637 501,38 MAD. À dire : « La forêt détecte l’événement rare. Le signe de la régression est juste, mais elle sous-estime fortement l’ampleur du retrait. »

À montrer : la référence SHAP vaut 0,592 % ; la contribution principale est asset_annual_pct (-0,649 point).

### Sortie ordinaire correctement détectée — Monétaire, 2026-06-12

Mode Historique · SHAP · cible 2026-06-19. Attendu à l’écran : -1,295 Mds MAD (-0,996 %), direction « sortie » (score 0,621), risque 0,289, lecture « sortie nette attendue ». Observé : -1 506 708 821,48 MAD (-1,159 %), sortie, classe de risque 0. Écart : 0,162682 point, soit 211 494 665,48 MAD. À dire : « Les trois sorties sont compatibles : le modèle prévoit un retrait et la forêt le distingue correctement d’une sortie exceptionnelle. »

À montrer : la référence SHAP vaut 0,592 % ; la contribution principale est net_flow_ratio_lag_3 (-1,715 point).

### Meilleure fidélité LIME disponible — Obligations moyen et long terme, 2026-01-30

Mode Historique · LIME · cible 2026-02-06. Attendu à l’écran : -1,232 Mds MAD (-0,343 %), direction « sortie » (score 0,757), risque 0,280, lecture « sortie nette attendue ». Observé : 12 520 017 280,66 MAD (3,481 %), entrée ou neutre, classe de risque 0. Écart : 3,823614 point, soit 13 752 436 685,25 MAD. À dire : « Même le meilleur substitut local explique moins de 30 % de la variation pondérée du voisinage. J’utilise ce cas pour montrer la limite de LIME. »

Fidélité locale mesurée : 0,287.

Les 204 observations ont été soumises à LIME. 170 explications disponibles ; les 34 autres cas présentent des variables manquantes et la route applicative refuse l’explication. Aucune fidélité élevée observée (repère descriptif R² ≥ 0,70).

### Simulation et backtest

Simulation What-If · Monétaire · 20/11/2026. Saisir 24509096953 dans « Rachats simulés · MAD », laisser les autres modifications vides. Le montant prédit pour le 27/11 passe de +397,07 millions à −1 600,68 millions de MAD. Cette simulation compare deux entrées du modèle ; aucune observation réelle du scénario modifié n’existe.

Backtesting · Obligations court terme · Régression · 01/01/2026 au 20/11/2026. 34 lignes avec vérité à J+7, MAE 3,516 points, RMSE 5,411, R² 0,433. Cette catégorie a le meilleur R² du test ; ce choix illustratif ne modifie pas le modèle.

## Verdict et améliorations à étudier

XGBoost bat la persistance sur la MAE globale, mais sa résolution limitée et 52 % de signes justes fragilisent la lecture directionnelle. La logistique détecte 79 sorties sur 96 au prix de 53 fausses alertes. La forêt détecte 5 événements rares sur 20 et en manque 15 ; son F1 dépasse celui de la règle toujours positive, mais son score de Brier est moins bon que la prévalence constante. Réserver les scores à un usage exploratoire. Pour une future étude, effectuer une validation à origine glissante groupée par semaine, régler la complexité sur validation, vérifier la calibration et choisir les seuils selon les coûts d’erreur. Afficher explicitement les désaccords et la fidélité locale. Évaluer les modifications sur de futures publications encore intactes. Aucun ajustement de modèle n’a été réalisé pendant cet audit.

Les tableaux complets et les baselines par catégorie figurent dans [regression.csv](regression.csv), [classifications.csv](classifications.csv), [coherence.csv](coherence.csv) et [classements.csv](classements.csv). Les 204 lignes détaillées sont dans [observations.csv](observations.csv) ; les 114 désaccords dans [contradictions.csv](contradictions.csv). Les erreurs monétaires sont en MAD ; la latence est celle mesurée par FastAPI pour l’inférence, hors transport. Les coefficients et les chiffres du rapport sont arrondis pour la lecture.
