# Feature engineering et labels

Le module `fundflow.data.features` trie les observations par catégorie et date, construit les ratios de flux à partir des colonnes sources, puis calcule les retards par rang de publication (1–4 observations), les moyennes/écarts-types des 4/12 publications précédentes, la fréquence historique des sorties et la saisonnalité. Le rang de publication évite de prétendre qu'une publication absente existe à J+7.

Le label de régression est `100 * (souscriptions - rachats à t+7 jours exacts) / actif_net(t)`. La jointure n'interpole rien et laisse la cible manquante quand la date exacte n'est pas publiée. La classe de sortie nette utilise le flux brut négatif. Le seuil du risque exceptionnel doit être appris sur les cibles du train seulement.

Les features d'une observation excluent la publication courante pour les statistiques roulantes. Les colonnes label/future/target sont rejetées par la liste de features. À compléter avant mise en production : évolutions d'actif, variables globales calculées sans fuite et tests de coupure temporelle sur tous les blocs du pipeline.
