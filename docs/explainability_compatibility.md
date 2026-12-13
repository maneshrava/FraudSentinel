# SHAP and Model Explainability Compatibility

## Scope

This report assesses whether SHAP can explain the saved Phase 16–21 FraudSentinel model. It does not add SHAP, retrain the model or alter model behavior.

## Current package state

The inspected environment reports:

- Python 3.14.6
- NumPy 2.5.5
- Pandas 3.1.2
- Scikit-learn 1.10.0
- SHAP: not installed

No package installation or upgrade is proposed as part of this report.

## Executable model structure

The artifact is a serialized `CalibratedClassifierCV` with `ensemble=False`. It wraps a pipeline containing:

1. A `ColumnTransformer`.
2. `StandardScaler` for `Time`.
3. Passthrough for `V1` through `V28`.
4. `StandardScaler` for `Amount`.
5. A `HistGradientBoostingClassifier` with 200 iterations, learning rate 0.1, 31 maximum leaves, no early stopping and `class_weight="balanced"`.
6. Sigmoid calibration.

The inference contract has 30 exact feature names in order:

```text
Time, V1, V2, ..., V28, Amount
```

`Class` is never an inference feature.

## TreeExplainer compatibility

The underlying fitted `HistGradientBoostingClassifier` is a tree-based estimator and may be a candidate for tree-style explanation support. However, this is a compatibility opportunity rather than a validated implementation result.

A safe implementation would need to identify the exact fitted estimator inside the calibrated artifact, retain the fitted preprocessing transformation and convert explanations back to the original 30-feature schema.

TreeExplainer should explain the underlying estimator's tree output or score interface, not the final sigmoid-calibrated probability, unless a documented transform maps the output into calibrated probability contributions. It must not be presented as an explanation of `CalibratedClassifierCV.predict_proba()` without that proof.

## Calibrated wrapper

`CalibratedClassifierCV` is not an estimator whose SHAP behavior can be assumed. The wrapper contains folds and a monotonic or sigmoid probability mapping. Explaining one internal base estimator alone would answer a different question from explaining the final artifact.

Therefore:

- Do not call SHAP directly on the wrapper without compatibility evidence.
- Do not silently substitute raw and calibrated outputs.
- Do not claim calibrated-probability contributions are causal effects.

## Model-agnostic alternatives

A model-agnostic approach could explain the final artifact's `predict_proba[:, 1]` output. Permutation feature importance and a bounded SHAP `KernelExplainer` or `PermutationExplainer` are alternatives.

Trade-offs:

| Approach | Strength | Limitation |
|---|---|---|
| TreeExplainer on underlying trees | Fast and structurally suited to trees | Explains the wrong component unless the calibrated probability mapping is handled |
| Permutation importance | Simple and model-agnostic | Correlated features and local importance require careful interpretation |
| SHAP kernel/permutation explainer | Can explain final calibrated probability | 30 features, 284,807 available rows and many background combinations increase cost |
| Dataset sampling summaries | Lower explanation cost | Selection of reference rows changes conclusions |

## Computational and data considerations

The complete dataset is available locally. A reference or background set would need to be sampled from training-only fitting rows, not the original outer test or demo traffic.

Suggested future experiment boundaries:

- Use no more than a small, documented training-only reference sample.
- Fit or transform a reference sample only after the preprocessing pipeline is fixed.
- Explain a small batch of held-out, training-only validation rows.
- Report wall time and memory.
- Compare local explanations across runs and seeds.
- Preserve feature names and exact order.

## Recommended decision

SHAP is not currently an implemented or verified capability.

The recommended first explainability implementation would be:

1. Verify a supported explainer interface against the exact saved pipeline.
2. Establish which model component is explained.
3. Use permutation importance or a bounded model-agnostic SHAP explainer for the final calibrated probability.
4. Test stability on small, training-only cohorts.
5. Label every output as associational contribution, not causal importance.

## Known limitations

- SHAP is not installed.
- Calibrated wrapper behavior is not directly validated.
- Preprocessing must be handled explicitly.
- V1–V28 are anonymized PCA components and have no documented financial meaning.
- Sample-level contributions cannot establish real-world causes.
- Any future UI would require a second validation and disclosure pass before deployment.
