# The author's histories read again with retrained classifier heads (classifier_reread.py)

Evidence only; FINAL's saved stores; ICE as tested. *without*: head retrained without the test conversations; *same*: the same recipe on every row (retraining noise). Differences: retrained minus shipped, points, paired per question, 95% interval over question families.

| head | asks read (probability moved) | fetch decision changed (on to off / off to on) | selection identical | evidence changed | found | in ten | in first 2K |
|---|---|---|---|---|---|---|---|
| without | 408 (408) | 4 (2 / 2) | 247 | 1 of 322 | -0.3 [-1.0, +0.0] | -0.3 [-1.0, +0.0] | +0.0 [+0.0, +0.0] |
| same | 408 (408) | 0 (0 / 0) | 350 | 0 of 322 | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
