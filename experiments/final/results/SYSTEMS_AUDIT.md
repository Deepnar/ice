# Where each memory loses what an answer needs (Added, exploratory)

Written by `experiments/final/systems_audit.py`; do not edit by hand. Same questions for all five systems within a suite; % of questions with every cited turn (written, returned) or every quote (kept), 95% interval over families. ICE and plain vector keep every exchange as said, so 'written' is by design. Exact words are strict for a memory that rewrites: read 'kept' beside 'right'.

## six people (1236 questions)

| system | written | returned | in the first ten pieces | words kept | words kept when written | right |
|---|---|---|---|---|---|---|
| ICE | every exchange, by design | 82.1 [78.5, 85.5] | 48.7 [43.5, 53.8] | 70.6 [66.3, 74.9] | by design | 61.9 [57.3, 66.2] |
| vector | every exchange, by design | 62.9 [58.0, 67.8] | 29.2 [24.3, 34.2] | 46.3 [41.0, 51.7] | by design | 49.8 [44.9, 54.8] |
| A-Mem | 100.0 [100.0, 100.0] | 40.2 [35.0, 45.4] | 35.0 [29.8, 40.2] | 36.7 [31.5, 41.9] | 100.0 [100.0, 100.0] | not graded |
| Mem0 | 94.1 [91.6, 96.4] | 41.9 [36.8, 47.1] | 41.9 [36.8, 47.1] | 0.8 [0.0, 1.8] | 0.7 [0.0, 1.6] | not graded |
| Graphiti | 63.3 [57.9, 68.7] | 22.5 [18.3, 27.2] | 22.5 [18.3, 27.2] | 0.2 [0.0, 0.8] | 0.0 [0.0, 0.0] | not graded |

Where a question stops (% of questions), and right answers there:

| system | not written | written, not returned | returned, words not kept | words kept | returned, the key has no quotes |
|---|---|---|---|---|---|
| ICE | — | 17.9 (right 31.4 [23.1, 40.5]) | 13.3 (right 32.9 [22.7, 43.8]) | 68.8 (right 75.4 [70.5, 79.6]) | — |
| vector | — | 37.1 (right 27.1 [20.5, 34.4]) | 21.6 (right 28.2 [19.1, 38.2]) | 41.3 (right 81.2 [75.4, 86.8]) | — |
| A-Mem | — | 59.8 | 6.7 | 33.5 | — |
| Mem0 | 5.9 | 52.2 | 41.3 | 0.7 | — |
| Graphiti | 36.6 | 40.9 | 22.4 | 0.1 | — |

## the author's (688 questions)

| system | written | returned | in the first ten pieces | words kept | words kept when written | right |
|---|---|---|---|---|---|---|
| ICE | every exchange, by design | 82.3 [77.3, 86.8] | 61.3 [54.5, 67.8] | 71.1 [64.8, 76.8] | by design | 64.5 [58.4, 70.3] |
| vector | every exchange, by design | 64.1 [58.1, 70.6] | 31.2 [25.3, 37.7] | 49.0 [42.3, 56.1] | by design | 50.5 [44.4, 57.2] |
| A-Mem | 100.0 [100.0, 100.0] | 39.1 [32.9, 45.7] | 32.1 [25.9, 38.9] | 35.2 [28.8, 41.8] | 100.0 [100.0, 100.0] | 40.7 [34.2, 47.4] |
| Mem0 | 92.9 [88.6, 96.6] | 40.3 [33.4, 47.4] | 40.3 [33.4, 47.4] | 0.4 [0.0, 1.4] | 0.0 [0.0, 0.0] | 17.9 [13.0, 23.0] |
| Graphiti | 88.4 [83.1, 93.0] | 30.2 [25.0, 35.7] | 30.2 [25.0, 35.7] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 9.0 [5.6, 12.7] |

Where a question stops (% of questions), and right answers there:

| system | not written | written, not returned | returned, words not kept | words kept | returned, the key has no quotes |
|---|---|---|---|---|---|
| ICE | — | 17.7 (right 10.0 [4.3, 16.5]) | 11.3 (right 37.2 [20.2, 54.9]) | 70.9 (right 82.3 [77.0, 87.2]) | — |
| vector | — | 35.9 (right 16.3 [10.2, 23.4]) | 15.3 (right 22.9 [10.7, 36.3]) | 48.8 (right 84.2 [77.5, 90.3]) | — |
| A-Mem | — | 60.9 (right 14.9 [9.3, 21.0]) | 5.1 (right 36.8 [15.8, 58.8]) | 34.0 (right 87.2 [80.0, 93.0]) | — |
| Mem0 | 7.1 (right 0.0 [0.0, 0.0]) | 52.6 (right 12.4 [6.8, 18.7]) | 40.1 (right 27.9 [19.3, 37.2]) | 0.1 (right 100.0) | — |
| Graphiti | 11.6 (right 0.0 [0.0, 0.0]) | 58.7 (right 8.5 [4.4, 13.2]) | 29.6 (right 13.1 [5.8, 21.2]) | — | — |

