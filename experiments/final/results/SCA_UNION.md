# SCA on full LSREP, the claim flags judged mechanically

Written by `experiments/final/sca_union.py`; do not edit by hand. SCA = right, current and nothing invented. The claim check calls stated
claims invented, so SCA is shown from its floor (every flag real) to its ceiling (no flag real), with an estimate between them.

Estimate: a flag the safe rule clears is real with P = 0.042, one it keeps with P = 0.148 (105 flags labelled by a person, none from the six people).

## private

| system | observations | floor (raw flags) | safe rule | word pairs | ceiling | estimate |
|---|---|---|---|---|---|---|
| ICE | 748 | 22.1 | 31.7 | 33.8 | 61.8 | 54.2 |
| vector | 749 | 13.8 | 21.6 | 23.5 | 49.8 | 42.2 |
| long context | 748 | 11.2 | 18.3 | 20.2 | 49.6 | 40.0 |
| Mem0 | 752 | 6.4 | 8.5 | 10.9 | 20.7 | 17.9 |
| A-Mem | 346 | 11.6 | 16.5 | 21.7 | 41.3 | 33.9 |
| Graphiti | 345 | 3.8 | 4.6 | 5.5 | 12.8 | 10.6 |

| ICE minus | floor | safe rule | estimate | ceiling |
|---|---|---|---|---|
| vector | +8.2 [+3.9, +12.6] | +10.1 [+5.3, +14.8] | +12.0 [+7.2, +16.9] | +11.9 [+6.7, +17.5] |
| long context | +10.9 [+7.1, +14.6] | +13.4 [+9.1, +17.6] | +14.2 [+9.7, +18.5] | +12.1 [+7.0, +17.1] |
| Mem0 | +15.6 [+10.7, +20.2] | +23.1 [+17.9, +28.0] | +36.2 [+30.1, +42.4] | +40.9 [+34.0, +47.8] |
| A-Mem | +11.4 [+5.7, +17.2] | +15.7 [+9.6, +22.0] | +21.4 [+15.4, +27.6] | +21.6 [+14.8, +28.4] |
| Graphiti | +19.0 [+13.8, +24.4] | +27.5 [+21.7, +33.2] | +44.8 [+38.7, +50.6] | +50.3 [+43.4, +56.8] |

## synthetic

| system | observations | floor (raw flags) | safe rule | word pairs | ceiling | estimate |
|---|---|---|---|---|---|---|
| ICE | 2389 | 34.4 | 50.1 | 49.6 | 90.1 | 80.2 |
| vector | 2391 | 37.0 | 52.8 | 53.2 | 91.9 | 82.2 |
| long context | 2375 | 26.0 | 42.9 | 45.1 | 86.0 | 74.8 |
| Mem0 | 1043 | 31.8 | 44.2 | 39.4 | 76.1 | 68.6 |
| A-Mem | 1043 | 35.0 | 46.7 | 47.6 | 80.9 | 72.7 |
| Graphiti | 1043 | 20.7 | 28.2 | 26.3 | 63.9 | 54.2 |

| ICE minus | floor | safe rule | estimate | ceiling |
|---|---|---|---|---|
| vector | -2.5 [-4.9, +0.0] | -2.7 [-5.2, -0.2] | -2.1 [-3.2, -0.9] | -1.8 [-2.9, -0.7] |
| long context | +8.5 [+5.9, +11.0] | +7.3 [+4.5, +10.1] | +5.4 [+4.0, +7.0] | +4.1 [+2.6, +5.8] |
| Mem0 | +3.2 [-0.7, +6.9] | +5.6 [+1.4, +9.5] | +10.8 [+8.2, +13.3] | +12.8 [+10.1, +15.5] |
| A-Mem | +0.1 [-3.5, +3.7] | +3.2 [-0.5, +6.8] | +6.7 [+4.7, +8.9] | +8.1 [+5.9, +10.3] |
| Graphiti | +14.2 [+10.7, +17.9] | +21.5 [+17.6, +25.8] | +25.1 [+22.1, +28.1] | +25.0 [+21.7, +28.3] |

## six people

| system | observations | floor (raw flags) | safe rule | word pairs | ceiling | estimate |
|---|---|---|---|---|---|---|
| ICE | 1387 | 18.8 | 25.8 | 26.2 | 61.1 | 51.6 |
| vector | 1388 | 14.9 | 21.2 | 21.4 | 50.7 | 42.5 |
| long context | 1388 | 10.2 | 14.2 | 14.8 | 44.9 | 35.5 |

