# Handoff: Queens Sale Classifier

This file gives a fresh Codex session the context needed to continue the AIDI 1100 assignment. Read `AGENTS.md`, `PROJECT.md`, and `GLOSSARY.md` first; then use the relevant stage guide.

## Repository and workspace

- Local project folder: `Finalassignment/` inside the GitHub Desktop clone of `Mict223/AIDI-1100-Assignments`.
- Current branch is `main`; `origin` points to `https://github.com/Mict223/AIDI-1100-Assignments.git`.
- The project folder was copied/moved from a similarly named folder with a trailing space (`Finalassignment `). At handoff time, Git shows the old tracked folder deleted and this new `Finalassignment/` folder untracked, along with a modified repository-root `.DS_Store`. This appears to be the user's folder move. Preserve it; do not run reset, clean, or restore commands.
- `data/raw/` contains the assignment workbooks and extracted PLUTO 24v2 files. `.gitignore` in this project folder excludes `data/raw/` and Finder `.DS_Store` files. Keep raw data local; do not commit it.
- The student wants to review changes and explicitly approve each commit/push. Do not commit or push without that approval.

## Goal and assignment stages

The project predicts, from a Queens address and proposed sale date, whether an eligible sale would be above the median of eligible sales in the same PLUTO ZIP during the prior 12 months, ending the day before the sale.

- **A3:** harness, framing, research decisions, and address/date-buildable features. No model code or training.
- **A4:** build the sale/label pipeline and train/compare models using the approved A3 decisions.
- **A5:** serve the chosen model with a FastAPI endpoint and matching prediction-time feature pipeline.

The assignment eligibility rules are building-class categories `01`–`03`, price at least $10,000, a matched PLUTO lot with valid ZIP, and at least 20 comparison sales.

## User preferences and decisions already discussed

- The student wants manageable steps, plain explanations, and to remain responsible for understanding and approving decisions.
- The student reviewed and accepted the harness draft for now.
- For the Part 2 user framing, the student selected a Queens real-estate agent/advisor.
- The framing draft treats the classifier as a screening cue for listing discussions, not as a dollar valuation. It proposes returning both class and probability; probability calibration still needs evaluation.
- Example request in `A3.md`: `83-28 268 Street, Queens, NY 11004`, proposed date `2025-10-15`. The response's `0.63` is explicitly a dummy placeholder, not a prediction.

## Current artifacts

- `AGENTS.md`: entry instructions and routing to A3/A4/A5.
- `stages/01-a3/README.md`, `stages/02-a4/README.md`, `stages/03-a5/README.md`: stage inputs, work, outputs, and checks.
- `.agents/skills/`: project-local skills for domain modeling, grilling, decisions, catch-up, handoff, and plain-language restatement. `SOURCES.md` records source links and license notices.
- `GLOSSARY.md`: shared terms such as eligible sale, comparison window, and leakage.
- `A3.md`: currently contains Parts 1–4, including data checks, research choices, and a feature table. It reports the fresh-session walk test and records the earlier harness review.

## Current A3 status

The student says the A3 assignment work is complete and the recording has been made. They then asked to add selected skills to the harness. Those skill changes happened after the recording, so check whether the recording shows the revised harness before submission. The student has not stated whether the public course-repository link has already been submitted.

## Data available locally

- `data/raw/2024_queens.xlsx`
- `data/raw/2025_queens.xlsx`
- `data/raw/nyc_pluto_24v2_csv/pluto_24v2.csv`
- `data/raw/nyc_pluto_24v2_csv/pluto_readme.pdf`
- `data/raw/nyc_pluto_24v2_csv/pluto_datadictionary.pdf`

The previous A3 draft reports 7,651 eligible matched sales in 2024; 7,908 in 2025; 7,894 labeled 2025 rows; 4,230 positive labels (53.6%); and H1/H2 development and holdout counts. Treat these as claims recorded in `A3.md` and verify from the local source files before relying on them.

## Suggested next steps

1. The fresh-session walk test passed after the revised `AGENTS.md` and skill set; rerun if either changes.
2. Compare the completed recording with the revised harness; record again only if it no longer shows the current harness clearly.
3. Confirm whether the public course-repository link has been submitted.
4. Keep raw datasets local; `.gitignore` excludes `data/raw/`.
5. Show the student the diff and wait for explicit approval before committing or pushing.

Target follow-up thread supplied by the student: `codex://threads/01a23d50-f86f-7780-8d60-48a87a65dcdf`.
