# Phase 15 — Implementation Gap Analysis and System Design

## Status and scope

This document began as an implementation gap analysis and system design. It is now also a historical blueprint for the application implemented through Phase 21. It does not imply deployment approval or a production threshold.

The research project has not reached an implementation-ready deployment state. The selected experimental candidate is **Balanced HistGradientBoostingClassifier with sigmoid calibration for further evaluation**. It is not a production model and no universal operational threshold has been approved.

The approved CSV is unchanged. Its SHA256 observed for this audit is:

```text
76274B691B16A6C49D3F159C883398E03CCD6D1EE12D9D8EE38F4B4B98551A89
```

## 1. Current project audit

### 1.1 Audited project structure

The project contains:

- `AGENTS.md`
- `requirements.txt`
- `README.md`
- `data/creditcard.csv`
- `notebooks/01_data_understanding.ipynb` through `notebooks/12_operational_evaluation.ipynb`
- `docs/` with the four approved Phase 14 documents and Phase 14 figures
- `models/`, currently empty
- `reports/`, currently empty
- `.gitignore`
- `.venv/`

The original implementation-gap baseline is retained below. At the end of Phase 21, a reusable Python package, FastAPI API, SQLite database, React frontend and test suites exist. Container, CI/CD and production deployment configuration remain absent.

### 1.2 Component inventory

| Component | Status | Evidence | Conclusion |
|---|---|---|---|
| Dataset | Implemented research input | [data/creditcard.csv](../data/creditcard.csv) | Supplied data is present and documented; not a production transaction source |
| Dataset validation | Implemented in notebooks | [01_data_understanding.ipynb](../notebooks/01_data_understanding.ipynb), [02_data_preprocessing.ipynb](../notebooks/02_data_preprocessing.ipynb) | 284,807 rows, 31 columns, no missing values; CSV hash asserted |
| Duplicate-group handling | Implemented in notebooks | [02_data_preprocessing.ipynb](../notebooks/02_data_preprocessing.ipynb) | Exact duplicate groups are group-isolated during splits |
| Train/test partition | Implemented in notebooks | [02_data_preprocessing.ipynb](../notebooks/02_data_preprocessing.ipynb) | 227,845 outer-training rows and 56,962 reused outer-test rows |
| Training-only scaling | Implemented in notebooks | [02_data_preprocessing.ipynb](../notebooks/02_data_preprocessing.ipynb), [10_probability_calibration.ipynb](../notebooks/10_probability_calibration.ipynb) | `Time` and `Amount` are standardized; V1-V28 pass through |
| Baseline models | Implemented experimentally | [03_baseline_model.ipynb](../notebooks/03_baseline_model.ipynb) through [07_model_comparison.ipynb](../notebooks/07_model_comparison.ipynb) | Experimental comparison only |
| Candidate model | Implemented experimentally | [06_gradient_boosting.ipynb](../notebooks/06_gradient_boosting.ipynb), [11_final_model_selection.ipynb](../notebooks/11_final_model_selection.ipynb) | Balanced HistGradientBoosting candidate selected for further evaluation |
| Calibration | Implemented experimentally | [10_probability_calibration.ipynb](../notebooks/10_probability_calibration.ipynb), [12_operational_evaluation.ipynb](../notebooks/12_operational_evaluation.ipynb) | Phase 11 sigmoid and Phase 13 nested sigmoid procedures differ; neither produces a deployable artifact |
| Threshold evaluation | Implemented experimentally | [08_threshold_optimization.ipynb](../notebooks/08_threshold_optimization.ipynb), [09_model_robustness.ipynb](../notebooks/09_model_robustness.ipynb), [12_operational_evaluation.ipynb](../notebooks/12_operational_evaluation.ipynb) | Illustrative policies exist; no approved operational threshold |
| Saved model artifact | Implemented | [artifacts/model/fraud_pipeline.joblib](../artifacts/model/fraud_pipeline.joblib) | Complete serialized inference pipeline and metadata are present |
| Reusable inference module | Implemented | [src/fraud_detection/prediction.py](../src/fraud_detection/prediction.py) | Single and batch inference functions are reusable outside notebooks |
| Input contract/validator | Implemented | [src/fraud_detection/validation.py](../src/fraud_detection/validation.py), [src/fraud_detection/api/schemas.py](../src/fraud_detection/api/schemas.py) | Exact research-schema validation is implemented |
| Backend API | Implemented | [src/fraud_detection/api/](../src/fraud_detection/api/) | Local FastAPI health, prediction, history, alert, analytics and demo endpoints exist |
| Database | Implemented | [src/fraud_detection/database/](../src/fraud_detection/database/) | SQLite and Alembic migrations persist application records |
| Frontend | Implemented | [frontend/](../frontend/) | React dashboard and Live Fraud Intelligence route exist |
| Tests | Implemented | [tests/](../tests/), [frontend/tests/e2e/](../frontend/tests/e2e/) | 49 Python tests and 6 browser tests are present |
| Monitoring | Proposed Only | [deployment_and_monitoring.md](deployment_and_monitoring.md) | The demo reports latency, but production monitoring is not implemented |
| Deployment configuration | Not Implemented | No container, process manager, reverse proxy or CI/CD configuration | No deployable system |
| Security controls | Partially Implemented | Pydantic validation, CORS and SQLite foreign-key settings exist | Authentication, authorization, rate limiting and production secrets remain absent |

