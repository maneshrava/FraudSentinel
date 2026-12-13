# Methodology and Reproducibility

This document records the implemented data preparation, model configurations, and evaluation protocols. Results belong in [Results and Analysis](results_and_analysis.md); the broader project narrative is in the [Final Technical Report](final_technical_report.md). There is no separate Phase 0 notebook in the current project tree; setup conventions are recorded in `AGENTS.md` and package pins in `requirements.txt`.

## 1. Dataset and target

The project reads `data/creditcard.csv` relative to the project root. Its verified shape is 284,807 rows by 31 columns: `Time`, `V1`–`V28`, `Amount`, and `Class`. `Class=1` denotes fraud and `Class=0` denotes legitimate activity. All columns are numeric; the 30 predictors are floating point and the target is integer. There are no missing values. `Time` is elapsed seconds from the first record, and V1–V28 are anonymized PCA-transformed features. The canonical dataset page describes two days of European cardholder transactions collected in September 2013 through a Worldline and Université Libre de Bruxelles research collaboration ([Kaggle dataset page](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud)). The project uses the supplied local CSV and does not download or replace it. The repository itself did not include source-attribution metadata; this audit did not compare the local file byte-for-byte with an independent download of the canonical copy.

The exact local-file SHA256 is `76274B691B16A6C49D3F159C883398E03CCD6D1EE12D9D8EE38F4B4B98551A89`. The notebooks verify the expected dimensions and class counts. Duplicate detection hashes complete rows to narrow candidate matches, then checks full-row equality. This avoids treating a hash collision as equality. No duplicate is deleted or silently down-weighted.

## 2. Group-safe partitioning and preprocessing

The approved Phase 3 split uses the first fold from `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)`. It contains 227,845 training rows (227,452 legitimate and 393 fraud) and 56,962 test rows (56,863 legitimate and 99 fraud). The group ID is derived from an exact complete-row match, including the label. The split has zero group overlap and preserves every source row. The test partition has subsequently been used in several project phases, so its results are retrospective and must not be described as an independent final estimate.

For Logistic Regression, `Time` and `Amount` are standardized. V1–V28 are left unchanged because they are already PCA-transformed. Scalers are fitted on the relevant training portion only, then applied to its validation or test rows. Later calibration and Phase 13 pipelines put the `ColumnTransformer` inside the model pipeline, so each calibration fold learns its own training-only scaler. The target is excluded from all predictor matrices.

No notebook applies random undersampling, SMOTE, or another resampling method. The implemented imbalance strategies are class weighting and threshold analysis. Although `imbalanced-learn` is pinned in `requirements.txt`, its samplers are not part of the executed experiments.

**Figure M1. Implemented preprocessing path.**

```mermaid
flowchart LR
    A[Supplied CSV] --> B[Validate schema, counts, missingness, SHA256]
    B --> C[Hash complete rows, confirm exact equality]
    C --> D[Assign duplicate-group IDs]
    D --> E[5-fold StratifiedGroupKFold, seed 42]
    E --> F[Outer training rows]
    E --> G[Held-out outer test]
    F --> H[Fit scaler on training rows: Time, Amount]
    H --> I[Pass V1-V28 unchanged]
    I --> J[Fit model]
    H --> K[Transform validation/test with fitted scaler]
```

**Figure M2. Group isolation.** Whole duplicate groups travel together; the number of groups assigned to each side is not an additional row-level split.

```mermaid
flowchart TB
    A[All source rows] --> B[Exact duplicate groups]
    B --> C{StratifiedGroupKFold<br/>n_splits=5, shuffle=true, seed=42}
    C --> D[First fold: outer test<br/>56,962 rows]
    C --> E[Other folds: outer train<br/>227,845 rows]
    D -.->|group IDs disjoint| E
```

## 3. Model configurations and rationale

