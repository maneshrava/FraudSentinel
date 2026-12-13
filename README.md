# FraudSentinel

**An End-to-End Credit Card Fraud Detection and Intelligence Platform**

FraudSentinel is a machine learning research and application project designed to study highly imbalanced credit card transaction data, develop and evaluate fraud detection models, and demonstrate their integration into an interactive full-stack application.

The project combines a reproducible machine learning pipeline, calibrated fraud probability estimation, a FastAPI backend, persistent transaction analytics, and a React dashboard with an interactive fraud simulation experience.

> **Project Status: Research & Demonstration**
>
> Balanced Histogram-based Gradient Boosting with sigmoid calibration is the selected candidate for further evaluation. The operating threshold remains pending validation. FraudSentinel is not approved for production deployment.

---

## Overview

Credit card fraud detection is a challenging classification problem because fraudulent transactions represent only a very small proportion of total transactions.

The project explores this challenge through systematic data analysis, leakage-conscious preprocessing, model comparison, probability calibration, group-safe validation, and operational evaluation.

FraudSentinel extends the research into an interactive application where users can explore transactions, inspect model predictions, review alerts, and observe the saved model processing simulated transactions.

## Key Features

- **Machine Learning Pipeline:** Reusable preprocessing, model inference, and probability calibration.
- **Imbalanced Classification:** Evaluation of multiple classification algorithms under severe class imbalance.
- **Probability Calibration:** Sigmoid calibration for more meaningful probability estimates.
- **Model Evaluation:** Precision, recall, F1-score, specificity, Average Precision, and confusion matrix analysis.
- **Persistent Data Management:** SQLite-based transaction, prediction, model-version, and review records.
- **REST API:** FastAPI endpoints for predictions, batch inference, transaction history, analytics, and demonstration sessions.
- **Interactive Dashboard:** React-based interface for monitoring transactions, predictions, alerts, and model insights.
- **Live Fraud Intelligence:** Interactive simulator using actual inference from the saved model.
- **Testing:** Automated Python tests and browser-based end-to-end tests.

## System Architecture

```mermaid
flowchart TB
    A["React Dashboard"] --> B["FastAPI Backend"]
    B --> C["Validation and Prediction Service"]
    C --> D["Saved ML Pipeline"]
    D --> E["Preprocessing"]
    E --> F["Balanced Gradient Boosting"]
    F --> G["Sigmoid Calibration"]
    B --> H["SQLite Database"]
    H --> A
    I["Live Transaction Simulator"] --> C
```

### Machine Learning Workflow

```mermaid
flowchart TD
    A["Credit Card Transaction Dataset"] --> B["Exploratory Data Analysis"]
    B --> C["Duplicate Group Analysis"]
    C --> D["Group-Safe Data Splitting"]
    D --> E["Training-Only Preprocessing"]
    E --> F["Model Comparison"]
    F --> G["Probability Calibration"]
    G --> H["Nested Evaluation"]
    H --> I["Model Selection"]
    I --> J["Reusable Inference Pipeline"]
```

## Dataset

The project uses the Credit Card Fraud Detection dataset containing:

| Property | Value |
|---|---:|
| Total transactions | 284,807 |
| Legitimate transactions | 284,315 |
| Fraudulent transactions | 492 |
| Fraud proportion | 0.172749% |
| Total features | 30 |
| Original columns | 31 |
| Observation period | 48 hours |

### Dataset Features

- `Time`: Seconds elapsed between the first transaction and each subsequent transaction.
- `V1–V28`: Anonymized PCA-transformed transaction features.
- `Amount`: Transaction amount.
- `Class`: Target variable indicating legitimate or fraudulent transactions.

The dataset contains repeated transaction records. Exact duplicate groups are kept intact during group-safe data splitting to prevent duplicate leakage between training and evaluation partitions.

**Dataset source:** [Credit Card Fraud Detection — Kaggle](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud)

