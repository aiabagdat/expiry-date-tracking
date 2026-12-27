---
title: "Expiry Date Tracking System for Grocery Stores"
subtitle: "Project Assignment 2: Project Plan, Requirements and Design"
author: "Aisulu Azimkhan"
---

# Abstract

This report develops the project defined in Assignment 1 into an implementable design. Eight weaknesses of the first report are corrected, and the system is specified by 29 requirements, 22 acceptance tests and a backlog of 150 hours that includes a reserve of 12%. Thirteen risks are assessed by probability, delay and cost. The proposed architecture is a modular monolith, documented in four views and three architecture decision records. A proof of concept compared two barcode libraries on 20 new codes under eight conditions. Neither library satisfied the criterion in every condition, and each returned one wrong code. In a subsequent test on an iPhone, the selected library read 18 of 20 real products without a wrong code, with a median time of 4.2 seconds. The design therefore verifies each code against the product catalogue, displays the product name and retains manual entry. It also supports several products with one barcode, a situation reported for the store studied. The first end-to-end workflow, from the receipt of a batch to its outcome, operates on test data and is covered by 45 automated tests. The plan provides for a working core scenario at the Midterm and a four-week pilot from 18 January 2027.

# 1. Corrections to Assignment 1

The problem, the aim, the minimum viable product (MVP) and the target values of the success criteria SC1 to SC8 remain unchanged. A review of the submitted report identified eight points that were incomplete or not feasible. The corrections in Table 1 replace the original statements and apply throughout this report. UMAG denotes the retail system used in the stores.

Table 1. Corrections to Assignment 1

| ID | Assignment 1 | Weakness | Correction | Used in |
| --- | --- | --- | --- | --- |
| CH1 | Section 1.5: the risk flag uses the quantity remaining in a batch. | The source of this quantity was not defined. UMAG reports sales per product, not per batch. | The remaining quantity is the last one confirmed by staff, starting from the quantity received. | BR-04, FR-09 |
| CH2 | Sections 1.5 and 5.1: the daily list shows batches that expire soon, with a risk flag. | A large batch with a distant expiry date that will not sell in time was not covered. | Every open batch is checked, and a batch at risk is listed even before its warning period. | BR-04, FR-07, FR-08 |
| CH3 | Section 1.5: each batch is marked as sold, exchanged or discounted. | A discounted product can still expire on the shelf. | Discounted is a status mark that keeps the batch open. Only sold and exchanged quantities reduce it. | BR-07, FR-11 |
| CH4 | Section 3: four baseline weeks and four pilot weeks. | No dates were set, and Assignment 4 is due in Weeks 7 to 8, before a full pilot can finish. | The baseline runs from 21 December to 17 January. The pilot runs from 18 January to 14 February, with an interim result after two weeks. | Section 6 |
| CH5 | Section 1.7: 150 hours. | The planned tasks used all 150 hours and left no reserve. | Hours are redistributed, with a reserve of 18 hours. | Section 4 |
| CH6 | Section 4.2: tests follow boundary value and equivalence class testing. | These methods do not cover combinations of dependent conditions, such as quantity, sales and days left. | A decision table is added for the risk rule. | AT-08 |
| CH7 | Section 4.2: the limits of free hosting are acceptable for a pilot. | A check showed that free plans expire after about one month and that one of them has no backups. | Hosting is treated as a financial risk with a daily backup and a paid fallback. | R-07, NFR-06 |
| CH8 | Section 5.4: SC8 includes a check of the risk rule on past UMAG sales. | No past expiry dates exist, so past sales cannot show whether a flag was correct. | SC8 is measured only on pilot batches. False warnings are reported as well. | Section 6 |

# 2. Software Requirements Specification

This section contains the software requirements specification (SRS) of the system. Requirements are prioritised at three levels. Must denotes a requirement of the MVP, Should a planned requirement that can be postponed, and Could a stretch goal. A batch is defined as one product delivered to one store with one expiry date.

## 2.1 Business Rules

The business rules in Table 2 define the terms used in the functional requirements.

Table 2. Business rules

| ID | Rule |
| --- | --- |
| BR-01 | The expiry date is the last day on which a product may be sold. A batch is expired from the next day. Dates use Astana local time. |
| BR-02 | Days left equals the expiry date minus today. A batch is expiring soon when days left is from 0 to the warning period of its product group. The period of each group is given in Table 3. A period of 3 days applies to products without a group. |
| BR-03 | Average daily sales equal the units sold in the store over the last 28 days of imported sales, divided by 28. |
| BR-04 | An unexpired batch is at risk when its confirmed quantity, plus the confirmed quantity of earlier-expiring open batches of the same product and store, is greater than average daily sales multiplied by the days from the latest quantity confirmation to the expiry date. |
| BR-05 | If a product has no imported sales, its risk is shown as unknown. It is never shown as safe. |
| BR-06 | An expired batch with a remaining quantity above 0 appears in the exchange list of its supplier. Products without a supplier appear under “Supplier unknown”. |
| BR-07 | Sold and exchanged quantities reduce the remaining quantity. A batch closes when it reaches 0. Discounted is a status mark and does not close the batch. |
| BR-08 | An expired batch can be exchanged but cannot be marked as discounted. |

BR-01 follows the practice of the stores and the legislation of Kazakhstan, which prohibits the sale of goods after the end of their shelf life (Republic of Kazakhstan, 2007, Article 12; Republic of Kazakhstan, n.d., Article 32). Neither of the cited articles prohibits sale on the last day. The date and hour printed on the package always take precedence.

BR-04 assumes that the units with the earliest expiry date are sold first. An older count is not reduced automatically, so the rule tends to produce too many warnings rather than too few.

Table 3. Warning periods by product group

| Product group | Storage period in the source, from +2 to +8 °C | Warning period, days |
| --- | --- | --- |
| Yoghurt | 14 days | 3 |
| Kefir and similar products, sealed | 7 days | 3 |
| Pasteurised milk, sealed | 5 days | 2 |
| Sour cream, 20 to 30% fat | 72 hours | 2 |
| Cooked sausage, highest grade | 72 hours | 2 |
| Frankfurters, chilled meat and poultry | 48 hours | 1 |
| Cottage cheese; cakes without butter cream | 36 hours | 1 |
| Pizza | 24 hours | 0 |
| Fried minced meat dishes; pies | 12 hours | 0 |
| Dressed vegetable salads | 3 hours | 0 |
| Bread | Not listed | 1, assumption |
| Sandwiches and other ready meals | Not listed | 0, assumption |

The storage periods in Table 3 originate from the sanitary rules of Kazakhstan for perishable products (Ministry of Health of the Republic of Kazakhstan, 2010). These rules were repealed in 2021, and the shelf life is now set by the producer and printed on the package. The table therefore serves only to select the initial warning periods and is not used to calculate expiry dates. A warning period of 3 days was assigned to storage periods of 7 days or longer, 2 days to periods of 3 to 6 days, 1 day to periods of more than 24 hours, and 0 days to shorter periods. A batch with a warning period of 0 is displayed on its last day. The system processes dates only, so the printed hour of products with a shelf life in hours must be checked by staff.

## 2.2 Functional Requirements

The functional requirements and their acceptance criteria are listed in Table 4.

Table 4. Functional requirements

