# Credit Card Fraud Detection: Final Technical Report

**Project scope:** Phases 0–13B  
**Environment audited:** Windows, Python 3.14.6, project `.venv`  
**Recommendation:** Balanced Histogram-based Gradient Boosting with sigmoid calibration for further evaluation  
**Deployment status:** **Not ready for deployment**

This report synthesizes the actual code and saved outputs in `notebooks/01_data_understanding.ipynb` through `notebooks/12_operational_evaluation.ipynb`. Its metric tables label the underlying evaluation regime. In particular, shared outer-test results are retrospective because the same test partition was reused during development. See [Methodology](methodology.md), [Results and Analysis](results_and_analysis.md), and [Deployment and Monitoring](deployment_and_monitoring.md) for reproducibility details and additional tables.

## Chapter 1 — Introduction

Credit card fraud detection is a rare-event classification problem: a system must rank or classify a small number of fraudulent transactions among a much larger volume of legitimate activity. The learning objective is not simply to maximize the share of correct classifications. A majority-class predictor can be highly accurate while failing to detect any fraud.

This project studies whether standard supervised classifiers can distinguish fraud from legitimate rows in a supplied, anonymized two-day transaction dataset. Its objectives are to understand the data, establish a simple baseline, compare linear and tree-based models, quantify imbalance and threshold trade-offs, assess probability calibration, and test a nested group-safe evaluation protocol. The project is learning-focused and reproducible; it does not implement a real transaction-scoring service.

The implemented approach preserves source rows, groups exact duplicates during splitting, fits scaling on training rows only, compares fixed model configurations, and evaluates precision, recall, F1, specificity, AP, ROC-AUC, confusion matrices, and probability losses where appropriate. Expected outcomes were evidence about model behavior and a candidate for further study, not a production-ready detector.

**Figure P1. Project workflow and evidence boundary.**

```mermaid
flowchart LR
    A[Supplied transaction CSV] --> B[Understand labels, features, duplicates]
    B --> C[Group-safe train/test partition]
    C --> D[Baseline and fixed model comparisons]
    D --> E[Training-only CV, threshold and calibration studies]
    E --> F[Phase 12 candidate recommendation]
    F --> G[Phase 13 nested group-safe evaluation]
    G --> H[Operational evidence and limitations]
    H --> I[Not ready for deployment]
    C -. reused during development .-> J[Outer-test results are retrospective]
```

## Chapter 2 — Dataset Understanding

The local source is `data/creditcard.csv`. The canonical Kaggle page describes transactions by European cardholders during September 2013 and a collection and analysis collaboration between Worldline and the Machine Learning Group at Université Libre de Bruxelles (ULB) [1]. The repository did not contain source-attribution metadata, and this audit did not compare the supplied file with an independent download; the citation provides dataset context rather than byte-level provenance. The project itself works with the supplied CSV and does not download another copy.

The table has 284,807 rows and 31 columns. It contains 30 numeric predictors and an integer target, `Class`. The predictors are `Time`, 28 anonymized PCA components (`V1`–`V28`), and `Amount`. `Time` records elapsed seconds from the first observed transaction; it is not a calendar timestamp. `Class=1` denotes fraud and `Class=0` legitimate activity. The local file contains 284,315 legitimate records and 492 fraud records, a fraud prevalence of 0.172749%. There are no missing values.

![Two-panel chart of transaction counts and percentages for legitimate and fraud classes](figures/class_distribution.png)

*Figure E1. The executed Phase 1 class-distribution figure. The percentage panel keeps the 0.173% fraud share visible despite the count imbalance.*

EDA reports 1,081 exact repeated occurrences beyond the first copies and 1,854 total rows belonging to repeated-value groups. These rows form 773 distinct groups: 760 groups labeled legitimate and 13 labeled fraud. There are 32 fraud rows among all duplicate-group members. The project does not delete duplicates because exact repetition does not prove a repeated source row is invalid or economically redundant.

`Time` spans 0–172,792 seconds, or 48 hours. `Amount` is strongly right-skewed: mean 88.35, median 22.00, standard deviation 250.12, and maximum 25,691.16. Fraud amounts have mean 122.21 but median 9.25; legitimate amounts have mean 88.29 and median 22.00. V1–V28 have no direct business interpretation in the notebooks because they are anonymized PCA-transformed values. EDA highlights V17, V14, V12, V10, and V16 among the V-features with the largest absolute Pearson correlation with `Class`; this is descriptive association, not causation or feature selection.

