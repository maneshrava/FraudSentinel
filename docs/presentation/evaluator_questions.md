# Evaluator Question Bank

## A. Problem and dataset

### 1. What problem does the project address?

It studies binary fraud detection for highly imbalanced credit-card transactions. The goal is to rank and classify rare fraudulent rows while reporting missed-fraud and false-alert trade-offs.

### 2. Why is this not just a binary classification problem?

The positive class is rare and operational costs are asymmetric. A high accuracy score can coexist with zero fraud detection.

**Likely follow-up:** A 99.8262% dummy accuracy is therefore a misleading headline.

### 3. How many rows and fraud cases are available?

284,807 rows, with 492 fraud cases and 284,315 legitimate cases. Fraud prevalence is 0.172749%.

### 4. What is the time coverage?

The source spans 48 hours and `Time` is elapsed seconds from the first record, not a complete calendar timestamp.

**Likely follow-up:** The project cannot establish seasonal or later-period performance.

### 5. What do V1 through V28 represent?

They are anonymized PCA-transformed components. Their original financial or behavioral meanings are not available.

### 6. Why does the project discuss Amount and Time separately?

They are the only clearly interpretable raw features and are standardized. V1-V28 are passed through unchanged.

### 7. Is this a real transaction-stream project?

No. It uses a static historical CSV and a local synthetic resampling demo. It has no bank gateway or real payment stream.

### 8. What are the dataset's biggest limitations?

Only 48 hours, 492 positives, anonymized features, a static cohort and no external or later-period validation.

### 9. What is exact duplicate repetition?

It is repeated complete feature and label rows. The project preserves them and assigns whole exact-row duplicate groups to splits.

### 10. Why are the dataset values protected?

The project keeps `data/creditcard.csv` unchanged and verifies a fixed SHA256. It does not replace or download another source.

## B. Preprocessing and leakage

### 11. Why was group-safe splitting necessary?

Exact duplicate groups can otherwise appear in both fitting and evaluation sets, causing optimistic performance.

### 12. How is group isolation implemented?

The project hashes complete rows to narrow candidates, confirms full-row equality and assigns exact duplicate groups. `StratifiedGroupKFold` receives those group IDs.

### 13. What does the split contain?

227,845 outer-training rows and 56,962 outer-test rows. It uses seed 42 and the first approved fold.

### 14. What preprocessing is applied?

Only `Time` and `Amount` are standardized. V1-V28 pass unchanged. The target is excluded.

### 15. What is the most important leakage control?

The scaler is fit on fitting training rows only and then applied to validation or test rows. Calibration and nested sampling also keep rows in distinct roles.

### 16. What about SMOTE or undersampling?

They are not implemented. The project uses class weighting and threshold analysis.

### 17. Why use class_weight='balanced'?

It increases the training cost of minority-class errors without changing or duplicating source rows.

### 18. Does class weighting guarantee better recall?

No. It can change ranking and probability scale and may produce many false alerts.

### 19. What is the target leakage risk in the live demo?

The demo excludes `Class` entirely. It resamples complete feature vectors and runs them through the saved pipeline.

### 20. How does the live demo differ from a fresh dataset?

It resamples rows from the existing source. It does not create new real transactions or prove a new distribution.

## C. Algorithms and model selection

### 21. Which models were compared?

Dummy, unweighted and balanced Logistic Regression, standard and balanced-subsample Random Forest, and standard and balanced HistGradientBoosting.

### 22. Why compare all of these?

To establish a baseline and compare linear, ensemble and additive nonlinear approaches under the same split.

### 23. Why was Balanced Gradient Boosting shortlisted?

In ten group-safe validation folds it has mean F1 0.8667 and AP 0.8504, among the strongest mean ranking metrics, with moderate fit time.

### 24. Why not select Random Forest?

Random Forest is strong but has mean F1 0.8502 and AP 0.8417 in the same training-only study. Its fit time is much higher. It also has higher default precision but lower mean F1.

### 25. Why not Balanced Logistic Regression?

It has high validation recall, 0.8995, but only 0.0636 precision and 1,048.6 false positives per fold.

### 26. How does HistGradientBoosting work?

It builds histogram-based decision trees sequentially, with each tree correcting the current logistic loss. Its 200 iterations and learning rate control the additive fit.

### 27. What random seed is used?

Random seed 42 is used for the split and estimator fits. Phase 10 robustness also uses seed 123.

### 28. Were hyperparameters broadly tuned?

No. The project uses fixed configurations rather than a broad hyperparameter search.

### 29. Why is the chosen model not a production winner?

No later-period evidence, approved cost function or review capacity exists. The original outer test was repeatedly reused.

