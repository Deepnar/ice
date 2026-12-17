# What plain vector search finds with another piece or a reranker

Written by `experiments/final/search_unit.py --report`; do not edit by hand. Evidence only: no model answers or judges.

## six people, every question with evidence (1236)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 89.2 | — | 81.0 | 82.1 | 61 | 28,402 | — |
| exchange, cosine, own | 53.8 | 54.0 | 60.1 | 44.0 | 23 | 29,385 | +20.9 [+15.7, +25.8] |
| exchange, reranked, own | 72.1 | 72.2 | 77.3 | 63.3 | 22 | 29,079 | +3.7 [+0.3, +7.2] |
| message, cosine, own | 71.7 | 47.7 | 55.5 | 63.7 | 81 | 29,415 | +25.5 [+20.5, +30.4] |
| message, reranked, own | 69.5 | 49.9 | 55.7 | 61.0 | 73 | 23,351 | +25.2 [+20.4, +30.0] |
| saved baseline | 70.8 | — | — | 62.9 | — | — | — |
| window, cosine, own | 80.3 | 61.0 | 55.3 | 72.0 | 115 | 29,416 | +25.7 [+20.9, +30.5] |
| ICE 2K | 63.5 | — | 44.4 | 52.8 | 12 | 1,903 | — |
| exchange, cosine, 2K | 24.2 | 24.3 | 26.9 | 20.1 | 4 | 1,957 | +17.5 [+13.2, +22.2] |
| exchange, reranked, 2K | 33.3 | 33.4 | 37.6 | 26.2 | 4 | 1,934 | +6.8 [+3.0, +10.5] |
| message, cosine, 2K | 38.0 | 21.5 | 25.2 | 31.2 | 18 | 1,987 | +19.2 [+14.3, +24.7] |
| message, reranked, 2K | 45.6 | 33.4 | 39.0 | 36.7 | 9 | 1,986 | +5.4 [+0.9, +10.2] |
| window, cosine, 2K | 39.5 | 25.1 | 26.6 | 32.2 | 16 | 1,987 | +17.8 [+13.1, +23.0] |

## six people, the user's words (330)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 86.1 | — | 79.4 | 79.4 | 54 | 26,406 | — |
| exchange, cosine, own | 60.3 | 60.3 | 63.9 | 50.0 | 24 | 27,528 | +15.4 [+6.0, +25.1] |
| exchange, reranked, own | 76.7 | 76.7 | 79.8 | 69.1 | 23 | 27,031 | -0.4 [-6.2, +5.7] |
| message, cosine, own | 76.4 | 74.1 | 77.2 | 70.3 | 84 | 27,566 | +2.1 [-6.0, +10.2] |
| message, reranked, own | 74.7 | 73.7 | 77.9 | 66.7 | 76 | 21,328 | +1.5 [-6.3, +9.2] |
| saved baseline | 76.7 | — | — | 70.6 | — | — | — |
| window, cosine, own | 77.7 | 76.5 | 74.3 | 71.8 | 94 | 27,566 | +5.1 [-2.5, +13.0] |
| ICE 2K | 65.7 | — | 45.4 | 53.0 | 12 | 1,883 | — |
| exchange, cosine, 2K | 29.4 | 29.4 | 30.5 | 23.0 | 4 | 1,950 | +14.9 [+5.9, +23.8] |
| exchange, reranked, 2K | 38.7 | 38.7 | 40.1 | 29.4 | 4 | 1,933 | +5.3 [-0.1, +11.0] |
| message, cosine, 2K | 49.4 | 46.8 | 49.4 | 38.5 | 18 | 1,988 | -4.0 [-14.1, +6.1] |
| message, reranked, 2K | 58.9 | 55.9 | 60.6 | 45.1 | 10 | 1,987 | -15.2 [-24.3, -7.1] |
| window, cosine, 2K | 51.1 | 49.9 | 49.2 | 39.4 | 15 | 1,986 | -3.9 [-14.0, +6.1] |

