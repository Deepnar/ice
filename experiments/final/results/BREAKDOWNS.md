# Breakdowns of full LSREP

Written by `experiments/final/breakdowns.py`; do not edit by hand. Exploratory: every score was known.

## six people, by tokens read when asked

| tokens read when asked | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| 32K to 64K | 15 | 15 | 80.0 | 66.7 | 80.0 | +13.3 [-6.7, +40.0] | +0.0 [+0.0, +0.0] | 92.9 | 100.0 |
| 64K to 128K | 59 | 41 | 72.9 | 58.6 | 71.2 | +13.8 [+0.0, +28.8] | +1.7 [-12.1, +15.8] | 96.9 | 89.3 |
| 128K to 256K | 132 | 108 | 72.0 | 66.7 | 74.2 | +5.3 [-3.2, +14.2] | -2.3 [-9.7, +4.7] | 96.4 | 87.9 |
| 256K to 512K | 497 | 265 | 65.1 | 54.5 | 51.6 | +10.5 [+4.9, +15.9] | +13.3 [+6.9, +19.3] | 91.9 | 75.2 |
| over 512K | 683 | 352 | 54.5 | 43.7 | 31.1 | +10.6 [+5.6, +15.6] | +23.2 [+18.1, +27.9] | 85.0 | 61.6 |

## private, by tokens read when asked

| tokens read when asked | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| 32K to 64K | 17 | 17 | 75.0 | 70.6 | 70.6 | +6.2 [-12.5, +25.0] | +6.2 [-12.5, +25.0] | 100.0 | 96.9 |
| 64K to 128K | 83 | 61 | 83.1 | 71.1 | 77.1 | +12.0 [+3.8, +20.7] | +6.0 [-2.5, +14.5] | 96.8 | 86.4 |
| 128K to 256K | 135 | 71 | 64.2 | 46.6 | 68.7 | +17.4 [+5.4, +29.8] | -4.5 [-14.0, +4.7] | 95.6 | 80.0 |
| 256K to 512K | 167 | 129 | 62.9 | 53.3 | 62.1 | +9.6 [+1.1, +18.0] | +0.6 [-7.9, +9.2] | 91.5 | 79.9 |
| over 512K | 346 | 134 | 54.1 | 42.6 | 27.9 | +11.3 [+4.1, +19.2] | +26.0 [+18.9, +33.0] | 83.2 | 57.5 |

## real people, by tokens read when asked

| tokens read when asked | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| 32K to 64K | 32 | 32 | 77.4 | 68.8 | 75.0 | +9.7 [-6.5, +25.8] | +3.2 [-6.5, +12.9] | 96.7 | 98.3 |
| 64K to 128K | 142 | 102 | 78.9 | 66.0 | 74.7 | +12.8 [+5.2, +20.8] | +4.2 [-3.4, +11.8] | 96.8 | 87.6 |
| 128K to 256K | 267 | 179 | 68.0 | 56.6 | 71.4 | +11.4 [+3.9, +18.7] | -3.4 [-9.6, +2.3] | 96.0 | 83.9 |
| 256K to 512K | 664 | 394 | 64.6 | 54.2 | 54.2 | +10.3 [+5.6, +14.9] | +10.1 [+4.8, +15.2] | 91.8 | 76.4 |
| over 512K | 1029 | 486 | 54.3 | 43.3 | 30.0 | +10.8 [+6.7, +14.8] | +24.2 [+20.1, +28.3] | 84.3 | 60.2 |

## synthetic, by tokens read when asked

| tokens read when asked | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| under 32K | 221 | 129 | 95.9 | 97.3 | 97.7 | -1.4 [-3.9, +0.9] | -1.9 [-4.3, +0.0] | 88.7 | 97.7 |
| 32K to 64K | 414 | 243 | 91.8 | 93.7 | 93.4 | -1.9 [-3.9, +0.0] | -1.2 [-3.3, +1.0] | 94.7 | 98.5 |
| 64K to 128K | 599 | 377 | 92.8 | 93.3 | 94.0 | -0.5 [-2.2, +1.2] | -1.2 [-3.0, +0.5] | 96.7 | 98.1 |
| 128K to 256K | 738 | 369 | 89.8 | 91.1 | 91.4 | -1.2 [-2.9, +0.5] | -1.7 [-3.7, +0.4] | 97.1 | 98.5 |
| 256K to 512K | 425 | 289 | 82.1 | 86.8 | 51.9 | -4.7 [-8.3, -1.1] | +30.1 [+23.9, +36.2] | 90.8 | 95.3 |

## all 19 histories, by tokens read when asked