### 1.3 Implemented, partial, proposed and missing components

**A. Implemented components**

- Reproducible notebook data inspection and CSV validation.
- Exact duplicate-group identification and leakage-safe group partition construction.
- Training-only `StandardScaler` logic for `Time` and `Amount`.
- Baseline, Logistic Regression, Random Forest, and Gradient Boosting experiments.
- Validation and nested threshold procedures.
- Phase 11 and Phase 13 calibration experiments.
- Phase 13 local benchmark.
- Phase 14 technical documentation.

**B. Partially implemented components**

- Preprocessing exists as notebook code but is not reusable or serialized.
- Calibration exists as in-notebook `CalibratedClassifierCV` workflows but not as packaged pipeline artifacts.
- The candidate exists as a code configuration but not as a fit final production model.
- Thresholds exist for analytical scenarios but no decision policy is approved.
- Monitoring exists as a documented proposal, not as executable telemetry.

**C. Proposed components that do not yet exist**

- Training pipeline artifact.
- Inference engine.
- FastAPI backend.
- React or another frontend.
- SQLite/PostgreSQL persistence.
- Fraud-alert workflow.
- Authentication.
- Model registry and versioning.
- Replay, shadow deployment, monitoring, retraining, rollback, and security controls.

**D. Missing components required for a working application**

At minimum, the project needs a validated candidate fit and preprocessing/calibration artifact; an explicit threshold configuration; an executable input validator and inference service; durable transaction/prediction storage; API endpoints; a minimal dashboard; tests; logging; and deployment configuration. An approved threshold and representative feature-generation process remain unresolved.

## 2. Final model pipeline design

### 2.1 Exact experimental candidate

The final candidate configuration is:

```python
HistGradientBoostingClassifier(
    max_iter=200,
    learning_rate=0.1,
    max_leaf_nodes=31,
    l2_regularization=0.0,
    class_weight="balanced",
    random_state=42,
    early_stopping=False,
)
```

The model runs 200 iterations and has no early stopping. These settings come from [06_gradient_boosting.ipynb](../notebooks/06_gradient_boosting.ipynb). Class weighting changes the minority-class influence in the training objective; it does not resample or increase the source-row count.

### 2.2 Feature order and preprocessing

The exact pandas feature order is:

```text
Time,
V1, V2, V3, V4, V5, V6, V7, V8, V9, V10,
V11, V12, V13, V14, V15, V16, V17, V18, V19, V20,
V21, V22, V23, V24, V25, V26, V27, V28,
Amount
```

This is 30 features:

1. `Time`
2. `V1` through `V28`
3. `Amount`

The target `Class` is never an inference feature.

The training-time preprocessing is:

- Fit a `StandardScaler` on `Time` using fitting training rows only.
- Fit a separate `StandardScaler` on `Amount` using fitting training rows only.
- Pass `V1` through `V28` unchanged.
- Preserve this exact feature order.
- Use training-fold or outer-training fitting data only.
- Never fit a new scaler from validation, test, live, batch, or API data.

The intended packaged equivalent is a `ColumnTransformer`:

```text
scale_time: ["Time"]
pca_passthrough: ["V1", ..., "V28"]
scale_amount: ["Amount"]
remainder: drop
```

with a `Pipeline` containing preprocessing followed by the classifier.

### 2.3 Calibration procedure

Phase 11 uses a single group-safe calibration-fit/validation split within the outer training partition. Its `CalibratedClassifierCV` configuration is:

- `method="sigmoid"` for the selected Gradient Boosting candidate.
- `ensemble=False`.
- Five explicit `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)` splits.
- A pipeline whose scaler is fit inside each calibration fold.
- Calibration fit uses out-of-fold predictions for calibrator fitting and then refits the base estimator on all calibration-training rows.

Phase 13 uses five nested outer folds within the outer training partition. For each outer fold:

- A threshold and outer-fit model are selected in an inner group-safe protocol.
- A sigmoid-calibrated Balanced Gradient Boosting pipeline is fit with five explicit group-safe calibration folds.
- The outer-test partition is excluded.

These are different evaluation procedures. Phase 11 calibration results must not be reused as Phase 13 estimates or vice versa.

### 2.4 Threshold state

No approved threshold exists.

Phase 13 outer-fold means include:

- Balanced F1 policy: mean threshold 0.3159; mean precision 0.9283, recall 0.8092, F1 0.8633.
- Precision-oriented policy with inner recall floor 75%: mean threshold 0.6044; mean precision 0.9602, recall 0.7736.
- Illustrative 90%-recall policy: mean threshold 0.0011; mean precision 0.0216, recall 0.9312, 5,536.6 mean false positives per fold.

These are nested analytical estimates, not a universal threshold. Threshold selection must remain an explicit configuration decision requiring business costs, review capacity, and later-period validation.

For a future implementation, the decision engine should support:

```text
approved = calibrated_probability >= configured_threshold
```

but no default threshold should be silently inferred or copied from the outer test.

### 2.5 Packaging the calibration procedure

`CalibratedClassifierCV(ensemble=False)` can be packaged safely if it is serialized as one complete fitted object:

