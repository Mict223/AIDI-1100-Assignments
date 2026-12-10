# Queens Sale Classifier workspace

This project is the AIDI 1100 three-part assignment. The student owns the project decisions and checks the agent's work.

## Start here

1. Read `PROJECT.md` for the current scope and open decisions.
2. Read `GLOSSARY.md` before changing project language.
3. Find the assignment stage from the task:
   - Assignment 3 planning/research: `stages/01-a3/README.md`
   - Assignment 4 data pipeline and model experiments: `stages/02-a4/README.md`
   - Assignment 5 prediction-time pipeline and FastAPI service: `stages/03-a5/README.md`
4. Use the project skills in `.agents/skills/` when their triggers fit the task. The list below shows which one owns each workflow.

## Skills

- `domain-modeling`: resolve Queens-sale terms, edge cases, and glossary changes.
- `grilling`: interview the student about an unresolved plan or design.
- `grill-with-docs`: coordinate the separate `grilling` and `domain-modeling` skills when both are needed.
- `decision-work`: research and record A3/A4/A5 modeling choices with evidence.
- `human-call`: decide whether to act, investigate, or ask the student.
- `decision-ladder`: present one consequential open choice in a structured format.
- `ketchup`: give a read-only catch-up after a pause.
- `handoff`: update the project handoff pointers for a fresh session.
- `bro`: restate the last answer in the project's plain-language voice.

## Working style

- Work in small, understandable steps. Explain choices in plain language and keep updates concise.
- Keep the student in control: offer evidence and a recommendation, but do not invent their rationale, claim they approved a choice, or present unverified results as facts.
- Research claims that depend on the data, course brief, or changing tools. Point to the source and distinguish verified evidence from a proposal.
- Ask the student when a decision materially changes the target, feature availability, evaluation, or serving contract. For routine reversible details, make a sensible choice and explain it.
- Before editing, inspect the project state and preserve existing work. Do not add or run tests unless the student asks for testing or verification.
- Assignment 3 is planning and evidence gathering only: do not write model code or train a model in that stage.
- Never use information unavailable at request time as a model feature. Keep an auditable link between a decision, its evidence, and the stage where it will be implemented.

## Stage checks

Each stage guide names its inputs, work, outputs, and human check. Do not advance a consequential choice until its owner has reviewed it. A check is a review gate, not a claim that work has passed.
