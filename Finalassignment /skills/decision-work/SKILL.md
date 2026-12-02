---
name: decision-work
description: Clarify Queens sale-classifier terms, compare concrete edge cases, and record evidence-backed project decisions. Use when planning A3 choices or changing the project glossary or decision notes.
---

# Decision work

Use this skill when the student and agent need to agree on what a project term or decision means. The student owns the decision; the agent helps make trade-offs visible.

## Steps

1. Read `PROJECT.md` and the relevant entries in `GLOSSARY.md`.
2. State the unresolved question in plain language. Point out conflicting definitions or assumptions instead of silently choosing one.
3. Give one or two concrete examples or edge cases that could change the answer. For data decisions, check the assignment brief and source columns before treating an assumption as fact.
4. Offer a small set of options with the practical consequence of each. Recommend one only when evidence supports it; label it as a proposal.
5. Ask the student to resolve decisions that change the target, usable-at-prediction-time features, validation design, or serving contract. Don't ask them to approve routine reversible wording or file choices.
6. Once settled, update `GLOSSARY.md` for vocabulary or `A3.md` for an assignment decision. Keep assignment answers to concise jot notes and cite the evidence/source near the decision.
7. Check that the decision agrees with the A3, A4, and A5 stage guides. If new evidence changes it, reopen the affected decision and note what changed.

## Boundaries

- A glossary defines terms; it is not a data dictionary or a place for implementation details.
- Do not claim a data distribution, class balance, feature column, or model result without checking the source.
- Do not treat an agent recommendation as the student's decision.
- Do not add a formal decision record for an ordinary, easy-to-reverse choice.