## six people, the assistant's words (736)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 90.7 | — | 81.5 | 85.7 | 63 | 29,165 | — |
| exchange, cosine, own | 51.0 | 51.0 | 58.4 | 43.9 | 23 | 30,142 | +23.1 [+16.5, +29.9] |
| exchange, reranked, own | 69.3 | 69.3 | 75.6 | 62.5 | 22 | 29,884 | +5.9 [+0.8, +11.0] |
| message, cosine, own | 68.5 | 32.8 | 43.4 | 62.6 | 78 | 30,170 | +38.1 [+31.4, +44.8] |
| message, reranked, own | 66.3 | 37.3 | 44.0 | 60.5 | 71 | 24,256 | +37.5 [+31.2, +43.7] |
| saved baseline | 67.3 | — | — | 61.7 | — | — | — |
| window, cosine, own | 80.9 | 52.4 | 44.1 | 74.5 | 126 | 30,171 | +37.3 [+30.9, +43.7] |
| ICE 2K | 63.9 | — | 44.9 | 56.7 | 12 | 1,909 | — |
| exchange, cosine, 2K | 21.6 | 21.6 | 25.2 | 19.7 | 4 | 1,957 | +19.7 [+13.7, +25.8] |
| exchange, reranked, 2K | 30.6 | 30.6 | 36.5 | 26.8 | 4 | 1,934 | +8.4 [+3.3, +13.5] |
| message, cosine, 2K | 33.6 | 9.2 | 13.5 | 30.4 | 20 | 1,986 | +31.4 [+25.4, +37.3] |
| message, reranked, 2K | 38.9 | 22.6 | 28.8 | 34.5 | 9 | 1,986 | +16.1 [+10.5, +21.7] |
| window, cosine, 2K | 35.0 | 13.4 | 16.0 | 31.7 | 16 | 1,987 | +28.9 [+23.1, +34.9] |

## private, every question with evidence (688)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 89.3 | — | 80.8 | 82.3 | 48 | 24,099 | — |
| exchange, cosine, own | 56.6 | 56.8 | 58.6 | 48.4 | 23 | 24,713 | +22.2 [+15.4, +28.8] |
| exchange, reranked, own | 71.2 | 71.3 | 73.4 | 63.5 | 23 | 24,662 | +7.4 [+2.4, +12.4] |
| message, cosine, own | 70.9 | 54.6 | 56.2 | 64.1 | 63 | 24,756 | +24.6 [+18.1, +31.2] |
| message, reranked, own | 74.2 | 63.8 | 66.1 | 66.3 | 48 | 19,286 | +14.6 [+8.1, +21.2] |
| saved baseline | 70.8 | — | — | 64.1 | — | — | — |
| window, cosine, own | 82.9 | 71.8 | 65.5 | 75.7 | 80 | 24,754 | +15.2 [+9.2, +21.3] |
| ICE 2K | 72.5 | — | 53.3 | 61.1 | 11 | 1,906 | — |
| exchange, cosine, 2K | 20.3 | 20.3 | 21.1 | 14.1 | 3 | 1,948 | +32.2 [+26.1, +38.6] |
| exchange, reranked, 2K | 35.5 | 35.6 | 36.9 | 28.1 | 3 | 1,934 | +16.5 [+10.2, +23.2] |
| message, cosine, 2K | 40.4 | 29.2 | 29.9 | 32.9 | 14 | 1,985 | +23.4 [+15.3, +31.3] |
| message, reranked, 2K | 47.8 | 38.8 | 40.5 | 39.2 | 7 | 1,983 | +12.8 [+5.3, +20.6] |
| window, cosine, 2K | 49.0 | 40.2 | 39.6 | 41.3 | 12 | 1,985 | +13.7 [+6.3, +21.0] |