### 30. Could a standard Random Forest be preferred in another context?

Yes. If default precision or stability is more valuable than Gradient Boosting mean F1, Random Forest could remain a candidate.

## D. Metrics, calibration and thresholds

### 31. Why is accuracy insufficient?

It can be driven by correctly predicting the majority class while catching no fraud.

### 32. What does precision measure?

The share of predicted fraud alerts that are actual fraud. It reflects alert reliability.

### 33. What does recall measure?

The share of actual fraud cases detected. It reflects missed-fraud risk.

### 34. What is F1?

The harmonic mean of precision and recall. It balances both but not actual fraud and review costs.

### 35. Why report Average Precision?

AP summarizes ranking quality across precision-recall thresholds for a rare positive class.

### 36. What is calibration?

Calibration asks whether assigned probabilities align with observed fraud frequencies. It is distinct from discrimination.

### 37. Why sigmoid calibration?

Phase 11 validation Brier score selected sigmoid for Balanced Gradient Boosting. Sigmoid improves probability scale with a small, smooth mapping.

### 38. How is calibration fitted?

Using `CalibratedClassifierCV(ensemble=False)` and five explicit StratifiedGroupKFold splits. Out-of-fold scores fit the calibrator, and the base estimator is refit as defined.

### 39. Why are Phase 11 and Phase 13 calibration values separate?

They use different splits and estimators: Phase 11 uses a single calibration-fit/validation split, while Phase 13 uses pooled outer-OOF predictions. They are not interchangeable.

### 40. Why is the threshold pending?

No business cost function or human-review capacity was approved. Nested thresholds vary and 90% recall creates thousands of false positives per fold.

### 41. What do nested outer-fold F1 metrics show?

For Balanced Gradient Boosting, mean precision 0.9283, recall 0.8092, F1 0.8633 and AP 0.8502.

### 42. What happens at the illustrative 90% recall policy?

It averages 0.0216 precision and 5,536.6 false positives per outer fold.

### 43. Why not simply use 0.5?

0.5 is an estimator default, not a fraud policy. Validation and nested evaluation show threshold choices can change precision, recall and workload significantly.

### 44. Is the original outer test used for threshold selection now?

No new threshold decision is made from it. Earlier test transfers are retrospective and are not independent validation.

### 45. How should a future threshold be chosen?

Using representative later-period validation, approved missed-fraud and false-alert costs, and actual review capacity.

## E. Backend and API

### 46. What is the backend?

FastAPI with typed Pydantic request and response models.

### 47. How is the model loaded?

Once during application startup through `PredictionEngine.load()`, using `joblib` and artifact metadata hash verification.

### 48. Why does startup load one model?

It avoids per-request deserialization and preprocessing/refit overhead.

### 49. Is the model retrained at inference?

No. It calls `predict_frame()` or `predict_single()` on the serialized fitted pipeline.

### 50. How are single and batch inputs validated?

Pydantic rejects missing or extra fields, wrong types, nulls and non-finite values. Batch size is bounded.

### 51. What is returned to the client?

Calibrated probability, risk percentage, model version, timestamp, threshold status and persistent record IDs where applicable.

### 52. How does the API distinguish risk from fraud?

It returns `THRESHOLD_PENDING` and does not invent a fraud/legitimate decision.

### 53. What endpoints were added?

Health, prediction, batch prediction, model information, transactions, predictions, alerts, analytics and demo-session lifecycle.

### 54. How are API failures handled?

Structured status codes distinguish invalid requests, unavailable model/database and inference failures. Internal tracebacks are not normally exposed.

### 55. What is missing for production API security?

Authentication, authorization, HTTPS, rate limiting and production secrets/configuration.

## F. Database and persistence

### 56. Why SQLite?

It is a practical local and learning-project database with no external server.

### 57. What tables exist?

Model versions, transactions, predictions, fraud alerts and prediction audit logs. Phase 21 adds demo sessions and demo-session markers.

### 58. How are predictions persisted?

The API writes transaction and prediction records in SQLAlchemy sessions and commits only after the actual inference is complete.

### 59. How are batch writes handled?

Batch persistence is one database transaction. Failures roll back the batch.

### 60. How are alerts separated from model scores?

Fraud alerts have their own review status and audit record. A probability does not automatically create an alert.

### 61. What is the demo reset rule?

Reset is allowed only after stop and deletes session-linked demo records, not unrelated transactions.

### 62. What migration version is current?

`0002_phase21_demo_sessions`.

### 63. How are foreign keys enforced?

SQLite foreign-key enforcement is enabled at connection time.

### 64. What database limitations remain?