```text
Feature validator
  -> fitted pipeline/preprocessor
  -> fitted CalibratedClassifierCV
  -> sigmoid probabilities
  -> versioned threshold policy
  -> structured decision
```

The serialized object should include:

- Candidate estimator settings.
- Fitted preprocessing.
- Fitted sigmoid calibrator.
- Package versions.
- Training-window or data-version identifier.
- Random seeds.
- Feature schema and order.
- Threshold-policy reference.
- Model hash.
- Calibration and evaluation report reference.

The historical notebooks do not establish which outer-fit fold should become the deployment candidate. Phase 13 nested folds are model-selection/evaluation folds, not a single final fit. Phase 16 would need an explicitly approved training window and a refit procedure.

### 2.6 Structured prediction output

Suggested future output:

```json
{
  "prediction_id": "uuid",
  "transaction_id": "caller-provided-or-generated-uuid",
  "fraud_probability": 0.1234,
  "decision": "review",
  "threshold_policy_id": "policy-not-yet-approved",
  "model_version": "candidate-not-yet-approved",
  "preprocessing_version": "training-preprocessor-v1",
  "latency_ms": 12.3
}
```

The probability must come from sigmoid calibration. A raw HistGradientBoosting score must not be returned as a calibrated probability. The decision engine must separate:

- Model ranking.
- Calibrated probability.
- Configured threshold.
- Alert/action policy.

### 2.7 Inference sequence

```mermaid
flowchart LR
    A[Validated 30-field input] --> B[Schema and numeric validation]
    B --> C[Reorder to Time, V1-V28, Amount]
    C --> D[Load fitted training pipeline]
    D --> E[Apply saved training scaler transformations]
    E --> F[Preserve V1-V28 unchanged]
    F --> G[HistGradientBoostingClassifier predict_proba]
    G --> H[CalibratedClassifierCV sigmoid output]
    H --> I[Load versioned threshold policy]
    I --> J{Probability >= threshold?}
    J -- Yes --> K[Review or alert action]
    J -- No --> L[No alert action]
    K --> M[Audit record]
    L --> M
```

## 3. Input data contract

### 3.1 Research dataset schema

The research input is a 31-column table:

| Field | Type | Required | Purpose |
|---|---|---:|---|
| `Time` | finite float64 | Yes | Elapsed seconds from the first historical observation |
| `V1`-`V28` | finite float64 | Yes | Anonymized PCA components |
| `Amount` | finite float64 | Yes | Historical transaction amount |
| `Class` | integer 0/1 | Training only | Fraud target; must not be used for inference |

No missing values exist in the supplied CSV. In a future API:

- Missing, null, or omitted fields are invalid.
- Infinite values are invalid.
- Strings that cannot be parsed as finite numbers are invalid.
- A boolean value must not be accepted as a float.
- Unexpected fields should be rejected or explicitly allow-listed.
- Feature order must not depend on JSON key insertion order.

The historical `Time` range is 0 to 172,792 seconds. `Amount` ranges from 0 to 25,691.16 in the source table. These ranges may inform plausibility checks, but they should not be universal production constraints until a data-generation contract is approved.

No PCA feature range is known in general, so production validity should use finite numeric checks and data-quality baselines rather than invented limits.

### 3.2 Hypothetical production transaction schema

A real payment gateway will not ordinarily provide V1-V28 PCA fields directly. It must generate them upstream from a feature pipeline:

1. Collect a stable raw transaction feature view.
2. Apply business-approved entity and transaction aggregations.
3. Align features to the historical PCA feature distribution.
4. Apply the exact PCA transformation fitted on the approved historical modeling data.
5. Preserve signed, finite numerical values.
6. Generate `Time` using a contract-defined elapsed-time convention.
7. Generate `Amount` in a documented unit, avoiding currency ambiguity.
8. Validate feature availability and model-serving time.
9. Return the 30-field research-compatible feature vector.

The actual upstream process should fit and version the PCA transform or obtain an export of the approved PCA transformation. No payment gateway integration is assumed by this document.

Additional application identifiers may be stored outside the model request:

- Transaction or correlation ID.
- Event timestamp.
- Optional merchant or account identifiers, where permitted.
- Feature-generation version.

Card number, CVV, PIN, and raw authentication secrets must not be stored or included in prediction payloads.

### 3.3 Duplicate transaction handling

The research project uses exact complete-row duplicate groups to keep exact repeats on one side of a split. This is not a real-time de-duplication policy.

A future service should distinguish:

- Exact duplicate prediction request: may return the existing prediction if the idempotency key and model version match.
- Same application transaction retried: use one stored transaction record and one or more auditable prediction attempts.
- Different transaction with identical model features: valid for scoring if application identifiers differ.
- Conflicting duplicate identifier: reject or quarantine.

Duplicate handling must not silently discard fraud labels or prediction audit records.

### 3.4 Valid input example