| ID | Requirement | Acceptance criterion | Priority |
| --- | --- | --- | --- |
| FR-01 | The system shall provide login with two roles, owner and seller. | An owner sees three stores and a seller sees only the assigned store. | Must |
| FR-02 | The system shall import the product catalogue from a UMAG Excel export. | All 13,210 products are either saved or listed as rejected with a reason. A repeated import creates no duplicates. | Must |
| FR-03 | The owner shall mark perishable products by supplier or individually and set a warning period per product group. | A marked supplier makes all its products perishable, and a changed period affects the next daily list. | Must |
| FR-04 | The system shall import UMAG sales and calculate average daily sales. | The average matches a manual calculation for 10 sampled products. | Must |
| FR-05 | A seller shall register a batch by scanning a barcode or searching by code or name, then entering the expiry date and quantity. | The batch is saved for the seller's store, registration is possible without a camera, and a barcode shared by several products opens a list to choose from. | Must |
| FR-06 | The system shall reject invalid batches. | A missing date, a past date and a quantity of 0 or less are rejected with a clear message. | Must |
| FR-07 | The system shall show each store a daily list of expired, expiring and at-risk batches ordered by expiry date. | The list contains exactly the open batches defined by BR-01, BR-02 and BR-04. | Must |
| FR-08 | The system shall flag batches at risk of not selling in time. | Flags match BR-04 and BR-05 on the test data. | Must |
| FR-09 | A seller shall confirm or correct the remaining quantity of a batch. | The new quantity and its date are saved, and the risk flag is recalculated. | Must |
| FR-10 | The system shall show expired batches to be exchanged, grouped by supplier. | The list matches BR-06. | Must |
| FR-11 | A seller shall record sold, exchanged and discounted outcomes, including part of a batch. | Quantities and status follow BR-07 and BR-08. | Must |
| FR-12 | The owner shall see expired and exchanged batches by store, supplier, product group and month. | Report totals equal the sum of the recorded batches for the chosen month. | Must |
| FR-13 | The system shall send each store a Telegram summary every morning at 08:00. | The message arrives by 08:10 with the same batches as the daily list. | Must |
| FR-14 | The system shall record who created or changed a batch and when. | Each change shows the user, time, old value and new value. | Should |
| FR-15 | The system may suggest a reorder quantity for perishables. | The suggestion follows the formula in Assignment 1, Section 5.2. | Could |
| FR-16 | The system shall store every day which batches were listed and which were flagged as at risk. | The stored rows for a day equal the daily list of that morning. | Must |

FR-16 was added because the evaluation of SC1 and SC8 requires the date of the first warning, and a risk flag can change after a new count.

## 2.3 Non-Functional Requirements

The quality requirements in Table 5 are expressed as measurable values.

Table 5. Non-functional requirements

| ID | Requirement | Measure | Priority |
| --- | --- | --- | --- |
| NFR-01 | Performance | The daily list loads in at most 2 seconds with 5,000 batches (SC6). | Must |
| NFR-02 | Entry speed | The median time to register a batch is at most 15 seconds (SC7). | Must |
| NFR-03 | Usability | The System Usability Scale (SUS) score is at least 70 (SC4), and the daily check takes at most 10 minutes (SC3). | Must |
| NFR-04 | Compatibility | All seller tasks work in Russian on a 360 pixel wide screen in current Chrome on Android and Safari on iOS. | Must |
| NFR-05 | Reliability | The daily list works when Telegram is unavailable. A failed message is logged and retried 3 times. | Must |
| NFR-06 | Recoverability | A backup is made every day, and a restore is tested before the pilot. At most 24 hours of data can be lost. | Must |
| NFR-07 | Testability | All tests pass and business logic has at least 80% line coverage (SC5). | Must |

## 2.4 Security and Privacy Requirements

The requirements in Table 6 protect store data and the personal data of staff.

Table 6. Security and privacy requirements

| ID | Requirement | Acceptance criterion | Priority |
| --- | --- | --- | --- |
| SEC-01 | All pages except login require authentication, and the deployed site uses HTTPS. | An anonymous request is redirected to login. | Must |
| SEC-02 | Store access is checked on the server for every request. | A seller who enters the address of another store's batch receives an error and no data. | Must |
| SEC-03 | Passwords are stored only as hashes, and keys are kept outside the repository. | No password or token is found in the database or the repository history. | Must |
| SEC-04 | Purchase prices, markup and revenue are not imported. | These columns are absent from the database after an import. | Must |
| SEC-05 | The system stores a code, a password hash, a role and a store for each staff member. Names, phone numbers and customer data are not stored. | The data model contains no fields for names or contacts that are filled in. | Must |
| SEC-06 | Repeated failed logins are limited. | After 5 failed attempts the login is blocked for 15 minutes. | Should |

# 3. Acceptance Tests

The acceptance tests in Table 7 verify the requirements of Section 2. Unless stated otherwise, the current date is 10 January 2027, the warning period is 3 days and average daily sales are 2 units. The input values follow boundary value testing, and AT-08 applies the decision table in Table 8 (Jorgensen, 2014). The current state of the tests is reported in Section 11.

Table 7. Acceptance tests

| Test | Requirements | Input or conditions | Expected result |
| --- | --- | --- | --- |
| AT-01 | FR-01, SEC-01, SEC-02 | A seller of store 1 opens a batch of store 2 by its address. An anonymous user opens the daily list. | The seller receives an error without data. The anonymous user is sent to login. |
| AT-02 | FR-02, SEC-04 | A file with 5 valid rows, 1 row without a name and 1 exact copy of a row is imported twice. Two of the valid rows have the same barcode and different names. | 5 products are saved once, 2 rows are listed with reasons, and no price columns are stored. |
| AT-03 | FR-03 | The owner marks a supplier with 3 products as perishable and sets a 5 day warning period for their group. | All 3 products become perishable. A batch with 5 days left appears in the list. |
| AT-04 | FR-04, BR-03, BR-05 | 56 units were sold in 28 days. Another product has no sales. | The average is 2.0 per day. The other product has unknown risk. |
| AT-05 | FR-05 | A known barcode is scanned. Then the camera is denied and the same code is typed. A barcode shared by two dishes is also scanned. | Both ways open the same product and save a batch for the seller's store. For the shared barcode the seller must choose a dish before saving. |
| AT-06 | FR-06 | Quantities 0 and 1. Expiry dates 9 and 10 January. No expiry date. | Quantity 1 and 10 January are accepted. All other values are rejected. |
| AT-07 | FR-07, BR-01, BR-02 | Batches of 1 unit of different products expire on 9, 10, 13 and 14 January. A batch of 50 units expires on 20 January. | 9 January is expired, 10 and 13 January are expiring soon, and 14 January is not listed. 20 January is listed as at risk. |
| AT-08 | FR-08, BR-04 | The four cases in Table 8. | The flags in Table 8. |
| AT-09 | FR-09 | A batch of 9 units with 4 days left is corrected to 8 units. | The flag changes from at risk to not at risk. |
| AT-10 | FR-10, BR-06 | Expired batches with 3 and 0 units left, and one of a product without a supplier. | The batch with 3 units is under its supplier, the empty batch is absent, and the last one is under “Supplier unknown”. |
| AT-11 | FR-11, BR-07, BR-08 | From an expired batch of 10, 4 are exchanged and then 6. A discount is attempted on another expired batch. | 6 remain and the batch is open, then 0 remain and it closes. The discount is refused. |
| AT-12 | FR-12 | January contains 3 expired batches of 2, 3 and 5 units in two stores. | The report shows 10 units in total and correct totals for each store. |
| AT-13 | FR-13, NFR-05 | The morning job runs normally and then with Telegram unavailable. | The message matches the daily list. In the second case 3 retries are logged and the daily list still opens. |
| AT-14 | FR-14 | A seller changes a quantity from 9 to 8. | The history shows the user, time, 9 and 8. |
| AT-15 | NFR-01 | 5,000 generated batches are loaded and the list is opened 20 times. | The 95th percentile load time is at most 2 seconds. |
| AT-16 | NFR-02, NFR-03 | Staff register 20 real deliveries, perform the daily check and complete the SUS form. | The median is at most 15 seconds, the check takes at most 10 minutes and SUS is at least 70. |
| AT-17 | NFR-04 | The seller tasks are completed on one Android phone and one iPhone. | All tasks can be completed in Russian without horizontal scrolling. |
| AT-18 | NFR-06 | A daily backup is restored to an empty database. | The numbers of products, batches and outcomes are equal to the original. |
| AT-19 | SEC-03, SEC-05 | The database fields and repository history are inspected. | Only hashed passwords and the permitted personal fields are found. |
| AT-20 | SEC-06 | Five wrong passwords are entered, followed by the correct one. | The sixth attempt is blocked for 15 minutes. |
| AT-21 | NFR-07 | The automated test suite runs with coverage. | All tests pass and coverage of business logic is at least 80%. |
| AT-22 | FR-16 | The morning job runs twice on one day with 4 listed batches, 2 of them at risk. | 4 rows are stored once for this day, and 2 are marked as at risk. |

