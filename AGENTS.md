# Credit Card Fraud Detection Project Instructions

## Objective and scope
Build a learning-focused, reproducible machine learning project that identifies fraudulent credit card transactions. Work through data understanding, model baselines, logistic regression, random forests, and imbalance strategies such as undersampling and SMOTE. Do not claim a model is production-ready.

## Technology stack
Use Python with NumPy, Pandas, Matplotlib, Seaborn, Scikit-learn, Imbalanced-learn, Jupyter, and ipykernel. Keep dependencies limited to tools used directly by the project.

## Directory conventions
- `data/`: supplied source dataset; keep `creditcard.csv` unchanged.
- `notebooks/`: numbered notebooks in project order, each focused on one stage or experiment.
- `models/`: saved model artifacts only when explicitly needed in a later phase.
- `reports/`: generated reports and figures when explicitly needed.
- Root: project-wide instructions, dependency pins, and Git ignore rules.
- Use paths relative to the project root. Open Jupyter with the project root as its working directory.

## Python coding standards
- Prefer clear names, small functions, and straightforward code over clever abstractions.
- Follow PEP 8 conventions and use explicit imports.
- Make random seeds explicit for randomized splits, samplers, and models.
- Do not hide warnings or errors without explaining why.
- Explain meaningful choices in plain language in notebooks and reports.

## Notebook organization
- Use a numeric prefix and a descriptive name, such as `01_data_understanding.ipynb`.
- Start with the goal and context, then organize work into short Markdown and code sections.
- Keep notebooks runnable from the project root and use relative paths.
- Avoid checking in large, stale cell outputs. Clear outputs before sharing unless outputs are needed to document a verified result.
- Keep experiments focused; place reusable code in modules only when a later phase calls for it.

## Dataset protection
- Never modify, overwrite, delete, or silently replace the supplied `data/creditcard.csv`.
- Do not download another dataset unless explicitly requested.
- Investigate duplicate rows and their labels before deciding whether they should affect analysis. Do not remove them without an explicit, documented decision.
- Keep derived or sampled data separate from the source and document how it was created.

## Reproducibility
- Use the project `.venv` and the exact dependency versions pinned in `requirements.txt`.
- Record random seeds and important split, sampling, and model settings.
- Keep training and evaluation procedures repeatable; report package versions when they affect results.
- Report only results actually produced by a run. Label planned work as planned.

## Machine learning evaluation
- Never evaluate models using accuracy alone. Report precision, recall, F1-score, confusion matrix, and precision-recall curves as appropriate.
- Use a simple baseline to put later models in context.
- Use stratified splitting when appropriate for the rare fraud class.
- Explain the tradeoff between missed fraud and false alarms; do not select a threshold using the test set.
- Compare models on the same held-out data and report actual measurements.

## Prevent data leakage
- Split data into training and test sets before applying undersampling or SMOTE.
- Fit preprocessing transformations using training data only, then apply the fitted transformation to validation or test data.
- When sampling is part of cross-validation, use an Imbalanced-learn pipeline so sampling occurs only inside each training fold.
- Keep the test set out of model selection, threshold tuning, and preprocessing fitting.

## Testing and verification
- Before edits, inspect existing files and preserve user data and unrelated work.
- After edits, verify requested files, dependency pins, imports, and notebook format with the project environment.
- Run focused checks relevant to the change. Do not claim a check passed unless its command completed successfully.
- Do not install or upgrade packages without user approval. If compatibility issues require a package change, explain the issue and ask first.

## Module-by-module workflow
For each phase: inspect current state, agree on scope and open decisions, make the smallest useful change, verify it, and report what changed and what remains. Complete one project module at a time. Do not start the next module until the user reviews and approves the current deliverable.
