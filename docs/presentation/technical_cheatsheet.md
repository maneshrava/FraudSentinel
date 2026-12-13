# Technical Presentation Cheatsheet

## Dataset

- 284,807 rows
- 492 fraud rows
- 284,315 legitimate rows
- Fraud prevalence: 0.172749%
- 31 columns: Time, V1-V28, Amount, Class
- 48-hour static period
- 1,081 repeated occurrences beyond first copies
- 773 exact duplicate groups
- No missing values

## Split

- `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)`
- Outer train: 227,845 rows
- Outer test: 56,962 rows
- 393 fraud in outer train
- 99 fraud in outer test
- No duplicate-group overlap

## Preprocessing

- Scale Time and Amount using fitting training rows.
- Pass V1-V28 unchanged.
- Target excluded from features.
- No SMOTE or undersampling.
- Class weighting only.

## Models

| Model | Key setting |
|---|---|
| Dummy | most frequent |
| Logistic Regression | unweighted and balanced |
| Random Forest | 300 trees; standard and balanced_subsample |
| HistGradientBoosting | 200 iterations; 0.1 learning rate; 31 leaves; no early stopping; balanced |

## Key robustness results

| Metric | Balanced Gradient Boosting |
|---|---|
| Mean F1 | 0.8667 |
| F1 SD | 0.0369 |
| Mean AP | 0.8504 |
| AP SD | 0.0423 |
| Mean FP/fold | 5.8 |
| Mean FN/fold | 14.0 |
| Fit seconds/fold | 2.236 |

## Phase 11 calibration

- Validation Brier raw: 0.000412
- Validation Brier sigmoid: 0.000399
- Validation log loss raw: 0.004144
- Validation log loss sigmoid: 0.002591
- Method selected by validation Brier only
- Outer-test values are retrospective

## Phase 13 nested evaluation

| Policy | Precision | Recall | F1 | FP/fold |
|---|---:|---:|---:|---:|
| Balanced F1 | 0.9283 | 0.8092 | 0.8633 | 5.0 |
| Precision-oriented 75% floor | 0.9602 | 0.7736 | 0.8561 | 2.6 |
| Illustrative 90% recall | 0.0216 | 0.9312 | 0.0419 | 5,536.6 |

Nested values are random group-safe estimates from one 48-hour sample.

## Artifact

- `artifacts/model/fraud_pipeline.joblib`
- `CalibratedClassifierCV`
- `ensemble=False`
- Sigmoid calibration
- Complete preprocessing and classifier
- Threshold status: PENDING_VALIDATION

## Application

- FastAPI single, batch, history, alert, model and demo endpoints
- SQLite, SQLAlchemy and Alembic
- React, TypeScript and Vite
- 49 Python tests
- 6 Chromium browser tests
- 30 exact input features
- No live payment gateway

## Key limits

- 48-hour static dataset
- PCA features are not financially interpretable
- Outer test was reused
- No external or later-period validation
- No approved cost or capacity target
- No authentication or production deployment
- Synthetic demo does not prove real-world performance