Table 8. Decision table for AT-08, with all quantities confirmed on the current date

| Case | Quantity in the batch | Earlier batch of the same product | Days left | Expected sales | Flag |
| --- | --- | --- | --- | --- | --- |
| A | 8 | None | 4 | 8 | Not at risk |
| B | 9 | None | 4 | 8 | At risk, although outside the warning period |
| C | 6 | 3 | 4 | 8 | At risk |
| D | 9 | None | 4 | No sales data | Unknown |

FR-15 is a stretch goal. Its acceptance test will be specified only if the requirement is included in a sprint.

# 4. Backlog and Traceability

## 4.1 Product Backlog

The planned work totals 150 hours, including a reserve of 18 hours (12%). Aisulu Azimkhan is responsible for all items. The item numbers in Table 9 correspond to the issue numbers in the project repository and on the task board (Section 14.1). Items 26 to 28 were added in this assignment.

Priority P1 denotes work required before the pilot, P2 work that is required for the course but can follow the start of the pilot, and P3 optional work. Week 3 covers 21 to 27 December 2026. An item is accepted when its listed tests pass or its stated result exists.

Table 9. Product backlog

| Item | Task | Requirements | Acceptance | Priority | Hours | Depends on | Week |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Submit the Assignment 1 report | None | Report submitted | Done | 2 | None | 2 |
| 2 | Confirm the sources with the instructor | None | Answer recorded in docs | P2 | 1 | 1 | 3 |
| 26 | Write the SRS, backlog, risk register and evaluation protocol | All | Week 3 checkpoint submitted | P1 | 8 | 1 | 3 |
| 3 | Interview the owners and two sellers | BR-01 to BR-08 | Answers recorded in docs | P1 | 2 | None | 3 |
| 16 | Audit the chilled shelf once a week | SC2 | Four dated audit records | P1 | 3 | None | 3 to 6 |
| 17 | Record customer returns of expired goods | SC2 | Dated return log | P1 | 1 | None | 3 to 6 |
| 18 | Design the data model, architecture views and ADRs | All | Views and at least two ADRs in docs | P1 | 6 | 26 | 4 |
| 19 | Design the four phone screens | NFR-03, NFR-04 | Sketches in docs | P1 | 2 | 26 | 4 |
| 27 | Build a proof of concept for barcode scanning | FR-05, NFR-04 | Results recorded for Android and iPhone | P1 | 4 | 26 | 4 |
| 4 | Import the product catalogue | FR-02, SEC-04 | AT-02 | P1 | 8 | 18 | 5 |
| 5 | Register a batch with scan or manual search | FR-05, FR-06, NFR-02 | AT-05, AT-06 | P1 | 10 | 18, 27; 4 for real products | 4 to 5 |
| 9 | Add login, roles and store access | FR-01, SEC-01, SEC-02, SEC-06 | AT-01, AT-20 | P1 | 6 | 18 | 4 to 5 |
| 6 | Build the daily list, quantity confirmation and risk flag | FR-07, FR-08, FR-09 | AT-07, AT-08, AT-09 | P1 | 12 | 5; 12 for the flag | 4 to 5 |
| 21 | Run tests automatically on every push | NFR-07 | Passing run on GitHub | P1 | 3 | 18 | 4 to 5 |
| 20 | Mark perishable products and warning periods | FR-03 | AT-03 | P1 | 3 | 4 | 5 |
| 12 | Import sales and calculate the average | FR-04 | AT-04 | P1 | 6 | 4 | 6 |
| 7 | Build the exchange list and outcomes | FR-10, FR-11, FR-14 | AT-10, AT-11, AT-14 | P1 | 9 | 6 | 6 |
| 13 | Send the morning Telegram message and store the daily warnings | FR-13, FR-16, NFR-05 | AT-13, AT-22 | P1 | 5 | 6 | 6 |
| 28 | Set up backups and secret storage | NFR-06, SEC-03, SEC-05 | AT-18, AT-19 | P1 | 2 | 22 | 6 |
| 22 | Deploy the application | SEC-01, NFR-04 | AT-17 on the deployed site | P1 | 5 | 5, 9 | 6 |
| 23 | Write the staff guide and train sellers | NFR-03 | Sellers register a batch unaided | P1 | 3 | 22 | 6 |
| 10 | Write unit and integration tests | NFR-07 | AT-21 | P1 | 10 | 4 to 9 | 5 to 8 |
| 8 | Build the owner report | FR-12 | AT-12 | P2 | 5 | 7 | 7 |
| 15 | Test performance with 5,000 batches | NFR-01 | AT-15 | P2 | 3 | 6 | 7 |
| 11 | Run the pilot and compare it with the baseline | SC1, SC2, SC8 | Interim and final comparison | P1 | 8 | 16, 17, 23 | 7 to 10 |
| 24 | Time data entry and collect SUS forms | NFR-02, NFR-03 | AT-16 | P2 | 3 | 11 | 7 to 8 |
| 25 | Prepare the final report and defence | All | Final package submitted | P1 | 2 | 11 | 9 to 10 |
| Reserve | Rework and risks | All | Use is recorded on the board | None | 18 | None | 3 to 10 |
| 14 | Suggest reorder quantities | FR-15 | To be defined if started | P3 | 8, outside the 150 | 12 | None |

## 4.2 Traceability

Table 10 links the success criteria to requirements, tests and backlog items. Table 11 extends the traceability to the design components.

Table 10. Traceability from success criteria to tests

| Success criterion | Requirements | Tests | Backlog items |
| --- | --- | --- | --- |
| SC1 Early warning | FR-03, FR-05, FR-07, FR-13, FR-16 | AT-03, AT-05, AT-07, AT-13, AT-22 | 5, 6, 13, 20, 11 |
| SC2 Fewer expired items | FR-07, FR-10, FR-11 | AT-07, AT-10, AT-11 | 6, 7, 16, 17, 11 |
| SC3 Daily check time | FR-07, FR-09, NFR-03 | AT-07, AT-09, AT-16 | 6, 24 |
| SC4 Usability | NFR-03, NFR-04 | AT-16, AT-17 | 19, 23, 24 |
| SC5 Correct logic | FR-06 to FR-11, NFR-07 | AT-06 to AT-11, AT-21 | 10, 21 |
| SC6 Performance | NFR-01 | AT-15 | 15 |
| SC7 Entry speed | FR-05, NFR-02 | AT-05, AT-16 | 27, 5, 24 |
| SC8 Risk flag quality | FR-04, FR-08, FR-09, FR-16 | AT-04, AT-08, AT-09, AT-22 | 6, 12, 13, 11 |

Table 11. Traceability from requirements to design components, backlog items and tests

