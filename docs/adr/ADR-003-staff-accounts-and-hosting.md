# ADR-003: Staff accounts and the place of data storage

**Status:** accepted for the pilot, to be confirmed with the supervisor

**Requirements:** SEC-02, SEC-05, FR-01, FR-14, NFR-06

## Issue

The change history must show who changed a batch. Names of staff are personal data, and Article 12 of the Law on Personal Data and Their Protection requires storage in a database located in Kazakhstan. The affordable hosting services considered in the risk register are located abroad.

## Alternatives

| Criterion | A. Names, hosting abroad | B. Names, hosting in Kazakhstan | C. Codes instead of names |
|---|---|---|---|
| Storage rule for personal data | Conflict | Met | Names are not stored in the system |
| Cost for two months | 0 to 26 USD | Not checked | 0 to 26 USD |
| Extra work | None | New search and setup | The owner keeps a list of codes |
| Accountability (FR-14) | Direct | Direct | Through the list of the owner |

## Decision

Option C. Each seller has a personal account with a code such as `seller1`. The list that connects codes and names is kept by the owner in the store and is not part of the system. The application stores no phone numbers, e-mail addresses or customer data.

## Consequences

- The free hosting plan can be used for the pilot without storing names abroad.
- The owner must update the list when staff change.
- A code can still point to a person for somebody who has the list. The supervisor is asked to confirm that this solution is sufficient for the pilot.
- If names are required later, the database moves to a provider in Kazakhstan. PostgreSQL and environment settings make this a deployment change and not a code change.
