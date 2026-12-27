# ADR-002: Barcode scanning in the browser

**Status:** accepted for the pilot, tested on an iPhone, test on Android pending

**Requirements:** FR-05, NFR-02, NFR-04

## Issue

Sellers register batches with their own phones. The scanner must work on Android and iPhone without extra hardware, and a wrong code must not create a batch of the wrong product.

## Alternatives

| Criterion | A. Browser BarcodeDetector | B. zxing-wasm | C. @zxing/library | D. Hardware scanner |
|---|---|---|---|---|
| Works on Android and iPhone | No, disabled by default in Safari on iOS | Yes, uses standard browser functions | Yes, uses standard browser functions | Yes |
| Codes read in the seven required conditions, round 2 | Not measured | 125 of 140 | 133 of 140 | Not measured |
| Wrong codes, round 2 | Not measured | 1 | 1 | Not measured |
| Longest time for one frame, round 2 | Not measured | 65 ms | 213 ms | Not measured |
| Files to download | None | 1,003 KB | 362 KB | None |
| Cost | None | None | None | One device per store |

## Decision

Option C, with four safeguards derived from the measurements.

1. An unread frame is processed again as a half-size copy and as a sharpened copy.
2. A code is accepted only after it is read in two frames.
3. A code is used only if it exists in the product catalogue, and the seller sees the product name before saving. If several products share the code, the seller selects one from a list.
4. The seller can always type the barcode or search by name.

## Consequences

- The proof of concept showed that two equal readings do not exclude a wrong code. Safeguard 3 is therefore required.
- Codes with strong blur in low light are not read reliably. Safeguard 4 applies in this case.
- Decoding one unread frame takes longer than with option B. On an iPhone 18 of 20 real products were read, no code was wrong, and the median time of the correct scans was 4.2 seconds. Two products were not read in 15 seconds, so safeguard 4 is required in daily use.
- Option B was not tested on a phone. If the scanner remains too slow after the corrections of Week 5, option B can replace the decoder, because only one function depends on the library.
- In the store all salads share one barcode, and all ready lunches share one. A barcode alone therefore does not identify a product, and the catalogue is unique by the combination of barcode and name.
- The library runs in the browser, and no camera image is sent to the server.
