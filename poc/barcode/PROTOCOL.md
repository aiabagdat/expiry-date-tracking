# Proof of concept: barcode scanning in the browser

This protocol was written and committed before the measurements were made.

**Risk:** R-03 in the risk register. Built-in barcode detection is disabled by default in Safari on iOS, so the application cannot rely on it.

**Technical question:** Can an open-source JavaScript library read EAN-13 barcodes from phone-size camera frames accurately and quickly enough for batch registration?

**Candidates**

| Library | Version | Type |
|---|---|---|
| zxing-wasm | 3.1.9 | C++ decoder compiled to WebAssembly |
| @zxing/library | 0.23.0 | Decoder written in TypeScript |

**Input data:** 20 synthetic EAN-13 codes from the in-store range (prefix 20 to 29, not real products). Each code is drawn on a 1280 x 720 frame under 8 conditions, which gives 160 frames. A further 20 frames have a code with part of the bars covered. The generator uses a fixed random seed.

| Condition | What it imitates |
|---|---|
| normal | Code in the centre, good light |
| small | Phone held too far away |
| blur | Camera out of focus |
| dark | Low light with sensor noise |
| rotated | Phone tilted by 20 degrees |
| perspective | Package photographed from the side |
| glare | Bright reflection over a part of the code |
| combined | Rotation, blur and low light together |

**Success criterion for a library**

1. At least 18 of 20 codes are read in each of the first seven conditions.
2. No frame returns a wrong code, including the 20 covered codes.
3. The median time to decode one frame is at most 300 ms.

The combined condition is reported without a threshold.

**Method:** Both libraries decode the same frames, one attempt per frame, in the same headless Chromium browser. Time is measured around the decode call after one warm-up frame.

**Known limits:** Synthetic frames do not replace a test on real phones. The second stage uses 20 real products on one Android phone and one iPhone, with the page in `phone/`.

## Round 2

This section was written after round 1 and before the round 2 measurement.

**Findings of round 1** (`results/round1_summary.md`): neither library met the criterion. Blurred frames were not read at all, and dark frames were read rarely. zxing-wasm also returned two wrong codes in dark frames, although both had a valid check digit.

**Changes to the scanner** (`batches/static/batches/scanner.js`)

1. A frame that is not read is tried again as a half-size copy, which averages the noise, and as a sharpened copy.
2. A code is accepted only after it was read in two different frames.

**Data:** The changes were developed on the codes of round 1 (seed 2026, `results/dev_summary.md`). The final measurement uses 20 new codes (seed 2027), which were not used during development. Each code has three frames per condition with a small movement of the hand.

**Criterion:** Unchanged. The time is the average for one frame, including all copies.