The original dataset is not included in this repository.

## Machine Learning Methodology

### Data Preprocessing

- Analysis of class imbalance and duplicate records.
- Group-safe training and testing partitions using `StratifiedGroupKFold`.
- Training-only scaling of `Time` and `Amount`.
- Original PCA features `V1–V28` passed through unchanged.
- Prevention of duplicate-group overlap between training and evaluation data.

### Models Evaluated

| Model | Evaluation |
|---|---|
| Dummy Classifier | Majority-class baseline |
| Logistic Regression | Unweighted and balanced |
| Random Forest | Standard and balanced subsample |
| Histogram-based Gradient Boosting | Standard and balanced |

Class weighting was explored to address class imbalance. SMOTE and undersampling were not implemented.

### Selected Candidate

**Balanced Histogram-based Gradient Boosting with Sigmoid Calibration**

The selection was informed by group-safe cross-validation, probability calibration, and nested evaluation.

### Evaluation Results

Ten-fold group-safe validation:

| Metric | Mean ± Standard Deviation |
|---|---:|
| F1-score | 0.8667 ± 0.0369 |
| Average Precision | 0.8504 ± 0.0423 |

Phase 13 nested group-safe evaluation:

| Metric | Mean |
|---|---:|
| Precision | 0.9283 |
| Recall | 0.8092 |
| F1-score | 0.8633 |
| Average Precision | 0.8502 |

These results belong to different evaluation procedures and should not be interpreted as production performance guarantees.

### Evaluation Considerations

- Accuracy alone is insufficient for highly imbalanced classification.
- False positives and false negatives have different operational consequences.
- Threshold selection requires business-approved costs and review capacity.
- The dataset's short observation period limits temporal generalization.
- The original outer test was reused during development, creating selection-bias risk.

No production operating threshold has been approved.

## Application Modules

### 1. Overview Dashboard

Provides an overview of transaction activity, predictions, risk information, and pending reviews.

![FraudSentinel Overview](docs/screenshots/01-overview.png)

### 2. Transaction Management

Displays persisted transaction records and their associated information.

![Transactions](docs/screenshots/02-transactions.png)

### 3. Prediction History

Provides access to model predictions and estimated fraud probabilities.

![Predictions](docs/screenshots/03-predictions.png)

### 4. Fraud Alert Review

Supports an explicit alert review workflow without automatically declaring transactions confirmed fraud.

![Fraud Alerts](docs/screenshots/04-fraud-alerts.png)

### 5. Model Insights

Displays model information, artifact details, calibration, and threshold status.

![Model Insights](docs/screenshots/05-model-insights.png)

### 6. Live Fraud Intelligence

Provides an interactive demonstration interface for simulated transaction processing.

![Live Fraud Intelligence](docs/screenshots/06-live-fraud-intelligence.png)

### 7. Active Simulation

The simulator resamples complete feature records from the supplied dataset and processes them through the actual saved inference pipeline.

![Active Simulator](docs/screenshots/07-live-simulator-active.png)

### 8. Investigation Details

Displays transaction information, model-estimated risk, and model-version context.

![Investigation Details](docs/screenshots/08-investigation-details.png)

**Simulation disclaimer:** Generated records are explicitly labelled as simulated transactions. They are not genuine live financial transactions and are not assigned fabricated confirmed-fraud labels.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Languages | Python, TypeScript |
| Machine Learning | Scikit-learn, NumPy, Pandas, SciPy |
| Data Analysis | Jupyter Notebook, Matplotlib |
| Backend | FastAPI, Uvicorn |
| Database | SQLite, SQLAlchemy, Alembic |
| Frontend | React 19, TypeScript |
| Build Tool | Vite |
| Browser Testing | Playwright |
| Testing | Python unittest, Playwright |
| Version Control | Git, GitHub |

## Project Structure

