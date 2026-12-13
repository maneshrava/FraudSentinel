# Results and Analysis

This document reports saved notebook outputs and labels each evaluation regime. It does not treat repeated original-test results as independent evidence. For methods and definitions, see [Methodology](methodology.md); the project-level narrative is in the [Final Technical Report](final_technical_report.md).

## 1. Dataset evidence

The executed data-understanding and preprocessing notebooks report 284,807 rows and 31 columns, with 284,315 legitimate transactions and 492 fraud transactions. Fraud prevalence is 0.172749%. There are no missing values. `Time` ranges from 0 to 172,792 elapsed seconds (48 hours). The amount mean is 88.349619, median 22.00, standard deviation 250.120109, and maximum 25,691.16.

The dataset contains 1,081 repeated occurrences beyond first copies, 1,854 rows in repeated-value groups, and 773 distinct duplicate groups. Repeated occurrences include 1,062 legitimate and 19 fraud records; all rows in repeated groups include 1,822 legitimate and 32 fraud records. No rows were removed. The Phase 3 group-aware split has no duplicate-group overlap.

## 2. Shared outer-test comparison (retrospective)

The following table is from executed Phase 7 model comparison on the same 56,962 rows (99 frauds), using default 0.5 decisions. The original outer test was reused across multiple development phases, so these results are retrospective and carry selection-bias risk. The phase comparison reports actual confusion counts and ranking metrics; accuracy alone is not a model-selection criterion.

| Model | Precision | Recall | F1 | Specificity | AP | ROC-AUC | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dummy, most frequent | 0.000000 | 0.000000 | 0.000000 | 1.000000 | 0.001738 | 0.500000 | 0 | 99 |
| Logistic Regression, unweighted | 0.932203 | 0.555556 | 0.696203 | 0.999930 | 0.803771 | 0.991223 | 4 | 44 |
| Logistic Regression, balanced | 0.067626 | 0.949495 | 0.126259 | 0.977208 | 0.776276 | 0.992305 | 1,296 | 5 |
| Random Forest, unweighted | 0.952381 | 0.808081 | 0.874317 | 0.999930 | 0.854352 | 0.956708 | 4 | 19 |
| Random Forest, `balanced_subsample` | 0.950617 | 0.777778 | 0.855556 | 0.999930 | 0.850563 | 0.977716 | 4 | 22 |
| HistGradientBoosting, unweighted | 0.083333 | 0.070707 | 0.076503 | 0.998646 | 0.007507 | 0.534546 | 77 | 92 |
| HistGradientBoosting, balanced | 0.912088 | 0.838384 | 0.873684 | 0.999859 | 0.875985 | 0.984217 | 8 | 16 |

The dummy baseline attains 99.8262% accuracy by predicting every row as legitimate, yet misses all 99 fraud cases. Balanced Logistic Regression captures 94 of 99 frauds but produces 1,296 false positives. The standard Random Forest has the highest precision and slightly higher default-threshold F1 than Balanced Gradient Boosting on this reused test split. Balanced Gradient Boosting has the highest AP in this comparison. These are not independent future-performance estimates.

![Seven model precision-recall curves from the shared original outer test](figures/phase07_outer_test_precision_recall.png)

*Figure E2. Phase 7 precision–recall curves computed on the shared original outer test. Treat them as retrospective comparison evidence; the curve does not select a final threshold.*

## 3. Phase 8 validation threshold selection and test transfer

Phase 8 selects thresholds using one group-safe validation partition from the original outer training data. It evaluates the frozen thresholds on the original outer test. The F1-selected thresholds are: Balanced Logistic Regression 0.999, Random Forest 0.390, and Balanced Gradient Boosting 0.732. On the test, their F1 results are 0.778846 (28 FP, 18 FN), 0.852632 (10 FP, 18 FN), and 0.882979 (6 FP, 16 FN), respectively.

The 90%-recall validation policy is particularly instructive. Balanced Gradient Boosting selected threshold 0.0, which flags every validation row; the same frozen threshold flags every outer-test row (56,863 FP and 99 TP). This meets recall only by eliminating useful selectivity. Logistic Regression and Random Forest also traded thousands of false positives for high validation recall: their frozen test operating points produce 2,814 FP/2 FN and 3,070 FP/8 FN, respectively. The original test results are retrospective and do not define an approved policy.

