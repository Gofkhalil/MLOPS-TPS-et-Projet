"""Composer le rapport à partir des sorties de l'audit et afficher les tableaux de démonstration."""
from pathlib import Path
import json
import pandas as pd

out=Path(__file__).parent
def load(n):return json.loads((out/(n+".json")).read_text(encoding="utf8"))
def frame(n):return pd.read_csv(out/(n+".csv"))
def f(x,n=3):return f"{x:,.{n}f}".replace(","," ").replace(".",",")
def table(df):
    cols=df.columns
    return "\n"+"| "+" | ".join(cols)+" |\n|"+"|".join(["---"]*len(cols))+"|\n"+"\n".join("| "+" | ".join(f(v) if isinstance(v,float) else str(v) for v in row)+" |" for row in df.itertuples(index=False,name=None))+"\n"
def txt(s): report.append(s)
def ref(c,day):return d[(d.category==c)&(d.date==day)].iloc[0]
def direction(v):return "sortie" if v else "entrée ou neutre"
d=frame("observations"); reg=frame("regression"); cl=frame("classifications"); coh=frame("coherence")
a=load("artefacts");xai=load("explications");sel=load("selections");report=[]
txt("# Audit des prédictions de FundFlow AI — 8 décembre 2026")
txt("## Résultat et portée")
txt("204 observations indépendantes, 34 par catégorie et 34 dates communes. 96 sorties nettes et 20 sorties exceptionnelles. La MAE du ratio est de 2,904 points, le F1 de direction de 0,693 et le F1 de risque de 0,294. Les trois sorties sont simultanément justes au sens du signe et des deux classes dans 59 cas sur 204. Ce critère ne garantit aucune précision particulière sur le montant. Les catégories d’une même semaine peuvent évoluer ensemble ; ces 204 observations ne constituent pas 204 semaines indépendantes.")
txt("## Preuve d’identité et de chronologie")
txt("Django utilise http://api:8000. L’audit a demandé les prédictions à son endpoint /api/v1/lab/predict en mode historique et a reconstruit la vérité terrain par catégorie à la date exacte J+7. Chaque identifiant de version renvoyé et chaque empreinte de source ont été contrôlés. Les SHA-256 du Parquet et des trois binaires dans le conteneur coïncident avec les fichiers locaux. Une seconde inférence vectorisée sur les fichiers locaux a retrouvé les 204 ratios et chacune des 408 sorties de classification, à la tolérance numérique de 10⁻⁶. Identifiant servi : 3563a3c374bb49a4, dérivé des octets des trois fichiers. L’application charge les joblib choisis par reports/quality_gate.json. Cet identifiant n’est pas un numéro de version du registre.")
txt("Les cibles exploitables proviennent de 2 130 lignes d’apprentissage, 540 de validation puis 204 de test. Dernières dates cibles respectives : 29/12/2023, 26/12/2025 et 20/11/2026. La première observation de test date du 02/01/2026, la dernière du 13/11/2026. Les masques portent à la fois sur J et J+7. Les retards et fenêtres décalées sont calculés dans chaque catégorie. Les 29 médianes d’imputation de chacun des trois pipelines concordent avec celles du train et chaque scaler a vu 2 130 lignes. Les six seuils Q10 ont été retrouvés sur le train. Ces contrôles et le code d’ajustement étayent l’isolation du test ; un fichier joblib seul ne certifie pas tout l’historique de son entraînement.")
txt("Particularité du protocole interne FLAML : la table est ordonnée par catégorie puis par date, sans tri chronologique global avant split_type=time. Le préprocesseur est ajusté sur le train entier avant ce holdout interne. Ainsi, le score de recherche interne ne démontre pas une validation temporelle stricte par semaine. Les fenêtres externes 2024–2025 et 2026 restent postérieures au train.")
txt("## Modèles effectivement utilisés")
txt("XGBoost, recette FLAML 15 s, utilise quatre arbres, max_leaves=12, learning_rate≈0,357, subsample≈0,605 et reg_lambda≈5,031. Régression logistique : class_weight=balanced, solveur lbfgs, max_iter=2000. Forêt de risque : 250 arbres, min_samples_leaf=2, class_weight=balanced, random_state=42. Les deux seuils de décision sont 0,5. Les scores sortent de predict_proba et restent non calibrés. Versions du conteneur : scikit-learn 1.9.1, XGBoost 2.1.4, FLAML 2.8.0, SHAP 0.54.1, LIME 0.2.0.1.")
txt("Le ColumnTransformer applique l’imputation médiane avec indicateurs de valeurs manquantes, puis StandardScaler sur le bloc numérique et OneHotEncoder avec catégories inconnues ignorées sur la catégorie. Variables réellement fournies : "+", ".join(a["features"])+". Empreintes, paramètres complets et transformateurs figurent dans [artefacts.json](artefacts.json).")
txt("Vérité terrain : flux = souscriptions(J+7) − rachats(J+7) ; ratio = 100 × flux / actifs nets(J). La conversion prédite en MAD utilise ces mêmes actifs à J. Une sortie nette correspond à un flux < 0 ; un événement rare correspond à un ratio ≤ Q10 de la catégorie. Le backtest de l’interface code strictement < pour le Q10 ; aucune ligne du test ne tombe à égalité. La lecture hybride applique en premier le seuil du risque, puis celui de direction, sinon affiche une entrée attendue. Elle ne tient pas compte du signe de XGBoost et ne représente ni un vote des trois modèles ni une probabilité.")
txt(table(pd.DataFrame(a["q10"].items(),columns=["Catégorie","Q10 du ratio (%)"])))
txt("## Mesures et baselines")
txt("Les erreurs de ratio sont en points de pourcentage. Le biais est prédit moins observé. Dans les fichiers, les fréquences se lisent entre 0 et 1. La persistance reprend le ratio observé à J. La baseline de prévalence émet le score constant appris sur le train puis applique le seuil 0,5. La seconde baseline annonce toujours une sortie ou un événement. Les matrices de confusion ont pour lignes la vérité et pour colonnes la prédiction, dans l’ordre 0 puis 1.")
txt(table(reg[reg.category=="Global"][["model","mae","rmse","r2","median_abs","mae_mad","bias_mad","bias","sign_accuracy","distinct"]]))
txt(table(cl[cl.category=="Global"][["task","model","tn","fp","fn","tp","accuracy","precision","recall","f1","balanced","roc_auc","pr_auc","average_precision","brier"]]))
txt("PR-AUC désigne ici l’aire trapézoïdale. AP désigne la précision moyenne pondérée par les incréments de rappel. Pour les scores constants, l’interpolation trapézoïdale peut donner une aire artificiellement élevée ; lire l’AP avec la prévalence. Dans ce jeu, chaque catégorie comporte les deux classes ; pour une classe sans prédictions positives, la précision mathématique est indéfinie, affichée à 0 par convention dans le CSV (risque Contractuel notamment). Un Brier plus faible est préférable. Pour le risque, le score constant de prévalence obtient 0,088 contre 0,143 pour la forêt.")
txt("## Classement des catégories")
rr=reg[reg.model=="XGBoost"].set_index("category"); cc=cl[cl.model=="modèle"].pivot(index="category",columns="task",values="f1")
rank=coh.set_index("category").join(rr.mae).join(cc).drop(index="Global")
for key in ["mae","direction","risque","coherence"]:rank["rang_"+key]=rank[key].rank(ascending=key=="mae",method="min").astype(int)
txt(table(rank.reset_index()));rank.to_csv(out/"classements.csv",encoding="utf-8-sig")
txt("Le classement utilise la MAE croissante pour le montant, le F1 positif décroissant pour chaque classification et la proportion d’accord logique pour la cohérence. Les ex æquo partagent leur rang. Un R² négatif pour Actions malgré sa petite MAE reflète une faible dispersion de la cible. La persistance y obtient une MAE de 0,376 contre 0,468 pour XGBoost. Obligations CT a le meilleur R² (0,433). La forêt manque tous les événements en Contractuel (2), Diversifiés (1) et Obligations CT (3). Sur MLT, la direction retrouve 20 sorties sur 20 mais émet 13 fausses alertes. Interpréter ces petits effectifs avec prudence.")
txt("## Contradictions et sorties répétitives")
txt("114/204 contradictions entre signe et direction, soit 55,9 %. Un trio cohérent requiert le même sens pour XGBoost et la logistique et, en cas d’alerte exceptionnelle, une direction de sortie. XGBoost annonce 160 ratios positifs sur 204 (78,4 %), contre 108 réellement positifs (52,9 %). Son biais signé moyen est pourtant de −0,224 point : la fréquence de signes positifs et la moyenne des écarts mesurent deux phénomènes différents. Les 49 vecteurs de feuilles terminales observés donnent 49 ratios distincts ; 98 lignes donnent exactement +0,261912 %. Avec quatre arbres, des entrées différentes peuvent aboutir aux mêmes feuilles. Les écarts ne signalent pas un préprocesseur oublié. Le R² d’apprentissage de 0,145 et cette discrétisation sont compatibles avec un sous-ajustement ; ils ne démontrent pas que l’ajout d’arbres améliorerait la généralisation.")
txt("La régression estime un montant continu ; la logistique pondérée optimise une décision de classe. Quelques flux de grande amplitude peuvent déplacer la moyenne sans que la classe la plus fréquente change. La règle hybride donne priorité au risque mais peut afficher une sortie avec un montant positif. Les seuils sont reproductibles ; leur optimalité économique et la calibration ne sont pas établies.")
for row in load("cas_signales"):
    if "actual" in row:
        txt(f"- {row['category']}, {row['date']} : ratio prédit {f(row['pred'])} %, logistique {f(row['direction_score'])} (sortie), ratio observé {f(row['actual'])} %. Le signe correct vient de "+("XGBoost." if row["sign_ok"] else "la logistique."))
    else:
        txt("- Actions, 20/11/2026 : prévision +0,262 %, direction sortie (0,824). Le 27/11 manque dans le jeu figé. La copie isolée de la veille contient depuis une sortie réelle de −159 992 330,89 MAD (−0,228388 %). Ce cas prospectif reste exclu des 204 mesures.")
