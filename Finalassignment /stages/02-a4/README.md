# Assignment 4 — Build the data and compare models

## Inputs

- Student-reviewed A3 choices in `A3.md`.
- `data/raw/2024_queens.xlsx`, `data/raw/2025_queens.xlsx`, and `data/raw/nyc_pluto_24v2_csv/pluto_24v2.csv`, with the accompanying PLUTO readme/data dictionary and source notes.
- `PROJECT.md`, `GLOSSARY.md`, and the model/validation choices carried forward from A3.

## Work

1. Inspect workbook and PLUTO schemas before coding. Confirm borough/block/lot keys, building-class mapping, sale date/price fields, ZIP, and chosen feature columns.
2. Build a reproducible lot join and eligible-sale filter; report unmatched rows and exclusions.
3. Build each 2025 label from eligible same-ZIP sales in the prior 12 months, strictly before the target date; require at least 20 comparisons. Prevent the target sale from entering its own median.
4. Add only A3-approved prediction-time features. Keep 2025 outcomes and sale-only columns out of the feature matrix.
5. Develop on January–June 2025. Tune and validate using a time-ordered strategy from A3. Keep July–December 2025 untouched until final evaluation.
6. Compare the selected models against the agreed simple benchmark with the agreed primary metric; record calibration/secondary metrics as appropriate.
7. Review errors, split differences, feature availability, and explanations with the student before carrying a model forward.

## Outputs

- Reproducible preprocessing/training workflow, with data access and generation instructions.
- Experiment results, class share/counts, split comparison, exclusions, and a selected model justified against the benchmark.
- Updated `PROJECT.md` with the selected model artifact and exact feature/preprocessing contract.

## Check before A4 is done

- Label windows and eligibility match the course brief; no target leakage or train/test contamination.
- Model comparison includes the benchmark and honors the untouched second-half holdout.
- Results can be reproduced from documented inputs and commands.
- Student understands and accepts the comparison and model selection.