| Requirement | Design component | Backlog | Test |
| --- | --- | --- | --- |
| FR-01, SEC-02 | accounts.access, Profile | 9 | AT-01 |
| FR-02, FR-04 | imports (planned), Product, DailySales | 4, 12 | AT-02, AT-04 |
| FR-03 | ProductGroup, Product | 20 | AT-03 |
| FR-05 | Barcode scanner, batches.views, register_batch | 27, 5 | AT-05 |
| FR-06 | register_batch, risk.rules | 5 | AT-06 |
| FR-07 | daily_list, risk.rules | 6 | AT-07 |
| FR-08 | assess_risk, average_sales | 6, 12 | AT-08 |
| FR-09 | confirm_quantity | 6 | AT-09 |
| FR-10 | exchanges (planned) | 7 | AT-10 |
| FR-11, FR-14 | record_outcome, BatchEvent | 7 | AT-11, AT-14 |
| FR-12 | reports (planned), BatchEvent | 8 | AT-12 |
| FR-13, FR-16 | alerts (planned), daily_list | 13 | AT-13, AT-22 |
| NFR-06 | Daily backup (planned) | 28 | AT-18 |

# 5. Risk Register

## 5.1 Risk Assessment

The principal risk is that the functions required for the pilot are not completed by 18 January 2027. Probabilities and delays are planning estimates and not measured values. They were revised on 27 December 2026 after the proof of concept. The risks are listed in Table 12.

Probability is expressed on five levels: 1 (10%), 2 (30%), 3 (50%), 4 (70%) and 5 (90%). Impact is expressed on five levels of delay: 1 (up to 2 hours), 2 (up to 5 hours), 3 (up to 10 hours), 4 (up to 20 hours) and 5 (more than 20 hours). The rating is the product of both levels and is classified as high from 12, medium from 6 to 11 and low up to 5. The expected delay is the probability multiplied by the estimated delay.

Table 12. Risk register

| ID | Type | Cause | Consequence | Probability | Delay, h | Impact | Rating | Expected delay, h |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R-01 | Schedule | About 94 hours of work fall in Weeks 4 to 6. | The pilot starts late and has too little data for Assignment 4. | 3 (50%) | 20 | 4 | 12 High | 10.0 |
| R-02 | Resource | Sellers are busy and forget to enter dates. | Missing batches produce no warning, and SC1 and SC2 cannot be shown. | 3 (50%) | 12 | 4 | 12 High | 6.0 |
| R-03 | Technical | Built-in barcode detection is disabled by default in Safari on iOS (Can I use, n.d.), and store lighting varies. | Scanning is slow or fails, and SC7 is missed. | 3 (50%) | 10 | 3 | 9 Medium | 5.0 |
| R-04 | Data | The UMAG sales export has not yet been obtained or checked. | Average sales and the risk flag cannot be calculated. | 3 (50%) | 8 | 3 | 9 Medium | 4.0 |
| R-05 | Technical | Average sales ignore weekends, holidays and promotions. | Too many false warnings, which staff begin to ignore. | 3 (50%) | 6 | 3 | 9 Medium | 3.0 |
| R-06 | Resource | Illness or deadlines in other courses. | Work stops for one week. | 2 (30%) | 15 | 4 | 8 Medium | 4.5 |
| R-07 | Financial | Free hosting has limits that conflict with a four-week pilot. | A paid plan or a move to another host is needed. | 3 (50%) | 4 | 2 | 6 Medium | 2.0 |
| R-08 | Data | A weekly audit or a customer return is not recorded. | The baseline for SC2 is incomplete. | 2 (30%) | 6 | 3 | 6 Medium | 1.8 |
| R-09 | Security | Store files or access keys are committed to the public repository. | Confidential data is disclosed. | 1 (10%) | 12 | 4 | 4 Low | 1.2 |
| R-10 | Technical | The database is lost or damaged. | Pilot data is lost. | 1 (10%) | 8 | 3 | 3 Low | 0.8 |
| R-11 | Technical | The scanner reads a wrong code that has a valid check digit. | A batch is saved for the wrong product. | 1 (10%) | 6 | 3 | 3 Low | 0.6 |
| R-12 | Legal | Personal data of staff is stored on a server outside Kazakhstan. | The hosting must be changed before the pilot. | 2 (30%) | 8 | 3 | 6 Medium | 2.4 |
| R-13 | Data | All salads share one barcode, and all lunches share one, so UMAG may not record sales of each dish. | The risk flag cannot be calculated for a dish, or a seller chooses the wrong dish. | 3 (50%) | 4 | 2 | 6 Medium | 2.0 |

The probability of R-01 was reduced from 70% to 50% because the core workflow already operates on test data. The trigger of R-03 was not reached, since 18 of 20 products were read in the iPhone test. Its probability remains at 50% because this result equals the minimum value and Android has not been tested. R-11 was added after wrong codes were observed in the measurements, R-12 during the design of staff accounts, and R-13 after it was established that different dishes share one barcode.

The expected delays total 43.3 hours before mitigation and exceed the reserve of 18 hours. The reserve alone is therefore not sufficient, and P2 items are scheduled after the start of the pilot so that they can be postponed.

## 5.2 Risk Responses

The response, trigger and contingency for each risk are given in Table 13.

Table 13. Risk responses

| ID | Owner | Response | Mitigation | Trigger | Contingency |
| --- | --- | --- | --- | --- | --- |
| R-01 | A. Azimkhan | Reduce | Build the scan, list and outcome workflow first. Compare hours used with the plan every Sunday. | The core workflow does not work by 10 January. | Start the pilot with dairy only and move Telegram and FR-14 after the start. |
| R-02 | Store owner | Reduce | Name one responsible seller per shift and limit entry to perishables. | Fewer than 80% of perishable receipts in UMAG have batches after 3 days. | The author enters missing batches from the receipts and reports how many. |
| R-03 | A. Azimkhan | Reduce | Test a scanning library on both phone types in Week 4. | Fewer than 18 of 20 barcodes are read in the proof of concept. | Use manual code entry and name search. |
| R-04 | A. Azimkhan | Reduce | Obtain and inspect one sales export before Week 5. | No usable export by 3 January. | Show the risk as unknown and use staff counts to estimate sales. |
| R-05 | A. Azimkhan | Accept and monitor | Count false warnings from the first day of the pilot. | More than half of closed flagged batches sold in time. | Record the limitation and test a weekday average after the pilot. |
| R-06 | A. Azimkhan | Accept | Keep the 18 hour reserve and finish P1 items first. | More than 8 planned hours are missed in one week. | Postpone P2 items by one week. |
| R-07 | A. Azimkhan | Reduce | Create the free database no earlier than 16 January and export a backup every day. | The service is unavailable during a morning check. | Pay for two months, up to 26 USD, with the owners' agreement. |
| R-08 | A. Azimkhan | Reduce | Fix the audit day in advance and keep a paper return log at the till. | No audit record by Sunday evening. | Audit the next day and report the actual number of audits. |
| R-09 | A. Azimkhan | Avoid | Exclude Excel files and keys from the repository and review files before each commit. | A store file or key appears in a commit. | Revoke the key, remove the file from the history and inform the owners. |
| R-10 | A. Azimkhan | Reduce | Back up daily and test a restore before the pilot. | A daily backup is missing. | Restore the last backup and re-enter one day from UMAG receipts. |
| R-11 | A. Azimkhan | Reduce | Accept only codes from the catalogue and show the product name before saving. | A seller reports a wrong product. | Turn scanning off and use search until the cause is found. |
| R-12 | A. Azimkhan | Avoid | Store codes instead of names (ADR-003) and ask the supervisor to confirm. | The supervisor does not accept codes. | Move the database to a provider in Kazakhstan. |
| R-13 | A. Azimkhan | Reduce | Let the seller choose the dish from a list and check these products in the first UMAG export. | UMAG has one product for several dishes. | Register the batch for the shared product and show its risk as unknown. |

## 5.3 Financial Exposure

Hosting is the only direct cost identified. A free PostgreSQL database on Render expires 30 days after creation and has no backups, and a free web service is suspended after 15 minutes without traffic (Render, n.d.-a). Free PythonAnywhere accounts expire web applications after one month (PythonAnywhere, n.d.). The lowest paid Render plans identified cost 7 USD per month for the web service and 6 USD per month for PostgreSQL (Render, n.d.-b).

