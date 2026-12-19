### v1, frozen (prereg.json): functional share

| arm | rover full | rover table | fighter full | fighter table | dog full | dog table | all |
|---|---|---|---|---|---|---|---|
| derived | 0/1 | 0/1 | 0/1 | 0/1 | 1/1 | 1/1 | 2/6 (33%) |
| Gemini (pictures), plain | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/18 (0%) |
| Gemini (pictures), informed | 0/3 | 0/3 | 0/3 | 0/3 | 1/3 | 2/3 | 3/18 (17%) |
| GPT (text), plain | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/18 (0%) |
| GPT (text), informed | 0/3 | 0/3 | 0/3 | 0/3 | 2/3 | 3/3 | 5/18 (28%) |
| Opus (pictures), plain | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/6 (0%) |
| Opus (pictures), informed | 0/1 | 0/1 | 0/1 | 0/1 | 1/1 | 1/1 | 2/6 (33%) |
| all predictions | 0/14 | 0/14 | 0/14 | 0/14 | 4/14 | 6/14 | 10/84 (12%) |

### v2 primary (prereg_v2.json + A2): derived against condition W (pictures or text, no measurements)

| arm | rover full | rover table | fighter full | fighter table | dog full | dog table | all |
|---|---|---|---|---|---|---|---|
| derived (v2 rule) | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 6/6 (100%) |
| Gemini (pictures), withheld | 1/3 | 2/3 | 0/3 | 0/3 | 0/3 | 0/3 | 3/18 (17%) |
| GPT (text), withheld | 0/3 | 0/3 | 0/3 | 2/3 | 0/3 | 0/3 | 2/18 (11%) |
| Opus (pictures), withheld | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/6 (0%) |
| all withheld | 1/7 | 2/7 | 0/7 | 2/7 | 0/7 | 0/7 | 5/42 (12%) |

### v2 tests on the v1 answers (exploratory: tests written after these scores were seen)

| arm | rover full | rover table | fighter full | fighter table | dog full | dog table | all |
|---|---|---|---|---|---|---|---|
| Gemini (pictures), plain | 1/3 | 3/3 | 3/3 | 1/3 | 0/3 | 0/3 | 8/18 (44%) |
| GPT (text), plain | 1/3 | 3/3 | 2/3 | 2/3 | 0/3 | 0/3 | 8/18 (44%) |
| Opus (pictures), plain | 0/1 | 1/1 | 0/1 | 1/1 | 0/1 | 0/1 | 2/6 (33%) |
| all plain | 2/7 | 7/7 | 5/7 | 4/7 | 0/7 | 0/7 | 18/42 (43%) |
| Gemini (pictures), informed | 3/3 | 3/3 | 3/3 | 3/3 | 1/3 | 2/3 | 15/18 (83%) |
| GPT (text), informed | 3/3 | 3/3 | 3/3 | 3/3 | 2/3 | 3/3 | 17/18 (94%) |
| Opus (pictures), informed | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 6/6 (100%) |
| all informed | 7/7 | 7/7 | 7/7 | 7/7 | 4/7 | 6/7 | 38/42 (90%) |

As-written F2 rise rule (before A2): 0 of 44 fighter runs pass it (none).
Sensitivity, R0 and F0 limits raised by 25%: 6/42 withheld answers functional.
