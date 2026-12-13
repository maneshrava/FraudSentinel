# 5–7 Minute Live Demo Script

## Timing

| Section | Time |
|---|---:|
| Problem and dataset | 0:00-0:55 |
| Methodology and model evaluation | 0:55-2:15 |
| System architecture | 2:15-2:50 |
| Live application walkthrough | 2:50-5:50 |
| Limitations and close | 5:50-6:45 |

## Opening

"FraudSentinel is a reproducible credit-card fraud research project that also includes a local FastAPI and React application. The key result is not simply that a model can be accurate: the project shows why accuracy is misleading for rare fraud and how to separate training, validation, calibration, threshold choice and operational limitations."

## 1. Problem and dataset

### Demonstrate

- Open [the README](../../README.md).
- Show the 284,807-row dataset, 492 fraud cases and 0.172749% prevalence.

### Narrate

"The class is extremely imbalanced. A majority-only classifier can be 99.8262% accurate on the outer test while detecting zero fraud. That is why this project reports confusion counts, precision, recall, F1, specificity, Average Precision and ROC-AUC rather than accuracy alone."

### Important limitation

The data contains 48 hours and 492 fraud labels. It is not temporal, external or prospective evidence.

## 2. Data and leakage controls

### Demonstrate

- Optionally show the class-distribution figure.
- Refer to [methodology](../methodology.md).

### Narrate

"Exact complete rows are grouped into duplicate identities. The project reproduces a StratifiedGroupKFold split seed 42, using 227,845 outer-training rows and 56,962 outer-test rows with zero duplicate-group overlap. Only Time and Amount are standardized. V1 through V28 pass through unchanged."

"Preprocessing is fit from fitting rows only. Sampling is not used. The outer test was reused across several development phases, so those scores are retrospective, not independent validation."

## 3. Model selection

### Demonstrate

- Refer to the results table.
- Use [results and analysis](../results_and_analysis.md).

### Narrate

"The shortlisted candidates were Balanced Logistic Regression, Random Forest and Balanced Gradient Boosting. Phase 10 training-only group-safe validation gives Balanced Gradient Boosting mean F1 0.8667 and AP 0.8504. Random Forest has F1 0.8502 and AP 0.8417. Logistic Regression has high recall but approximately 1,049 false positives per validation fold."

"The selected candidate is Balanced HistGradientBoostingClassifier: 200 iterations, learning rate 0.1, 31 maximum leaves, no early stopping and class_weight='balanced'."

## 4. Calibration and threshold

### Narrate

"Phase 11 uses a single training-only validation split and selects sigmoid calibration for Balanced Gradient Boosting by validation Brier score. It improves validation Brier from 0.000412 to 0.000399 and log loss from 0.004144 to 0.002591. Phase 13 uses separate nested outer-fold evaluation and reports F1, precision, recall and false-positive counts."

"Phase 13 nested F1 policy averages precision 0.9283, recall 0.8092 and F1 0.8633 across five outer folds. The 90%-recall scenario averages precision 0.0216 and 5,536.6 false positives per fold. It is illustrative, not an approved operating threshold."

"The threshold remains PENDING_VALIDATION."

## 5. Architecture

### Demonstrate

- Open [README](../../README.md) architecture diagrams.
- Optionally open API documentation locally.

### Narrate

"The Phase 16 package contains preprocessing, the classifier and calibration artifact. Phase 17 adds FastAPI. Phase 18 persists transactions, predictions, model versions, alerts and audit logs in SQLite. Phase 19 adds React. Phase 21 adds a backend-managed live demo."

"The frontend does not calculate model probabilities. It calls the API, which loads the saved Phase 16 artifact once and calls the same Phase 16 prediction engine."

## 6. Live application walkthrough

### Backend and frontend

```powershell
alembic upgrade head
python -m uvicorn src.fraud_detection.api.main:app --host 127.0.0.1 --port 8000
```

```powershell
cd frontend
npm run dev
```

Open `http://127.0.0.1:3000`.

### Screen sequence

1. **Overview**
   - Point to backend and database connectivity.
   - Read only the displayed database totals and average model risk.
   - Say: "These are stored-record metrics, not confirmed-fraud counts."

2. **Transactions**
   - Open transaction history.
   - Open one transaction detail.
   - Explain that the transaction table contains source, amount, status and timestamp, not payment-card secrets.

3. **Predictions**
   - Open prediction history.
   - Show model-estimated risk, model version and `PENDING_VALIDATION`.
   - Open one prediction detail.

4. **Model Insights**
   - Show sigmoid calibration and the Phase 16 model version.
   - State that no operating threshold is configured.

5. **Live Fraud Intelligence**
   - State that every record is synthetic.
   - Set 60 transactions per minute and batch size 1.
   - Start the demo.
   - Let several batches complete.
   - Point to generated, successful, failed and latency metrics.
   - Open an incoming prediction and explain that the risk is an actual saved-model output.
   - Pause, resume and stop.
   - Reset only after stopping; explain that reset removes only demo-linked records.

6. **Fraud Alerts**
   - Show that no alert was created automatically.
   - Explain the manual review workflow and `DEMO_USER` limitation.

### Live fallback

If backend startup fails:

- Check Uvicorn terminal errors.
- Verify `alembic upgrade head`.
- Verify `.venv\Scripts\python.exe`.
- Do not show an old screenshot as live data.

If frontend fails:

- Check Vite output.
- Verify `npm install` and `frontend/.env.local`.
- Fall back to API documentation and the captured overview/live screenshots.

If the database is empty:

- Show the empty-state handling.
- Use the existing isolated screenshot set.
- Do not seed or fabricate records for the presentation.

## 7. Testing and close

### Narrate

"The verified baseline is 49 Python tests and 6 Playwright Chromium tests. Frontend lint and production build pass. The model artifact and CSV hashes match the documented values."

"The project remains limited by 48-hour static data, anonymized features, a repeated outer test, no approved threshold and no deployment controls."

"The result is a defensible local research and demonstration system, not a production-ready fraud detector."

## Closing sentence

"FraudSentinel demonstrates the full scientific and engineering workflow: honest rare-event evaluation, calibration and nested validation, a reusable model pipeline, persistent application records and a carefully labelled synthetic live demo."