The cost of two months is (7 + 6) × 2 = 26 USD. With a probability of 50%, the expected exposure is 0.50 × 26 = 13 USD, excluding taxes and exchange rate changes. The cost of lost customer trust or of a data leak is not expressed in monetary terms because the stores hold no records that would support an estimate.

# 6. Evaluation Protocol

## 6.1 Criteria and Procedure

The evaluation compares one store before and after the introduction of the system. The rules, warning periods and thresholds are fixed before the pilot starts on 18 January 2027. Any later change will be reported with its date. Table 14 describes the procedure for each criterion.

Table 14. Evaluation procedure for the success criteria

| Criterion | Procedure and conditions | Data and evidence | Threshold |
| --- | --- | --- | --- |
| SC1 | For every batch that expires in the pilot, compare the date of its first warning with the expiry date. Batches missing from the system but found in an audit count as not warned. | System log and audit records | At least 90% warned one warning period ahead |
| SC2 | Audit the same chilled shelf once a week without telling staff. Count all items checked and all expired items. Record each customer return of an expired product. | Dated audit forms and return log | At least 50% fewer than in the baseline, per week |
| SC3 | Time the full daily check with a stopwatch on at least 3 days in the baseline and 3 days in the pilot. | Timing sheet | At most 10 minutes and below the baseline |
| SC4 | Ask 3 to 5 staff members to complete the SUS form after at least one week of use. | Anonymous forms | Score of at least 70 |
| SC5 | Run the automated tests with coverage on the submitted version. | Test and coverage report | All pass, at least 80% coverage |
| SC6 | Load the list 20 times with 5,000 generated batches on the deployed site. | Load time log | 95th percentile of at most 2 seconds |
| SC7 | Time 20 real batch entries from opening the form to the saved message. | Timing sheet | Median of at most 15 seconds |
| SC8 | Find all batches with stock left at expiry and count those flagged at risk before expiry. | Flag history and outcomes | At least 70% flagged |

Some products, such as sandwiches, may arrive with fewer days left than their warning period. For SC1 they are counted as warned in time if the warning appears on the day of registration, and their number is reported separately.

SC1 and SC8 could be satisfied by issuing a warning for every batch. The share of flagged batches that were sold in time is therefore also reported. No target is set for this share because no earlier data exist.

## 6.2 Baseline

One audit is planned for each week from 21 December to 17 January. The spot audit of 20 December, in which 9 of approximately 40 to 50 items were expired, is treated as preliminary evidence because the number of items was approximate.

The first weekly audit was carried out by the author on 27 December. It covered the dairy shelf (yoghurt, kefir, milk, cottage cheese, curd snacks and sour cream) and the ready food (3 hot dogs, 1 croissant, 7 salads and 2 lunches). The results are presented in Table 15.

Table 15. Results of the first weekly audit, 27 December 2026

| Part of the shelf | Checked | Expired | Share |
| --- | --- | --- | --- |
| Dairy | About 213 | 7 | About 3.3% |
| Ready food | 13 | 3, all salads | 23% |
| Total | About 226 | 10 | About 4.4% |

The lower share of expired items compared with 20 December cannot be interpreted as an improvement, because the conditions differed. The audit of 20 December took place at the end of a shift with fewer goods on the shelf, whereas the audit of 27 December took place at the start of a shift with a full shelf and involved a more careful check. In addition, the share for ready food is based on only 13 items.

The remaining audits will follow the conditions of 27 December. They will be carried out at the start of a shift and will cover every package on both parts of the shelf. Exact numbers will be recorded, together with a note on whether expired items were removed, so that no item is counted twice.

## 6.3 Data Management and Limitations

The date, period, store and number of rows are recorded for each UMAG export. The files are kept outside the public repository. To prevent data leakage, the averages behind each flag use only sales dated before the day of the flag. Generated batches are used only for functional and performance tests and are excluded from the evaluation of SC1, SC2 and SC8.

The evaluation covers one store over a short period without a control group. Season, holidays and increased staff attention may therefore influence the results. The findings will apply to this store and will not be generalised.

# 7. Architecture and Data Design

## 7.1 Architecture Views

The system is a modular monolith that consists of one Django application and one PostgreSQL database. This style was justified in Section 4 of Assignment 1 on the basis of Richards and Ford (2020). The architecture is documented in four views. The context, container and component views follow the C4 model, and the data view is an entity relationship diagram. Elements with a dashed border are planned and have not yet been implemented.

![Figure 1. System context: users and external systems](../figures/fig1_context.png){width=95%}

Sellers and owners use the same web application (Figure 1). There is no live connection to UMAG. The owner exports Excel files and uploads them, so a failure of UMAG does not interrupt the daily list.

![Figure 2. Containers and deployment](../figures/fig2_containers.png){width=88%}

Camera images are processed on the phone and are not transmitted (Figure 2). The database accepts connections only from the application and the morning job. Access keys and the database address are stored in the server environment and not in the repository (SEC-03).

![Figure 3. Components of the web application](../figures/fig3_components.png){width=95%}

The rules BR-01 to BR-05 are implemented as functions without database access, which allows boundary values to be tested directly (Figure 3). All changes to a batch pass through the module batches.services, where they are validated and written to the history. All access decisions are made in the module accounts.access (SEC-02).

## 7.2 Interfaces

The main interfaces are listed in Table 16. All of them require authentication.

Table 16. Main interfaces of the application

| Interface | Input | Result | Errors |
| --- | --- | --- | --- |
| GET / | Store, optional | Daily list of the store | 403 for another store |
| POST /batches/new/ | Product, expiry date, quantity | New batch and history record | Message for invalid data |
| POST /batches/{id}/action/ | Counted, sold, exchanged or discounted; quantity | Changed batch and history record | 404 for a batch of another store |
| GET /products/search/ | Barcode or part of a name | All products with the barcode or up to 10 by name, in JSON | Empty list |
| UMAG import, planned | Excel file | Saved and rejected rows | List of reasons for each row |
| Telegram Bot API, planned | Message text and chat | Delivery status | 3 retries and a log record |

## 7.3 Data Model

![Figure 4. Data model](../figures/fig4_data.png){width=100%}

Each batch belongs to one product and one store (Figure 4). The table BatchEvent records the old and new quantity, the user and the time of each change and provides the data for the owner report. A table of daily warnings (FR-16) will be added together with the morning job. One barcode may belong to several products because some suppliers print the same code on different dishes. Database constraints prevent a negative quantity, a second sales record for the same day and a seller without a store.

## 7.4 Main Workflow

The registration and control of a batch consist of five steps.

1. The seller scans a barcode, and the scanner accepts the code after two equal readings.
2. The application finds the code in the catalogue and displays the product name. If several products share the code, the seller selects one.
3. The seller enters the expiry date and quantity. The application checks BR-01 and FR-06 and saves the batch with a history record.
4. The daily list presents the expired, expiring and at-risk batches of the store each time it is opened.
5. The seller confirms the quantity or records an outcome. A batch with no remaining units is removed from the list.

# 8. Architecture Decision Records

Three architecture decision records (ADRs) document the main design decisions. They are also available in the folder docs/adr of the repository.

## ADR-001: Source of the remaining quantity of a batch

**Status:** accepted, 27 December 2026

**Requirements:** FR-07, FR-08, FR-09, BR-03, BR-04, BR-05

**Issue**

The risk flag compares the quantity left in a batch with expected sales. UMAG reports sales per product, not per batch, so the quantity left in a batch is not available from any existing source.

**Alternatives**

Table 17. Alternatives for the source of the remaining quantity