```json
{
  "transaction_id": "example-transaction-001",
  "Time": 86400.0,
  "V1": -0.12,
  "V2": 0.45,
  "V3": -1.20,
  "V4": 0.33,
  "V5": 0.08,
  "V6": -0.22,
  "V7": 1.10,
  "V8": -0.05,
  "V9": 0.77,
  "V10": -0.60,
  "V11": 0.24,
  "V12": -0.91,
  "V13": 0.18,
  "V14": -1.44,
  "V15": 0.52,
  "V16": -0.71,
  "V17": 0.26,
  "V18": -0.38,
  "V19": 0.64,
  "V20": 0.11,
  "V21": -0.30,
  "V22": 0.49,
  "V23": -0.16,
  "V24": 0.82,
  "V25": -0.21,
  "V26": 0.39,
  "V27": -0.07,
  "V28": 0.05,
  "Amount": 125.50
}
```

### 3.5 Invalid input example

```json
{
  "transaction_id": "example-invalid-001",
  "Time": "not-a-number",
  "V1": null,
  "V2": 1e999,
  "Amount": -10
}
```

This example should return HTTP 422 for missing, null, non-numeric, infinite, or invalid application fields. Negative `Amount` is invalid until a documented refund or reversal schema defines otherwise.

## 4. System architecture

### 4.1 Recommended practical architecture

A monolithic Python backend is appropriate for this student project:

- FastAPI provides typed request validation, OpenAPI documentation, asynchronous HTTP handling, and straightforward testing.
- SQLite is sufficient for a local prototype, with a migration path to PostgreSQL.
- React is suitable if a separate interactive dashboard is required.
- SQLAlchemy or SQLModel can provide typed database models and migrations.
- Pydantic provides request, response, and configuration schemas.
- pytest provides unit and integration testing.

No Kubernetes, message broker, data lake, model registry service, or microservice split is justified initially.

### 4.2 High-level architecture

```mermaid
flowchart LR
    U[Authenticated dashboard user] --> F[React dashboard]
    C[Controlled batch replay or prototype client] --> B[FastAPI backend]
    F --> B
    B --> V[Request and feature validator]
    V --> I[Versioned inference engine]
    I --> P[Preprocessing and calibration pipeline]
    P --> T[Decision threshold policy]
    T --> D[SQLite or PostgreSQL]
    T --> A[Fraud alert record]
    B --> L[Structured application logs]
    D --> H[History and analytics queries]
    H --> B
    A --> F
```

For a local student project, SQLite avoids external infrastructure. PostgreSQL should be selected for concurrent users or a multi-process deployment.

### 4.3 Transaction prediction sequence

```mermaid
sequenceDiagram
    participant Client
    participant API as FastAPI
    participant Validator
    participant Engine as Inference Engine
    participant Policy as Threshold Policy
    participant DB as Database

    Client->>API: POST prediction request
    API->>Validator: Validate schema and values
    Validator-->>API: Validated feature vector
    API->>Engine: predict(validated_features)
    Engine->>Engine: reorder features
    Engine->>Engine: apply fitted scaler pipeline
    Engine->>Engine: calibrated predict_proba
    Engine-->>API: fraud_probability, model_version
    API->>Policy: apply versioned threshold
    Policy-->>API: allow, review, or quarantine
    API->>DB: insert transaction and prediction audit
    API-->>Client: prediction response
```

### 4.4 Backend component diagram

```mermaid
flowchart TB
    subgraph API Layer
        H[Health Router]
        PR[Prediction Router]
        TX[Transaction Router]
        AL[Alert Router]
        AN[Analytics Router]
        MD[Model Router]
    end
    subgraph Application Layer
        VS[Validation Service]
        IE[Inference Engine]
        DE[Decision Engine]
        TS[Transaction Service]
        AS[Alert Service]
        MS[Model Metadata Service]
    end
    subgraph Infrastructure
        DB[(Database)]
        ML[Serialized Pipeline Artifact]
        CFG[Environment and Policy Config]
        LOG[Structured Logs]
    end
    H --> MS
    PR --> VS --> IE --> DE
    IE --> ML
    DE --> CFG
    PR --> TS
    TS --> DB
    AS --> DB
    AN --> DB
    MD --> DB
    API Layer --> LOG
```

### 4.5 Model inference pipeline diagram

```mermaid
flowchart LR
    I[30 named floats] --> K[Allow-list and feature order]
    K --> P[Fitted ColumnTransformer]
    P --> S1[Saved Time StandardScaler]
    P --> V[Passthrough V1-V28]
    P --> S2[Saved Amount StandardScaler]
    S1 --> R[30-column transformed matrix]
    V --> R
    S2 --> R
    R --> C[HistGradientBoostingClassifier]
    C --> RA[Raw base probability]
    RA --> CAL[Sigmoid CalibratedClassifierCV]
    CAL --> FP[Calibrated fraud probability]
    FP --> TH[Versioned threshold policy]
    TH --> O[Decision and alert record]
```

## 5. Database design

### 5.1 Core tables

#### `model_versions`

- Primary key: `id` UUID or integer surrogate.
- Important columns:
  - `id`
  - `model_name`
  - `model_version`
  - `artifact_uri_or_hash`
  - `preprocessing_hash`
  - `calibration_method`
  - `threshold_policy_id`
  - `training_start`
  - `training_end`
  - `source_data_sha256`
  - `package_versions_json`
  - `status`
  - `created_at`
- Relationship: one model version has many predictions.
- Indexes: unique `(model_name, model_version)`, `status`.