| Candidate | Frozen F1 threshold | Test precision | Test recall | Test F1 | FP | FN |
|---|---:|---:|---:|---:|---:|---:|
| Balanced Logistic Regression | 0.999 | 0.743119 | 0.818182 | 0.778846 | 28 | 18 |
| Random Forest | 0.390 | 0.890110 | 0.818182 | 0.852632 | 10 | 18 |
| Balanced Gradient Boosting | 0.732 | 0.932584 | 0.838384 | 0.882979 | 6 | 16 |

![Validation precision, recall, and F1 as a function of threshold for three shortlisted models](figures/phase08_validation_threshold_metrics.png)

*Figure E3. Phase 8 validation-only threshold curves. The original outer test does not participate in these curves; the 90% recall target is illustrative.*

**Figure R1. Thresholds move the alert operating point.** Lowering a cutoff can recover fraud cases while sharply increasing the number of legitimate transactions sent for review; the project supplies no approved cost or review-capacity target.

```mermaid
flowchart LR
    A[Higher score threshold] --> B[Fewer positive alerts]
    B --> C[Usually fewer false positives]
    B --> D[May increase missed fraud]
    E[Lower score threshold] --> F[More positive alerts]
    F --> G[Usually higher recall]
    F --> H[Can sharply increase false positives]
    I[Threshold choice] --> J[Needs validation evidence plus business costs and review capacity]
```

## 4. Repeated group-safe validation (Phase 10)

Phase 10 evaluates three finalist configurations on ten validation folds: five folds for seed 42 and five for seed 123. Each fold fits on 182,276 rows and validates on 45,569 rows; fold-local preprocessing scales `Time` and `Amount`. The outer test is excluded. Values below are mean ± sample standard deviation across folds; FP and FN are average counts per validation fold.

| Model | Precision | Recall | F1 | AP | FP/fold | FN/fold | Fit seconds/fold |
|---|---:|---:|---:|---:|---:|---:|---:|
| Balanced Logistic Regression | 0.0636 ± 0.0057 | 0.8995 ± 0.0382 | 0.1187 ± 0.0099 | 0.7162 ± 0.0442 | 1,048.6 ± 103.4 | 7.9 ± 3.0 | 0.587 ± 0.147 |
| Random Forest | 0.9375 ± 0.0252 | 0.7786 ± 0.0390 | 0.8502 ± 0.0286 | 0.8417 ± 0.0434 | 4.1 ± 1.7 | 17.4 ± 3.0 | 49.025 ± 1.712 |
| Balanced Gradient Boosting | 0.9178 ± 0.0318 | 0.8219 ± 0.0495 | 0.8667 ± 0.0369 | 0.8504 ± 0.0423 | 5.8 ± 2.3 | 14.0 ± 3.9 | 2.236 ± 0.176 |

Balanced Gradient Boosting has the highest mean F1 and AP among these three default-threshold CV candidates, with much lower average fit time than the forest. The Random Forest has a lower F1 standard deviation, so the gradient boosting candidate is not best on every stability criterion. Balanced Logistic Regression reaches higher recall but at the cost of roughly one thousand false positives per validation fold.

The robustness notebook also reports mean training-versus-validation scores. Random Forest and Balanced Gradient Boosting both reach training F1 and AP of 1.000, while validation F1/AP are 0.8502/0.8417 and 0.8667/0.8504, respectively. Their training recall is 1.000 versus validation recall of 0.7786 and 0.8219. These gaps are consistent with overfitting or an easier in-sample fit, but do not prove the cause; the validation folds also differ from training data. Balanced Logistic Regression has a smaller train-validation gap in these reported metrics.

Thresholds also vary substantially across folds. The F1-selected Balanced Gradient Boosting thresholds have mean 0.710, sample SD 0.308, and range 0.194–0.989. Its 90%-recall thresholds have mean 0.008, SD 0.026, and range 0–0.083. Fold-level standard deviations describe observed spread; they are not confidence intervals.

## 5. Phase 11 calibration method comparison

Phase 11 compares original, sigmoid, and isotonic probabilities on one group-safe training-only validation subset. Calibration method selection is based on validation Brier score only. The selected methods are isotonic for Balanced Logistic Regression, isotonic for Random Forest, and sigmoid for Balanced Gradient Boosting.

