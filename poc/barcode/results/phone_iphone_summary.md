# Phone test: iPhone, 27 December 2026

Aisulu Azimkhan scanned products with the page `phone/index.html` in Safari 26.6.1 on an iPhone and compared each code with the package. The page uses the scanner of the application and stops after 15 seconds. The light and the place were not recorded.

| Measure | Result |
|---|---|
| Different products | 20 |
| Products read correctly | 18 |
| Scans | 21 |
| Wrong codes | 0 |
| Scans not read in 15 seconds | 3 |
| Median time of the 18 correct scans | 4.2 s |
| Median time of all 21 scans, unread scans counted with their full time | 5.1 s |
| Longest correct scan | 10.0 s |

Scans 3 and 4 were two attempts with the same product, kefir in a bottle. The reason for the failure is not known. Scan 17 was a product with a faint barcode printed by the supplier.

Scan 16 is a Caesar salad, although its prefix 978 is reserved for books. The supplier probably makes this code. All salads in the store carry the same barcode, and all ready lunches also share one (risk R-13).

The full product codes are not published. The file `phone_iphone_results.csv` contains only the first three digits. The page showed a median of 4.3 s, because it took the upper of the two middle values. This was corrected after the test.

The test on an Android phone has not been done.