```text
FraudSentinel/
│
├── artifacts/
│   ├── metadata/
│   │   └── fraud_pipeline_metadata.json
│   └── model/
│       └── fraud_pipeline.joblib
│
├── docs/
│   ├── figures/
│   ├── screenshots/
│   ├── presentation/
│   ├── deployment_and_monitoring.md
│   ├── explainability_compatibility.md
│   ├── final_technical_report.md
│   ├── implementation_blueprint.md
│   ├── methodology.md
│   ├── results_and_analysis.md
│   └── security_and_deployment_audit.md
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── lib/
│   │   ├── pages/
│   │   └── types.ts
│   └── tests/
│
├── migrations/
│   └── versions/
│
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_data_preprocessing.ipynb
│   ├── 03_baseline_model.ipynb
│   ├── 04_logistic_regression.ipynb
│   ├── 05_random_forest.ipynb
│   ├── 06_gradient_boosting.ipynb
│   ├── 07_model_comparison.ipynb
│   ├── 08_threshold_optimization.ipynb
│   ├── 09_model_robustness.ipynb
│   ├── 10_probability_calibration.ipynb
│   ├── 11_final_model_selection.ipynb
│   └── 12_operational_evaluation.ipynb
│
├── src/
│   └── fraud_detection/
│       ├── api/
│       │   ├── routes/
│       │   └── services/
│       ├── database/
│       │   ├── repositories/
│       │   └── services/
│       ├── calibration.py
│       ├── model_loader.py
│       ├── prediction.py
│       ├── preprocessing.py
│       ├── training.py
│       └── validation.py
│
├── tests/
│   ├── api/
│   ├── database/
│   └── ML pipeline tests
│
├── .env.example
├── AGENTS.md
├── alembic.ini
├── requirements.txt
└── README.md
```

## Research and Notebook Sequence

The twelve notebooks document the machine learning research process:

| Notebook | Research Focus |
|---|---|
| 01 | Data understanding and exploratory analysis |
| 02 | Data preprocessing and group-safe splitting |
| 03 | Baseline classification |
| 04 | Logistic Regression |
| 05 | Random Forest |
| 06 | Gradient Boosting |
| 07 | Model comparison |
| 08 | Threshold optimization |
| 09 | Model robustness |
| 10 | Probability calibration |
| 11 | Final model selection |
| 12 | Nested evaluation and operational assessment |

## Testing and Verification

The verified project baseline includes:

- 49 Python tests passed.
- 6 Chromium end-to-end browser tests passed.
- Frontend lint checks passed.
- TypeScript checks passed.
- Production frontend build passed.
- Database migration head: `0002_phase21_demo_sessions`.

## Documentation

Additional project documentation is available under `docs/`:

- **Final Technical Report:** Complete research methodology, findings, limitations, and conclusions.
- **Methodology:** Data preparation, model configurations, evaluation, and calibration.
- **Results and Analysis:** Experimental results across evaluation procedures.
- **Implementation Blueprint:** Application architecture and implementation decisions.
- **Explainability Compatibility:** SHAP and calibrated-model compatibility assessment.
- **Security and Deployment Audit:** Security considerations and deployment readiness.
- **Presentation Materials:** Demonstration script, evaluator questions, technical cheat sheet, and final demo checklist.

## Limitations and Future Work

FraudSentinel is currently a research and demonstration system. Important limitations include:

- Only 48 hours of transaction data are available.
- The number of fraudulent examples is limited.
- No independent external or later-period evaluation has been performed.
- An approved business cost function and alert threshold are unavailable.
- No real transaction stream or production feature contract exists.
- No actual human fraud-review operation has been validated.
- Authentication, authorization, rate limiting, and production security controls require implementation.
- Production monitoring, rollback, and deployment readiness remain outstanding.

Future work includes temporal validation on representative datasets, external model evaluation, business-driven threshold selection, operational monitoring, model explainability, and production security hardening.

---

**FraudSentinel — From Imbalanced Data Research to an Interactive Fraud Intelligence Platform.**
