# FraudSentinel

**A reproducible credit-card fraud research system with an interactive FastAPI + React demonstration.**

FraudSentinel progresses from a highly imbalanced data study through model comparison, calibration, nested evaluation and a complete local application stack. The project includes a reusable inference pipeline, persistent prediction history, explicit alert review, and an interactive simulated-transaction experience powered by the saved model.

> **Status: Not ready for deployment.** The selected candidate is Balanced Gradient Boosting with sigmoid calibration for further evaluation. The operating threshold remains `PENDING_VALIDATION`.

## Key capabilities

- 30-feature leakage-conscious fraud scoring pipeline.
- Sigmoid-calibrated Balanced Histogram-based Gradient Boosting.
- Persistent SQLite transactions, predictions, model versions and review audit records.
- FastAPI health, prediction, batch, history, analytics and demo-session endpoints.
- React dashboard for overview, transactions, predictions, alerts and model insights.
- Live simulator that resamples the supplied dataset and invokes the real saved model.
- No automatic confirmed-fraud labels and no production threshold.

```mermaid
flowchart LR
    A[React dashboard] --> B[FastAPI routes]
    B --> C[Validation and prediction service]
    C --> D[Saved preprocessing, classifier and sigmoid calibrator]
    B --> E[SQLite transactions, predictions and alerts]
    F[Live demo resampling] --> C
    E --> A
```

## System architecture

```mermaid
flowchart TB
    subgraph Frontend
        UI[React 19 dashboard]
    end
    subgraph Backend
        API[FastAPI]
        PIPE[Phase 16 inference pipeline]
        DEMO[Demo session manager]
        DB[SQLite and SQLAlchemy]
    end
    UI --> API
    API --> PIPE
    API --> DEMO
    API --> DB
    PIPE --> DB
    DEMO --> PIPE
```

```mermaid
flowchart LR
    A[284,807-row source CSV] --> B[Exact duplicate group split]
    B --> C[Training-only Time and Amount scaling]
    C --> D[Balanced HistGradientBoosting]
    D --> E[Sigmoid calibration]
    E --> F[Calibrated fraud probability]
    F --> G[Threshold pending configuration]
```

## Problem

Fraud is rare: the supplied 284,807-row table contains 492 fraud transactions (0.172749%). A majority-only classifier achieves 99.8262% test accuracy while detecting no fraud. The project therefore reports precision, recall, F1, specificity, confusion counts, and Average Precision (AP), not accuracy alone.

## Dataset

Place the supplied file at `data/creditcard.csv`. It has 31 columns: `Time`, anonymized PCA features `V1`–`V28`, `Amount`, and the `Class` label. The data spans 48 hours, contains no missing values, and has 1,081 repeated occurrences beyond first copies. Exact duplicate groups are preserved and kept intact across group-safe splits; no source rows are removed. The canonical dataset description is available on the [Kaggle dataset page](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud).

The verified local CSV SHA256 is:

```text
76274B691B16A6C49D3F159C883398E03CCD6D1EE12D9D8EE38F4B4B98551A89
```

## Workflow and highlights

- Reproduce a 5-fold `StratifiedGroupKFold` partition with shuffle and seed 42: 227,845 training rows and 56,962 original test rows, with zero exact-duplicate-group overlap.
- Scale `Time` and `Amount` using training-only fit; pass V1–V28 through unchanged.
- Compare a `DummyClassifier`, unweighted and balanced Logistic Regression, standard and `balanced_subsample` Random Forests, and standard and balanced Histogram-based Gradient Boosting.
- Use class weighting; **SMOTE and undersampling were not implemented**.
- In ten training-only group-safe folds, Balanced Gradient Boosting averages F1 0.8667 ± 0.0369 and AP 0.8504 ± 0.0423. These are cross-validation results, not outer-test scores.
- In Phase 13 nested group-safe evaluation, its inner-selected F1 policy averages precision 0.9283, recall 0.8092, F1 0.8633, and AP 0.8502 across five outer folds.
- The illustrative 90%-recall policy reaches that outer-fold recall in 4/5 Balanced Gradient Boosting folds, but averages about 5,537 false positives per fold. There is no business-approved recall target or review capacity.
- Phase 13B completed a clean-kernel run of the operational notebook in 23 minutes 28 seconds. The local benchmark reports 7.40 ms single-row median latency, 10.89 ms p95, and 188,396 rows/second for batch size 8,192. These host-dependent measurements are not production service guarantees.

