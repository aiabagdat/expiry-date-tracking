# Barcode scanning proof of concept

The question, criterion and method are in [PROTOCOL.md](PROTOCOL.md). The decision is in [ADR-002](../../docs/adr/ADR-002-barcode-scanning.md).

## Results

| File | Content |
|---|---|
| `results/round1_*` | First measurement, one attempt per frame |
| `results/dev_*` | Improved scanner on the codes of round 1, used for development |
| `results/round2_*` | Final measurement on 20 new codes |
| `results/phone_iphone_*` | Test with real products on an iPhone |

## Repeat the measurement

Python 3.13 and Node.js 22 are needed. Run from the main folder of the repository:

```
pip install -r requirements-dev.txt
cd poc/barcode
npm install
npx playwright install chromium
node --test
python generate_frames.py
node run.mjs local
```

The last command writes `results/local_summary.md`. The codes read should equal round 2, and the times depend on the computer. For the development data use `python generate_frames.py --seed 2026`. Round 1 used the code of commit c2a5e5a.

## Test on a phone

Open `phone/index.html` over HTTPS, for example through GitHub Pages, scan 20 products and copy the result. The page sends no data.
