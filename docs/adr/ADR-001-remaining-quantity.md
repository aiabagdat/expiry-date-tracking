# ADR-001: Source of the remaining quantity of a batch

**Status:** accepted, 27 December 2026

**Requirements:** FR-07, FR-08, FR-09, BR-03, BR-04, BR-05

## Issue

The risk flag compares the quantity left in a batch with expected sales. UMAG reports sales per product, not per batch, so the quantity left in a batch is not available from any existing source.

## Alternatives

| Criterion | A. Calculate from UMAG sales | B. Staff count every batch daily | C. Staff confirm listed batches |
|---|---|---|---|
| Staff time (SC3, at most 10 minutes) | None | High, grows with every batch | Low, only listed batches |
| Accuracy | Unknown, because it assumes that the oldest units are sold first | High | High on the day of the count |
| Dependence on UMAG | Needs a new sales file every day | None | Needs sales only for the average |
| Behaviour without new data | The quantity becomes wrong unnoticed | The list becomes incomplete | The last count and its date stay visible |

## Decision

Option C. The quantity starts as the quantity received and changes only when a seller confirms a count or records an outcome. The rule compares this quantity with expected sales from the day of the count to the expiry date.

Daily subtraction of expected sales would not add information, because the same amount would be removed from both sides of the comparison and the flag would not change.

## Consequences

- Staff time is spent only on batches that need attention.
- A flag can change only after a new count, a new batch or new sales data.
- If two batches of a product were counted on different days, the older count is not reduced. The rule then produces too many warnings rather than too few. False warnings are measured in the pilot (R-05).
- The rule is implemented as a function without database access, so all cases of the decision table are tested directly.