| tokens read when asked | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| under 32K | 229 | 137 | 95.6 | 96.9 | 97.3 | -1.3 [-3.8, +0.9] | -1.8 [-4.1, +0.0] | 89.1 | 97.7 |
| 32K to 64K | 446 | 275 | 90.8 | 91.9 | 92.1 | -1.1 [-3.3, +0.9] | -0.9 [-3.0, +1.2] | 94.8 | 98.5 |
| 64K to 128K | 741 | 479 | 90.1 | 88.1 | 90.3 | +2.0 [+0.0, +4.1] | -0.1 [-2.2, +1.9] | 96.8 | 96.1 |
| 128K to 256K | 1005 | 548 | 84.0 | 82.0 | 86.1 | +2.1 [-0.3, +4.7] | -2.1 [-4.4, +0.0] | 96.8 | 94.7 |
| 256K to 512K | 1089 | 683 | 71.4 | 66.9 | 53.3 | +4.4 [+1.1, +7.8] | +17.9 [+13.6, +22.1] | 91.4 | 84.0 |
| over 512K | 1029 | 486 | 54.3 | 43.3 | 30.0 | +10.8 [+6.7, +14.8] | +24.2 [+20.1, +28.3] | 84.3 | 60.2 |

## six people, by evidence said by

| evidence said by | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| the user | 330 | 94 | 69.0 | 67.0 | 47.9 | +1.8 [-6.3, +9.6] | +21.0 [+12.9, +28.7] | 86.1 | 76.7 |
| the assistant | 736 | 231 | 60.9 | 43.5 | 44.3 | +17.2 [+11.4, +23.3] | +16.5 [+11.7, +21.2] | 90.7 | 67.3 |
| both | 170 | 62 | 52.3 | 43.5 | 32.5 | +8.8 [-3.6, +20.9] | +19.5 [+9.6, +28.6] | 88.7 | 74.9 |

## private, by evidence said by

| evidence said by | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| the user | 173 | 53 | 70.5 | 69.9 | 47.7 | +0.6 [-11.4, +13.7] | +22.7 [+11.5, +32.5] | 94.5 | 79.0 |
| the assistant | 394 | 117 | 70.0 | 49.2 | 56.5 | +21.0 [+13.6, +28.9] | +13.6 [+6.8, +20.3] | 88.8 | 68.9 |
| both | 121 | 42 | 37.3 | 26.7 | 33.9 | +10.2 [+0.8, +20.9] | +3.4 [-6.6, +15.2] | 83.4 | 65.4 |

## real people, by evidence said by

| evidence said by | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| the user | 503 | 147 | 69.5 | 68.0 | 47.8 | +1.4 [-5.4, +8.6] | +21.6 [+15.5, +27.7] | 89.0 | 77.5 |
| the assistant | 1130 | 348 | 64.1 | 45.5 | 48.5 | +18.5 [+13.6, +23.2] | +15.5 [+11.4, +19.2] | 90.0 | 67.8 |
| both | 291 | 104 | 46.2 | 36.5 | 33.1 | +9.4 [+1.5, +17.6] | +12.9 [+4.9, +20.6] | 86.5 | 70.9 |

## synthetic, by evidence said by

| evidence said by | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| the user | 2130 | 514 | 91.1 | 93.2 | 86.5 | -2.1 [-3.3, -0.9] | +4.7 [+3.0, +6.4] | 94.4 | 97.7 |
| the assistant | 156 | 42 | 98.7 | 99.4 | 99.4 | -0.6 [-3.9, +1.8] | -0.6 [-4.0, +1.7] | 98.7 | 98.7 |

## all 19 histories, by evidence said by

| evidence said by | asks | questions | ICE | vector | long context | ICE − vector | ICE − long context | found ICE | found vector |
|---|---|---|---|---|---|---|---|---|---|
| the user | 2633 | 661 | 87.0 | 88.4 | 79.0 | -1.4 [-3.0, +0.3] | +7.9 [+6.0, +9.9] | 93.4 | 93.8 |
| the assistant | 1286 | 390 | 68.3 | 52.0 | 54.7 | +16.2 [+11.9, +20.7] | +13.5 [+9.8, +16.9] | 91.1 | 71.6 |
| both | 291 | 104 | 46.2 | 36.5 | 33.1 | +9.4 [+1.5, +17.6] | +12.9 [+4.9, +20.6] | 86.5 | 70.9 |

## The key's exact words in the prompt

| suite | asks | ICE | vector |
|---|---|---|---|
| six people | 1236 | 81.0 | 54.5 |
| private | 688 | 80.8 | 55.8 |
| real people | 1924 | 80.9 | 55.0 |

## What a piece is

