# Barcode benchmark results

Chromium 159.0.8154.112, 20 codes in each condition.

| Measure | zxing-wasm | @zxing/library |
|---|---|---|
| Read, normal | 20 of 20 | 20 of 20 |
| Read, small | 20 of 20 | 20 of 20 |
| Read, blur | 9 of 20 | 19 of 20 |
| Read, dark | 16 of 20 | 14 of 20 |
| Read, rotated | 20 of 20 | 20 of 20 |
| Read, perspective | 20 of 20 | 20 of 20 |
| Read, glare | 20 of 20 | 20 of 20 |
| Read, combined | 2 of 20 | 0 of 20 |
| Wrong codes | 1 | 1 |
| Median time per frame, ms | 9.9 | 5.8 |
| Longest time per frame, ms | 65.0 | 212.7 |
| Criterion met | No | No |