The original outer test was reused in multiple development phases. Its model-comparison and Phase 11 calibration outputs are retrospective and carry selection-bias risk. The Phase 12 recommendation is based on training-only CV and validation calibration evidence; Phase 13 adds nested group-safe evaluation but still uses only this short 48-hour dataset.

## Technology and setup

The project pins Python-library dependencies in `requirements.txt`. The audited environment used Python 3.14.6.

From PowerShell at the project root:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python --version
jupyter lab
```

If the project `.venv` already exists, activate it and run Jupyter from the project root. Do not replace or modify `data/creditcard.csv`. Notebooks use project-relative paths and can run in fresh kernels without state from a previous live notebook; Phase 12 intentionally audits saved outputs from earlier notebook files. Some later notebooks refit models and take substantially longer than the earlier EDA and baseline stages.

## Backend and frontend

Create a local root environment file:

```powershell
Copy-Item .env.example .env
```

The root variables are optional for local defaults:

- `FRAUD_DATABASE_URL`: SQLite or PostgreSQL URL for the backend.
- `FRAUD_API_CORS_ORIGINS`: comma-separated browser origins.
- `VITE_API_BASE_URL`: frontend API origin, configured in `frontend/.env.local`.

Real `.env` files are ignored by Git. Do not place secrets or credentials in `.env.example`.

From the project root:

```powershell
.\.venv\Scripts\Activate.ps1
alembic upgrade head
python -m uvicorn src.fraud_detection.api.main:app --host 127.0.0.1 --port 8000
```

In a second PowerShell window:

```powershell
cd C:\Users\Shrawa\Projects\credit-card-fraud-detection\frontend
npm install
npm run dev
```

Open `http://127.0.0.1:3000`. The API documentation is available at `http://127.0.0.1:8000/docs` for local use.

The SQLite database is stored in `runtime-data/fraud.db`. It is runtime data and is excluded from version control. `runtime-data/` must not be used to seed or replace the supplied source CSV.

Copy `frontend/.env.example` to `frontend/.env.local` to override `VITE_API_BASE_URL`. No secrets are required for the local research demo.

## Live demonstration

Open **Live Fraud Intelligence** to start, pause, resume, stop, or reset a synthetic transaction session. The simulator resamples complete 30-feature rows from the supplied dataset and sends them through the saved preprocessing, Balanced Gradient Boosting, sigmoid calibration, and Phase 16 prediction service.

Each generated row is explicitly marked `SIMULATED TRANSACTION` and stored with source `DEMO`. It has no fabricated fraud label or confirmed-fraud classification. The threshold remains `PENDING_VALIDATION`.

Reset removes only records associated with the selected demo session. It does not delete ordinary API transactions or unrelated historical predictions.

## Screenshots

The following captures use an isolated local database and genuine predictions from the saved model. Live-demo records are explicitly synthetic.

### Overview

![FraudSentinel overview dashboard](docs/screenshots/01-overview.png)

*Actual database-derived transaction, prediction, average-risk and pending-review summaries.*

### Transactions

![Transaction monitoring page](docs/screenshots/02-transactions.png)

*Persisted transaction history with source, status and creation time.*

### Predictions

![Prediction history page](docs/screenshots/03-predictions.png)

*Actual model-estimated risk scores remain separate from threshold decisions.*

### Fraud Alerts

![Fraud alert review page](docs/screenshots/04-fraud-alerts.png)

*Explicit PENDING_REVIEW alert workflow; no automatic confirmed-fraud classification.*

### Model Insights

![Model information page](docs/screenshots/05-model-insights.png)

*Registered artifact, model family, calibration and threshold status.*

### Live Fraud Intelligence

![Live fraud intelligence page](docs/screenshots/06-live-fraud-intelligence.png)

*Live demo idle state with clearly labeled synthetic data.*

### Active simulator

![Active live simulator](docs/screenshots/07-live-simulator-active.png)

*The running demo uses resampled dataset features and the real saved inference pipeline.*

### Investigation details

![Prediction investigation panel](docs/screenshots/08-investigation-details.png)

*Synthetic transaction metadata, model risk and model version shown together for review.*

## Notebook order

