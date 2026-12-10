---
name: handoff
description: Prepare a concise pointer note so a fresh session can continue this assignment. Use when the student asks for a handoff or session transfer.
argument-hint: What will the next session be used for?
disable-model-invocation: true
---

# Handoff

Update the existing `HANDOFF.md` with pointers to the files that own each fact, not a copied project summary.

1. Check the current branch and working tree before describing repository state.
2. Keep decisions in `PROJECT.md`, `GLOSSARY.md`, or `A3.md`; keep the handoff focused on where to look, current open work, and the next step.
3. Mark user statements that are not yet recorded in an owning project file as needing confirmation.
4. Add any mistake that the next session could repeat and point to its fix.
5. Leave out secrets and personal details. Do not commit or push.

The note can become stale. Tell the next session to check each pointer against current files before relying on it.