#### `transactions`

- Primary key: `id` UUID.
- Important columns:
  - `id`
  - `external_transaction_id` nullable but unique when supplied
  - `event_timestamp`
  - `received_at`
  - `amount`
  - `time_offset`
  - `feature_schema_version`
  - `feature_hash`
- Do not store card numbers, CVV, PIN, account passwords, or direct cardholder identity.
- Relationships: one transaction has many prediction attempts.
- Indexes: `external_transaction_id`, `event_timestamp`, `received_at`, `(event_timestamp, feature_schema_version)`.

The 28 PCA components need not be stored in the dashboard-facing `transactions` table if feature persistence is limited to prediction audit records. If stored for replay or monitoring, use a separate JSON or 28 numeric columns with access controls.

#### `predictions`

- Primary key: `id` UUID.
- Foreign keys:
  - `transaction_id -> transactions.id`
  - `model_version_id -> model_versions.id`
- Important columns:
  - `calibrated_probability`
  - `raw_probability` optional
  - `threshold`
  - `threshold_policy_id`
  - `decision`
  - `latency_ms`
  - `feature_schema_version`
  - `input_fingerprint`
  - `created_at`
- Indexes: `transaction_id`, `model_version_id`, `decision`, `created_at`, `(model_version_id, created_at)`.

The raw probability should be retained only for debugging and calibration audit; the calibrated probability is the score used for the policy.

#### `fraud_alerts`

- Primary key: `id` UUID.
- Foreign key: `prediction_id -> predictions.id`.
- Important columns:
  - `status`
  - `priority`
  - `reviewed_at`
  - `review_disposition`
  - `label_source`
  - `label_maturity`
  - `reviewer_id` nullable
  - `created_at`
- No personal information is required.
- Indexes: `prediction_id`, `status`, `created_at`, `(status, priority)`.

#### `prediction_audit_logs`

- Primary key: `id` UUID.
- Foreign key: `prediction_id -> predictions.id`.
- Important columns:
  - `event_type`
  - `model_version`
  - `request_id`
  - `feature_schema_version`
  - `decision`
  - `latency_ms`
  - `error_code`
  - `created_at`
- Never log raw request secrets or full payment credentials.
- Indexes: `prediction_id`, `request_id`, `event_type`, `created_at`.

### 5.2 Database entity relationship diagram

```mermaid
erDiagram
    MODEL_VERSIONS ||--o{ PREDICTIONS : produces
    TRANSACTIONS ||--o{ PREDICTIONS : receives
    PREDICTIONS ||--o| FRAUD_ALERTS : creates
    PREDICTIONS ||--o{ PREDICTION_AUDIT_LOGS : records

    MODEL_VERSIONS {
        uuid id PK
        string model_name
        string model_version
        string artifact_hash
        string preprocessing_hash
        string calibration_method
        string threshold_policy_id
        date training_start
        date training_end
        string source_data_sha256
        string status
        datetime created_at
    }

    TRANSACTIONS {
        uuid id PK
        string external_transaction_id
        datetime event_timestamp
        datetime received_at
        decimal amount
        float time_offset
        string feature_schema_version
        string feature_hash
    }

    PREDICTIONS {
        uuid id PK
        uuid transaction_id FK
        uuid model_version_id FK
        float calibrated_probability
        float threshold
        string threshold_policy_id
        string decision
        float latency_ms
        string input_fingerprint
        datetime created_at
    }

    FRAUD_ALERTS {
        uuid id PK
        uuid prediction_id FK
        string status
        string priority
        string review_disposition
        string label_source
        datetime label_maturity
        datetime created_at
    }

    PREDICTION_AUDIT_LOGS {
        uuid id PK
        uuid prediction_id FK
        string event_type
        string request_id
        string feature_schema_version
        string decision
        float latency_ms
        string error_code
        datetime created_at
    }
```

## 6. Backend API design

All endpoints require HTTPS in deployment and explicit authentication for dashboard and alert operations. Authentication implementation is not current.

### 6.1 `GET /health`

Required functionality.

Response:

```json
{
  "status": "ok",
  "model_loaded": true,
  "model_version": "candidate-not-yet-approved",
  "database": "ok"
}
```

No production readiness claim is implied.

### 6.2 `POST /v1/predictions`

Required functionality.

Request: one transaction object from Section 3.

Response:

```json
{
  "prediction_id": "uuid",
  "transaction_id": "example-transaction-001",
  "fraud_probability": 0.1234,
  "decision": "review",
  "threshold": null,
  "threshold_policy_id": "unapproved-placeholder",
  "model_version": "candidate-not-yet-approved",
  "latency_ms": 12.3
}
```

Validation:

- Require exactly the expected feature fields.
- Reject missing and extra fields.
- Reject null and non-finite numbers.
- Validate the transaction ID format.
- The threshold must be a versioned approved policy before a production decision is returned.

Errors:

- `422` invalid input.
- `409` conflicting duplicate transaction ID.
- `503` model unavailable.
- `500` unexpected server error.

### 6.3 `POST /v1/predictions/batch`

Optional initially, useful for replay.

Request:

```json
{
  "transactions": [
    {
      "transaction_id": "batch-001",
      "Time": 86400.0,
      "V1": 0.0
    }
  ]
}
```