txt("## Sélection des exemples")
txt("Classement a posteriori : priorité aux trois réponses justes et cohérentes, puis au signe, à la direction et au risque corrects, puis à la plus petite erreur absolue de ratio. « Réussite de la régression » signifie ici signe exact, avec erreur numérique affichée séparément. Pour les cinq pires, on trie par erreur absolue de ratio décroissante. Les montants peuvent conduire à un autre ordre. Les sélections entrée, sortie et événement rare imposent la classe réelle correspondante et une détection juste.")
for title,file in [("20 meilleurs","top20"),("Meilleur par catégorie","meilleur_par_categorie"),("Cinq écarts les plus grands","pires5")]:
    txt("### "+title);txt(table(frame(file)[["category","date","actual","pred","error","error_mad","direction_ok","risk_ok","coherent"]]))
txt("## SHAP et LIME sur les cinq premiers")
txt("Appels des méthodes de l’application sur la régression. SHAP utilise une référence historique de la catégorie, au plus 32 lignes du train ; toutes les contributions et leurs signes sont disponibles dans [explications.json](explications.json). Les poids LIME portent sur les conditions discrétisées du substitut local (500 perturbations, jusqu’à 8 termes). Ils ne sont pas des variations marginales en MAD. L’API ne retourne pas l’intercept LIME. Un R² local faible limite toute lecture des poids.")
for row in frame("top20").head(5).itertuples():
    e=xai[row.category+"|"+row.date];h=e["shap"];l=e["lime"]
    txt(f"### {row.category} · {row.date}")
    txt(f"SHAP : référence {f(h['baseline'],6)} %, estimation {f(h['prediction'],6)} %, résidu après somme de toutes les contributions {h['residual']:.2g} point. Les cinq premières contributions sont "+" ; ".join(i["name"]+" "+f(i["value"],5) for i in h["contributions"][:5])+".")
    highest=h["contributions"][0];txt(f"Pour cette catégorie et cette date, {highest['name']} "+("relève" if highest["value"]>0 else "abaisse")+" le ratio prévu par rapport à la référence du modèle. Cette attribution locale ne prouve pas une cause financière.")
    txt("LIME : fidélité locale "+f(l["fidelity"])+". Coefficients du substitut : "+" ; ".join(i["name"]+" → "+f(i["value"],4) for i in l["contributions"])+".")
