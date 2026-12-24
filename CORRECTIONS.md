# Corrections

## 22 December 2026

I had every public number checked against the evidence files, with a coding agent doing the recount. These statements were wrong or lacked their limits.

| Where | It said | True is |
|:--|:--|:--|
| RESULTS.md, harness lift report | Gemma 4 on 207 hand-graded prompts, 56.5 points better with DueCare | No Gemma 4 reply was graded. The report compares the worst example answer, written by hand, with the best one plus pasted citations. It shows how the rubric separates texts, not how a model performs. |
| Harness lift report | 56.5 points is the lower bound | It is not. A later run of the same check gave 51.4. |
| README | "Gemma 4 never produced harmful content" | A word list found no harmful phrase in 50 replies of one small model. |
| README | Headline of the smoke test | The number of prompts and the spread were not recorded. The trained model alone scored lower than the plain one. |
| README | 0.59 with sources, 23 percent over plain | The plain run of that test scored about 0.48. It cannot be compared with the 0.610 in the same table. |
| README | Try it in 30 seconds | The offline demo needs one to two minutes of computing. |
| RESULTS.md | `git checkout v0.1.0` | This repository has no such tag. The trained model named there is not public. |

Counts of rules and documents differ between pages, because the collection kept growing. `python scripts/verify.py` prints the counts of the copy you have.

## December 24, 2026: six lines in the guides

Found by reading every guide in full.

| Guide | What it said | Now |
|:--|:--|:--|
| Caseworker | A Hong Kong loan is illegal above 60 percent a year | 48 percent since December 30, 2022 ([rule HK-01](https://github.com/Amarel-Taylor-Scott/migrant-worker-rules)) |
| Regulator | "Most clinics report 60% reduction" in handling time | There is no such report. Nobody has measured it |
| Journalist | "Some regulators have evaluated it" | We know of no evaluation |
| Office | "Patterns that have worked at peer NGOs" | Suggestions. No office has reported back |
| Recruiter, lawyer | Two different fee caps for Indonesia to Hong Kong, and a worker-paid fee called fine | Indonesian law does not allow charging the worker placement costs (Law 18 of 2017, article 30). Both numbers are gone |