The roughly 0.17% fraud prevalence makes accuracy deceptive. A predictor that labels every row legitimate would be correct on 99.827251% of the full dataset while detecting zero fraud. Chapter 5 and the [results tables](results_and_analysis.md) put this baseline alongside models that trade false positives against false negatives.

## Chapter 3 — Data Preprocessing

The preprocessing notebooks validate the expected schema, class counts, missingness, and dataset integrity. The exact local CSV SHA256 is `76274B691B16A6C49D3F159C883398E03CCD6D1EE12D9D8EE38F4B4B98551A89`. All rows are retained. Exact row hashes narrow duplicate candidates, and a full-row equality comparison assigns duplicate-group identifiers.

The approved Phase 3 split takes the first fold from `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)`: 227,845 training rows (393 fraud) and 56,962 outer-test rows (99 fraud). No exact duplicate group crosses the split. Random group stratification prevents exact copies from appearing on both sides; it does not establish time-forward generalization.

Only `Time` and `Amount` are standardized for models that need scaling. `StandardScaler` learns its moments from the fitting rows and then transforms validation or test rows. V1–V28 pass through unchanged. The target is excluded from features. During calibration and cross-validation, the transformation is contained inside the estimator pipeline so that each fit learns preprocessing only from its own training fold. No undersampling, SMOTE, or other resampling is performed.

## Chapter 4 — Methodology and Model Development