| system | pieces seen | median tokens | mean tokens | from one turn | mean turns |
|---|---|---|---|---|---|
| ICE | 314931 | 238 | 340 | 96.8 | 1.07 |
| vector | 640897 | 99 | 178 | 100.0 | 1 |
| ICE 2K | 49257 | 63 | 154 | 94.2 | 1.11 |
| vector 2K | 71460 | 75.0 | 116 | 100.0 | 1 |
| Mem0 | 42100 | 53.0 | 54 | 100.0 | 1 |
| A-Mem | 67026 | 466.0 | 819 | 100.0 | 1 |
| Graphiti | 40439 | 29 | 32 | 91.5 | 1.15 |

## The same questions at all four points

| suite | questions | system | 25% | 50% | 75% | 100% |
|---|---|---|---|---|---|---|
| six people | 65 of 77 | ICE | 69.2 | 76.9 | 72.3 | 66.1 |
| six people | 65 of 77 | vector | 61.5 | 60.0 | 58.5 | 58.5 |
| six people | 65 of 77 | long context | 70.8 | 50.8 | 23.1 | 21.5 |
| private | 31 of 34 | ICE | 74.2 | 64.5 | 61.3 | 58.1 |
| private | 31 of 34 | vector | 64.5 | 61.3 | 58.1 | 58.1 |
| private | 31 of 34 | long context | 71.0 | 29.0 | 32.3 | 22.6 |
| private | 31 of 34 | Mem0 | 25.8 | 29.0 | 29.0 | 38.7 |
| real people | 96 of 111 | ICE | 70.8 | 72.9 | 68.8 | 63.5 |
| real people | 96 of 111 | vector | 62.5 | 60.4 | 58.3 | 58.3 |
| real people | 96 of 111 | long context | 70.8 | 43.8 | 26.0 | 21.9 |
| synthetic | 155 of 166 | ICE | 94.2 | 87.7 | 91.6 | 94.8 |
| synthetic | 155 of 166 | vector | 94.8 | 93.5 | 93.5 | 94.2 |
| synthetic | 155 of 166 | long context | 95.5 | 94.8 | 76.8 | 69.0 |
| all 19 histories | 251 of 277 | ICE | 85.3 | 82.1 | 82.9 | 82.9 |
| all 19 histories | 251 of 277 | vector | 82.5 | 80.9 | 80.1 | 80.5 |
| all 19 histories | 251 of 277 | long context | 86.1 | 75.3 | 57.4 | 51.0 |

## Right answers lost, wrong ones regained

| suite | system | lost, same key | lost, key changed | regained, same key | regained, key changed |
|---|---|---|---|---|---|
| six people | ICE | 43 of 311 | 4 of 5 | 32 of 167 | 9 of 12 |
| six people | vector | 21 of 252 | 3 of 6 | 18 of 226 | 6 of 12 |
| six people | long context | 119 of 229 | 3 of 4 | 13 of 248 | 9 of 14 |
| private | ICE | 19 of 177 | 5 of 8 | 14 of 91 | 6 of 12 |
| private | vector | 17 of 139 | 5 of 9 | 12 of 128 | 3 of 10 |
| private | long context | 55 of 138 | 3 of 8 | 13 of 131 | 5 of 12 |
| real people | ICE | 62 of 488 | 9 of 13 | 46 of 258 | 15 of 24 |
| real people | vector | 38 of 391 | 8 of 15 | 30 of 354 | 9 of 22 |
| real people | long context | 174 of 367 | 6 of 12 | 26 of 379 | 14 of 26 |
| synthetic | ICE | 35 of 815 | 10 of 84 | 26 of 74 | 6 of 6 |
| synthetic | vector | 22 of 838 | 6 of 85 | 15 of 54 | 4 of 4 |
| synthetic | long context | 95 of 778 | 7 of 83 | 19 of 99 | 5 of 5 |
| all 19 histories | ICE | 97 of 1303 | 19 of 97 | 72 of 332 | 21 of 30 |
| all 19 histories | vector | 60 of 1229 | 14 of 100 | 45 of 408 | 13 of 26 |
| all 19 histories | long context | 269 of 1145 | 13 of 95 | 45 of 478 | 19 of 31 |

## The replaced value given as current