| Model | Method | Validation Brier | Validation log loss | Validation AP | Validation ROC-AUC |
|---|---|---:|---:|---:|---:|
| Balanced Logistic Regression | Original | 0.025211 | 0.120681 | 0.696941 | 0.966177 |
|  | Sigmoid | 0.000683 | 0.004054 | 0.689183 | 0.966173 |
|  | Isotonic (selected) | 0.000578 | 0.003346 | 0.704450 | 0.966911 |
| Random Forest | Original | 0.000408 | 0.005960 | 0.859913 | 0.958776 |
|  | Sigmoid | 0.000722 | 0.005312 | 0.859913 | 0.958776 |
|  | Isotonic (selected) | 0.000408 | 0.002606 | 0.851935 | 0.958779 |
| Balanced Gradient Boosting | Original | 0.000412 | 0.004144 | 0.864585 | 0.989299 |
|  | Sigmoid (selected) | 0.000399 | 0.002591 | 0.864585 | 0.989299 |
|  | Isotonic | 0.000407 | 0.002711 | 0.819945 | 0.985765 |

For Balanced Gradient Boosting, sigmoid calibration modestly improves validation Brier and log loss while leaving AP and ROC-AUC unchanged at the printed precision. Calibration need not improve discrimination because score ordering and probability scale answer different questions.

## 6. Phase 11 outer-test calibration (retrospective)

After method choices were frozen, the selected calibrated models were refit on all outer-training rows and scored on the original outer test. These outputs are retrospective because the same test partition was already used in prior development.

| Model (selected method) | Original Brier | Selected Brier | Original log loss | Selected log loss | Original AP | Selected AP |
|---|---:|---:|---:|---:|---:|---:|
| Balanced Logistic Regression (isotonic) | 0.023820 | 0.000523 | 0.113219 | 0.002778 | 0.777321 | 0.786991 |
| Random Forest (isotonic) | 0.000421 | 0.000414 | 0.006271 | 0.002646 | 0.854352 | 0.848238 |
| Balanced Gradient Boosting (sigmoid) | 0.000374 | 0.000362 | 0.003318 | 0.002435 | 0.875985 | 0.875985 |

Isotonic Random Forest slightly improves the probability losses while AP falls. For Balanced Gradient Boosting, sigmoid calibration improves Brier and log loss while AP is unchanged at the displayed precision. These metrics are not pooled with Phase 13.

**Figure R2. Calibration workflow in Phase 11.**

```mermaid
flowchart TB
    A[Original outer training rows] --> B[Group-safe calibration-fit / validation split]
    B --> C[Five explicit group-safe calibration folds]
    C --> D[Fit original, sigmoid, isotonic candidates]
    D --> E[Compare Brier on training-only validation rows]
    E --> F[Freeze one calibration method per model]
    A --> G[Refit selected calibrated candidate on all outer-training rows]
    F --> G
    G --> H[Score original outer test once for retrospective report]
```

## 7. Phase 12 selection evidence

Phase 12 performs no new model fitting. It audits Phase 10 CV and Phase 11 validation outputs, then recommends Balanced Gradient Boosting with sigmoid calibration for further evaluation. The rationale is its best mean default-threshold CV F1 (0.8667) and AP (0.8504) among the three finalists, modest fit time (2.236 seconds per fold), and improved validation probability losses under sigmoid calibration. Random Forest has higher default precision and lower F1 spread; Logistic Regression has the highest recall but very low precision. The recommendation depends on unspecified fraud and review costs and is not a universal winner.

## 8. Phase 13 nested operational evaluation

Phase 13 runs five outer group-safe folds within the original outer-training partition. Within each outer-fit portion, an inner group-safe fold selects a threshold; the outer fold evaluates it. The original outer test is excluded from all Phase 13 fits and choices. Balanced Gradient Boosting uses sigmoid calibration with five explicit group-safe calibration folds. The Random Forest is an uncalibrated comparator.