SQLite concurrency, backup, recovery and multi-instance behavior are not production-grade for this application.

## G. Frontend and architecture

### 65. What frontend stack is used?

React 19, TypeScript 7, Vite 8, Tailwind CSS 4, React Router 7, Recharts and Lucide.

### 66. What are the main pages?

Overview, Transactions, Predictions, Fraud Alerts, Model Insights and Live Fraud Intelligence.

### 67. How does it call the backend?

A centralized fetch client reads `VITE_API_BASE_URL`, handles timeout/error states and provides typed response interfaces.

### 68. How are loading and empty states handled?

Each data page uses loading, error and empty components or explicit fallback states.

### 69. How does the overview avoid fake metrics?

It calls analytics and transaction/prediction/alert endpoints and does not fabricate time series or confirmed-fraud counts.

### 70. How does the frontend handle risk percentages?

It labels values as model-estimated risk and never converts them into confirmed-fraud decisions.

### 71. What does the simulator page show?

Session status, controls, generated/successful/failed counts, measured latency and a live incoming-feed chart.

### 72. Why is a 30-feature investigation panel safe?

It is limited to resampled research-schema values and labels them synthetic. It does not expose card secrets or customer identity.

## H. Live demonstration

### 73. How are synthetic transactions created?

The backend randomly resamples complete feature rows from `data/creditcard.csv` and preserves the 30-column schema.

### 74. Does resampling create fraud labels?

No. `Class` is excluded and no fake confirmed-fraud label is generated.

### 75. Are synthetic probabilities real?

Yes, every batch is sent through the saved Phase 16 calibrated pipeline.

### 76. How are batch sizes controlled?

Pydantic accepts 1-32 rows per demo batch and 1-60 transactions per minute.

### 77. What happens to one running demo if another starts?

The manager rejects duplicate start while another task is active.

### 78. What does pause do?

It changes session status to PAUSED and stops the worker loop from issuing batches.

### 79. What does reset do?

After stop, it deletes only demo-session-linked records and clears counters.

### 80. What does a live chart prove?

Only the distribution of actual synthetic model scores. It does not prove detection of real fraud.

### 81. What happens if a model batch fails?

The failed count and a generic last error are recorded. No replacement probability is fabricated.

### 82. What is the demo's host-dependent latency claim?

The application measured 27.28 ms average and 73.25 ms p95 in one smoke run for its local batch-to-row process. It is not a network or production SLA.

### 83. Does the UI display transactions as actual customers?

No. Incoming records are explicitly labelled `SIMULATED TRANSACTION`.

## I. Security and deployment

### 84. Is the application production-ready?

No. Authentication, authorization, HTTPS, rate limiting, production database, backups and monitoring are absent.

### 85. Is authentication currently implemented?

No. Alert and demo routes are unauthenticated in the local application.

### 86. Is the CORS configuration secure?

It is explicitly allow-listed by default for localhost origins, but deployment requires a review and credentials policy.

### 87. Are API errors sanitized?

Structured responses avoid traceback exposure. Logs and audit redaction still need a documented policy.

### 88. Is the dataset sensitive?

It is an anonymized PCA dataset, but full feature replay should still be classified and protected rather than exposed broadly.

### 89. What must change before deployment?

Authentication, authorization, HTTPS, rate limiting, secret management, production database, monitoring, logging, backups and independent security testing.

### 90. Can demo reset delete real records?

It is session-scoped and only deletes demo-linked rows. It should not be exposed without authorization.

### 91. Is explainability implemented?

No. SHAP is not installed and the calibrated wrapper is not directly validated for SHAP.

### 92. What explainability risk exists?

Explaining one internal tree may not explain final sigmoid-calibrated probability. V1-V28 are not causally interpretable.

## J. Limitations and future work

### 93. What is the biggest methodological limitation?

The dataset has only 48 hours and 492 fraud cases, and the outer test was repeatedly inspected.

### 94. What evaluation is missing?

External validation and later-period temporal validation.

### 95. What threshold evidence is missing?

Approved fraud costs, false-positive capacity and a representative prospective threshold study.

### 96. What calibration evidence is missing?

Long-term prospective calibration and delayed-label monitoring.

### 97. What is missing for explainability?

A validated calibrated-pipeline explainer and stability testing.

### 98. What database future work is needed?

A migration to PostgreSQL or another production database with backup and concurrent workload support.

### 99. What application security future work is needed?

Authentication, authorization, rate limits, HTTPS, secrets, monitoring and audit ownership.

### 100. What would be an appropriate final conclusion?

FraudSentinel demonstrates honest rare-event model evaluation and a complete local ML application. It should be described as a research and local demonstration system, not a production fraud detector.