| Criterion | A. Calculate from UMAG sales | B. Staff count every batch daily | C. Staff confirm listed batches |
|---|---|---|---|
| Staff time (SC3, at most 10 minutes) | None | High, grows with every batch | Low, only listed batches |
| Accuracy | Unknown, because it assumes that the oldest units are sold first | High | High on the day of the count |
| Dependence on UMAG | Needs a new sales file every day | None | Needs sales only for the average |
| Behaviour without new data | The quantity becomes wrong unnoticed | The list becomes incomplete | The last count and its date stay visible |

**Decision**

Option C. The quantity starts as the quantity received and changes only when a seller confirms a count or records an outcome. The rule compares this quantity with expected sales from the day of the count to the expiry date.

Daily subtraction of expected sales would not add information, because the same amount would be removed from both sides of the comparison and the flag would not change.

**Consequences**

- Staff time is spent only on batches that need attention.
- A flag can change only after a new count, a new batch or new sales data.
- If two batches of a product were counted on different days, the older count is not reduced. The rule then produces too many warnings rather than too few. False warnings are measured in the pilot (R-05).
- The rule is implemented as a function without database access, so all cases of the decision table are tested directly.

## ADR-002: Barcode scanning in the browser

**Status:** accepted for the pilot, tested on an iPhone, test on Android pending

**Requirements:** FR-05, NFR-02, NFR-04

**Issue**

Sellers register batches with their own phones. The scanner must work on Android and iPhone without extra hardware, and a wrong code must not create a batch of the wrong product.

**Alternatives**

Table 18. Alternatives for barcode scanning

| Criterion | A. Browser BarcodeDetector | B. zxing-wasm | C. @zxing/library | D. Hardware scanner |
|---|---|---|---|---|
| Works on Android and iPhone | No, disabled by default in Safari on iOS | Yes, uses standard browser functions | Yes, uses standard browser functions | Yes |
| Codes read in the seven required conditions, round 2 | Not measured | 125 of 140 | 133 of 140 | Not measured |
| Wrong codes, round 2 | Not measured | 1 | 1 | Not measured |
| Longest time for one frame, round 2 | Not measured | 65 ms | 213 ms | Not measured |
| Files to download | None | 1,003 KB | 362 KB | None |
| Cost | None | None | None | One device per store |

**Decision**

Option C, with four safeguards derived from the measurements.

1. An unread frame is processed again as a half-size copy and as a sharpened copy.
2. A code is accepted only after it is read in two frames.
3. A code is used only if it exists in the product catalogue, and the seller sees the product name before saving. If several products share the code, the seller selects one from a list.
4. The seller can always type the barcode or search by name.

**Consequences**

- The proof of concept showed that two equal readings do not exclude a wrong code. Safeguard 3 is therefore required.
- Codes with strong blur in low light are not read reliably. Safeguard 4 applies in this case.
- Decoding one unread frame takes longer than with option B. On an iPhone 18 of 20 real products were read, no code was wrong, and the median time of the correct scans was 4.2 seconds. Two products were not read in 15 seconds, so safeguard 4 is required in daily use.
- Option B was not tested on a phone. If the scanner remains too slow after the corrections of Week 5, option B can replace the decoder, because only one function depends on the library.
- In the store all salads share one barcode, and all ready lunches share one. A barcode alone therefore does not identify a product, and the catalogue is unique by the combination of barcode and name.
- The library runs in the browser, and no camera image is sent to the server.

## ADR-003: Staff accounts and the place of data storage

**Status:** accepted for the pilot, to be confirmed with the supervisor

**Requirements:** SEC-02, SEC-05, FR-01, FR-14, NFR-06

**Issue**

The change history must show who changed a batch. Names of staff are personal data, and Article 12 of the Law on Personal Data and Their Protection requires storage in a database located in Kazakhstan. The affordable hosting services considered in the risk register are located abroad.

**Alternatives**

Table 19. Alternatives for staff accounts and data storage

| Criterion | A. Names, hosting abroad | B. Names, hosting in Kazakhstan | C. Codes instead of names |
|---|---|---|---|
| Storage rule for personal data | Conflict | Met | Names are not stored in the system |
| Cost for two months | 0 to 26 USD | Not checked | 0 to 26 USD |
| Extra work | None | New search and setup | The owner keeps a list of codes |
| Accountability (FR-14) | Direct | Direct | Through the list of the owner |

**Decision**

Option C. Each seller has a personal account with a code such as seller1. The list that connects codes and names is kept by the owner in the store and is not part of the system. The application stores no phone numbers, e-mail addresses or customer data.

**Consequences**

- The free hosting plan can be used for the pilot without storing names abroad.
- The owner must update the list when staff change.
- A code can still be linked to a person by anyone who holds the list. The supervisor is asked to confirm that this solution is sufficient for the pilot.
- If names are required later, the database can be moved to a provider in Kazakhstan. This requires a change of deployment settings but not of the code.

# 9. Applicable Standards and National Requirements

## 9.1 International Standards

The project applies selected guidance from two international standards (International Organization for Standardization, 2018, 2022). Clause numbers were verified in the public previews because the full texts were not available. Full compliance is not claimed. Table 20 shows the guidance applied, and Table 21 relates the stakeholders to the architecture views.

Table 20. Selected guidance and evidence

| Source | Guidance | Use in the project | Evidence |
| --- | --- | --- | --- |
| ISO/IEC/IEEE 29148:2018, 5.2.5 | Characteristics of individual requirements | FR-06, NFR-01 and SEC-02 each state one verifiable condition. | Sections 2.2 to 2.4 |
| ISO/IEC/IEEE 29148:2018, 5.2.6 | Characteristics of a set of requirements | FR-07, FR-08 and BR-04 were checked together, which revealed correction CH2. | Section 1 |
| ISO/IEC/IEEE 29148:2018, 5.2.8 | Attributes of requirements | Each requirement has an ID, a priority and a verification criterion. | Sections 2 to 4 |
| ISO/IEC/IEEE 29148:2018, 9.6 | Content of an SRS | Functions, performance, usability, interfaces and security are covered. | Sections 2 and 7 |
| ISO/IEC/IEEE 42010:2022, 6.2 and 6.4 | Stakeholders and concerns | Stakeholder concerns are related to the views. | Table 21 |
| ISO/IEC/IEEE 42010:2022, 6.6 and 6.7 | Viewpoints and views | C4 and entity relationship notation are used. | Figures 1 to 4 |
| ISO/IEC/IEEE 42010:2022, 6.9 | Correspondences | Requirements are connected with components and tests. | Table 11 |
| ISO/IEC/IEEE 42010:2022, 6.10 | Decisions and rationale | Alternatives and consequences are recorded. | Section 8 |

Table 21. Stakeholders, concerns and views

| Stakeholder | Concern | View |
| --- | --- | --- |
| Sellers | Fast entry on a phone | Figure 2 |
| Owners | Access to all stores, confidentiality, cost | Figures 1 and 2 |
| Developer | Simple changes and tests | Figures 3 and 4 |
| Supervisor | Agreement of design and requirements | Figures 1 to 4, Table 11 |

## 9.2 National Requirements

The legal requirements in Table 22 were identified from published copies of the laws (Republic of Kazakhstan, n.d., 2007, 2013). Their completeness has not yet been confirmed by the supervisor. The confirmation is planned for the design review.

Table 22. National requirements of Kazakhstan

| Law | Relevant rule | Effect on the design |
| --- | --- | --- |
| Law on Food Safety, Article 12 | Products with an expired shelf life may not be in circulation. | BR-01, BR-06, BR-08 |
| Law on Consumer Protection, Article 32 | Goods may not be sold after the shelf life has ended. | BR-01, FR-07 |
| Law on Personal Data and Their Protection, Articles 7, 12 and 22 | Data is limited to a defined purpose, stored in Kazakhstan and protected from access by others. | SEC-01 to SEC-05, ADR-003 |

# 10. Proof of Concept: Barcode Scanning

## 10.1 Question and Criterion