## synthetic (2286 questions)

| system | written | returned | in the first ten pieces | words kept | words kept when written | right |
|---|---|---|---|---|---|---|
| ICE | every exchange, by design | 94.4 [92.8, 95.8] | 82.5 [79.9, 85.3] | — | by design | 91.6 [89.8, 93.3] |
| vector | every exchange, by design | 97.3 [96.4, 98.2] | 76.0 [73.0, 79.1] | — | by design | 93.6 [91.8, 95.2] |
| A-Mem | 100.0 [100.0, 100.0] | 73.0 [69.7, 76.2] | 68.6 [65.1, 72.0] | — | — | 83.5 [80.8, 86.0] |
| Mem0 | 99.1 [98.2, 99.7] | 65.6 [62.2, 69.0] | 65.6 [62.2, 69.0] | — | — | 78.3 [75.1, 81.3] |
| Graphiti | 88.8 [86.1, 91.4] | 60.7 [57.2, 64.1] | 60.7 [57.2, 64.1] | — | — | 64.7 [61.2, 68.2] |

Where a question stops (% of questions), and right answers there:

| system | not written | written, not returned | returned, words not kept | words kept | returned, the key has no quotes |
|---|---|---|---|---|---|
| ICE | — | 5.6 (right 55.5 [44.6, 66.7]) | — | — | 94.4 (right 93.8 [92.1, 95.4]) |
| vector | — | 2.7 (right 60.7 [43.9, 80.4]) | — | — | 97.3 (right 94.5 [92.9, 96.0]) |
| A-Mem | — | 27.0 (right 47.4 [39.6, 54.9]) | — | — | 73.0 (right 95.4 [93.7, 97.0]) |
| Mem0 | 0.9 (right 70.0 [36.4, 100.0]) | 33.5 (right 57.5 [50.3, 63.9]) | — | — | 65.6 (right 87.8 [84.8, 90.3]) |
| Graphiti | 11.2 (right 66.7 [55.8, 77.7]) | 29.8 (right 35.9 [29.4, 42.5]) | — | — | 59.0 (right 79.2 [75.5, 82.6]) |

## LoCoMo (1492 questions; others' conversations and evidence marks; Muse answering and judging)

| system | evidence session returned | by chance | evidence turn returned | answer words there | by chance | right | right if session returned | right if not |
|---|---|---|---|---|---|---|---|---|
| ICE | 95.6 [94.4, 96.6] | 95.3 [94.2, 96.4] | 90.2 [88.7, 91.7] | 69.2 [66.8, 71.5] | 51.2 [48.7, 53.9] | 91.3 [89.8, 92.6] | 92.4 [91.0, 93.7] | 68.2 [57.6, 78.8] |
| ICE 2K | 89.5 [87.9, 91.0] | 34.2 [31.7, 36.7] | 81.6 [79.6, 83.6] | 59.8 [57.2, 62.2] | 9.5 [8.0, 11.0] | 88.5 [86.9, 90.0] | 92.0 [90.4, 93.3] | 58.6 [51.0, 66.2] |
| vector | 97.0 [96.2, 97.9] | 97.0 [96.1, 97.9] | 96.9 [96.0, 97.7] | 69.5 [67.2, 71.8] | 70.5 [68.1, 72.8] | 80.0 [78.0, 82.1] | 79.6 [77.5, 81.6] | 95.5 [88.6, 100.0] |
| A-Mem | 82.4 [80.6, 84.3] | 37.5 [35.0, 40.0] | 61.1 [58.8, 63.6] | 44.7 [42.2, 47.2] | 10.3 [8.8, 11.9] | 69.0 [66.7, 71.3] | 77.1 [74.6, 79.4] | 31.3 [25.6, 37.0] |
| Mem0 | 77.1 [74.9, 79.2] | 24.7 [22.5, 26.9] | not traceable | 45.9 [43.5, 48.4] | 6.0 [4.8, 7.3] | 74.0 [71.9, 76.1] | 85.6 [83.5, 87.6] | 35.1 [30.1, 40.4] |
| Graphiti | 71.0 [68.8, 73.5] | 23.1 [21.0, 25.1] | not traceable | 31.2 [28.9, 33.5] | 4.8 [3.7, 5.8] | 55.8 [53.3, 58.3] | 67.1 [64.1, 69.9] | 28.2 [24.1, 32.4] |