| Balanced Gradient Boosting policy | Mean precision | Mean recall | Mean F1 | Mean AP | Mean FP/fold | Mean FN/fold | Threshold mean (SD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Balanced F1 | 0.9283 | 0.8092 | 0.8633 | 0.8502 | 5.0 | 15.0 | 0.3159 (0.2547) |
| Precision-oriented, inner recall floor 75% | 0.9602 | 0.7736 | 0.8561 | 0.8502 | 2.6 | 17.8 | 0.6044 (0.2904) |
| Recall-oriented, illustrative target 90% | 0.0216 | 0.9312 | 0.0419 | 0.8502 | 5,536.6 | 5.4 | 0.0011 (0.0006) |

The outer evaluation recall reached 90% in 4 of 5 Balanced Gradient Boosting folds. The low recall-policy precision and large false-positive count make clear that a recall target alone is insufficient. For comparison, the uncalibrated Random Forest F1 policy averages precision 0.8743, recall 0.8220, F1 0.8465, and AP 0.8399. Its recall-oriented policy reached 90% in 4 of 5 folds but averaged 27,826 false positives per fold. These are fold-level estimates within one short static dataset, not temporal validation.

**Figure R3. Phase 13 nested threshold evaluation.**

```mermaid
flowchart LR
    A[Outer-fit data] --> B[Inner fit and validation groups]
    B --> C[Select F1 / precision / recall policy threshold]
    A --> D[Refit calibrated BG on outer-fit groups]
    C --> E[Freeze threshold]
    D --> F[Score held-out outer fold]
    E --> F
    H[Separate outer evaluation groups] --> F
    F --> G[Report outer precision, recall, F1, FP, FN, AP]
```

## 9. Phase 13 pooled OOF calibration and local benchmark

The Phase 13 pooled outer-OOF calibration analysis reuses the predictions produced by the nested evaluation. Brier improves from 0.000405 (raw) to 0.000396 (sigmoid), and log loss from 0.004375 to 0.002755. AP changes from 0.850303 to 0.850308; ROC-AUC changes from 0.968824 to 0.969412. The fitted calibration intercept/slope estimates change from −1.325412/0.453537 to 0.014976/1.094131. These are pooled OOF estimates with only 393 frauds across the Phase 3 training partition, so calibration bins and regression estimates remain data-limited.

![Reliability curves for raw and sigmoid calibrated pooled nested outer-fold scores](figures/phase13_nested_calibration_reliability.png)

*Figure E4. Phase 13 pooled outer-fold reliability diagram for raw and sigmoid Balanced Gradient Boosting. The jagged points reflect sparse fraud observations across equal-width bins; the plot is descriptive and does not establish long-term calibration stability.*

![Score distributions for raw and sigmoid calibrated pooled nested outer-fold probabilities](figures/phase13_nested_probability_distributions.png)

*Figure E5. Phase 13 pooled outer-fold score distributions. Most rows receive very small scores; these histograms do not show individual decision quality or uncertainty by themselves.*

The latest Phase 13B clean-kernel benchmark used the fifth outer-fold calibrated model and 8,192 rows drawn from the training partition. It reports an in-memory serialized size of 8,065,204 bytes, single-row median latency 7.3969 ms and p95 10.8894 ms, and batch throughput 188,395.9 rows/second at batch size 8,192 (batch median 40.4864 ms, p95 52.9902 ms). Peak process working set was 862.4 MiB across the complete notebook run, including nested training; this is not inference-only memory. The earlier timing values differ because this is a local microbenchmark and execution conditions vary. No model artifact was saved.

## 10. Evidence boundaries

The one original outer test has been repeatedly inspected in Phases 7–11; the Phase 12 model recommendation explicitly excludes those test results. Phase 13 provides a better separated estimate for threshold selection, but remains random group-safe cross-validation on the same 48-hour sample. The project has no later-period cohort, external dataset, approved cost function, or human-review capacity target. Do not combine Phase 7/9/11 test figures with Phase 10 training-only CV or Phase 13 nested estimates as if they were one experiment.

## 11. Application verification and live-demo measurements

The application implementation has separate verification evidence. Phase 21 demo smoke testing produced a live session with 50 successful synthetic predictions and no recorded failures; stop/reset returned its counters to zero and reset was limited to session-linked records. One live smoke sample reported mean 27.2800 ms and p95 73.2495 ms for batch-to-row inference measurements. These are host-dependent application measurements, not production latency guarantees.

The verified baseline contains 49 Python tests and 6 Playwright Chromium tests. Frontend lint is clean and the production build passes. These tests verify application behavior, database persistence and browser responsiveness; they do not re-establish fraud-model discrimination or calibration validity.