| Notebook | Focus |
|---|---|
| [`01_data_understanding.ipynb`](notebooks/01_data_understanding.ipynb) | Schema, class balance, duplicates, and exploratory analysis |
| [`02_data_preprocessing.ipynb`](notebooks/02_data_preprocessing.ipynb) | Exact duplicate groups, train/test split, training-only scaling |
| [`03_baseline_model.ipynb`](notebooks/03_baseline_model.ipynb) | Majority-class Dummy baseline |
| [`04_logistic_regression.ipynb`](notebooks/04_logistic_regression.ipynb) | Unweighted and balanced Logistic Regression |
| [`05_random_forest.ipynb`](notebooks/05_random_forest.ipynb) | Standard and balanced-subsample Random Forest |
| [`06_gradient_boosting.ipynb`](notebooks/06_gradient_boosting.ipynb) | Standard and balanced Histogram-based Gradient Boosting |
| [`07_model_comparison.ipynb`](notebooks/07_model_comparison.ipynb) | Shared-split comparison and precision–recall curves |
| [`08_threshold_optimization.ipynb`](notebooks/08_threshold_optimization.ipynb) | Validation-selected thresholds and frozen test transfer |
| [`09_model_robustness.ipynb`](notebooks/09_model_robustness.ipynb) | Ten group-safe validation folds and threshold variability |
| [`10_probability_calibration.ipynb`](notebooks/10_probability_calibration.ipynb) | Sigmoid/isotonic calibration and reliability analysis |
| [`11_final_model_selection.ipynb`](notebooks/11_final_model_selection.ipynb) | Evidence audit and candidate recommendation; no new model fits |
| [`12_operational_evaluation.ipynb`](notebooks/12_operational_evaluation.ipynb) | Nested threshold evaluation, calibration, benchmark, readiness |

The saved outputs of all notebooks were inspected for this documentation phase, but they were not all independently rerun. Phase 13B is the only clean-kernel full-notebook execution verified during this audit. See [Methodology and Reproducibility](docs/methodology.md#7-implemented-environment-and-reproducibility).

## Documentation

- [Final technical report](docs/final_technical_report.md) — 15 chapters, project scope, evidence, limitations, and conclusion.
- [Methodology](docs/methodology.md) — split, preprocessing, model configurations, metrics, thresholds, calibration, and setup.
- [Results and analysis](docs/results_and_analysis.md) — actual notebook results, separated by evaluation regime.
- [Deployment and monitoring proposal](docs/deployment_and_monitoring.md) — proposed architecture and unmet readiness gates.

Notebook outputs contain the executed charts, confusion matrices, precision–recall and calibration plots, threshold plots, and Phase 13 architecture diagrams. Selected evidence plots are exported to [`docs/figures/`](docs/figures/) for the report. The reusable artifact is stored under [`artifacts/`](artifacts/), not under `models/`; [reports/](reports/) remains without generated report files.

Additional implementation documentation:

- [Implementation blueprint](docs/implementation_blueprint.md) — planned application architecture and original implementation gap analysis.
- [Final technical report](docs/final_technical_report.md) — experimental methodology and project conclusion.
- [Explainability compatibility](docs/explainability_compatibility.md) — SHAP and calibrated-pipeline compatibility assessment.
- [Security and deployment audit](docs/security_and_deployment_audit.md) — readiness, risk and remediation findings.
- [Presentation demo script](docs/presentation/demo_script.md) — 5–7 minute live demonstration walkthrough.

## Testing

From the project root:

```powershell
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests -p "test_*.py" -v
```

From `frontend/`:

```powershell
npm run lint
npm run build
npm run test:e2e
```

Playwright uses an isolated SQLite test database and the real saved model. The browser suite does not modify `runtime-data/fraud.db`.

For a portable browser run from the project root:

```powershell
cd frontend
npm run test:e2e
```

The Playwright configuration derives the project root and Python executable from the checkout. It accepts optional overrides:

- `PYTHON_EXE`
- `FRAUD_TEST_DATABASE_URL`
- `PLAYWRIGHT_BACKEND_URL`
- `PLAYWRIGHT_FRONTEND_URL`

The test setup removes only `runtime-data/phase20-test.db` and never targets `runtime-data/fraud.db`.

Current verified baseline:

- 49 Python tests.
- 6 Chromium browser tests.
- Frontend lint passes.
- TypeScript and production build pass.
- Migration head is `0002_phase21_demo_sessions`.

## Limitations and future work

The dataset covers only 48 hours and 492 fraud cases; V1–V28 are difficult to interpret; no independent external or later-period evaluation was performed; and the original outer test was repeatedly inspected. No business cost function, approved alert threshold, actual human review process, real transaction stream, production feature contract, security review, or rollback process exists. Local inference timings depend on hardware and load, and the reported peak memory includes training. Future work needs representative temporal data, business-approved costs and capacity, prospective calibration monitoring, external validation, and operational and security evidence before deployment can be considered.