## private, the user's words (173)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 94.5 | — | 88.0 | 89.0 | 51 | 24,730 | — |
| exchange, cosine, own | 63.8 | 63.8 | 65.6 | 53.8 | 33 | 25,469 | +22.4 [+9.7, +35.2] |
| exchange, reranked, own | 70.2 | 70.2 | 74.1 | 60.7 | 28 | 25,365 | +13.9 [+6.2, +21.9] |
| message, cosine, own | 79.3 | 77.8 | 80.0 | 75.7 | 107 | 25,512 | +8.0 [-2.7, +20.2] |
| message, reranked, own | 87.5 | 82.2 | 83.7 | 81.5 | 100 | 17,264 | +4.2 [-5.2, +14.9] |
| saved baseline | 79.0 | — | — | 75.7 | — | — | — |
| window, cosine, own | 92.8 | 88.7 | 91.0 | 89.6 | 125 | 25,498 | -3.0 [-9.4, +4.5] |
| ICE 2K | 73.7 | — | 48.5 | 59.0 | 10 | 1,867 | — |
| exchange, cosine, 2K | 31.2 | 31.2 | 31.7 | 22.0 | 4 | 1,952 | +16.8 [+4.8, +29.1] |
| exchange, reranked, 2K | 43.7 | 43.7 | 45.8 | 34.7 | 4 | 1,933 | +2.7 [-7.8, +14.6] |
| message, cosine, 2K | 66.9 | 66.9 | 67.5 | 61.3 | 17 | 1,986 | -19.0 [-33.9, -2.5] |
| message, reranked, 2K | 66.6 | 61.3 | 62.6 | 58.4 | 10 | 1,982 | -14.1 [-29.0, +1.4] |
| window, cosine, 2K | 66.5 | 65.0 | 72.5 | 58.4 | 16 | 1,986 | -24.0 [-33.9, -13.9] |

## private, the assistant's words (394)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 88.8 | — | 79.2 | 85.8 | 50 | 23,885 | — |
| exchange, cosine, own | 52.9 | 52.9 | 53.5 | 49.8 | 23 | 24,474 | +25.7 [+16.3, +34.9] |
| exchange, reranked, own | 71.0 | 71.0 | 71.2 | 67.8 | 23 | 24,439 | +7.9 [+1.2, +15.0] |
| message, cosine, own | 68.9 | 43.9 | 44.3 | 66.0 | 66 | 24,515 | +34.8 [+25.9, +43.7] |
| message, reranked, own | 69.2 | 55.2 | 57.1 | 65.0 | 46 | 18,898 | +22.1 [+13.1, +31.4] |
| saved baseline | 68.9 | — | — | 66.0 | — | — | — |
| window, cosine, own | 81.3 | 65.9 | 56.0 | 78.2 | 80 | 24,517 | +23.2 [+14.0, +32.1] |
| ICE 2K | 74.8 | — | 57.3 | 70.6 | 11 | 1,923 | — |
| exchange, cosine, 2K | 14.8 | 14.8 | 15.1 | 13.7 | 4 | 1,946 | +42.2 [+33.9, +50.6] |
| exchange, reranked, 2K | 33.5 | 33.5 | 33.5 | 30.2 | 3 | 1,937 | +23.8 [+14.4, +32.9] |
| message, cosine, 2K | 27.5 | 11.5 | 11.5 | 25.6 | 15 | 1,984 | +45.8 [+37.4, +54.5] |
| message, reranked, 2K | 39.5 | 29.3 | 30.2 | 35.5 | 7 | 1,985 | +27.1 [+17.8, +36.5] |
| window, cosine, 2K | 40.9 | 28.5 | 24.7 | 37.3 | 13 | 1,984 | +32.6 [+23.7, +41.8] |