The request should enforce a bounded batch size, for example 1-1,024 rows for the first implementation. Each row should receive a stable index and independent validation error. A batch endpoint must not silently accept invalid rows.

Response includes `accepted_count`, `rejected_count`, `results`, and `errors`.

### 6.4 `GET /v1/transactions`

Required for history.

Query parameters:

- `page`
- `page_size`
- `from`
- `to`
- `decision`
- `model_version`

Response includes transaction metadata and latest prediction summary, not full payment secrets.

### 6.5 `GET /v1/predictions/{prediction_id}`

Required for prediction detail.

Response includes model version, probability, threshold policy, decision, timing, feature schema version, transaction reference, and audit fields.

### 6.6 `GET /v1/alerts`

Required for fraud-alert review.

Query parameters:

- `status`
- `priority`
- `from`
- `to`
- `model_version`

Response includes alert ID, prediction reference, probability, status, timestamp, and review disposition.

### 6.7 `GET /v1/analytics/dashboard`

Required for a minimal dashboard.

Potential fields:

- Prediction count.
- Alert count.
- Decision distribution.
- Probability histogram bins.
- Mean and p95 latency.
- Model versions in use.
- Data-quality counts.
- Delayed-label metrics only when mature labels exist.

The endpoint must clearly label experimental versus retrospectively inspected metrics.

### 6.8 `GET /v1/models/current`

Required for model information.

Response includes model name, version, calibration method, feature schema, threshold policy ID, artifact hash, training window, source SHA256, and readiness status.

Optional future endpoints:

- `POST /v1/alerts/{alert_id}/review`
- `POST /v1/replay`
- `GET /v1/monitoring/drift`
- `POST /v1/models/activate`

Activation and replay endpoints require stronger authorization and audit controls.

## 7. Frontend functional specification

React is appropriate for a single-page dashboard. It should be a presentation layer over the documented API, not a second source of model logic.

### 7.1 Overview dashboard

Purpose: summarize current prototype activity.

Components:

- Prediction count cards.
- Fraud-alert count.
- Decision distribution chart.
- Probability distribution chart.
- Latency summary.
- Model version badge.
- Explicit non-production status banner.

Data: analytics endpoint.

Interactions: date range, model-version filter, refresh.

Loading state: skeleton cards and chart placeholders.

Empty state: no predictions in selected range.

Error state: retry and display a non-sensitive API error.

### 7.2 Transaction monitoring

Purpose: inspect transaction-level prediction activity.

Components:

- Filterable and paginated table.
- Time range and decision filters.
- Transaction ID and model-version columns.
- Probability and action fields.

Data: transaction and alert endpoints.

Interactions: pagination, sorting, opening detail.

Loading state: table skeleton.

Empty state: no matching transactions.

Error state: retry; preserve filters.

### 7.3 Transaction prediction

Purpose: submit a valid research-schema transaction.

Components:

- Thirty-field form or JSON editor.
- Field validation and required markers.
- Submit button.
- Prediction result panel.

Data: prediction endpoint.

Interactions: JSON paste, reset, submit, copy prediction ID.

Loading state: disable submission and show progress.

Empty state: no result before submission.

Error state: field errors or API error details.

### 7.4 Fraud alerts

Purpose: list and review alert records.

Components:

- Alert queue.
- Status and priority filters.
- Prediction probability.
- Model and policy version.
- Review disposition controls if implemented and authorized.

Data: alerts endpoint.

Interactions: filter, open detail, optional review action.

Loading state: queue skeleton.

Empty state: no alerts.

Error state: API failure and retry.

### 7.5 Model performance

Purpose: distinguish experimental evidence from operational monitoring.

Components:

- Evaluation-regime labels.
- Cross-validation and nested evaluation tables.
- Phase 11 versus Phase 13 calibration labels.
- No independent-validation label for retrospective test figures.
- Limitations banner.

Data: local report data or a future analytics endpoint.

Interactions: switch model, metric, and evaluation regime.

Loading state: chart placeholders.

Empty state: no mature prospective metrics.

Error state: report unavailable.

### 7.6 Model information

Purpose: show the candidate and active configuration.

Components:

- Model configuration.
- Feature order and preprocessing summary.
- Calibration method.
- Artifact hash.
- Training window.
- Package versions.
- Status and approval state.

Data: model information endpoint.

Interactions: copy model version or hash.

Loading state: metadata skeleton.

Empty state: no model loaded.

Error state: model metadata unavailable.

### 7.7 Prediction details

Purpose: inspect one prediction.

Components:

- Probability and threshold.
- Decision.
- Model and preprocessing versions.
- Timing.
- Related alert.
- Audit status.

Data: prediction detail and alert endpoints.

Interactions: navigate to alert or transaction.

Loading state: detail skeleton.

Empty state: unknown prediction.

Error state: not found or API failure.

## 8. Testing strategy

### 8.1 Unit testing

Input validation:

- All 30 fields required.
- String, null, boolean, NaN, and infinite values rejected.
- Extra fields rejected.
- Feature order normalized explicitly.
- Duplicate transaction ID behavior tested.
- Out-of-range and negative amount policy tested.

Preprocessing:

