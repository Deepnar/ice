# Why answers are wrong

Written by `experiments/final/why_wrong.py`; do not edit by hand. Was the turn holding the right value in the prompt?

## real people

| system | wrong answers | all there | part | none | old value given | new value's turn there | not there | right answers lost, same key | less of the text there | all of it still there | share there before, after |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 713 | 454 | 174 | 85 | 61 of 212 | 57 | 4 | 60 | 14 | 39 | 93.9, 78.3 |
| vector | 959 | 421 | 209 | 329 | 46 of 212 | 28 | 18 | 36 | 9 | 20 | 86.3, 64.1 |
| long context | 1036 | 345 | 0 | 691 | 40 of 212 | 28 | 12 | 171 | 134 | 18 | 88.9, 10.5 |
| Mem0 | 265 | 91 | 76 | 98 | 8 of 31 | 4 | 4 | 0 | 0 | 0 | — |
| A-Mem | 191 | 26 | 54 | 111 | 3 of 31 | 1 | 2 | 0 | 0 | 0 | — |
| Graphiti | 292 | 97 | 54 | 141 | 7 of 31 | 3 | 4 | 0 | 0 | 0 | — |

Which layer was on the page, after a change (asks; old value given):

- ICE: both 51, 10; neither 5, 0; new only 10, 3; old only 4, 2
- vector: both 28, 5; neither 17, 3; new only 12, 2; old only 13, 5

## six people

| system | wrong answers | all there | part | none | old value given | new value's turn there | not there | right answers lost, same key | less of the text there | all of it still there | share there before, after |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 470 | 319 | 98 | 53 | 46 of 122 | 44 | 2 | 42 | 10 | 26 | 92.5, 76.2 |
| vector | 620 | 287 | 128 | 205 | 34 of 122 | 23 | 11 | 19 | 2 | 14 | 88.6, 78.1 |
| long context | 696 | 211 | 0 | 485 | 28 of 122 | 22 | 6 | 117 | 97 | 9 | 90.6, 7.7 |

Which layer was on the page, after a change (asks; old value given):

- ICE: both 15, 4; neither 5, 0; new only 6, 1
- vector: both 10, 1; neither 6, 0; new only 4, 2; old only 6, 2

## private

| system | wrong answers | all there | part | none | old value given | new value's turn there | not there | right answers lost, same key | less of the text there | all of it still there | share there before, after |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 243 | 135 | 76 | 32 | 15 of 90 | 13 | 2 | 18 | 4 | 13 | 97.2, 83.3 |
| vector | 339 | 134 | 81 | 124 | 12 of 90 | 5 | 7 | 17 | 7 | 6 | 83.8, 48.5 |
| long context | 340 | 134 | 0 | 206 | 12 of 90 | 6 | 6 | 54 | 37 | 9 | 85.2, 16.7 |
| Mem0 | 565 | 199 | 155 | 211 | 21 of 90 | 8 | 13 | 3 | 0 | 2 | 77.8, 77.8 |
| A-Mem | 191 | 26 | 54 | 111 | 3 of 31 | 1 | 2 | 0 | 0 | 0 | — |
| Graphiti | 292 | 97 | 54 | 141 | 7 of 31 | 3 | 4 | 0 | 0 | 0 | — |

Which layer was on the page, after a change (asks; old value given):

- ICE: both 36, 6; new only 4, 2; old only 4, 2
- vector: both 18, 4; neither 11, 3; new only 8, 0; old only 7, 3

## synthetic

| system | wrong answers | all there | part | none | old value given | new value's turn there | not there | right answers lost, same key | less of the text there | all of it still there | share there before, after |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ICE | 191 | 134 | 0 | 57 | 15 of 415 | 12 | 3 | 35 | 11 | 20 | 88.6, 57.1 |
| vector | 146 | 122 | 0 | 24 | 10 of 416 | 10 | 0 | 22 | 2 | 20 | 100.0, 90.9 |
| long context | 287 | 157 | 0 | 130 | 7 of 413 | 7 | 0 | 95 | 46 | 48 | 99.0, 50.5 |
| Mem0 | 202 | 78 | 0 | 124 | 22 of 157 | 3 | 19 | 0 | 0 | 0 | — |
| A-Mem | 154 | 32 | 0 | 122 | 19 of 157 | 1 | 18 | 0 | 0 | 0 | — |
| Graphiti | 329 | 121 | 0 | 208 | 11 of 157 | 3 | 8 | 0 | 0 | 0 | — |

Which layer was on the page, after a change (asks; old value given):

- ICE: both 372, 12; neither 6, 1; new only 9, 0; old only 28, 2
- vector: both 390, 9; neither 1, 0; new only 3, 1; old only 22, 0

