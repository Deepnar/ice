# Synthetic questions about a past month whose key had moved on

Written by `experiments/final/key_dates.py`; do not edit by hand.

34 asks of 2397 on the synthetic suite, 16 questions, all in S9. Main scores keep them.

| every ask: 2397 asks, 34 affected | as run | without them | ICE minus it, as run | without them |
|---|---|---|---|---|
| ICE | 90.1 | 90.7 |  |  |
| vector | 91.9 | 92.4 | -1.8 [-2.9, -0.7] p 0.0014 | -1.7 [-2.8, -0.6] p 0.0027 |
| long context | 86.0 | 86.4 | +4.1 [+2.5, +5.7] p 0.0001 | +4.3 [+2.7, +5.9] p 0.0001 |
| Mem0 | 76.1 | 76.5 | +12.8 [+10.1, +15.5] p 0.0001 | +12.9 [+10.3, +15.6] p 0.0001 |
| A-Mem | 80.9 | 81.3 | +8.1 [+5.9, +10.3] p 0.0001 | +8.3 [+6.1, +10.5] p 0.0001 |
| Graphiti | 63.9 | 64.2 | +25.0 [+21.7, +28.3] p 0.0001 | +25.3 [+22.1, +28.7] p 0.0001 |

| changed facts: 451 asks, 34 affected | as run | without them | ICE minus it, as run | without them |
|---|---|---|---|---|
| ICE | 89.8 | 93.2 |  |  |
| vector | 94.0 | 96.9 | -4.2 [-7.4, -1.4] p 0.0088 | -3.6 [-6.7, -0.9] p 0.0203 |
| long context | 93.7 | 96.9 | -3.8 [-7.0, -0.8] p 0.0235 | -3.4 [-6.3, -0.9] p 0.0223 |

| the registered run: 1044 asks, 11 affected | as run | without them | ICE minus it, as run | without them |
|---|---|---|---|---|
| ICE | 88.9 | 89.5 |  |  |
| vector, no dates | 87.6 | 88.1 | +1.4 [-0.3, +3.1] p 0.1459 | +1.5 [-0.3, +3.1] p 0.1108 |
| long context, no dates | 85.2 | 85.6 | +3.9 [+2.0, +5.8] p 0.0001 | +4.0 [+2.0, +6.0] p 0.0001 |

| ask | valid in the month asked about | the key requires |
|---|---|---|
| S9|S9:F169@1000#100 | monthly tooling budget is 180 GBP | monthly tooling budget is 210 GBP |
| S9|S9:F169@775#4 | monthly tooling budget is 180 GBP | monthly tooling budget is 210 GBP |
| S9|S9:F170@1000#100 | the freight test environment runs on 4 nodes | the freight test environment runs on 3 nodes |
| S9|S9:F171@1000#100 | my 5k goal is 28:00 | my 5k goal is 25:10 |
| S9|S9:F171@525#2 | my 5k goal is 28:00 | my 5k goal is 26:30 |
| S9|S9:F171@750#75 | my 5k goal is 28:00 | my 5k goal is 26:30 |
| S9|S9:F172@1000#100 | the mug price is 22 GBP | the mug price is 26 GBP |
| S9|S9:F172@750#75 | the mug price is 22 GBP | the mug price is 24 GBP |
| S9|S9:F173@1000#100 | the shop revenue target is 3,000 GBP a month | the shop revenue target is 4,500 GBP a month |
| S9|S9:F173@675#2 | the shop revenue target is 3,000 GBP a month | the shop revenue target is 4,500 GBP a month |
| S9|S9:F173@750#75 | the shop revenue target is 3,000 GBP a month | the shop revenue target is 4,500 GBP a month |
| S9|S9:F174@1000#100 | physio is three sessions a week | physio is two sessions a week |
| S9|S9:F174@750#75 | physio is three sessions a week | physio is two sessions a week |
| S9|S9:F175@1000#100 | the ETA p95 latency target is 400 ms | the ETA p95 latency target is 350 ms |
| S9|S9:F177@1000#100 | studio rent is 950 GBP a month | studio rent is 1,050 GBP a month |
| S9|S9:F177@750#2 | studio rent is 950 GBP a month | studio rent is 1,050 GBP a month |
| S9|S9:F178@1000#100 | my sleep target is 7 hours | my sleep target is 7.5 hours |
| S9|S9:F178@725#3 | my sleep target is 7 hours | my sleep target is 7.5 hours |
| S9|S9:F178@750#75 | my sleep target is 7 hours | my sleep target is 7.5 hours |
| S9|S9:F179@1000#100 | the ETA team has 5 engineers | the ETA team has 4 engineers |
| S9|S9:F180@1000#100 | the photo walk attendance target is 6 people | the photo walk attendance target is 9 people |
| S9|S9:F180@925#3 | the photo walk attendance target is 6 people | the photo walk attendance target is 9 people |
| S9|S9:F182@1000#100 | my coffee limit is 3 cups a day | my coffee limit is 2 cups a day |
| S9|S9:F182@600#3 | my coffee limit is 3 cups a day | my coffee limit is 2 cups a day |
| S9|S9:F182@750#75 | my coffee limit is 3 cups a day | my coffee limit is 2 cups a day |
| S9|S9:F185@1000#100 | the invoice late-fee threshold is 30 days | the invoice late-fee threshold is 45 days |
| S9|S9:F187@1000#100 | the Postgres storage quota is 200 GB | the Postgres storage quota is 350 GB |
| S9|S9:F187@675#2 | the Postgres storage quota is 200 GB | the Postgres storage quota is 350 GB |
| S9|S9:F187@750#75 | the Postgres storage quota is 200 GB | the Postgres storage quota is 350 GB |
| S9|S9:F187@825#3 | the Postgres storage quota is 200 GB | the Postgres storage quota is 350 GB |
| S9|S9:F188@1000#100 | I buy clay in 12.5 kg bags | I buy clay in 25 kg bags |
| S9|S9:F188@950#3 | I buy clay in 12.5 kg bags | I buy clay in 25 kg bags |
| S9|S9:F189@1000#100 | the Harrogate stand costs 320 GBP | the Harrogate stand costs 380 GBP |
| S9|S9:F189@825#3 | the Harrogate stand costs 320 GBP | the Harrogate stand costs 380 GBP |
