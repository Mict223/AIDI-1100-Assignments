# Assignment 5 — Serve the prediction

## Inputs

- Student-reviewed model and feature contract from A4.
- The trained artifact and exact preprocessing steps.
- PLUTO 24v2 lookup data (or an explicitly chosen address-to-lot lookup process).
- `PROJECT.md` and `GLOSSARY.md`.

## Work

1. Define and document the request fields: Queens address and proposed sale date.
2. Resolve the address to the same PLUTO borough/block/lot record used by the model; handle no match, ambiguous match, and missing feature cases explicitly.
3. Build all features with the same names, types, order, and transformations used in A4 using only the address, proposed date, and approved PLUTO snapshot.
4. Return the predicted class and probability if A3 selected both, plus a plain explanation of what the result means and a clear error when the address cannot be served.
5. Wrap prediction in FastAPI and package the app/model/data requirements for a repeatable local run (Docker only if required by the course instructions or student chooses it).

## Outputs

- FastAPI prediction endpoint and documented request/response examples.
- Matching prediction-time feature pipeline and run instructions.
- Verification evidence for valid, unknown, ambiguous, and missing-data requests.

## Check before A5 is done

- A5 feature construction matches A4's training contract exactly.
- The request contains only address and date; no unavailable sale outcome enters features.
- Error paths are clear and do not produce misleading predictions.
- The student can start the service and explain an example response.