## real, every question with evidence (1924)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 89.2 | — | 80.9 | 82.2 | 56 | 26,863 | — |
| exchange, cosine, own | 54.8 | 55.0 | 59.6 | 45.6 | 23 | 27,715 | +21.3 [+17.5, +25.2] |
| exchange, reranked, own | 71.8 | 71.9 | 75.9 | 63.4 | 22 | 27,499 | +5.0 [+2.3, +7.9] |
| message, cosine, own | 71.4 | 50.2 | 55.8 | 63.8 | 76 | 27,749 | +25.1 [+21.3, +29.0] |
| message, reranked, own | 71.2 | 54.9 | 59.5 | 62.9 | 68 | 21,897 | +21.5 [+17.6, +25.2] |
| saved baseline | 70.8 | — | — | 63.4 | — | — | — |
| window, cosine, own | 81.2 | 64.9 | 59.0 | 73.3 | 102 | 27,749 | +22.0 [+18.3, +25.8] |
| ICE 2K | 66.7 | — | 47.6 | 55.8 | 11 | 1,904 | — |
| exchange, cosine, 2K | 22.8 | 22.9 | 24.8 | 17.9 | 4 | 1,953 | +22.8 [+19.2, +26.7] |
| exchange, reranked, 2K | 34.1 | 34.2 | 37.3 | 26.9 | 3 | 1,934 | +10.3 [+7.1, +13.6] |
| message, cosine, 2K | 38.9 | 24.3 | 26.9 | 31.8 | 16 | 1,986 | +20.7 [+16.6, +25.1] |
| message, reranked, 2K | 46.4 | 35.3 | 39.5 | 37.6 | 8 | 1,985 | +8.1 [+4.2, +11.9] |
| window, cosine, 2K | 42.9 | 30.5 | 31.2 | 35.4 | 14 | 1,986 | +16.4 [+12.1, +20.5] |

## real, the user's words (503)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 89.0 | — | 82.3 | 82.7 | 54 | 25,830 | — |
| exchange, cosine, own | 61.5 | 61.5 | 64.5 | 51.3 | 25 | 26,820 | +17.8 [+10.5, +25.5] |
| exchange, reranked, own | 74.5 | 74.5 | 77.8 | 66.2 | 24 | 26,458 | +4.5 [-0.5, +9.4] |
| message, cosine, own | 77.4 | 75.4 | 78.2 | 72.2 | 88 | 26,860 | +4.2 [-2.2, +11.0] |
| message, reranked, own | 79.1 | 76.6 | 79.9 | 71.8 | 82 | 19,930 | +2.4 [-3.3, +8.7] |
| saved baseline | 77.5 | — | — | 72.4 | — | — | — |
| window, cosine, own | 82.9 | 80.7 | 80.0 | 77.9 | 102 | 26,855 | +2.3 [-2.9, +8.0] |
| ICE 2K | 68.4 | — | 46.4 | 55.1 | 11 | 1,877 | — |
| exchange, cosine, 2K | 30.0 | 30.0 | 30.9 | 22.7 | 4 | 1,950 | +15.5 [+8.4, +22.4] |
| exchange, reranked, 2K | 40.5 | 40.5 | 42.0 | 31.2 | 4 | 1,933 | +4.4 [-1.0, +9.8] |
| message, cosine, 2K | 55.4 | 53.7 | 55.6 | 46.3 | 17 | 1,987 | -9.2 [-18.1, -0.9] |
| message, reranked, 2K | 61.5 | 57.7 | 61.3 | 49.7 | 10 | 1,986 | -14.8 [-22.8, -7.0] |
| window, cosine, 2K | 56.4 | 55.1 | 57.2 | 45.9 | 16 | 1,986 | -10.8 [-18.6, -3.5] |

