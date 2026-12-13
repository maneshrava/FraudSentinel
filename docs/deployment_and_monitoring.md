# Proposed Deployment and Monitoring Plan

This document distinguishes the local implementation from a deployment proposal. Through Phase 21, the project has a local FastAPI service, SQLite persistence, React dashboard and a simulator, but no production deployment, deployed model, monitoring service, authenticated human-review workflow or approved threshold. The current readiness conclusion is **Not ready for deployment**. See the [Final Technical Report](final_technical_report.md#chapter-16-implemented-application-through-phase-21) and [Results and Analysis](results_and_analysis.md#11-application-verification-and-live-demo-measurements).

## 0. Implemented local scope

The local stack currently provides actual saved-model inference, database-backed transactions and predictions, manual alert-review endpoints, database-derived analytics and a live demonstration controlled by demo-session APIs. It does not provide authentication, authorization, HTTPS, production database administration, monitoring, backups, rate limiting or deployment configuration.

## 1. Intended future scoring flow

A controlled future prototype would receive transaction features in batch replay or shadow mode. It would validate the feature contract, apply the exact fitted training transformation, score with a versioned model, calibrate the score, and route according to an approved threshold. The project has selected Balanced Gradient Boosting with sigmoid calibration for further evaluation; it has not selected a production threshold. The 75% recall floor and 90% recall target in Phase 13 are illustrative analysis scenarios only.

```mermaid
flowchart LR
    A[Batch replay or future transaction input] --> B[Validate schema, types, missingness, ranges]
    B --> C[Apply versioned training preprocessing]
    C --> D[Balanced Gradient Boosting candidate]
    D --> E[Sigmoid calibration]
    E --> F[Business-approved threshold policy]
    F --> G[Approve / send to review / hold]
    G --> H[Human decision and later label]
    B --> I[Log input-contract result]
    E --> J[Log score, versions, latency]
    G --> J
    H --> J
    J --> K[Auditable monitoring]
```

**Figure D1. Proposed scoring architecture.** The final action labels and policy depend on a future business process; they are not part of the current notebook implementation.

Before scoring, the input contract should define feature names and order, types, units, finite-value rules, allowed ranges, missing-value handling, and the availability time of each feature. The current `Time` field is elapsed seconds within this historical file, not a production calendar timestamp. Online values must use the same semantics as training. Schema failures should stop scoring or route to a documented safe path; silent column reordering or default substitution is not acceptable.

The transformation must be the fitted training pipeline used by the approved candidate. It standardizes `Time` and `Amount` and passes V1–V28 through. Re-fitting a scaler on live or test traffic would change score behavior and leak deployment data into model preprocessing. Calibration must follow the base estimator exactly as in the saved pipeline. Every score should bind to model, preprocessing, calibration, and policy versions.

## 2. Batch versus real-time

The source data is a two-day static table and provides no request-rate, authorization-time latency SLO, upstream feature contract, network, queue, database, or concurrent-request evidence. The Phase 13B benchmark is a local CPU/DataFrame microbenchmark. Its latest figures are single-record median 7.3969 ms and p95 10.8894 ms, with 188,395.9 rows/second at batch size 8,192. These measurements exclude network and service overhead and vary with hardware and system load. They do not demonstrate production latency or capacity.

Batch replay or shadow scoring is the defensible first prototype because it supports controlled output inspection and alert-volume estimation without affecting authorization decisions. Real-time inference should be considered only if a real process requires it and a feature contract, latency budget, throughput demand, and failure behavior are specified.

## 3. Monitoring design proposal

Monitoring thresholds and cadences below are proposals, not standards or project measurements. Establish baselines from representative prospective traffic before setting alert limits.

| Area | Measures | Suggested response |
|---|---|---|
| Input quality | Schema and version, types, missing/non-finite values, range checks, duplicate rate, feature availability | Reject/quarantine invalid batches; investigate schema or source changes |
| Feature drift | Time, Amount, V1–V28 distributions; fixed-bin PSI and complementary distribution summaries | Investigate changes; do not infer model failure from a drift statistic alone |
| Score/policy drift | Probability quantiles and histograms, alert rate, alert volume by channel and policy version | Compare with review capacity and recent reference periods |
| Delayed-label performance | Precision, recall, F1, AP, confusion counts, Brier/log loss, calibration slope/intercept after labels mature | Review at agreed label-maturity intervals; investigate sustained degradation |
| Operations | End-to-end latency, p95, timeouts, errors, CPU/memory, queue depth, model and pipeline version | Route through an approved fallback or queue; notify the named owner |
| Human review | Dispositions, overrides, reviewer agreement, appeals/reversals, label source and maturity | Audit label quality and selection bias; retain an independently sampled audit set where permitted |

Population Stability Index compares reference and current bin proportions using \(\sum_j(q_j-r_j)\log(q_j/r_j)\), with smoothing needed for empty bins. Bins and alert limits must be fixed using suitable reference data. PSI is a screening signal rather than evidence that fraud performance is harmed. Concept drift requires outcome labels and can therefore be observed only after label delay.

**Figure D2. Proposed monitoring and retraining lifecycle.**

```mermaid
flowchart TB
    A[Versioned scores, inputs, actions, delayed labels] --> B[Quality, drift, performance, operations monitors]
    B --> C{Validated sustained issue?}
    C -- No --> D[Continue monitoring and retain audit trail]
    C -- Yes --> E[Investigate data, labels, costs, and failure mode]
    E --> F[Train challenger on matured earlier data]
    F --> G[Chronological validation and group-aware duplicate handling]
    G --> H[Independent later-period evaluation]
    H --> I{Human approval and agreed gates?}
    I -- No --> D
    I -- Yes --> J[Register version; shadow or canary]
    J --> K{Monitoring gates remain satisfied?}
    K -- Yes --> L[Continue controlled rollout]
    K -- No --> M[Rollback to prior compatible approved version]
    M --> D
```

## 4. Retraining, versioning, and rollback

Do not trigger retraining automatically from a drift alert. Retraining should use sufficiently mature labels, retain the time at which features became available, and use a chronological split: earlier training, later validation for calibration and threshold policy, and a still-later untouched evaluation window. Exact duplicate groups must be kept together or purged across boundaries. Challenger and current candidate comparisons should use identical time windows, agreed costs, and the same policy evaluation rules.

A version record should bind the estimator/calibrator artifact hash, feature schema, preprocessing definition, training window, source-data reference, code revision, package versions, seeds, calibration method, threshold policy, evaluation report, and approval identity. Prediction logs should include the version ID, event time, score, action, and later outcome linkage. Rollback means returning to a previously approved compatible version after a defined gate failure; it is not simply loading the latest artifact.

## 5. Readiness gates not yet met

| Readiness dimension | Current project evidence | Evidence still required |
|---|---|---|
| Temporal generalization | Random group-safe CV over 48 hours | Independent later-period and external-cohort validation |
| Decision policy | Illustrative thresholds and FP/FN trade-offs | Business-approved costs, review capacity, and acceptance gates |
| Calibration | One validation comparison and five nested outer folds | Prospective, longer-term calibration and delayed-label monitoring |
| Data pipeline | Offline CSV schema and fitted preprocessing | Versioned online/batch feature contract, integration, and failure tests |
| Human process | Review is proposed only | Actual staffed workflow, label QA, audit sampling, and bias controls |
| Operations | Local benchmark only | Target-hardware, concurrency, load, availability, and SLO tests |
| Governance | No deployment process in repository | Privacy/security review, access controls, audit ownership, rollback drill |

The current evidence supports further offline evaluation only. It does not support real transaction decisions, a production claim, or a final alert threshold.
