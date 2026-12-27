# Barcode benchmark results

Chromium 159.0.8154.112, 20 codes in each condition.

| Measure | zxing-wasm | @zxing/library |
|---|---|---|
| Read, normal | 20 of 20 | 20 of 20 |
| Read, small | 20 of 20 | 20 of 20 |
| Read, blur | 13 of 20 | 19 of 20 |
| Read, dark | 19 of 20 | 17 of 20 |
| Read, rotated | 20 of 20 | 20 of 20 |
| Read, perspective | 20 of 20 | 20 of 20 |
| Read, glare | 20 of 20 | 20 of 20 |
| Read, combined | 1 of 20 | 0 of 20 |
| Wrong codes | 0 | 0 |
| Median time per frame, ms | 10.3 | 5.8 |
| Longest time per frame, ms | 64.8 | 216.5 |
| Criterion met | No | No |