- Saved training scaler statistics are never recalculated.
- `Time` and `Amount` transform exactly.
- V1-V28 remain unchanged.
- Feature order remains stable.
- Fitted pipeline reproduces the notebook on fixed fixtures.

Prediction pipeline:

- Candidate configuration exact.
- Sigmoid output is probability-valued.
- Raw and calibrated probabilities are distinguishable.
- Output remains finite.
- Threshold decision is separate from probability calculation.

Calibration:

- Phase 11 and Phase 13 procedures do not share fixtures unless explicitly tested.
- Outer test labels are never used to select a threshold or calibration method.
- Retrospective test data is not used to fit live configuration.

### 8.2 Integration testing

- Backend plus inference engine.
- Backend plus SQLite/PostgreSQL.
- API plus authentication.
- Frontend plus backend contract.
- Batch endpoint plus database transaction boundaries.
- Alert creation plus audit logging.

### 8.3 Model pipeline testing

- Serialize and load the complete pipeline.
- Verify feature names and order.
- Verify preprocessing statistics against fixture outputs.
- Verify probability range `[0,1]`.
- Verify repeated inference is deterministic in the same runtime.
- Verify invalid input cannot reach the estimator.
- Verify model and policy version headers or response fields.
- Verify no original outer-test labels are referenced in inference code.
- Verify no training split is loaded during prediction.

### 8.4 Security testing

- Authentication and authorization where enabled.
- API schema and content-type validation.
- Payload-size limits.
- SQL injection and unsafe query handling.
- Sensitive field rejection or redaction.
- Log and database audit checks for card/PIN/CVV absence.
- Path traversal and artifact-loading restrictions.
- Dependency and container vulnerability scans.
- Authentication failure and rate-limiting behavior.

### 8.5 Performance testing

- Single-row inference.
- Batch 32, 256, 1,024, and 8,192 rows.
- API response latency, excluding and including database writes.
- Concurrent requests.
- Warm-up behavior.
- Memory growth.
- Model load time.
- Database query latency.

The existing 7.3969 ms single-row median and 188,395.9 rows/second batch result is a historical local microbenchmark. It must not be cited as a pass/fail production SLA until target-hardware and service-load tests exist.

### 8.6 Required test layout

Proposed future layout:

```text
tests/
  unit/
  integration/
  model/
  security/
  performance/
```

Not yet created.

## 9. Implementation roadmap

### Phase 16 — Reproducible Model Pipeline and Artifact Packaging

Objectives:

- Approve an artifact-training window and final fit procedure.
- Extract preprocessing and final candidate code from notebooks.
- Package complete preprocessing and calibration.
- Define an explicit, approved threshold policy mechanism.

Expected files:

- `src/fraud_detection/__init__.py`
- `src/fraud_detection/pipeline.py`
- `src/fraud_detection/validation.py`
- `src/fraud_detection/config.py`
- `src/fraud_detection/decision.py`
- `tests/model/`
- `tests/unit/`

Dependencies:

- Existing pinned Python packages.
- FastAPI, Pydantic, joblib, and pytest may be added only after explicit dependency approval.

Testing:

- Pipeline equivalence against notebook fixtures.
- Feature-order tests.
- Scaler non-refit tests.
- Calibration range tests.
- Deterministic serialization tests.

Completion criteria:

- One versioned pipeline artifact loads from disk.
- Preprocessing equals the approved training procedure.
- Calibration and threshold policy are explicitly represented.
- No outer-test labels participate.
- No production threshold is invented.

### Phase 17 — Backend API and Inference Integration

Objectives:

- Implement health, prediction, batch, history, alert, analytics, and model endpoints.
- Integrate the versioned pipeline.

Expected files:

- `src/fraud_detection/api/main.py`
- `src/fraud_detection/api/routers/*.py`
- `src/fraud_detection/api/schemas.py`
- `src/fraud_detection/inference.py`
- `tests/integration/`

Dependencies:

- Phase 16 artifact and FastAPI/Pydantic stack.

Testing:

- Endpoint contracts.
- Pydantic validation.
- Model integration.
- Error responses.
- Authentication if enabled.

Completion criteria:

- Single and batch prediction work with documented examples.
- Invalid inputs never reach the model.
- Prediction details expose model and policy versions.

### Phase 18 — Database and Transaction Management

Objectives:

- Add durable transaction, prediction, alert, model-version, and audit storage.

Expected files:

- `src/fraud_detection/db/models.py`
- `src/fraud_detection/db/repository.py`
- `src/fraud_detection/db/session.py`
- `migrations/`
- `tests/integration/test_database.py`

Dependencies:

- SQLite for local prototype or PostgreSQL for concurrent deployment.
- Migration tooling.

Testing:

- Foreign keys and indexes.
- Duplicate transaction behavior.
- Prediction and alert lifecycle.
- Audit log completeness.

Completion criteria:

- API-created transactions and predictions persist.
- Sensitive fields are absent.
- Model versions and policy versions are auditable.

### Phase 19 — Frontend Dashboard

Objectives:

- Build the overview and monitoring pages.

Expected files:

- `frontend/package.json`
- `frontend/src/pages/*.tsx`
- `frontend/src/components/*.tsx`
- `frontend/src/api/*.ts`
- `frontend/tests/`

Dependencies:

