# Research Starter Skills

**Turn a broad topic into a question you can take to your next lab meeting.**

[![Validation](https://github.com/YCC-Lover/research-starter-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/YCC-Lover/research-starter-skills/actions/workflows/validate.yml) [![Latest release](https://img.shields.io/github/v/release/YCC-Lover/research-starter-skills?label=release&color=087F8C)](https://github.com/YCC-Lover/research-starter-skills/releases/latest)

New to research and working with little day-to-day guidance? Bring Codex a note, a figure, a rough paragraph, or just the direction your supervisor suggested. Read the [original tutorials](docs/LEARNING_PATH.md) alongside your own work. You can start before you have a literature collection or a full study plan.

**[Install](#quick-start) · [Try a worked example](examples/worked/checks.md) · [See the files](#deliverables) · [Guides](docs/README.md) · [Credits](#credits) · [中文](README.md)**

**Research map** · [简体中文](docs/atlas/zh.md) · [English](docs/atlas/en.md) · [日本語](docs/atlas/ja.md) · [한국어](docs/atlas/ko.md) · [Español](docs/atlas/es.md) · [Français](docs/atlas/fr.md)

[![A pop-up book connects study design, literature, data and figures, writing, peer review and presentations. Open the English map for prompts.](docs/images/atlas-en.png)](docs/atlas/en.md)

[Explore the prompts](docs/atlas/en.md) · [Download the multilingual map (main branch)](https://github.com/YCC-Lover/research-starter-skills/archive/refs/heads/main.zip). Unzip and open `docs/atlas/index.html` to pick a scene, switch languages and copy a prompt. No installation needed.

> **A first request**<br>
> Use $research-starter-paper. I want to study how first-year graduate students adjust to a new research group. I have no formal interview data. Help me frame one question for my supervisor.
>
> **One possible result**<br>
> When students have a question at a group meeting, how do they decide whether to ask it on the spot?<br>
> [Original synthetic exercise and recorded responses in Chinese](evals/integration-v22/REPORT.md)

## Start With the Problem

| Where you're stuck | Bring one thing | A useful first result |
| --- | --- | --- |
| No clear topic | A supervisor's comment | [A question card](docs/BEGINNER.md) and a feasible next check |
| Papers disagree | Two abstracts or a figure | [A comparison with source locations](skills/rsk-literature/references/verification.md), not a vote by paper count |
| Five readings, but how many samples? | A table and repeat labels | [A paired plot and caption](examples/worked/checks.md) using independent units |
| The paragraph no longer sounds like me | Your draft, optionally a style sample | [A natural revision](skills/rsk-paper-writing/references/prose-editing.md) that keeps uncertainty and citations intact |
| A revision is due | Reviewer comments and what changed | [Point-by-point replies](skills/rsk-rebuttal/references/decision-review.md) checked against the drafts |
| A talk or conference is coming up | Notes, a time limit or an existing deck | [Editable slides](examples/research-presentation/README.md), notes and one question at a time |

**New in v2.2.0:** check allocation and data leakage, match citations to a local library, compare paired or independent groups, inspect selected native Office objects, locate revision claims, and check access statements. Trace changes from a registered source to dependent figures and sections. [Changelog](CHANGELOG.md) · [Method references](docs/METHODS.md)

<a name="quick-start"></a>

## Start in Three Steps

**1. Download.** Get `research-starter-skills-v<version>.zip` under Assets on the [latest release](https://github.com/YCC-Lover/research-starter-skills/releases/latest). Extract it and open the directory containing `catalog.json`. Use Python 3.10 or newer.

**2. Try it, then install.** The first command uses only Python's standard library and public examples. No model, credentials, private manuscript, or network required. The second installs the seven sibling skills in `$CODEX_HOME/skills`, defaulting to `~/.codex/skills`.

~~~text
python scripts/try_examples.py --lang en
python scripts/install_skills.py
~~~

**3. Open a new Codex chat** in your research project:

~~~text
Use $research-starter-paper. I'm new to this group.
My supervisor suggested [topic]. I have a meeting next week.
Help me prepare one question card. Reply in English.
~~~

Ask to save progress in the project directory to resume later. For advice only, say “Review only. Do not edit files.” Detailed guides and most recorded prompts are in Chinese.

<details>
<summary>Already installed? Check local changes before updating</summary>

In the newly downloaded directory, run:

~~~text
python scripts/install_skills.py --check
python scripts/install_skills.py --doctor
~~~

Review `local_changes_since_install` and preserve custom work first. Replace the placeholder with a backup directory outside the repository and installation.

~~~text
python scripts/install_skills.py --update --backup-dir <backup-directory>
python scripts/install_skills.py --check
~~~

The installer keeps extra files. See [setup and verification](docs/INSTALLATION.md) for Git, optional dependencies and troubleshooting.

</details>

[19 example prompts](examples/README.md) · [Seven teaching tasks](examples/worked/README.md) · [Learning path](docs/LEARNING_PATH.md)

<a name="deliverables"></a>

## Inspect the Deliverables

### Nine Readings, Four Pairs

A second instrument reading does not create another independent unit. Average technical repeats first, then match by ID. In this synthetic example the mean change was **+1 percentage point**. Under the paired t model the 95% interval spans zero. The direction remains uncertain. Short bars show group means.

[![Four synthetic pairs, three increases and one decrease; means of 25.5% and 26.5%](docs/images/paired-units.png)](examples/worked/checks.md)

[Source CSV](examples/worked/paired.csv) · [Reproduce the plot and calculations](examples/worked/checks.md) · [More examples](examples/SHOWCASE.md)

### From Notes to Editable Slides

This is an actual PowerPoint render from the four-slide v2.1.0 synthetic teaching deck. Download the PPTX to inspect native chart data, tables, formulas and speaker notes.

[![Actual PowerPoint render of a synthetic research slide with editable chart and table; not a real experiment](docs/images/presentation-native.png)](https://github.com/YCC-Lover/research-starter-skills/releases/download/v2.1.0/research-presentation-demo-v2.1.0.pptx)

**[Download the editable example](https://github.com/YCC-Lover/research-starter-skills/releases/download/v2.1.0/research-presentation-demo-v2.1.0.pptx) · [Inputs and exercise](examples/research-presentation/README.md) · [Actual checks](evals/presentations-v21/REPORT.md)**

The file contains a native Chart, Table, embedded workbook, OMML formula and four note pages. A separate cover-only edit preserved 15 untouched slide/master/layout/note parts byte-for-byte. The inputs are synthetic teaching materials, not real research findings. [Preview provenance](docs/images/presentation-native.source.md)

## One Router, Six Modules

![Research Starter Skills concept map: one router, six task-selected modules and evidence boundaries](docs/images/workflow-product.png)

The original diagram shows how the modules connect. Both illustrations use GPT Image; the charts are conceptual. [Map design and prompt](docs/images/research-atlas.prompt.md) · [Original notes](docs/images/workflow-product.prompt.md) · [More examples](examples/SHOWCASE.md)

Start with [`$research-starter-paper`](skills/research-starter-paper/SKILL.md) or choose a specific entry:

- [`$rsk-research-design`](skills/rsk-research-design/SKILL.md) Research questions, proposals, controls and competing explanations.
- [`$rsk-literature`](skills/rsk-literature/SKILL.md) Search, close reading, synthesis, DOI updates, BibTeX and RIS.
- [`$rsk-experiments-figures`](skills/rsk-experiments-figures/SKILL.md) Statistical comparisons, TG/DTG, characterization and figures.
- [`$rsk-paper-writing`](skills/rsk-paper-writing/SKILL.md) Manuscripts, theses, editing in your voice and submission checks.
- [`$rsk-rebuttal`](skills/rsk-rebuttal/SKILL.md) Mock reviews, response letters, draft comparisons and re-review.
- [`$rsk-research-workflow`](skills/rsk-research-workflow/SKILL.md) Research logs, access statements, editable decks and rehearsals.

## Advanced Work and Limits

The seven entries connect **35 advanced modes**. Plain writing tasks need no plotting or presentation dependencies. Statistical inference, library parsing, Office tools and external lookups depend on [available software and permissions](docs/INSTALLATION.md).

<details>
<summary>Capabilities and execution conditions</summary>

| Task | Available workflow |
| --- | --- |
| Develop a research question | Socratic guidance, deep research, WHY/HOW/WHAT and fact checks |
| Conduct a systematic review | Protocols, deduplication, pilot screening, independent contexts and conflict resolution |
| Organize a manuscript | Planning, outline, sections, abstract, literature review and citation verification |
| Review and revise | Multi-perspective review, methodology checks, coaching, author decisions and re-review |
| Connect research stages | Material passports, checkpoints, evidence records, AI-use disclosure and submission checks |

Independent screening and review require actual independent contexts. Network access, conversions and external services depend on the environment. Presentation routes include generation, source-preserving editing, templates, beautification and image reconstruction. Outline and rehearsal requests do not start deck production.

[Research modes](skills/research-starter-paper/references/advanced-research.md) · [Research helpers](skills/research-starter-paper/references/runtime-helpers.md) · [Presentations](skills/rsk-research-workflow/references/presentations.md) · [Presentation dependencies and limits](skills/rsk-research-workflow/references/presentation-tools.md)

</details>

**What was checked?** The [synthetic regression](evals/integration-v22/REPORT.md) records an initial failure, a focused retest, file outputs and a repeated question. The [engineering audit](docs/PROJECT_AUDIT.md) separates integrity, execution and rendering. These are not guarantees of time saved, scientific validity, detector outcomes or acceptance.

**What can you share?** Use only authorized materials. Confirm the scope of online queries and follow applicable rules for unpublished work, interviews and peer review. [Resuming a project](docs/BEGINNER.md) uses files in the authorized directory, not hidden memory or background monitoring.

<a name="credits"></a>

## Sources and Thanks

The methods originate in all 19 tutorials of [LAMDA-NeSy/Research-Starter-Kit](https://github.com/LAMDA-NeSy/Research-Starter-Kit). Thanks to Guo Lanzhe, Chen Yuyang, Ge Lingyue, Zhang Yikai and the other contributors. YCC-Lover independently distills, adapts, extends and maintains this repository.

The new checks draw on [nature-skills design ideas and methodological sources](docs/METHODS.md). Advanced research resources are subject to CC BY-NC 4.0, including a noncommercial restriction. Editing and presentation materials retain their own terms. No new unified license has been added to the whole repository. [Tutorial sources](skills/research-starter-paper/references/sources.md) · [Attribution and usage scope](NOTICE.md) · [Citation](CITATION.cff) · [Changelog](CHANGELOG.md)

## Use It and Help Improve It

Different Codex accounts can use the same installed files in one local user profile. Reinstall on another machine. Clone or fork the public repository; write access is controlled separately by GitHub permissions.

Star to find it again, share a sanitized scenario in [Issues](https://github.com/YCC-Lover/research-starter-skills/issues), or contribute a reproducible example through a Pull Request. [Contributing](CONTRIBUTING.md)