All learned estimators use the approved feature set and random seed 42. The model comparison phases fit on the same training rows and report the same outer-test observations at the default 0.5 classification threshold. The detailed table is in [Results and Analysis](results_and_analysis.md#2-shared-outer-test-comparison-retrospective).

### 3.1 Dummy Classifier

`DummyClassifier(strategy="most_frequent")` predicts the majority class without using features. It is a reference point, not a fraud detector. It exposes the accuracy trap: on this dataset, a majority-only prediction is about 99.8% accurate while detecting no fraud.

### 3.2 Logistic Regression

For binary labels, Logistic Regression models the log odds as a linear function of features:

\[
\log\frac{P(Y=1\mid x)}{1-P(Y=1\mid x)}=\beta_0+\beta^T x,
\qquad P(Y=1\mid x)=\sigma(\beta_0+\beta^T x),
\]

where \(\sigma(z)=1/(1+e^{-z})\). The project uses `max_iter=1000`, `random_state=42`, and compares `class_weight=None` with `class_weight="balanced"`; other estimator parameters retain the installed Scikit-learn defaults. The balanced weights are inverse-frequency weights, \(w_c=n/(K n_c)\). Weighting emphasizes minority-class errors during fitting but can greatly increase the number of false alerts. The linear log-odds form is a useful baseline and comparatively simple to inspect, although anonymized PCA inputs limit business interpretation and linearity can underfit nonlinear structure.

### 3.3 Random Forest

The project uses `RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1)` with `class_weight=None` and `class_weight="balanced_subsample"`. A Random Forest fits randomized decision trees on bootstrap samples and aggregates their predictions, which can capture nonlinear interactions while reducing variance relative to a single tree. Class weighting changes the impurity/loss emphasis in tree construction; it does not resample the dataset. The forest is more computationally expensive here and its impurity-based feature importances are not causal explanations.

### 3.4 Histogram-based Gradient Boosting

The project uses `HistGradientBoostingClassifier(max_iter=200, learning_rate=0.1, max_leaf_nodes=31, l2_regularization=0.0, random_state=42, early_stopping=False)`, comparing no class weighting with `class_weight="balanced"`. Gradient boosting adds trees sequentially to reduce the current loss, approximately \(F_m(x)=F_{m-1}(x)+\eta h_m(x)\), where \(h_m\) is a new tree correction and \(\eta\) is the learning rate. With logistic loss, the current score is mapped to a probability by a sigmoid and each stage approximates a correction to that score. Histogram binning limits candidate split points. `max_iter`, `learning_rate`, and `max_leaf_nodes` control the number, step size, and complexity of additive trees. Disabling early stopping makes the configured 200 iterations run. The balanced model was selected for further evaluation based on training-only CV F1/AP and the chosen validation calibration method, not because it is universally superior.

**Figure M3. Training and evaluation roles.** The test set below is the original Phase 3 test and is now retrospective because it was reused in development.

```mermaid
flowchart LR
    A[Outer training partition] --> B[Fit preprocessing and candidate models]
    B --> C[Training-only CV and validation comparisons]
    C --> D[Candidate recommendation]
    E[Original outer test] --> F[Retrospective reporting only]
    E -.-> G[Excluded from Phase 12 selection]
```

## 4. Evaluation definitions

Fraud is the positive class. Confusion matrices use actual labels as rows and predicted labels as columns:

| | Predicted legitimate | Predicted fraud |
|---|---:|---:|
| Actual legitimate | TN | FP |
| Actual fraud | FN | TP |

\[
\text{Accuracy}=\frac{TP+TN}{N},\quad
\text{Precision}=\frac{TP}{TP+FP},\quad
\text{Recall}=\frac{TP}{TP+FN},
\]
\[
F_1=\frac{2\,\text{Precision}\,\text{Recall}}{\text{Precision}+\text{Recall}},\qquad
\text{Specificity}=\frac{TN}{TN+FP}.
\]

Precision measures the share of alerts that are fraud; recall measures the share of fraud cases detected; specificity measures the share of legitimate transactions correctly left unflagged. A false positive creates an unnecessary alert or review; a false negative is missed fraud. If a denominator is zero, the executed notebooks use `zero_division=0` or an explicit zero value.

Average Precision (AP) summarizes the precision–recall curve over score cutoffs; Scikit-learn’s non-interpolated AP is \(\sum_n (R_n-R_{n-1})P_n\), where \(P_n\) and \(R_n\) are precision and recall at each step. It is useful when the positive class is rare, but does not define a single operating point. ROC-AUC is the area under the receiver operating characteristic curve, which plots true-positive rate against false-positive rate. Neither AP nor ROC-AUC supplies a business threshold. Accuracy is included for context, never used alone.

## 5. Threshold procedures

For score \(p_i\) and threshold \(t\), the decision rule is fraud if \(p_i\ge t\). Decreasing \(t\) generally flags more rows, tends to increase recall, and tends to create more false positives; increasing it generally reduces alerts and can miss more fraud.

Phase 8 selected thresholds on one group-safe validation fold drawn from the original outer training partition. It used a grid from 0.001 to 0.999 in 0.001 increments, plus 0, 1, and 0.5. It selected the highest validation F1 (ties favor the higher threshold) and the most precise grid threshold reaching an illustrative 90% validation-recall target. Thresholds were frozen before refitting each candidate on all original outer-training rows. Phase 9/10 expanded threshold analysis to two seeds and five group-safe validation folds per seed. These procedures do not make the reused outer-test results prospective.

Phase 13 uses nested group-safe evaluation within the original outer-training partition. Each of five outer folds is held out for evaluation. Within each outer-fit portion, an inner group-safe validation fold selects illustrative precision-oriented (at least 75% recall), F1-maximizing, and 90%-recall thresholds. A calibrated model with five explicit group-safe calibration folds is fit within the relevant training portion. The chosen threshold is then applied once to the separate outer evaluation fold. Threshold selection, calibration, preprocessing, and evaluation rows therefore have distinct roles. The target percentages are analytical scenarios, not business requirements.

The nested Phase 13 protocol is illustrated in [Results and Analysis](results_and_analysis.md#8-phase-13-nested-operational-evaluation), where the outer evaluation role is shown explicitly.

## 6. Calibration procedures

Calibration maps model scores to probabilities whose empirical frequencies should align more closely with the assigned values. The Brier score is mean squared probability error, \(N^{-1}\sum_i(p_i-y_i)^2\); lower is better. Log loss is \(-N^{-1}\sum_i[y_i\log p_i+(1-y_i)\log(1-p_i)]\); it strongly penalizes confident errors. AP and ROC-AUC measure ranking, not calibration.

Phase 11 compares uncalibrated scores, sigmoid calibration, and isotonic calibration. `CalibratedClassifierCV` is configured with `ensemble=False` and five explicit `StratifiedGroupKFold` splits. The base estimator and its scaler are fit on calibration-training folds; out-of-fold scores fit the calibrator, then a base estimator is refit on the whole calibration-training partition. A separate validation fold selects isotonic or sigmoid using Brier score only (ties choose sigmoid). After the method is frozen, final calibrated candidates are fit on the original outer-training partition and the original outer test is scored for retrospective reporting.

Sigmoid calibration learns a smooth logistic mapping from estimator response to the observed label. Isotonic calibration learns a non-decreasing piecewise-constant mapping without assuming a sigmoid shape. Isotonic can fit more flexible patterns but can be unstable when validation data are sparse. Reliability diagrams bin predictions and compare mean predicted probability with the observed fraud fraction; bins near the high-probability tail can have very few observations.

Phase 13 also reports a logistic calibration diagnostic, \(\operatorname{logit}(Y)=\alpha+\beta\operatorname{logit}(p)\). Ideal calibration has intercept \(\alpha=0\) and slope \(\beta=1\): an intercept shift indicates systematic over- or underprediction, while a slope below one often indicates scores that are too extreme. These estimates can be unstable with few positive labels or near-separation, so they are descriptive rather than a deployment guarantee.

Phase 13 separately assesses raw and sigmoid Balanced Gradient Boosting predictions across its five outer folds and uses the pooled outer-OOF scores for calibration diagnostics. Those values are not interchangeable with Phase 11’s single validation split or retrospective outer-test values.

## 7. Implemented environment and reproducibility

The pinned versions below are in `requirements.txt` and were observed in the project `.venv` during the Phase 14 audit:

| Package | Pin / observed version |
|---|---:|
| Python | 3.14.6 |
| NumPy | 2.5.5 |
| Pandas | 3.1.2 |
| Matplotlib | 3.11.2 |
| Seaborn | 0.13.2 |
| Scikit-learn | 1.10.0 |
| Imbalanced-learn | 0.14.2 |
| Jupyter | 1.1.1 |
| ipykernel | 7.4.0 |

Random states are 42 throughout the initial split and model fits; Phase 10 robustness additionally uses seed 123. Group folds use `shuffle=True`. Notebook outputs exist for all 12 numbered notebooks and no stored code-cell errors were found during this documentation audit. This audit did not re-execute all notebooks. Phase 13B’s final notebook was independently run from the first cell to the last in a clean `.venv` kernel: all six code cells succeeded in 23 minutes 28 seconds. Its saved execution metadata records these cell wall times:

| Phase 13 notebook cell | Work | Execution time |
|---:|---|---:|
| 3 | Setup and data preparation | 44.25 s |
| 5 | Nested evaluation | 22 min 34 s |
| 6 | Threshold-policy summary | 0.03 s |
| 8 | Calibration diagnostics from reused OOF predictions | 1.64 s |
| 11 | Local inference/resource benchmark | 7.57 s |
| 13 | Proposed architecture diagrams | 0.49 s |
| **Total** | | **23 min 28 s** |

The local kernel runner emitted Windows Proactor event-loop fallback, IPython profile permission, and kernel TCP transport warnings; model cells reported no estimator warnings. See the Phase 13B section of the [Final Technical Report](final_technical_report.md#chapter-14-limitations-and-future-scope).

Reproduce one notebook by opening Jupyter with the project root as the working directory and running its cells in order. Notebooks rebuild their own needed variables; later notebooks do not rely on a previous notebook’s interactive kernel state. A full rerun of all notebooks is computationally expensive, particularly the Phase 10 calibration and Phase 13 nested evaluation; Phase 14 did not retrain models.

## 8. Application and live-demo reproducibility

The Phase 16 reusable pipeline serializes preprocessing, the balanced HistGradientBoosting estimator and sigmoid calibration as one inference artifact. It must be loaded with `src/fraud_detection/model_loader.py`; application startup does not retrain or refit preprocessing or calibration.

The FastAPI application starts after upgrading the database with Alembic. SQLite runtime data is stored under `runtime-data/` and is excluded from source control. The local frontend is started from `frontend/` with npm and uses `VITE_API_BASE_URL` to locate the API.

Phase 21 live demonstration sessions resample complete rows from `data/creditcard.csv`. The resampling preserves the exact `Time`, `V1`–`V28`, `Amount` schema and excludes `Class`. It does not alter feature values, use a synthetic second model or create probability scores. The backend passes resampled rows through `PredictionEngine.predict_frame()`, persists them as `DEMO` source records and reports measured batch-to-row inference time.

Live-session measurements are local application benchmark data, not a service-level or production latency claim. Reset is session-scoped and must not remove non-demo records.

Reproducibility baseline:

- 49 Python tests execute Phase 16–21 behavior.
- 6 Chromium Playwright tests verify application routes, real prediction integration and responsive behavior.
- Lint and production build commands must pass before sharing a portfolio build.