R-03 is the main technical risk that can be examined before the pilot. The proof of concept addresses the question of whether an open-source JavaScript library can read EAN-13 barcodes from phone-size frames with sufficient accuracy and speed.

The criterion was fixed before the measurement. A library must read at least 18 of 20 codes in each of seven conditions, return no wrong code and require a median of at most 300 ms per frame. An eighth, combined condition is reported without a threshold.

## 10.2 Data and Method

Synthetic frames of 1280 by 720 pixels were generated with a fixed random seed. The conditions represent good light, distance, blur, darkness, rotation, a side view, a reflection, and a combination of rotation, blur and darkness. A further 20 codes were partly covered and must not be read. Both libraries decoded the same frames in Chromium 159. The protocol was committed to the repository before the results were obtained.

Round 1 used one attempt per frame. The scanner was then modified so that an unread frame is processed again as a half-size copy and as a sharpened copy, and a code is accepted only after two equal readings. The modifications were developed on the codes of round 1. Round 2 used 20 new codes with three frames each.

## 10.3 Results of the Synthetic Test

The results of both rounds are presented in Table 23.

Table 23. Codes read out of 20 in the synthetic test

| Measure | zxing-wasm, round 1 | @zxing/library, round 1 | zxing-wasm, round 2 | @zxing/library, round 2 |
| --- | --- | --- | --- | --- |
| Normal, small, rotated, side view, reflection (each) | 20 | 20 | 20 | 20 |
| Blur | 0 | 0 | 9 | 19 |
| Darkness | 5 | 0 | 16 | 14 |
| Combined, without threshold | 0 | 0 | 2 | 0 |
| Wrong codes, all frames | 2 | 0 | 1 | 1 |
| Median time for one frame, ms | 11.2 | 5.4 | 9.9 | 5.8 |
| Longest time for one frame, ms | 13.0 | 83.9 | 65.0 | 212.7 |
| Criterion met | No | No | No | No |

Neither library satisfied the complete criterion, and the result is therefore negative. In five conditions both libraries read all 20 codes. The results for blur and darkness improved considerably between the rounds, but both libraries remained below 18 of 20 in darkness. All wrong codes had a valid check digit. In round 2 one blurred code was misread identically in two frames, which shows that repeated reading does not guarantee a correct code.

The library @zxing/library was selected because it read 133 of 140 codes in the required conditions, compared with 125 of 140 for zxing-wasm. A code is accepted only if it exists in the catalogue. The seller verifies the product name, and manual entry is always available (ADR-002).

Synthetic frames do not reproduce the behaviour of a real camera with automatic focus, and the times were measured on a computer. A second stage with 20 real products on an Android phone and an iPhone was therefore planned.

## 10.4 Results of the iPhone Test

On 27 December the author scanned 20 different products in Safari on an iPhone and compared the codes with the packages. The scanner read 18 of the 20 products correctly and returned no wrong code. Two products were not read within the limit of 15 seconds. The first was kefir in a bottle, which was attempted twice, so the total number of scans was 21. The cause of this failure is unknown. The second had a faint barcode printed by the supplier. The median time was 4.2 seconds for the correct scans and 5.1 seconds for all 21 scans, with unread scans included at their full duration. The longest correct scan took 10.0 seconds.

The trigger of R-03, fewer than 18 of 20 products, was not reached, although the result equals the minimum value. A product that cannot be scanned will present the same difficulty at every delivery. Manual entry and search therefore remain necessary for batch registration.

A median of 4.2 seconds leaves approximately 10 seconds of the 15 second target of SC7 for entering the date and quantity. The scanner is accepted for the pilot, although it is slower and less reliable than on the synthetic frames in good light. No code in this test was read after 10 seconds, so the application should suggest manual entry at this point. This change and a repeated test of the unread products are included in item 5 of the Week 5 sprint.

## 10.5 Shared Barcodes

One of the products read, a Caesar salad, carries a code with the prefix 978, which is reserved for books. According to the author's knowledge of the store, all salads carry one barcode and all ready lunches also share one, although the dishes differ. The initial design permitted only one product for each barcode and was corrected on the same day. The catalogue is now unique by the combination of barcode and name, and the seller selects the dish from a list after the scan. It is not yet known whether UMAG records the sales of each dish separately. If it does not, the risk of these products is displayed as unknown, while the expiry warning remains available (R-13).

## 10.6 Limitations and Reproduction

The phone test was carried out by one person on one phone, and the lighting was not recorded. The times cover the scan only and not the complete registration. The test on an Android phone has not been performed and is scheduled for Week 5.

The folder poc/barcode of the repository contains the protocol, the source code, the results and five automated tests of the calculation. The commands required to repeat the measurement are given in its README file.

# 11. State of the Initial Implementation

The first end-to-end workflow operates on invented test data. It comprises login, registration of a batch by scan or search, the daily list with the risk flag, confirmation of a quantity and recording of an outcome. The application has not yet been used in a store. Figure 5 shows two of its pages. The test evidence is presented in Table 24 and the state of the acceptance tests in Table 25.

![Figure 5. Daily list (left) and registration of a batch (right) with invented data](../figures/fig5_screens.png){width=78%}

Table 24. Test evidence, 27 December 2026

