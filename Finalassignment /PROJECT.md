# Project brief

## Goal

Build one Queens property sale classifier across AIDI 1100 Assignments 3–5.

- **A3:** define the user decision, training row, research choices, and features buildable from an address and proposed date. No model code.
- **A4:** build the eligible-sale/label pipeline using 2024–2025 sales and PLUTO 24v2, then train and compare the selected models.
- **A5:** serve the selected model through FastAPI and build its prediction-time features from an address and date.

## Assignment target

For a Queens address and proposed sale date, predict whether its eligible sale price would be above the median of eligible sales in its PLUTO ZIP over the preceding 12 months, ending the day before the sale. The course brief specifies building class categories `01`–`03`, price at least $10,000, a matched lot with a valid ZIP, and at least 20 comparison sales. The 2024 and 2025 Queens sales workbooks provide sales; PLUTO 24v2 provides the ZIP and property attributes.

## Working agreement

- Keep this brief current as decisions become accepted; identify proposals as proposals.
- Prefer small artifacts that directly support the assignment. Do not install a reference framework just to imitate its size.
- The student reviews domain and modeling decisions and verifies evidence. The agent supports research, drafting, implementation, and explanation.
- For A3, retain jot-note answers in `A3.md`; do not write long essay answers.

## Current status

- Harness: selected, focused skills added under `.agents/skills/`; the fresh-session walk test after those additions passed.
- A3 Part 2: framing draft added; the sample address is verified in PLUTO 24v2.
- A3 Parts 1–4: content and decisions approved by the student; no models trained.
- Recording: made, per the student's update. Check whether it shows the revised harness before submitting it.
- Public course repository submission: the repository is cloned locally; whether the course submission link has been submitted is not recorded here.
- A4: pipeline and approved H1 experiments run; reference counts matched. Random Forest is the current H1-selected candidate, with one H2 evaluation recorded. Candidate awaits student review before it is carried into A5. The A4 recording remains to be made.
- A5: not started; use the reviewed A4 model, metadata, and `src/a4/features.py` as the handoff.
- Walk test: fresh-session routing and skill discovery passed after the skill additions; rerun if the entry file, stage routes, or skill list changes.