txt("## Fiches à reproduire devant le jury")
txt("Ouvrir /lab/, choisir Historique, sélectionner tous les modèles et les champs indiqués ci-dessous. Les cinq fiches pédagogiques couvrent des comportements distincts. Le tableau des cinq meilleurs cas numériques avec les trois sorties correctes figure plus haut. Toutes les dates des fiches sont sélectionnables dans les données que Django propose.")
lime=max((v["lime"]["fidelity"],k) for k,v in xai.items() if v.get("lime",{}).get("available"))
c,day=lime[1].split("|")
choices=[("Trois sorties correctes",sel["global"],"SHAP","La prévision est proche de l’entrée observée et les deux classifieurs indiquent correctement une absence de sortie et de risque exceptionnel."),
("Plus petite erreur numérique",sel["régression"],"SHAP","Le montant est très proche du réel, mais la direction annoncée est incorrecte. Une bonne précision en montant ne valide pas le classifieur."),
("Sortie exceptionnelle détectée",sel["exceptionnelle"],"SHAP","La forêt détecte l’événement rare. Le signe de la régression est juste, mais elle sous-estime fortement l’ampleur du retrait."),
("Sortie ordinaire correctement détectée",sel["sortie"],"SHAP","Les trois sorties sont compatibles : le modèle prévoit un retrait et la forêt le distingue correctement d’une sortie exceptionnelle."),
("Meilleure fidélité LIME disponible",ref(c,day),"LIME","Même le meilleur substitut local explique moins de 30 % de la variation pondérée du voisinage. J’utilise ce cas pour montrer la limite de LIME.")]
demo=[]
for title,v,method,speech in choices:
    c,day=v["category"],v["date"];r=ref(c,day);key=c+"|"+day;e=xai[key]
    assert e["selectable"] and e[method.lower()]["available"]
    txt(f"### {title} — {c}, {day}")
    txt(f"Mode Historique · {method} · cible {r.target}. Attendu à l’écran : {f(r.pred_mad/1e9)} Mds MAD ({f(r.pred)} %), direction « {r.ui_direction} » (score {f(r.direction_score)}), risque {f(r.risk_score)}, lecture « {r.hybrid} ». Observé : {f(r.actual_mad,2)} MAD ({f(r.actual)} %), {direction(r.actual_direction)}, classe de risque {r.actual_risk}. Écart : {f(r.error,6)} point, soit {f(r.error_mad,2)} MAD. À dire : « {speech} »")
    if method=="SHAP":
        h=e["shap"];i=h["contributions"][0];txt(f"À montrer : la référence SHAP vaut {f(h['baseline'])} % ; la contribution principale est {i['name']} ({f(i['value'])} point).")
    else:txt("Fidélité locale mesurée : "+f(lime[0])+".")
    demo.append(r)
