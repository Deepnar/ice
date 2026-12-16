# Why answers are wrong

Written by `experiments/final/why_wrong.py`; do not edit by hand. Was the turn holding the right value in the prompt?

## real people

| system | wrong answers | all there | part | none | old value given | new value's turn there | not there | right answers lost, same key | less of the text there | all of it still there | share there before, after |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 713 | 454 | 174 | 85 | 61 of 212 | 57 | 4 | 60 | 14 | 39 | 93.9, 78.3 |
| vector | 959 | 421 | 209 | 329 | 46 of 212 | 28 | 18 | 36 | 9 | 20 | 86.3, 64.1 |
| long context | 1036 | 320 | 121 | 595 | 40 of 212 | 27 | 13 | 171 | 145 | 10 | 89.2, 7.3 |
| Mem0 | 265 | 91 | 76 | 98 | 8 of 31 | 4 | 4 | 0 | 0 | 0 | — |
| A-Mem | 191 | 26 | 54 | 111 | 3 of 31 | 1 | 2 | 0 | 0 | 0 | — |
| Graphiti | 292 | 97 | 54 | 141 | 7 of 31 | 3 | 4 | 0 | 0 | 0 | — |

Which layer was on the page, after a change (asks; old value given):

- ICE: both 177, 53; neither 10, 0; new only 18, 4; old only 7, 4
- vector: both 131, 26; neither 31, 7; new only 25, 2; old only 25, 11
- Mem0: both 9, 3; neither 11, 3; new only 10, 1; old only 1, 1
- A-Mem: both 10, 0; neither 10, 0; new only 7, 1; old only 4, 2
- Graphiti: both 6, 3; neither 12, 1; new only 10, 1; old only 3, 2
- long context: both 117, 21; neither 61, 13; new only 33, 6; old only 1, 0

## six people

| system | wrong answers | all there | part | none | old value given | new value's turn there | not there | right answers lost, same key | less of the text there | all of it still there | share there before, after |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 470 | 319 | 98 | 53 | 46 of 122 | 44 | 2 | 42 | 10 | 26 | 92.5, 76.2 |
| vector | 620 | 287 | 128 | 205 | 34 of 122 | 23 | 11 | 19 | 2 | 14 | 88.6, 78.1 |
| long context | 696 | 194 | 87 | 415 | 28 of 122 | 21 | 7 | 117 | 103 | 4 | 90.7, 4.7 |

Which layer was on the page, after a change (asks; old value given):

- ICE: both 100, 42; neither 7, 0; new only 12, 2; old only 3, 2
- vector: both 77, 21; neither 18, 4; new only 10, 2; old only 17, 7
- long context: both 65, 19; neither 42, 7; new only 14, 2; old only 1, 0

## private

| system | wrong answers | all there | part | none | old value given | new value's turn there | not there | right answers lost, same key | less of the text there | all of it still there | share there before, after |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 243 | 135 | 76 | 32 | 15 of 90 | 13 | 2 | 18 | 4 | 13 | 97.2, 83.3 |
| vector | 339 | 134 | 81 | 124 | 12 of 90 | 5 | 7 | 17 | 7 | 6 | 83.8, 48.5 |
| long context | 340 | 126 | 34 | 180 | 12 of 90 | 6 | 6 | 54 | 42 | 6 | 86.1, 13.0 |
| Mem0 | 565 | 199 | 155 | 211 | 21 of 90 | 8 | 13 | 3 | 0 | 2 | 77.8, 77.8 |
| A-Mem | 191 | 26 | 54 | 111 | 3 of 31 | 1 | 2 | 0 | 0 | 0 | — |
| Graphiti | 292 | 97 | 54 | 141 | 7 of 31 | 3 | 4 | 0 | 0 | 0 | — |

Which layer was on the page, after a change (asks; old value given):

- ICE: both 77, 11; neither 3, 0; new only 6, 2; old only 4, 2
- vector: both 54, 5; neither 13, 3; new only 15, 0; old only 8, 4
- Mem0: both 32, 7; neither 30, 8; new only 24, 3; old only 4, 3
- A-Mem: both 10, 0; neither 10, 0; new only 7, 1; old only 4, 2
- Graphiti: both 6, 3; neither 12, 1; new only 10, 1; old only 3, 2
- long context: both 52, 2; neither 19, 6; new only 19, 4

## synthetic

| system | wrong answers | all there | part | none | old value given | new value's turn there | not there | right answers lost, same key | less of the text there | all of it still there | share there before, after |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 191 | 134 | 0 | 57 | 15 of 415 | 12 | 3 | 35 | 11 | 20 | 88.6, 57.1 |
| vector | 146 | 122 | 0 | 24 | 10 of 416 | 10 | 0 | 22 | 2 | 20 | 100.0, 90.9 |
| long context | 287 | 113 | 0 | 174 | 7 of 413 | 7 | 0 | 95 | 82 | 12 | 99.0, 12.6 |
| Mem0 | 202 | 78 | 0 | 124 | 22 of 157 | 3 | 19 | 0 | 0 | 0 | — |
| A-Mem | 154 | 32 | 0 | 122 | 19 of 157 | 1 | 18 | 0 | 0 | 0 | — |
| Graphiti | 329 | 121 | 0 | 208 | 11 of 157 | 3 | 8 | 0 | 0 | 0 | — |

Which layer was on the page, after a change (asks; old value given):

- ICE: both 372, 12; neither 6, 1; new only 9, 0; old only 28, 2
- vector: both 390, 9; neither 1, 0; new only 3, 1; old only 22, 0
- Mem0: both 55, 2; neither 39, 8; new only 33, 1; old only 30, 11
- A-Mem: both 70, 1; neither 29, 6; new only 24, 0; old only 34, 12
- Graphiti: both 61, 2; neither 32, 2; new only 27, 1; old only 37, 6
- long context: both 398, 7; new only 15, 0

