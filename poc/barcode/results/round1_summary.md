# Barcode benchmark results

Chromium 159.0.8154.112, 180 frames for each library.

| Measure | zxing-wasm | @zxing/library |
|---|---|---|
| Read, normal | 20 of 20 | 20 of 20 |
| Read, small | 20 of 20 | 20 of 20 |
| Read, blur | 0 of 20 | 0 of 20 |
| Read, dark | 5 of 20 | 0 of 20 |
| Read, rotated | 20 of 20 | 20 of 20 |
| Read, perspective | 20 of 20 | 20 of 20 |
| Read, glare | 20 of 20 | 20 of 20 |
| Read, combined | 0 of 20 | 0 of 20 |
| Wrong codes | 2 | 0 |
| Median time, ms | 11.2 | 5.4 |
| Longest time, ms | 13.0 | 83.9 |
| Criterion met | No | No |