| Evidence | Result |
| --- | --- |
| Automated Python tests | 45 passed on SQLite and on PostgreSQL 16 |
| Line coverage | 98% of the application modules |
| Browser test of the whole workflow | Passed at a width of 360 pixels with a simulated camera |
| Automatic run on GitHub | [Passed for commit 9ba27ec](https://github.com/aiabagdat/expiry-date-tracking/actions/runs/52060803494) |
| Early performance check with 5,000 batches | 95th percentile 0.27 s for the server response on the development computer |

Table 25. State of the acceptance tests

| State | Tests |
| --- | --- |
| Automated and passed | AT-01, AT-04, AT-06, AT-07, AT-08, AT-09, AT-11, AT-14 |
| Partly passed | AT-03 (warning period), AT-05 (simulated camera, and scanning alone on an iPhone), AT-15 (development computer), AT-21 (part of the system) |
| Not started | AT-02, AT-10, AT-12, AT-13, AT-16, AT-17, AT-18, AT-19, AT-20, AT-22 |

The core scenario of the Midterm still requires the real product catalogue (item 4), the marking of perishable products (item 20), corrections of the scanner and a test on Android (item 5), a limit for failed logins (item 9) and a trial of the daily list with sellers (item 6).

Sales import, the exchange list by supplier, Telegram messages, backups and deployment are scheduled for Week 6, and the owner report for Week 7. The reorder suggestion (FR-15) remains a stretch goal. The MVP defined in Assignment 1 is unchanged.

# 12. Project Plan and Effort Estimate

## 12.1 Schedule

The core scenario is planned for 10 January 2027 and the start of the pilot for 18 January 2027 (Figure 6). The milestones are listed in Table 26.

![Figure 6. Schedule and planned hours for each week](../figures/fig6_schedule.png){width=100%}

Table 26. Milestones and planned hours

| Week | Dates | Milestone | Planned hours |
| --- | --- | --- | --- |
| 3 | 21 to 27 December | Requirements, backlog, risks | 12 |
| 4 | 28 December to 3 January | Design, proof of concept, first workflow; Assignment 2 | 31 |
| 5 | 4 to 10 January | Core scenario with the real catalogue; Midterm | 29 |
| 6 | 11 to 17 January | All P1 features, deployment, training; Assignment 3 | 34 |
| 7 | 18 to 24 January | Pilot starts, owner report, performance test | 14 |
| 8 | 25 to 31 January | Interim pilot result; Assignment 4 | 4 |
| 9 to 10 | 1 to 14 February | Pilot ends, final comparison; Endterm | 6 |

The total of 150 hours includes 2 hours used for Assignment 1 and the reserve of 18 hours. The hours of items that extend over several weeks are distributed among these weeks. The dates assume that Week 3 started on 21 December.

The critical path consists of the product import (item 4), registration (item 5), the daily list (item 6), deployment (item 22), training (item 23) and the pilot (item 11). A delay in any of these items postpones the pilot. The owner report (item 8) and the performance test (item 15) are not on the critical path.

## 12.2 Effort Estimate

The six largest items were estimated with three values each (Table 27).

Table 27. Three-point estimates of the largest items, in hours

| Item | Optimistic | Most likely | Pessimistic | Expected | Main uncertainty |
| --- | --- | --- | --- | --- | --- |
| Item 6: Daily list and flag | 8 | 11 | 20 | 12 | Changes after the trial with sellers |
| Item 5: Registration and scan | 6 | 9 | 18 | 10 | Behaviour of real phone cameras |
| Item 10: Tests | 7 | 9 | 17 | 10 | Number of defects found |
| Item 7: Exchange list and outcomes | 6 | 8 | 16 | 9 | Suppliers' way of working |
| Item 4: Product import | 5 | 7 | 15 | 8 | Quality of 13,210 product rows |
| Item 11: Pilot | 6 | 8 | 10 | 8 | Number of store visits |

The expected value is calculated as (optimistic + 4 × most likely + pessimistic) / 6. The six items total 57 hours, with a combined standard deviation of approximately 4 hours if they are independent. Two standard deviations correspond to approximately 8 hours, which are covered by the reserve of 18 hours. The remaining 10 hours are assigned to the risks in Section 5. The smaller items were estimated by comparison with these six items.

## 12.3 Resources and Control

The project is carried out by one developer, and the 150 hours are unpaid coursework. The stores already have phones, internet access and UMAG, and all software used is free of charge. Hosting costs range from 0 to 26 USD. Staff require approximately 1 hour of training and at most 10 minutes per day during the pilot.

Weeks 4 to 6 require approximately 31 hours per week, compared with an average of 15 hours over ten weeks. The author has confirmed this availability. The workload decreases to 14 hours or less from Week 7, when testing and reporting begin.

Completed and remaining hours are recorded on the task board every Sunday. No time log exists for the work before 27 December, so actual hours are not reported.

# 13. Sprint Plan for Week 5

## 13.1 Goal and Tasks

The goal of the sprint is that by 10 January a seller can register a real product by scan or search, find it in the daily list and record its outcome. The sprint comprises 29 planned hours. Aisulu Azimkhan is responsible for all tasks, which are listed in Table 28 in order of execution.

Table 28. Tasks of the Week 5 sprint

| Order | Backlog item and task | Hours | Depends on | Acceptance |
| --- | --- | --- | --- | --- |
| 1 | Item 4: Import the UMAG product file | 8 | UMAG export | AT-02. All 13,210 rows are saved or listed with a reason. |
| 2 | Item 20: Mark perishable suppliers and set the periods of Table 3 | 3 | 4 | AT-03 |
| 3 | Item 5: Suggest manual entry after 10 seconds, repeat the unread products and test on Android | 2 | Android phone | AT-05 on both phones |
| 4 | Item 6: Test the list and the count with two sellers and correct defects | 8 | 20 | AT-07 and AT-09 with real products |
| 5 | Item 9: Limit failed logins | 2 | None | AT-20 |
| 6 | Items 10 and 21: Tests for the import and login limit | 5 | Tasks 1 and 5 | All tests pass on GitHub |
| 7 | Items 16 and 17: Weekly shelf audit and return log | 1 | None | Dated records |

If the sprint falls behind schedule, task 5 is moved to Week 6 first. Tasks 1, 2 and 4 are not moved because the Midterm scenario depends on them.

A task is complete when its acceptance tests pass, the code is in the repository, the result is shown on the task board and the author can explain the change.

## 13.2 Contingency Plan

If the core scenario does not operate with real products by 10 January (R-01), the pilot will start on 18 January with dairy products only. The effects are summarised in Table 29.

Table 29. Effects of the contingency plan

| Aspect | Effect of the contingency |
| --- | --- |
| Scope | The pilot covers dairy, where 8 of the 9 expired items were found on 20 December. Telegram messages move to Week 8, but the daily warnings are still stored from the first day. |
| Architecture | No change. Only dairy groups are marked as perishable, and sending by Telegram is added later. |
| Schedule | The start on 18 January is kept, and up to 10 hours move from Week 6 to Weeks 7 and 8. |
| Cost | No additional cost, unless the longer work needs a paid hosting month of 13 USD. |
| Evaluation | SC2 is compared for dairy only, and the smaller number of batches is reported as a limitation. |

# 14. Repository, Contribution and AI Use

## 14.1 Repository and Submission Version

- Repository: <https://github.com/aiabagdat/expiry-date-tracking>
- Task board: <https://github.com/users/aiabagdat/projects/2>
- Submission version: commit d4ffdf9
- Instructions for the application, tests and proof of concept: README.md
- Key prompts: docs/ai-log.md

## 14.2 Individual Contribution Statement

This is an individual project by Aisulu Azimkhan. The author selected the problem, provided the knowledge of the stores and their data, and carried out the shelf audits of 20 and 27 December and the iPhone test of 27 December. The author also reported the shared barcodes, defined the rule for sale on the last day, confirmed the available time and is responsible for all decisions. The text, diagrams and code were drafted with an AI assistant, as described in Section 14.3.

## 14.3 AI Use Statement

The tool used was Claude (Anthropic). It was used for the following purposes.

- Drafting the text and tables of all sections in English, including the estimates and risk values
- Finding sources on storage periods, laws, hosting limits and browser support
- Writing the proof of concept, the first version of the application and its automated tests, and running the measurements reported in Sections 10 and 11, except the iPhone test, which was carried out by the author
- Drawing Figures 1 to 4 and 6

With the exception of the iPhone test, the measurements in Sections 10 and 11 are results of programs stored in the repository and can be repeated. Facts about the stores were provided by the author and the owners. Estimates and risk values were proposed by the assistant, and the author takes responsibility for them. Key prompts are recorded in docs/ai-log.md.

# References

Can I use. (n.d.). *BarcodeDetector API*. Retrieved December 27, 2026, from https://caniuse.com/mdn-api_barcodedetector

International Organization for Standardization. (2018). *Systems and software engineering: Life cycle processes: Requirements engineering* (ISO/IEC/IEEE 29148:2018).

International Organization for Standardization. (2022). *Software, systems and enterprise: Architecture description* (ISO/IEC/IEEE 42010:2022).

Jorgensen, P. C. (2014). *Software testing: A craftsman's approach* (4th ed.). CRC Press.

Ministry of Health of the Republic of Kazakhstan. (2010). *Sanitary and epidemiological requirements for storage conditions and sale periods of perishable food products* (V1000006525, repealed 2021). https://zakon.uchet.kz/rus/docs/V1000006525

PythonAnywhere. (n.d.). *Free accounts features*. Retrieved December 27, 2026, from https://help.pythonanywhere.com/pages/FreeAccountsFeatures/

Render. (n.d.-a). *Deploy for free*. Retrieved December 27, 2026, from https://render.com/docs/free

Render. (n.d.-b). *Pricing*. Retrieved December 27, 2026, from https://render.com/pricing.md

Republic of Kazakhstan. (n.d.). *Law on Consumer Protection*. https://pavlodar.com/zakon/?dok=04636&uro=080037

Republic of Kazakhstan. (2007). *Law on Food Safety* (Z070000301). https://zakon.uchet.kz/rus/docs/Z070000301_

Republic of Kazakhstan. (2013). *Law on Personal Data and Their Protection* (Z1300000094). https://zakon.uchet.kz/rus/docs/Z1300000094

Richards, M., & Ford, N. (2020). *Fundamentals of software architecture: An engineering approach*. O'Reilly Media.
