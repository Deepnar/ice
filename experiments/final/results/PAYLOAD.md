# What ICE's prompts are made of

Written by `experiments/final/payload.py`; do not edit by hand. The shipped configuration, every answered question. Means over questions.

## six people

1390 questions, 30,938 tokens a prompt; memory fetched on 98.7%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 0.9 |
| slots | 68.8 | 0.2 |
| recent_turns | 2,165.7 | 7.0 |
| evidence | 28,410.5 | 91.8 |
| user_message | 23.4 | 0.1 |

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 8.3 | 10,147.9 | 35.8 | 32.8 | 19.1 | 16.2 |
| bm25+vector | 8.37 | 9,556.1 | 33.7 | 30.9 | 37.9 | 35.9 |
| cold | 0.01 | 6.8 | 0.0 | 0.0 | 0.1 | 0.1 |
| facts | 27.08 | 1,491.3 | 5.3 | 4.8 | 28.8 | 6.6 |
| vector | 17.01 | 7,173.2 | 25.3 | 23.2 | 26.1 | 8.2 |

## private

752 questions, 28,728 tokens a prompt; memory fetched on 99.9%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 0.9 |
| slots | 54.1 | 0.2 |
| recent_turns | 4,300.3 | 15.0 |
| evidence | 24,077.4 | 83.8 |
| user_message | 26.1 | 0.1 |

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 5.4 | 6,139.4 | 25.5 | 21.4 | 16.7 | 9.6 |
| bm25+vector | 8.45 | 9,790.3 | 40.7 | 34.1 | 31.7 | 31.0 |
| facts | 20.87 | 1,164.4 | 4.8 | 4.0 | 34.7 | 3.0 |
| vector | 14.95 | 6,949.2 | 28.9 | 24.2 | 39.4 | 13.9 |

## synthetic

2397 questions, 28,709 tokens a prompt; memory fetched on 97.9%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 0.9 |
| slots | 75.5 | 0.3 |
| recent_turns | 4,190.3 | 14.6 |
| evidence | 24,153.2 | 84.1 |
| user_message | 19.8 | 0.1 |

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 21.47 | 7,534.3 | 31.2 | 26.2 | 15.7 | 15.6 |
| bm25+vector | 24.66 | 8,578.6 | 35.6 | 29.9 | 66.1 | 65.0 |
| cold | 0.53 | 77.6 | 0.3 | 0.3 | 1.3 | 1.3 |
| facts | 17.62 | 988.4 | 4.1 | 3.4 | 8.4 | 3.2 |
| vector | 25.08 | 6,938.8 | 28.8 | 24.2 | 8.4 | 4.4 |

## all 19 histories

4539 questions, 29,395 tokens a prompt; memory fetched on 98.5%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 0.9 |
| slots | 69.9 | 0.2 |
| recent_turns | 3,588.5 | 12.2 |
| evidence | 25,444.4 | 86.6 |
| user_message | 21.9 | 0.1 |

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 14.78 | 8,103.6 | 31.9 | 27.6 | 16.9 | 14.8 |
| bm25+vector | 16.98 | 9,078.7 | 35.7 | 30.9 | 52.2 | 50.9 |
| cold | 0.29 | 43.1 | 0.2 | 0.1 | 0.8 | 0.8 |
| facts | 21.06 | 1,171.6 | 4.6 | 4.0 | 18.7 | 4.2 |
| vector | 20.93 | 7,012.3 | 27.6 | 23.9 | 18.7 | 7.1 |

## LoCoMo

1540 questions, 18,477 tokens a prompt; memory fetched on 98.4%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 1.5 |
| slots | 42.2 | 0.2 |
| recent_turns | 1,172.5 | 6.3 |
| evidence | 16,975.8 | 91.9 |
| user_message | 16.2 | 0.1 |

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 46.38 | 5,794.7 | 34.2 | 31.4 | 9.5 | 9.5 |
| bm25+vector | 47.88 | 5,893.8 | 34.8 | 31.9 | 76.7 | 76.6 |
| facts | 13.45 | 656.7 | 3.9 | 3.5 | 0.9 | 0.8 |
| fallback | 0.08 | 8.2 | 0.1 | 0.0 | 0.1 | 0.1 |
| vector | 44.92 | 4,589.8 | 27.1 | 24.8 | 5.8 | 5.8 |

## BEAM 100K

400 questions, 24,275 tokens a prompt; memory fetched on 99.5%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 1.1 |
| slots | 53.9 | 0.2 |
| recent_turns | 4,288.6 | 17.7 |
| evidence | 19,638.0 | 80.9 |
| user_message | 24.8 | 0.1 |

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 1.91 | 1,753.9 | 8.9 | 7.2 | — | — |
| bm25+vector | 14.72 | 13,915.2 | 71.0 | 57.3 | — | — |
| facts | 25.89 | 1,334.6 | 6.8 | 5.5 | — | — |
| vector | 13.22 | 2,599.5 | 13.3 | 10.7 | — | — |

## BEAM 500K

100 questions, 34,280 tokens a prompt; memory fetched on 100.0%.

| block | tokens | % of the prompt |
|---|---|---|
| system_prompt | 270.0 | 0.8 |
| slots | 60.6 | 0.2 |
| recent_turns | 2,196.3 | 6.4 |
| evidence | 31,727.2 | 92.5 |
| user_message | 25.7 | 0.1 |

| leg | pieces | tokens | % of the memory | % of the prompt | % of the cited turns it reaches | % only it reaches |
|---|---|---|---|---|---|---|
| bm25 | 8.25 | 8,173.5 | 25.8 | 23.8 | — | — |
| bm25+vector | 15.1 | 14,470.9 | 45.7 | 42.2 | — | — |
| facts | 25.34 | 1,326.5 | 4.2 | 3.9 | — | — |
| vector | 21.87 | 7,720.0 | 24.4 | 22.5 | — | — |