## real, the assistant's words (1130)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 90.0 | — | 80.7 | 85.8 | 58 | 27,324 | — |
| exchange, cosine, own | 51.7 | 51.7 | 56.7 | 45.9 | 23 | 28,166 | +24.0 [+18.8, +29.5] |
| exchange, reranked, own | 69.9 | 69.9 | 74.1 | 64.3 | 22 | 27,985 | +6.6 [+2.7, +10.8] |
| message, cosine, own | 68.6 | 36.7 | 43.7 | 63.8 | 74 | 28,198 | +37.0 [+31.8, +42.3] |
| message, reranked, own | 67.3 | 43.5 | 48.6 | 62.0 | 68 | 22,388 | +32.1 [+27.0, +37.4] |
| saved baseline | 67.8 | — | — | 63.2 | — | — | — |
| window, cosine, own | 81.1 | 57.1 | 48.3 | 75.8 | 112 | 28,200 | +32.4 [+27.2, +37.8] |
| ICE 2K | 67.7 | — | 49.2 | 61.5 | 12 | 1,914 | — |
| exchange, cosine, 2K | 19.2 | 19.2 | 21.6 | 17.6 | 4 | 1,953 | +27.6 [+22.1, +32.5] |
| exchange, reranked, 2K | 31.6 | 31.6 | 35.4 | 28.0 | 3 | 1,935 | +13.8 [+8.9, +18.7] |
| message, cosine, 2K | 31.5 | 10.0 | 12.8 | 28.8 | 17 | 1,985 | +36.4 [+31.5, +41.1] |
| message, reranked, 2K | 39.1 | 24.9 | 29.3 | 34.9 | 8 | 1,985 | +19.9 [+14.8, +24.7] |
| window, cosine, 2K | 37.0 | 18.6 | 19.0 | 33.6 | 15 | 1,986 | +30.2 [+25.2, +35.0] |

## synthetic, every question with evidence (2286)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 94.7 | — | — | 93.7 | 94 | 24,246 | — |
| exchange, cosine, own | 95.7 | 95.7 | — | 94.8 | 103 | 26,800 | — |
| message, cosine, own | 97.8 | 97.2 | — | 97.2 | 190 | 26,911 | — |
| saved baseline | 97.8 | — | — | 97.2 | — | — | — |
| window, cosine, own | 97.8 | 97.3 | — | 97.2 | 190 | 26,909 | — |
| ICE 2K | 83.8 | — | — | 80.5 | 10 | 1,708 | — |
| exchange, cosine, 2K | 70.1 | 70.1 | — | 65.8 | 8 | 1,968 | — |
| message, cosine, 2K | 79.9 | 77.1 | — | 76.4 | 14 | 1,986 | — |
| window, cosine, 2K | 80.0 | 77.4 | — | 76.5 | 14 | 1,985 | — |

## synthetic, the user's words (2130)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 94.4 | — | — | 93.3 | 96 | 24,403 | — |
| exchange, cosine, own | 96.1 | 96.1 | — | 95.2 | 103 | 27,014 | — |
| message, cosine, own | 97.7 | 97.2 | — | 97.0 | 194 | 27,124 | — |
| saved baseline | 97.7 | — | — | 97.0 | — | — | — |
| window, cosine, own | 97.7 | 97.2 | — | 97.0 | 193 | 27,122 | — |
| ICE 2K | 83.2 | — | — | 79.7 | 10 | 1,701 | — |
| exchange, cosine, 2K | 71.2 | 71.2 | — | 66.6 | 8 | 1,971 | — |
| message, cosine, 2K | 81.0 | 79.3 | — | 77.3 | 14 | 1,986 | — |
| window, cosine, 2K | 81.0 | 79.6 | — | 77.2 | 14 | 1,985 | — |

## synthetic, the assistant's words (156)

| search | turns found | the messages themselves | quoted words there | whole evidence | pieces | tokens | ICE minus it, words |
|---|---|---|---|---|---|---|---|
| ICE | 98.7 | — | — | 98.7 | 61 | 22,100 | — |
| exchange, cosine, own | 90.4 | 90.4 | — | 90.4 | 40 | 23,882 | — |
| message, cosine, own | 98.7 | 97.4 | — | 98.7 | 76 | 24,002 | — |
| saved baseline | 98.7 | — | — | 98.7 | — | — | — |
| window, cosine, own | 99.4 | 98.7 | — | 99.4 | 90 | 24,000 | — |
| ICE 2K | 91.7 | — | — | 91.7 | 9 | 1,794 | — |
| exchange, cosine, 2K | 55.8 | 55.8 | — | 55.8 | 4 | 1,937 | — |
| message, cosine, 2K | 64.1 | 46.8 | — | 64.1 | 8 | 1,985 | — |
| window, cosine, 2K | 66.0 | 47.4 | — | 66.0 | 9 | 1,983 | — |

