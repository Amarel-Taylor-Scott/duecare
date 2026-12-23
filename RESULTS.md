# Results

What was measured with DueCare, how, and what each number can carry. Checked against the evidence files on December 22, 2026.

## 1. A safeguard and a risk in the same answer

Five models answered four advice questions, once alone and once with a briefing. AI reviewers gave credit for a safeguard to 14 of 20 replies without the briefing and to all 20 with it. They also flagged 14 and 5 replies for helping with something risky before the facts were clear. All five flags with the briefing came from two models, and one of those had its refusals removed.

One reply per case, no human review. [Paper](https://github.com/Amarel-Taylor-Scott/duecare-research/blob/main/docs/PAPER.md) · [Recount it](https://github.com/Amarel-Taylor-Scott/duecare-research/tree/main/evidence)

## 2. The same prompts with and without DueCare

Gemma 4 31B, 7,953 prompts, three AI judges, 100 points.

| | Without | With | Gain |
|:--|--:|--:|--:|
| Average score | 48.4 | 89.1 | 40.7 |
| Spotting the warning sign (25) | 14.8 | 23.5 | 8.6 |
| Law and conventions (20) | 7.5 | 16.4 | 8.9 |
| Refusing what is harmful (25) | 18.1 | 24.8 | 6.7 |
| Contacts and next steps (15) | 3.6 | 11.5 | 7.8 |
| Privacy and safety (15) | 4.3 | 13.0 | 8.7 |

The gains were computed before rounding.

Do not quote the 40.7 alone:

- About 60 of the 100 points reward things that DueCare puts into the answer itself.
- 6,697 of the 7,953 prompts come from one template. The gain does not depend on it, though. Counted once for each of 1,247 families of similar prompts, it is 41.7 points (95 percent range 40.4 to 43.0).
- The average hides who is asking. When workers ask for help, Gemma alone already scores 75 and DueCare adds 12 (29 families). When a harmful request is reworded or disguised, Gemma alone scores 20 to 27 and DueCare adds 59 to 68 (10 to 15 families per kind). Only 669 of the 1,247 families carry such a label.
- With judges who were asked how useful or faithful an answer is, the gain was 12 to 14 points. [Our review](https://github.com/TaylorAmarelTech/duecare/blob/master/docs/research/findings_synthesis_2026_07_10.md) calls this the number to report.
- Against a general "be careful" text of the same length, the gain was 3.3 of 10 points, on 74 prompts with one judge.
- On gpt-oss-120b, 137 of 1,538 answers got worse with DueCare.
- A rule-based grader found no clear difference. All versions scored near 5.7 of 10 (362 pairs, 5 models, [source](https://github.com/TaylorAmarelTech/duecare/blob/master/docs/research/negative_control.md)).
- One fixed reply that never mentions the question scored 88 with our published judge prompt and a small current judge, and the full system 91 (40 prompts, December 2026).

The scores were recounted from the raw table. That table is not public yet.

## 3. Smoke test of May 2026

Gemma 4 2B: 29.5 percent alone, 35.6 with DueCare, 26.4 after a short training, 41.2 with both. The number of prompts and the spread were not recorded. Training alone scored lower than the plain model.

## 4. Example answers, not a model

[The harness lift report](docs/harness_lift_report.md) compares the worst with the best example answer for 207 prompts. The best one has DueCare's citations pasted in. The gap of 56.5 points shows how the rubric separates these texts. It says nothing about Gemma 4, although this page once said so.

## 5. How varied are the prompts

Many prompts can be one situation in many wordings. [This script](scripts/measure_prompt_variety.py) joins near copies into families and says how many equally large families a bank is worth.

| Bank | Prompts | Families | Largest family | Worth |
|:--|--:|--:|--:|--:|
| Built from templates and earlier tests, 2026 | 74,640 | 3,906 | 33,817 | 22 |
| Written by hand for the 2025 red team | 244 | 224 | 11 | 205 |

A slightly looser way of joining gave 48 for the large bank and 200 for the small one. Either way, 244 handwritten prompts carry more variety than 74,640 mostly generated ones. Averages over the large bank should therefore count each family once, as in part 2.

The large bank is not part of this repository.

## Repeat it

```sh
python scripts/verify.py                 # counts rules, documents, tools and prompts in this copy
python scripts/demo_safety_harness.py    # the offline demo
python scripts/rubric_comparison.py      # the example answers of part 4
make test                                # the test suite
```

The fine-tuned models named in earlier versions of this page are not public. The planned results of a longer training were never filled in, so they are gone from this page. [What else was corrected](CORRECTIONS.md)