| suite | asks | n | ICE | vector | long context | ICE − vector | ICE − long context |
|---|---|---|---|---|---|---|---|
| six people | every ask after a change | 122 | 37.7 | 27.9 | 22.9 | +9.8 [+1.7, +18.3] | +14.8 [+7.7, +22.8] |
| six people | first ask after a change | 54 | 31.5 | 27.8 | 22.2 | +3.7 [-9.3, +16.7] | +9.3 [+1.8, +18.5] |
| private | every ask after a change | 90 | 16.7 | 13.3 | 13.3 | +3.3 [-4.6, +12.3] | +3.3 [-5.3, +13.5] |
| private | first ask after a change | 36 | 25.0 | 16.7 | 8.3 | +8.3 [-5.6, +22.2] | +16.7 [+5.6, +30.6] |
| real people | every ask after a change | 212 | 28.8 | 21.7 | 18.9 | +7.1 [+0.9, +13.5] | +9.9 [+3.9, +16.3] |
| real people | first ask after a change | 90 | 28.9 | 23.3 | 16.7 | +5.6 [-3.3, +15.6] | +12.2 [+5.6, +18.9] |
| synthetic | every ask after a change | 417 | 3.6 | 2.4 | 1.7 | +1.2 [-0.8, +3.5] | +1.7 [-0.3, +4.2] |
| synthetic | first ask after a change | 116 | 2.6 | 2.6 | 2.6 | +0.0 [-3.5, +3.5] | +0.0 [-4.4, +4.4] |
| all 19 histories | every ask after a change | 629 | 12.1 | 8.9 | 7.5 | +3.2 [+0.6, +5.8] | +4.5 [+2.0, +7.1] |
| all 19 histories | first ask after a change | 206 | 14.1 | 11.7 | 8.8 | +2.5 [-2.5, +6.9] | +5.4 [+1.5, +9.3] |

## Registered questions, two weightings

| suite | ICE minus | asks | questions | per ask | per question |
|---|---|---|---|---|---|
| synthetic | vector, no dates | 1038 | 643 | +1.4 [-0.3, +3.1] | +3.2 [+1.1, +5.3] |
| synthetic | vector, dates | 1038 | 643 | -1.4 [-2.8, +0.1] | -0.5 [-2.1, +1.0] |
| synthetic | long context, no dates | 1032 | 641 | +3.9 [+2.0, +5.8] | +5.7 [+3.5, +8.0] |
| synthetic | long context, dates | 1034 | 643 | +0.1 [-1.6, +1.9] | +0.4 [-1.6, +2.2] |
| private | vector, no dates | 342 | 231 | +11.1 [+5.3, +16.9] | +8.4 [+3.0, +14.2] |
| private | vector, dates | 343 | 231 | +12.2 [+5.9, +18.4] | +9.2 [+2.9, +15.4] |
| private | long context, no dates | 342 | 230 | +5.9 [+0.0, +11.4] | +2.7 [-2.8, +8.1] |
| private | long context, dates | 340 | 230 | +5.6 [+0.3, +10.8] | +2.0 [-3.2, +7.1] |

Vector search's pieces that are the user's own messages: real 87.3, synthetic 59.8.

## How the real histories' questions were made

| history | ledger entries | both writers agree | questions kept by the code checks | rejected by them | dropped in review |
|---|---|---|---|---|---|
| STORY | 7895 | 5538 | 88 | 11 | 11 |
| NOVEL | 3029 | 2113 | 91 | 6 | 12 |
| VIDEO | 3543 | 2671 | 86 | 15 | 10 |
| CIRCUIT | 3823 | 2754 | 89 | 17 | 10 |
| STUDENT | 5398 | 4653 | 85 | 17 | 21 |
| DEMAND | 1122 | 893 | 87 | 17 | 16 |
| A | 3275 | 2192 | 76 | 17 | 10 |
| SW | 635 | 414 | 30 | 6 | 9 |
| LAP | 979 | 720 | 24 | 6 | 10 |
| ICE2 | 4400 | 3251 | 92 | 20 | 16 |
| B | 8513 | 6927 | 181 | 47 | 18 |

Registered questions whose evidence lies beyond the window: synthetic 21, private 60.

## The history as the unit, ICE minus vector

| suite | histories | mean of the histories' differences |
|---|---|---|
| six people | 6 | +10.4 [+2.4, +18.5] |
| private | 5 | +11.2 [+0.7, +21.8] |
| synthetic | 8 | -1.6 [-3.2, +0.1] |

## Same verdict, ICE and vector

| history | asks | same verdict | both wrong |
|---|---|---|---|
| STORY | 265 | 174 | 110 |
| NOVEL | 263 | 216 | 57 |
| VIDEO | 203 | 136 | 52 |
| CIRCUIT | 262 | 211 | 84 |
| STUDENT | 179 | 133 | 45 |
| DEMAND | 213 | 142 | 76 |
| A | 199 | 146 | 64 |
| SW | 44 | 39 | 4 |
| LAP | 25 | 20 | 4 |
| ICE2 | 241 | 171 | 96 |
| B | 237 | 171 | 62 |
| S1 | 271 | 258 | 7 |
| S2 | 218 | 212 | 13 |
| S3 | 143 | 136 | 7 |
| S4 | 379 | 330 | 30 |
| S5 | 253 | 240 | 6 |
| S6 | 150 | 144 | 13 |
| S7 | 310 | 310 | 7 |
| S9 | 660 | 615 | 63 |