The project develops four model types. Full configurations are listed in [Methodology](methodology.md#3-model-configurations-and-rationale).

1. **Dummy Classifier.** `strategy="most_frequent"` predicts the majority class and ignores features. It supplies a meaningful floor for class-imbalanced classification. Its weakness is fundamental: fraud recall is zero.
2. **Logistic Regression.** The model estimates fraud log odds as a linear function of features and maps them to probabilities with the logistic sigmoid. The project compares unweighted and inverse-frequency `class_weight="balanced"` fits, using `max_iter=1000` and seed 42. It is a useful, relatively simple baseline but cannot represent arbitrary nonlinear decision boundaries. Class weighting raises minority-class influence, which can increase false alarms substantially.
3. **Random Forest.** The project fits 300 randomized decision trees (`n_estimators=300`, `random_state=42`, `n_jobs=-1`), comparing no class weights with `balanced_subsample`. Bootstrap sampling and random feature selection produce diverse trees whose predictions are aggregated. The method captures nonlinear effects but costs more to fit, and impurity feature importance is not causal interpretation.
4. **Histogram-based Gradient Boosting.** `HistGradientBoostingClassifier` uses 200 sequential boosting iterations, learning rate 0.1, at most 31 leaves per tree, no L2 leaf regularization, no early stopping, and seed 42. The project compares no weights with `class_weight="balanced"`. Sequential additive trees can model nonlinear interactions; histogram bins reduce split-search work. Its behavior depends on iteration count, step size, tree complexity, and class weighting.

Class weighting changes the training objective rather than the source-row count. No models use undersampling or SMOTE despite `imbalanced-learn` being pinned in the environment. The experiments use fixed model settings rather than a broad hyperparameter search.

## Chapter 5 — Model Evaluation

Fraud is the positive class. For the confusion matrix, rows are actual classes and columns are predicted classes. True positives (TP) are detected fraud; false negatives (FN) are missed fraud; false positives (FP) are legitimate rows flagged for review; true negatives (TN) are legitimate rows correctly left unflagged.

Accuracy is \((TP+TN)/N\). Precision is \(TP/(TP+FP)\), recall is \(TP/(TP+FN)\), F1 is the harmonic mean \(2PR/(P+R)\), and specificity is \(TN/(TN+FP)\). Precision captures alert reliability, recall captures fraud coverage, and specificity captures legitimate transaction rejection avoidance. Average Precision (AP) summarizes the precision–recall curve; ROC-AUC summarizes ranking across false-positive and true-positive rates. Brier score and log loss assess probability quality rather than classification threshold quality.

Accuracy is misleading when 99.827% of rows are legitimate. The Dummy model achieves 99.8262% accuracy on the outer test while missing all 99 frauds. For this reason the notebooks report precision, recall, F1, confusion counts, and AP as well as accuracy. The outer-test model comparison appears in [Results and Analysis](results_and_analysis.md#2-shared-outer-test-comparison-retrospective); it is explicitly retrospective.

## Chapter 6 — Model Comparison

On the reused outer test at the default threshold, standard Random Forest has precision 0.952381 and F1 0.874317, while Balanced Gradient Boosting has precision 0.912088 and F1 0.873684. The difference in F1 is small on this one held-out sample; neither is an independent confirmation. Balanced Gradient Boosting has the highest AP in the seven-model table (0.875985), while standard Random Forest produces fewer false positives (4 vs. 8) and misses 19 frauds instead of 16. Balanced Logistic Regression catches 94 of 99 frauds but makes 1,296 false alerts. These values illustrate that “best” depends on missed-fraud cost and review capacity.

The training-only ten-fold study later reports mean F1 0.8667 and AP 0.8504 for Balanced Gradient Boosting, compared with RF mean F1 0.8502 and AP 0.8417. Balanced Gradient Boosting also averages about 2.24 seconds to fit per fold, compared with about 49.03 seconds for the RF in that study. RF F1 has a lower fold SD, so Gradient Boosting does not dominate every stability dimension. These cross-validation results, rather than the repeatedly reused test score, support its shortlisting.

**Figure P2. Phase 12 candidate decision.**

```mermaid
flowchart TB
    A[Phase 10: 10 group-safe training-only folds] --> B[Compare mean F1, AP, spread, FP/FN, fit time]
    C[Phase 11: training-only calibration validation] --> D[Choose calibration by validation Brier]
    B --> E[Balanced Gradient Boosting leads mean F1 and AP]
    D --> F[Sigmoid chosen for Balanced Gradient Boosting]
    E --> G[Phase 12 recommends candidate for further evaluation]
    F --> G
    G --> H[Phase 13 nested group-safe evaluation]
    H --> I[Not a universal winner; not production approved]
```

## Chapter 7 — Threshold Optimization

Probability scores do not make an alert decision until a threshold is chosen. For threshold \(t\), the notebooks predict fraud when \(p\ge t\). Decreasing the threshold tends to flag more rows, raising recall and FP workload; increasing it tends to lower alert count while potentially missing more fraud.

Phase 8 uses a group-safe validation partition from outer-training data to select F1 and illustrative 90%-recall thresholds. It freezes those values before refitting on all outer-training rows. Phase 9/10 examine threshold behavior across folds. Phase 13 uses nested group-safe evaluation to separate threshold choice from outer-fold evaluation. All operating targets (including 75% and 90% recall) are hypothetical; there is no business-approved threshold, fraud-cost function, or review-capacity limit.

Phase 10 shows threshold instability: Balanced Gradient Boosting F1 thresholds have mean 0.710, SD 0.308, range 0.194–0.989; recall thresholds have mean 0.008, SD 0.026, range 0–0.083. Phase 13’s nested 90%-recall policy reaches the target in four of five Balanced Gradient Boosting outer folds, but averages 5,536.6 false positives per fold and precision 0.0216. A recall target alone is therefore not an operational policy.

The Phase 10 cross-validation is training-only, but Phase 8/9 later report frozen-threshold outcomes on the repeatedly inspected original outer test. These test outcomes are not independent final estimates. Detailed distinctions are tabulated in [Results and Analysis](results_and_analysis.md#3-phase-8-validation-threshold-selection-and-test-transfer).

## Chapter 8 — Robustness and Generalization

Phase 10 uses two random seeds (42 and 123), each with five group-safe validation folds inside the outer-training partition. For every fold, the validation side contains 45,569 rows and 78–79 frauds; the fitting side contains 182,276 rows and 314–315 frauds. Each row is used for validation once per seed, duplicate groups remain intact, and the original outer test is excluded.

The mean and sample standard deviation across the ten folds are useful summaries of observed variation, not confidence intervals. Balanced Gradient Boosting mean F1 is 0.8667 ± 0.0369 and AP 0.8504 ± 0.0423; RF mean F1 is 0.8502 ± 0.0286 and AP 0.8417 ± 0.0434; Balanced Logistic Regression mean F1 is 0.1187 ± 0.0099 and AP 0.7162 ± 0.0442. The RF is steadier by F1 SD, while Gradient Boosting has higher mean F1/AP. This is evidence for continued evaluation, not proof of deployment generalization.

The robustness notebook reports mean in-sample training F1/AP of 1.000/1.000 for both Random Forest and Balanced Gradient Boosting, versus validation F1/AP of 0.8502/0.8417 and 0.8667/0.8504. This gap is consistent with overfitting or the expected optimism of in-sample scores, but does not establish a cause because train and validation rows differ.

Phase 13 adds a five-fold nested group-safe evaluation for thresholds and calibration on the same Phase 3 outer-training portion. Its fold metrics show that selected operating points vary materially. Both cross-validation approaches are random rather than chronological. Since the dataset spans only 48 hours, they do not establish seasonal, monthly, or future-period performance.

## Chapter 9 — Probability Calibration

Calibration asks whether predictions assigned probability \(p\) occur as fraud at approximately rate \(p\) over groups of comparable cases. Brier score is the mean squared probability error; log loss is the mean negative log likelihood. Lower values are better. Reliability diagrams compare average probability with observed fraud fraction by bin. Discrimination concerns ordering; AP and ROC-AUC evaluate ranking and may stay similar after a monotone calibration map changes the probability scale.

Phase 11 evaluates sigmoid and isotonic calibration on one training-only validation fold. By validation Brier, it selects isotonic for Balanced Logistic Regression and Random Forest, and sigmoid for Balanced Gradient Boosting. For the latter, validation Brier changes from 0.000412 (raw) to 0.000399 (sigmoid), and log loss from 0.004144 to 0.002591; AP and ROC-AUC are unchanged at the displayed precision. Its retrospective outer-test results improve Brier from 0.000374 to 0.000362 and log loss from 0.003318 to 0.002435.

Phase 13 supplies a separate pooled outer-OOF analysis: raw-to-sigmoid Brier 0.000405→0.000396 and log loss 0.004375→0.002755, with AP 0.850303→0.850308. These figures differ from Phase 11 because the evaluation predictions and splits differ. The Phase 13 regression-style calibration estimates move from intercept/slope −1.3254/0.4535 to 0.0150/1.0941. There are only 393 frauds in the underlying outer-training partition, so reliability bins and calibration regressions are data-limited; long-term stability is not established.

## Chapter 10 — Final Model Selection

Phase 12 performs no new model fits and does not use outer-test results for selection. It audits the Phase 10 training-only cross-validation and Phase 11 training-only calibration validation. The recommendation is **Balanced Gradient Boosting with sigmoid calibration for further evaluation** because it has the highest mean F1 and AP among the three finalists, a modest per-fold fitting time, and a small validation calibration-loss improvement. Random Forest has higher default precision and a lower F1 standard deviation; Logistic Regression offers high recall only at a much larger false-alert burden.

This is not a universal winner. The results depend on the 48-hour sample, a fixed 0.5 default for cross-validation comparisons, hypothetical threshold scenarios, limited fraud counts, and absent business costs. The candidate is selected for further study, not as an approved fraud policy or production model.

## Chapter 11 — Operational Evaluation

Phase 13 evaluates inner-selected policies on separate group-safe outer folds. Balanced Gradient Boosting’s F1 policy averages precision 0.9283, recall 0.8092, F1 0.8633, AP 0.8502, five FP, and 15 FN per outer fold. Its precision-oriented scenario averages precision 0.9602 and recall 0.7736 (2.6 FP and 17.8 FN per fold). Its illustrative 90%-recall policy averages 0.9312 recall but precision 0.0216 and 5,536.6 FP per fold. The high-recall policy would require an explicit review-capacity and customer-impact decision.

The Phase 13B clean-kernel local benchmark reports single-row median latency 7.3969 ms and p95 10.8894 ms, batch throughput 188,395.9 rows/second at 8,192 rows, and in-memory serialization size 8,065,204 bytes. Peak process working set is 862.4 MiB across training and evaluation, not inference-only memory. The model was deserialized from memory for measurement; no artifact was written. These are local CPU/DataFrame microbenchmarks, not a service-level result.

## Chapter 12 Proposed Deployment Architecture

The Phase 13 notebook proposes a future production architecture. It is distinct from the local application implemented in later phases. A production prototype would still need to validate input schema and numeric ranges, apply the versioned fitted preprocessing, generate and calibrate scores, compare scores with an approved policy threshold, route uncertain/high-risk cases to human review, and log model version, score, action, latency and eventual label. Batch replay or shadow scoring remains a defensible local operating experiment because the data is static and no authorization-time latency requirement or feature contract is provided.

The proposed scoring-flow diagram is in [Deployment and Monitoring](deployment_and_monitoring.md#1-intended-future-scoring-flow), Figure D1. The design is not implemented.

## Chapter 13 — Monitoring and Retraining

The proposed monitoring plan covers schema validity, missingness and finite values, feature and score distributions, alert volume, delayed-label precision/recall/AP and calibration, latency/errors/resource use, model versions, and human-review outcomes. Population Stability Index and distribution tests can signal changes for investigation, but drift alone is not proof that detection quality has degraded. Review outcomes are selected by the alert policy, so they can create selective-label bias.

Any retraining process should use mature labels, record feature availability times, split chronologically, and maintain a group-aware duplicate policy. A challenger should be evaluated on a later untouched time window with agreed costs and thresholds before approval. Version records should bind the model, preprocessing, calibration method, threshold policy, data window, code and package versions, seeds, and evaluation report. A rollback route and owner must be defined before a canary. None of these operational mechanisms is implemented here.

## Chapter 14 Limitations and Future Scope

The dataset covers only two days (48 hours), has only 492 fraud labels, and provides no calendar timestamps. It cannot establish temporal generalization, seasonality, changing tactics, delayed label behavior, or long-run calibration stability. V1–V28 are anonymized PCA components with limited interpretability. No independent external dataset or later-period cohort was evaluated.

Exact duplicate rows were kept and group-isolated, but duplicate identities may reflect source collection semantics that are not documented. The original outer test was reused across Phases 7–11; reported test metrics are retrospective and have selection-bias risk. Phase 13 improves threshold/evaluation separation but remains random group-safe validation within the same outer-training sample.

There is no approved threshold, business cost function, fraud-loss estimate, alert-volume capacity, or staffed human-review workflow. No real transaction stream, online feature service, real-time SLO, concurrent load or production data contract was tested. Local benchmarks are hardware- and load-dependent. The saved model artifact exists for local research and live demo use, but no production deployment, authentication, security review, privacy assessment or operational rollback process exists. The project should not be described as production-ready.

Future work requires later and more representative labeled data, temporal validation, business-approved FP/FN costs and capacity constraints, prospective calibration monitoring, external validation, documented human review, online feature contracts, security/privacy controls, and target-hardware load testing. Sampling methods could be studied in a separate leakage-safe experiment, but they were not implemented in the current notebooks.

## Chapter 15 — Conclusion

The project built a reproducible notebook sequence for data understanding, group-safe preprocessing, baseline and fixed model comparisons, threshold studies, repeated cross-validation, calibration, model selection, and operational assessment. It showed why high accuracy is inadequate for rare fraud, how class weighting shifts the precision–recall balance, and why threshold selection must be separated from evaluation. Training-only CV and nested evaluation favor Balanced Gradient Boosting on mean F1/AP, while a standard Random Forest can achieve higher default precision and lower fold F1 variability. Sigmoid calibration improves the selected Gradient Boosting candidate’s probability losses in the reported validation and pooled OOF analyses.

Balanced Gradient Boosting with sigmoid calibration is therefore the recommended candidate for further evaluation, not a universally superior model or a deployed solution. The project’s strongest remaining needs are temporal and external validation, approved costs and alert capacity, calibration monitoring, human review, and operational and security evidence. **Deployment readiness remains: Not ready for deployment.**

## Chapter 16 — Implemented Application Through Phase 21

The experimental project has subsequently been extended into a local, working application. Phase 16 packages the balanced HistGradientBoosting pipeline, fitted preprocessing and sigmoid calibrator for reusable inference. Phase 17 exposes health, single prediction, batch prediction and model metadata through FastAPI. Phase 18 adds SQLite persistence and Alembic migrations for model versions, transactions, predictions, alerts and audit logs. Phase 19 adds a React dashboard. Phase 20 adds Playwright end-to-end verification and responsive QA. Phase 21 adds a backend-controlled Live Fraud Intelligence simulator.

The live demo resamples complete 30-feature vectors from the supplied CSV and sends them through the saved Phase 16 pipeline. It does not pass `Class`, retrain a model, hardcode probabilities or generate confirmed-fraud labels. Records are marked `DEMO` and `SIMULATED TRANSACTION`. They are linked to a demo session and can be reset without deleting unrelated transaction history.

Application evidence is separate from experiment evidence. A local demo session is not temporal validation, an independent test set or evidence of production generalization. The live page reports actual model outputs and measured inference durations only.

The implementation adds 49 Python tests and 6 Playwright browser tests in the verified baseline. The frontend is lint-clean and the production build succeeds. These results do not establish deployment readiness.

## References

1. Machine Learning Group, Université Libre de Bruxelles (ULB), “Credit Card Fraud Detection,” Kaggle dataset page. [https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud).

The formulas and model descriptions above explain the implementations in this project; no additional empirical claims are attributed to external literature.
