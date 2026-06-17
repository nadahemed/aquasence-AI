# Model Card: AquaSense AI Champion

## 1. Informations Générales
- **Nom du Modèle Champion :** XGBoost (ou ensemble XGBoost/RF basé sur les résultats du Sprint 5)
- **Version :** v1.0
- **Type de Modèle :** Classification Multi-classes (Functional, Needs Repair, Non-functional)
- **Auteurs :** Équipe AquaSense AI (MIG EHTP)

## 2. Performances Attendues
Basé sur les évaluations du jeu de validation (Sprint 5) :
- **F1-Macro :** $\geq$ 0.72
- **Recall ("needs repair") :** $\geq$ 0.65 (Critère d'acceptation métier atteint avec ajustement du seuil)
- **Accuracy globale :** ~80%
- **Latence d'inférence :** < 5 ms par pompe.

> **Justification du choix :** XGBoost offre un excellent compromis entre performance globale (F1-Macro supérieur), temps d'inférence très faible (adapté pour des appels API massifs), et interprétabilité (via Feature Importance) indispensable pour aiguiller les techniciens de maintenance au Maroc. L'utilisation d'un Soft Voting Ensemble apporte un gain mineur en F1 mais au prix d'une latence accrue, c'est pourquoi un modèle unique (XGBoost) est privilégié en production.

## 3. Données d'Entraînement
- **Source :** Données gouvernementales tanzaniennes (via DrivenData *Pump it Up*).
- **Taille :** 59 400 observations (Train set), 40 features (brutes).
- **Distribution cible originale :**
  - `functional` : ~54%
  - `non functional` : ~39%
  - `functional needs repair` : ~7%
- **Pré-traitement appliqué :** Imputation des valeurs nulles, encodage One-Hot (faible cardinalité), OrdinalEncoding (haute cardinalité), MinMaxScaler. Création de features géographiques et temporelles (âge de la pompe).

## 4. Biais Connus et Limites
- **Déséquilibre de classe majeur :** La classe *« needs repair »* (la plus importante pour la maintenance préventive) est très sous-représentée (7%). Le modèle a naturellement tendance à sous-prédire cette classe. L'utilisation de `class_weight` et l'ajustement du seuil (probabilité abaissée autour de 0.35) permettent de compenser, mais induisent plus de faux positifs.
- **Biais spatial :** Les régions fortement représentées dans le dataset obtiendront de meilleures prédictions que des bassins ruraux reculés moins renseignés.
- **Outliers non-naturels :** Les observations avec `construction_year = 0` ont dû être imputées, entraînant une marge d'erreur artificielle sur la feature dérivée `pump_age`.

## 5. Cas d'Usage Recommandé
- **Système d'Alerte Préventive :** Intégration à un dashboard de surveillance IoT. Chaque pompe remonte ses informations, le modèle score la probabilité de panne. Si la probabilité *"needs repair"* dépasse le seuil optimisé (ex: 0.35), une alerte est levée pour déclencher une inspection visuelle.

## 6. Précautions et Suivi
- Ne pas utiliser ce modèle pour commander automatiquement un remplacement de pompe (coût unitaire trop élevé) ; le modèle est une **aide à la décision** pour planifier les tournées des opérateurs.
- Surveiller le *data drift* : le modèle doit être ré-entraîné annuellement avec les nouvelles installations et réparations effectuées sur le réseau d'eau.
