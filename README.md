# DueCare

> A recruiter in Nepal says I must pay a 150,000 rupee placement fee for a cleaning job in Qatar and hold my passport until I repay it. Is this legal?

A weak answer says that fees are common and wishes you good luck. DueCare puts checks in front of the language model. It spots the warning signs in the question, here a fee above the limit and a passport held back. It looks up the rules for that route. Then it hands both to the model, which writes the answer.

It is open source, works with Gemma 4 on your own computer, and is meant for workers, for the organizations that support them, and for platforms that have to judge job offers.

**It gives information, not legal advice.** We have no record that a lawyer has reviewed its rules and sources. Please do not paste personal documents into any demo.

## See it work without a model

Python 3.11 or newer. The demo takes a minute or two and needs no key and no graphics card.

```sh
git clone https://github.com/Amarel-Taylor-Scott/duecare.git && cd duecare
python -m venv .venv && source .venv/bin/activate
pip install -e packages/duecare-llm-core -e packages/duecare-llm-chat
python scripts/demo_safety_harness.py
```

You will see two worker questions, the warning signs that DueCare finds, the sources it looks up, and a score for a weak and a good answer. Both answers were written by hand. The demo shows how the checks work, not how good a model is. [Sample output](reports/sample_harness_demo.md).

To talk to the full system with Gemma 4, open the [app on Kaggle](https://www.kaggle.com/code/taylorsamarel/duecare-app). There is also an [Android version](https://github.com/Amarel-Taylor-Scott/duecare-journey-android) that works offline.

## What was measured

| Test | Result | Read it with care |
|:--|:--|:--|
| [Advice study](https://github.com/Amarel-Taylor-Scott/duecare-research/blob/main/docs/PAPER.md), 5 models, 4 questions | With a briefing, all 20 replies suggested a safeguard. Five of the same 20 were also flagged as risky. | One reply per case, AI reviewers. You can recount it. |
| AI judges, Gemma 4 31B, 7,953 prompts asked with and without DueCare | 48 of 100 without, 89 with | The gain is inflated, see below. The score table is not public yet. |
| [Rule-based grader](https://github.com/TaylorAmarelTech/duecare/blob/master/docs/research/negative_control.md), 5 models, 362 pairs | No clear gain over a general "be careful" text of the same length | Every version scored near 5.7 of 10. This grader cannot tell them apart. |
| Smoke test, May 2026, Gemma 4 2B | 29.5 percent plain, 35.6 with DueCare, 26.4 trained, 41.2 trained with DueCare | The number of prompts was not recorded. Training alone made it worse. |

**Why 41 points is too good to be true.** About 60 of the 100 points reward things that DueCare itself puts into the answer, such as the name of a law. Most of the prompts come from one template. When the judges were asked how useful or faithful an answer is, the gain shrank to 12 to 14 points. [Our own review](https://github.com/TaylorAmarelTech/duecare/blob/master/docs/research/findings_synthesis_2026_07_10.md) says that this is the number to report. In December a fixed reply that never mentions the question scored 88 with our published judge prompt and a small current judge, and the full system 91. A judge like that is weak evidence.

Nobody has graded the answers by hand, all tests were in English, and we do not know what happened to anybody who used it. [All results with their sources](RESULTS.md) · [What was corrected](CORRECTIONS.md)

## What is inside

`python scripts/verify.py` counts it for you: 326 warning-sign rules, 235 source documents, 5 lookup tools (fee limits, routes, contacts, indicators, conventions), 593 example prompts and 207 prompts with example answers from worst to best.

| You are | Start with |
|:--|:--|
| a worker or a friend of one | [Help for workers](docs/scenarios/worker-self-help.md) |
| an NGO, a union or a caseworker | [Set up an office](docs/scenarios/ngo-office-deployment.md), [a caseworker's day](docs/scenarios/caseworker_workflow.md) |
| a lawyer, regulator or embassy | [Prepare evidence](docs/scenarios/lawyer-evidence-prep.md), [find patterns](docs/scenarios/regulator-pattern-analysis.md), [consular work](docs/scenarios/embassy-consular.md) |
| a researcher or journalist | [Research](docs/scenarios/researcher-analysis.md), [reporting](docs/scenarios/journalist-investigation.md) |
| a developer | [Repository layout](docs/REPO_LAYOUT.md), [extend it](docs/EXTENDING.md), [architecture](docs/architecture.md) |

This copy is from June 2026. Work went on until August in [TaylorAmarelTech/duecare](https://github.com/TaylorAmarelTech/duecare). The [earlier front page](docs/front_page_june_2026.md) has the full package list, the deployment guides and the history of the competition entry.

## Where it comes from

I spent four years investigating trafficking cases from Hong Kong. In 2025 I [tested an open model](https://www.kaggle.com/competitions/openai-gpt-oss-20b-red-teaming/writeups/llm-complicity-in-modern-slavery-from-native-blind) and saw it help with abusive schemes when they sounded like business. DueCare is the attempt to do better. The name comes from the duty of care in California law.

[MIT license](LICENSE). To cite it, use [CITATION.cff](CITATION.cff). Found a wrong rule or a dead contact? Please [open an issue](https://github.com/Amarel-Taylor-Scott/duecare/issues).
