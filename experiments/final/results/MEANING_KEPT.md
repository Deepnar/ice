# Meaning kept: the audit's words kept, with a paraphrase credited (Z4, exploratory, local NLI)

Verifier MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli@b3546ea6b0346eb6f8d5d68b13c7dc6d0376b3d7, threshold 0.95. Controls on 300 quotes: kept word for word entailed 41.0%; another question's quote entailed 11.0% (false credit).

## six people

| system | questions | words kept | meaning kept | meaning kept where words were not | right, meaning kept | right, not |
|---|---|---|---|---|---|---|
| ICE | 1236 | 70.6 | 73.3 | 9.1 | 73.9 | 28.9 |
| vector | 1236 | 46.3 | 48.0 | 3.2 | 80.6 | 21.2 |
| A-Mem | 1236 | 36.7 | 40.0 | 5.1 | — | — |
| Mem0 | 1236 | 0.8 | 5.3 | 4.6 | — | — |
| Graphiti | 1236 | 0.2 | 0.6 | 0.3 | — | — |

## the author's

| system | questions | words kept | meaning kept | meaning kept where words were not | right, meaning kept | right, not |
|---|---|---|---|---|---|---|
| ICE | 688 | 71.1 | 72.8 | 6.0 | 82.0 | 17.3 |
| vector | 688 | 49.0 | 50.3 | 2.6 | 84.1 | 16.5 |
| A-Mem | 688 | 35.2 | 37.1 | 2.9 | 83.9 | 15.7 |
| Mem0 | 688 | 0.4 | 3.9 | 3.5 | 74.1 | 15.6 |
| Graphiti | 688 | 0.0 | 0.7 | 0.7 | 50.0 | 8.8 |

## synthetic

| system | questions | words kept | meaning kept | meaning kept where words were not | right, meaning kept | right, not |
|---|---|---|---|---|---|---|
| ICE | 0 | — | — | — | — | — |
| vector | 0 | — | — | — | — | — |
| A-Mem | 0 | — | — | — | — | — |
| Mem0 | 0 | — | — | — | — | — |
| Graphiti | 0 | — | — | — | — | — |