- Backend API from Phase 17.
- Database from Phase 18.

Testing:

- Contract-based API mocks.
- Loading, empty, and error states.
- Form validation.
- Accessibility basics.

Completion criteria:

- All proposed pages consume real backend endpoints.
- Experimental and operational evidence are labeled correctly.
- The dashboard does not claim production readiness.

### Phase 20 — End-to-End Integration and Testing

Objectives:

- Replay a complete transaction workflow.
- Integrate frontend, backend, database, and inference.
- Run functional, security, and performance checks.

Expected files:

- `docker-compose.yml` optional
- `tests/e2e/`
- `tests/performance/`
- `scripts/benchmark.py`
- `Makefile` or project-specific task runner

Dependencies:

- Phases 16-19.

Testing:

- End-to-end single and batch predictions.
- Alert creation and review.
- Database persistence.
- API and UI error handling.
- Concurrent and batch load tests.

Completion criteria:

- Documented local demo passes.
- Audit trail is complete.
- Test evidence is recorded as actual results.

### Phase 21 — Monitoring, Security and Final System Verification

Objectives:

- Add data-quality and delayed-label monitoring.
- Verify authentication, secrets, logging, privacy, and rollback.
- Add a controlled deployment/replay process.

Expected files:

- `src/fraud_detection/monitoring/*.py`
- `src/fraud_detection/jobs/retrain_or_review.py`
- `deployment/`
- `.github/workflows/` if CI is approved
- `docs/operations.md`

Dependencies:

- Mature labels and an approved threshold policy.
- Target hardware and operational requirements.

Testing:

- Drift and quality checks.
- Alert-volume checks.
- Security review.
- Rollback drill.
- Prospective calibration and performance validation.

Completion criteria:

- Readiness evidence exists for temporal generalization, costs, review capacity, pipeline contracts, operations, and security.
- Deployment remains gated until approval.

## 10. Final gap analysis

| Component | Current Status | Required Work | Planned Phase |
|---|---|---|---|
| Model artifact | Not Implemented | Train and package one explicitly approved candidate; no outer-test threshold or method changes | Phase 16 |
| Preprocessing artifact | Partially Implemented | Extract fitted pipeline, scaler and feature order into serializable code | Phase 16 |
| Calibration artifact | Partially Implemented | Package fitted sigmoid calibrator with approved base fit | Phase 16 |
| Threshold configuration | Proposed Only | Obtain approved policy, cost, and review capacity; configure versioned threshold | Phase 16 and later governance |
| Input validation | Proposed Only | Implement Pydantic and application-level schema validation | Phase 17 |
| Inference engine | Not Implemented | Create reusable validation, preprocessing, calibration and decision flow | Phase 16-17 |
| Candidate model | Partially Implemented | Convert exact notebook configuration into package code and approved artifact | Phase 16 |
| Base model prediction | Implemented experimentally | Preserve HistGradientBoosting configuration and no early stopping | Phase 16 |
| Feature generation/PCA contract | Not Implemented | Define upstream PCA, Time and Amount semantics | Phase 16-17 |
| Backend | Not Implemented | Implement FastAPI health, prediction, history and alert APIs | Phase 17 |
| Database | Not Implemented | Create SQLite/PostgreSQL entities and migrations | Phase 18 |
| Transaction history | Proposed Only | Implement durable transaction and latest-prediction retrieval | Phase 18 |
| Prediction audit log | Proposed Only | Implement prediction and audit records | Phase 18 |
| Fraud alerts | Proposed Only | Implement alert states and optional authorized review workflow | Phase 18 |
| Frontend | Not Implemented | Build React dashboard pages and API integration | Phase 19 |
| API integration | Not Implemented | Align typed frontend and backend contracts | Phase 19 |
| Testing | Not Implemented | Add unit, integration, model, security, performance and E2E tests | Phases 16-20 |
| Model pipeline tests | Not Implemented | Verify feature order, preprocessing, calibration and serialization | Phase 16 |
| Security | Not Implemented | Authentication, authorization, secrets, payload, log and privacy controls | Phase 17 and 21 |
| Monitoring | Proposed Only | Implement quality, drift, performance, label and alert monitoring | Phase 21 |
| Retraining | Proposed Only | Define mature labels, temporal splits and challenger approval | Phase 21 |
| Deployment configuration | Not Implemented | Add process/container/reverse-proxy/health configuration only after design approval | Phase 20-21 |
| CI/CD | Not Implemented | Add only after test suite and infrastructure requirements exist | Phase 20-21 |
| Production readiness | Needs Verification | Not currently supported; requires temporal and external evidence plus operations | Future gated approval |

## 11. Technical conclusions

The project already has a sound experimental foundation for data understanding and nested model evaluation, but it has no runtime implementation.

The first technical build must not:

- Fit a new scaler in the API.
- Recreate calibration from the original outer test.
- Copy a test-only threshold into production.
- Persist card or identity secrets.
- Claim that the local benchmark is a service-level guarantee.
- Represent the historical dataset as a real gateway feature source.

The recommended implementation order is model pipeline packaging, backend API integration, database, frontend, end-to-end testing, and then monitoring/security verification. The threshold and upstream PCA feature contract must be resolved before any production decision policy is implemented.
