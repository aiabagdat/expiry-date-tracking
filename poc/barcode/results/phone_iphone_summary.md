# Phone test: iPhone, 27 December 2026

Aisulu Azimkhan scanned products with the page `phone/index.html` in Safari 26.6.1 on an iPhone and compared each code with the package. The page uses the scanner of the application and stops after 15 seconds. The light, the place and the unread products were not recorded in the result.

| Measure | Result |
|---|---|
| Scans | 21 |
| Read correctly | 18 |
| Wrong codes | 0 |
| Not read in 15 seconds | 3 |
| Median time of the 18 correct scans | 4.2 s |
| Median time of all 21 scans, unread scans counted with their full time | 5.1 s |
| Longest correct scan | 10.0 s |

The protocol planned 20 products. In the first 20 scans 17 codes were read. Scan 16 is a Caesar salad, although its prefix 978 is reserved for books. The supplier probably makes this code, which has not been confirmed. Such a code may be shared by several products (risk R-13).

The full product codes are not published. The file `phone_iphone_results.csv` contains only the first three digits. The page showed a median of 4.3 s, because it took the upper of the two middle values. This was corrected after the test.

The test on an Android phone has not been done.
