# Assignment 3 — Frame, research, choose

## Inputs

- The official [Assignment 3 brief](https://github.com/bipin-a/aidi-1100-2026/blob/main/Assignments/Assignment3.md) and the local copy attached by the student.
- Local data now provided in `data/raw/`: `2024_queens.xlsx`, `2025_queens.xlsx`, and `nyc_pluto_24v2_csv/` (CSV, readme, and data dictionary). Use these exact files for checks; the official [2024 workbook](https://home4.nyc.gov/assets/finance/downloads/pdf/rolling_sales/annualized-sales/2024/2024_queens.xlsx), [2025 workbook](https://home4.nyc.gov/assets/finance/downloads/pdf/rolling_sales/annualized-sales/2025/2025_queens.xlsx), and [PLUTO 24v2 archive](https://s-media.nyc.gov/agencies/dcp/assets/files/zip/data-tools/bytes/pluto/nyc_pluto_24v2_csv.zip) remain the provenance.
- The [December 1 lecture notebook](https://aidi-1100.pages.dev/dec-01/?chapter=start&clip=st-read), especially the harness, skills, domain-modeling, and assignment sections.
- `PROJECT.md` and `GLOSSARY.md`.
- The project skills listed in `AGENTS.md`, especially `domain-modeling`, `grill-with-docs`, `human-call`, and `decision-ladder`.

## Work

1. Complete Part 1 harness decisions in `A3.md`, including what references informed this workspace and the cold-start walk test.
2. Frame the user and decision, example request/response, and meaning of one training row.
3. Research each Part 3 choice. Keep proposed choices separate from student-approved decisions; verify column names and label/class counts from the data before stating them as findings.
4. Select at least five features that can be derived from an address, its PLUTO lot, and the proposed date. Identify a sales-only field that would leak.
5. Keep answers as short jot notes with a reason and supporting source/evidence.

## Outputs

- `A3.md` Parts 1–4.
- Updated `PROJECT.md` and `GLOSSARY.md` when a definition or project-level choice is settled.
- Optional EDA evidence only after checking the actual data.

## Check before A3 is done

- The entry file routes a fresh agent to this stage from the request alone.
- The fresh agent identifies inputs, task, output files, and the student's review point without relying on chat history.
- Model/benchmark, validation, preprocessing, imbalance, outlier, feature-selection, tuning, metric, drift, and explanation choices are internally consistent.
- Every listed feature can be built from the address/date and PLUTO snapshot; no unsupported counts or column claims remain.
- The student has reviewed the decisions and can explain their reasons.
- A fresh session can find the project skills and route to them by their triggers; the skills stay short and do not reopen decisions already settled by the student.

## A3 non-goals

Do not build the training pipeline, train models, or implement the prediction service in this stage.
