# prose-writing

An [Agent Skill](https://agentskills.io/specification) for writing, revising, and reviewing argued prose that people read for its ideas: essays, articles, blog posts, newsletters, op-eds, and the posts that share them. It keeps the author's voice, checks every claim the argument rests on, and grades a draft against a weighted rubric when asked. The skill is instructions only, with no scripts, hooks, or dependencies.

## What it does

- Works in three modes, chosen from the request: draft from notes, revise a draft, or review one, with or without a grade.
- Starts from the reader, what they should understand or do after reading, and the thesis in one sentence.
- Learns the author's voice and house rules from their own text, and lets those rules override its guidance.
- When revising, keeps the author's paragraphs and wording and fixes correctness and the narrative, instead of rewriting in a new voice.
- Holds claims to their sources: each link supports the exact sentence it sits on, estimates stay estimates, and causes appear only when a source states them.
- Writes simply: ordinary words, short paragraphs, glossed foreign phrases, and back-references with clear antecedents.
- Grades on five weighted criteria, adjusted to the audience, and lists fixes by impact with exact replacements in the author's voice.
- When asked for a line the author must own, such as a title, subtitle, hook, or ending, offers two or three options with a recommendation.

## What it doesn't do

- It doesn't write engineering documents such as READMEs, runbooks, ADRs, or PR descriptions; use [`technical-writing`](technical-writing.md).
- It doesn't write text that agents read, such as skills, prompts, or `AGENTS.md`.
- It doesn't impose a voice. Where the author's style and this skill disagree, the author wins.
- It doesn't research a topic from scratch. It checks and strengthens the sources a piece already uses, and names gaps.

## Install

Install the skill for Claude Code with the [skills CLI](https://github.com/vercel-labs/skills):

```sh
npx skills add afreire-laptop/agent-skills --skill prose-writing -g -a claude-code
```

Start a new session after installing. The [README](../README.md#install) covers project installs, updates, and pinning a release.

## Use

The agent loads the skill when a task matches its description, such as "revise my blog post but keep my voice" or "grade this essay for an engineering audience". To invoke it explicitly in Claude Code, run `/prose-writing`; the [README](../README.md#use) has the commands for Codex and Pi.

## Evaluation

No release has been evaluated yet. A one-trial smoke run for Claude Code passed every [release gate](../evals/README.md#release-gates): judges preferred the skill over the short rule in 8 of 14 groups and the rule in 3, net on 5 of 7 cases; the skill passed 93% of checks against the rule's 89%, and the judges passed its fidelity in 86% of groups against 71%. With one trial and seven cases, the 95% interval on the preference runs from −0.21 to +0.86, so a release run with three trials is still needed.

The suite, in [`evals/suites/prose-writing/`](../evals/suites/prose-writing/), has seven cases: revising in the author's voice, matching claims to their sources, grading for engineers, plain language for readers who aren't native English speakers, subtitle options, a LinkedIn post that shares an article, and an essay drafted from notes. Code checks em dashes, spelled-out numbers, kept headings, numbers, and links, paragraph length, and `[verify]` markers on unsourced claims. The trigger suite, [`triggers.json`](../evals/suites/prose-writing/triggers.json), has 10 should-trigger queries and 10 near misses, most of them `technical-writing` tasks; its smoke run gave a recall of 100% and no false positives. With this skill installed, `technical-writing`'s own trigger suite still passes.

Run any command with `--skill prose-writing`, for example `uv run evals/run.py lint --skill prose-writing`.

The skill costs about 74 tokens for its description and about 1,800 more when it activates.

## Limitations

- It can only check sources it can open. Paywalled or blocked pages are named in the note, not verified.
- The grading rubric's default weights are tuned for an engineering audience. Other audiences get adjusted weights, which the review states.
- Its guidance is tuned for English. It follows the language of the request, but its examples of formulaic prose are English.

## Design decisions

- It replaces a voice-imitation approach. An earlier essayist skill asked for a set voice, short paragraphs, and no headings by default. This skill preserves the voice instead, and keeps the author's structure where it works.
- The fact rules have an order: sources first, then their strength, then causality, then writing only what is supported, then the author's ownership of the piece.
- New wording must pass two tests: would the author say it, and does the source already establish it? For lines the author must own, such as titles and endings, the skill offers options only when asked, and otherwise keeps the author's line.
- Grading is weighted by audience. For engineers, evidence and depth carry half the weight, because that reader checks claims and wants something they can apply.
- Re-reviews check only what changed and what it touched, and accept the author's decisions on taste, so a review converges instead of reopening settled points.
- Formulaic prose is handled by pattern, as in `technical-writing`, and devices the author doesn't use elsewhere, such as rhetorical questions, count as breaks in voice.

## Sources

The rules restate these sources; nothing is copied.

- Paul Graham, [Write Simply](https://www.paulgraham.com/simply.html) (2021): ordinary words and simple sentences, fancy words only on purpose, cutting as the main part of editing, and readers who are not native English speakers.
- Gergely Orosz, [Becoming a better writer](https://newsletter.pragmaticengineer.com/p/becoming-a-better-writer) (2022): rereading as the recipient, one thought per paragraph, sparing bold, visuals, valuing the reader's time, and asking for specific feedback.

## Versioning

The skill follows the repository's [versioning policy](../CONTRIBUTING.md#versioning). A major release adds forms of prose to or drops them from the description, or removes or weakens a rule in "Keep it true". The [changelog](../skills/prose-writing/CHANGELOG.md) lists every release.
