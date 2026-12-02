# Project glossary

| Term | Meaning in this project |
|---|---|
| Eligible sale | A Queens sales record in a building class category `01`–`03`, with recorded price of at least $10,000, matched to a PLUTO lot with a valid ZIP. |
| PLUTO lot | A NYC tax lot represented in PLUTO 24v2, identified for the assignment join by borough, block, and lot. |
| Proposed sale date | The date supplied with an address for a prediction request. |
| Comparison window | The 12 months before a sale date, ending on the preceding day. |
| Comparison sales | Eligible sales in the same PLUTO ZIP and comparison window. |
| Above-median label | `1` when the target sale price is strictly greater than the comparison-sales median; `0` when equal to or below it. |
| Training row | A single eligible 2025 sale with a valid PLUTO match, enough comparison sales to form a label, and features available from its lot and sale date. |
| Feature leakage | Using information that would not be available from only the requested address and proposed date when the prediction is made. |
| Walk test | A cold-start check where a fresh agent, without chat history, uses only the harness files to route and explain the next assignment step. |