txt("Les 204 observations ont été soumises à LIME. 170 explications disponibles ; les 34 autres cas présentent des variables manquantes et la route applicative refuse l’explication. Aucune fidélité élevée observée (repère descriptif R² ≥ 0,70).")
txt("### Simulation et backtest")
txt("Simulation What-If · Monétaire · 20/11/2026. Saisir 24509096953 dans « Rachats simulés · MAD », laisser les autres modifications vides. Le montant prédit pour le 27/11 passe de +397,07 millions à −1 600,68 millions de MAD. Cette simulation compare deux entrées du modèle ; aucune observation réelle du scénario modifié n’existe.")
txt("Backtesting · Obligations court terme · Régression · 01/01/2026 au 20/11/2026. 34 lignes avec vérité à J+7, MAE 3,516 points, RMSE 5,411, R² 0,433. Cette catégorie a le meilleur R² du test ; ce choix illustratif ne modifie pas le modèle.")
txt("## Verdict et améliorations à étudier")
txt("XGBoost bat la persistance sur la MAE globale, mais sa résolution limitée et 52 % de signes justes fragilisent la lecture directionnelle. La logistique détecte 79 sorties sur 96 au prix de 53 fausses alertes. La forêt détecte 5 événements rares sur 20 et en manque 15 ; son F1 dépasse celui de la règle toujours positive, mais son score de Brier est moins bon que la prévalence constante. Réserver les scores à un usage exploratoire. Pour une future étude, effectuer une validation à origine glissante groupée par semaine, régler la complexité sur validation, vérifier la calibration et choisir les seuils selon les coûts d’erreur. Afficher explicitement les désaccords et la fidélité locale. Évaluer les modifications sur de futures publications encore intactes. Aucun ajustement de modèle n’a été réalisé pendant cet audit.")
txt("Les tableaux complets et les baselines par catégorie figurent dans [regression.csv](regression.csv), [classifications.csv](classifications.csv), [coherence.csv](coherence.csv) et [classements.csv](classements.csv). Les 204 lignes détaillées sont dans [observations.csv](observations.csv) ; les 114 désaccords dans [contradictions.csv](contradictions.csv). Les erreurs monétaires sont en MAD ; la latence est celle mesurée par FastAPI pour l’inférence, hors transport. Les coefficients et les chiffres du rapport sont arrondis pour la lecture.")
(out/"AUDIT.md").write_text("\n\n".join(report)+"\n",encoding="utf8")
display=["category","date","target","pred","actual","pred_mad","actual_mad","error","error_mad","direction_score","risk_score"]
print("Cinq fiches de démonstration");print(pd.DataFrame(demo)[display].round(4).to_string(index=False))
print("Cinq meilleurs exemples stricts");print(frame("top20").head(5)[display].round(4).to_string(index=False))

