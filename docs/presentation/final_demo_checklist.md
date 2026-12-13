# Final Live Demo Checklist

## Before presenting

- [ ] Open the project root in PowerShell.
- [ ] Activate `.venv`.
- [ ] Confirm the CSV SHA256 matches `76274B691B16A6C49D3F159C883398E03CCD6D1EE12D9D8EE38F4B4B98551A89`.
- [ ] Confirm the model SHA256 matches `EED8A5AC5C63BE027F160A221E0D5BB92E89C1D382AC9787802983B905DE9B09`.
- [ ] Run `alembic upgrade head`.
- [ ] Confirm no existing demo session is running.
- [ ] Start FastAPI on `127.0.0.1:8000`.
- [ ] Start Vite on `127.0.0.1:3000`.
- [ ] Open the browser at `http://127.0.0.1:3000`.
- [ ] Verify backend connectivity indicator.
- [ ] Verify database connectivity indicator.
- [ ] Close browser extensions or overlays that may obscure the UI.
- [ ] Set browser zoom to 100%.
- [ ] Use 1440x900 viewport.

## Demo sequence

- [ ] Overview dashboard.
- [ ] Explain `PENDING_VALIDATION`.
- [ ] Transactions page.
- [ ] Open a real transaction detail.
- [ ] Predictions page.
- [ ] Open a prediction detail.
- [ ] Model Insights page.
- [ ] Live Fraud Intelligence page.
- [ ] Set 60 transactions/minute.
- [ ] Set batch size 1.
- [ ] Start simulator.
- [ ] Allow at least two batches.
- [ ] Open a synthetic incoming prediction.
- [ ] Pause simulator.
- [ ] Resume simulator.
- [ ] Stop simulator.
- [ ] Reset session.
- [ ] Do not show a confirmed-fraud alert.

## Narration checkpoints

- [ ] Accuracy is not the primary rare-fraud metric.
- [ ] Duplicate groups are isolated.
- [ ] Phase 10, 11 and 13 results are not combined.
- [ ] Sigmoid calibration is separate from discrimination.
- [ ] 90% recall is illustrative and can create thousands of false positives.
- [ ] Synthetic records come from resampled dataset feature rows.
- [ ] Synthetic risk does not prove real-world performance.
- [ ] Latency is a local application measurement.
- [ ] Authentication and deployment are not implemented.

## Fallback plan

- If the backend fails: show a screenshot and explain the startup command.
- If the browser fails: use `/docs` and captured screenshots.
- If demo records are empty: explain that live simulation is not a fake-record fallback.
- If a chart is slow: show transaction/prediction tables instead.
- If the database is unavailable: show the backend health error state.

## End

- [ ] Stop frontend server.
- [ ] Stop backend server.
- [ ] Stop demo session.
- [ ] Reset demo session.
- [ ] Do not delete historical development records.