| ICE minus | floor | safe rule | estimate | ceiling |
|---|---|---|---|---|
| vector | +3.9 [+0.9, +6.9] | +4.6 [+1.0, +8.2] | +9.0 [+5.1, +12.8] | +10.2 [+6.0, +14.4] |
| long context | +8.5 [+6.0, +11.0] | +11.5 [+8.4, +14.4] | +15.9 [+12.9, +18.9] | +16.0 [+12.5, +19.5] |

## S8 (S1's style twin)

| system | observations | floor (raw flags) | safe rule | word pairs | ceiling | estimate |
|---|---|---|---|---|---|---|
| ICE | 271 | 35.8 | 56.8 | 44.3 | 94.5 | 85.0 |
| vector | 271 | 38.0 | 57.6 | 53.5 | 95.2 | 86.3 |
| long context | 265 | 29.1 | 48.3 | 41.5 | 94.3 | 82.6 |
| Mem0 | 130 | 40.0 | 56.1 | 47.7 | 81.5 | 75.1 |
| A-Mem | 130 | 46.2 | 56.1 | 52.3 | 88.5 | 81.0 |
| Graphiti | 130 | 20.8 | 27.7 | 29.2 | 83.1 | 69.1 |

| ICE minus | floor | safe rule | estimate | ceiling |
|---|---|---|---|---|
| vector | -2.2 [-9.2, +4.7] | -0.7 [-6.9, +5.2] | -1.3 [-4.5, +1.3] | -0.7 [-4.3, +1.9] |
| long context | +6.0 [-1.2, +13.2] | +7.9 [+0.7, +15.2] | +2.4 [-0.2, +5.3] | +0.4 [-1.7, +2.8] |
| Mem0 | -4.6 [-14.3, +5.0] | +1.5 [-9.5, +12.4] | +10.4 [+4.1, +17.0] | +13.1 [+6.7, +20.3] |
| A-Mem | -10.8 [-20.6, -0.8] | +1.5 [-8.8, +11.9] | +4.4 [-0.6, +9.5] | +6.2 [+0.9, +11.3] |
| Graphiti | +14.6 [+5.2, +24.4] | +30.0 [+18.8, +41.3] | +16.4 [+10.2, +23.2] | +11.5 [+4.9, +18.9] |

## real people (six + private)

| system | observations | floor (raw flags) | safe rule | word pairs | ceiling | estimate |
|---|---|---|---|---|---|---|
| ICE | 2135 | 20.0 | 27.9 | 28.8 | 61.3 | 52.5 |
| vector | 2137 | 14.5 | 21.3 | 22.1 | 50.4 | 42.4 |
| long context | 2136 | 10.5 | 15.6 | 16.7 | 46.5 | 37.1 |

| ICE minus | floor | safe rule | estimate | ceiling |
|---|---|---|---|---|
| vector | +5.4 [+3.0, +7.9] | +6.5 [+3.8, +9.3] | +10.0 [+6.9, +13.1] | +10.8 [+7.3, +14.2] |
| long context | +9.3 [+7.3, +11.4] | +12.2 [+9.8, +14.6] | +15.3 [+12.8, +17.8] | +14.6 [+11.6, +17.6] |

## all 19 histories

| system | observations | floor (raw flags) | safe rule | word pairs | ceiling | estimate |
|---|---|---|---|---|---|---|
| ICE | 4524 | 27.6 | 39.6 | 39.8 | 76.5 | 67.1 |
| vector | 4528 | 26.4 | 38.0 | 38.5 | 72.3 | 63.4 |
| long context | 4511 | 18.7 | 30.0 | 31.6 | 67.3 | 56.9 |

| ICE minus | floor | safe rule | estimate | ceiling |
|---|---|---|---|---|
| vector | +1.2 [-0.6, +2.9] | +1.7 [-0.2, +3.6] | +3.6 [+2.1, +5.2] | +4.1 [+2.4, +5.9] |
| long context | +8.9 [+7.2, +10.5] | +9.6 [+7.8, +11.4] | +10.1 [+8.6, +11.6] | +9.1 [+7.5, +10.8] |

## six people, the estimate with their own labels

Each grader's decided labels on the six people's flags; cant_tell is left out. The graders saw the closest passages, not the whole chat, so
not_stated can also mean not shown.

| labels | flags decided | P real, cleared | P real, kept | ICE | vector | long context | ICE minus vector | ICE minus long |
|---|---|---|---|---|---|---|---|---|
| grader-1 | 56 | 0.525 | 0.6447 | 28.1 | 22.7 | 16.0 | +5.3 [+2.1, +8.5] | +11.9 [+9.4, +14.4] |
| grader-2 | 28 | 0.2333 | 0.3667 | 39.2 | 31.9 | 24.4 | +7.1 [+3.6, +10.5] | +14.6 [+12.0, +17.2] |
