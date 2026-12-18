---
name: skill-judge
description: Proposes 3 (or as many as asked) genuinely different fixes or improvements for an existing skill, then has a fresh-context judge compare them blind against the original on cost, speed and accuracy, and returns one verdict - keep the original, pick one proposal, or combine parts. Use when the user says /skill-judge, asks to improve, fix, optimize or rethink a skill, asks "is there a better way to do this skill", or wants options for a skill weighed against each other.
---

# Skill judge

Find out whether a skill can be made cheaper, faster or more accurate, without trusting the same mind that wrote the ideas to grade them.

## 1. Read the skill and the problem

- Read the whole skill: `SKILL.md` plus every file in `references/`, `scripts/` and `evals/`. A fix that ignores a reference file is a fix to a skill that doesn't exist.
- Name the problem in one line. Use what the user said; if they gave none, look for evidence (their feedback in this chat, failing evals, steps that repeat or waste tool calls). If there is still no clear problem, ask one short question: "What bugs you about it: too slow, too expensive, or wrong results?"
- Note how the skill runs today: roughly how many tool calls, sub-agents, paid API calls and questions to the user per run. This is the baseline every proposal is scored against.

## 2. Write the proposals

Default **3**; use the number the user gives.

- Each proposal takes a **different strategy**, not a reworded version of another. Good spreads: cut steps or text / restructure the flow / move work into a script / add a check or a sub-agent / change when it triggers. Three variations of "shorten the wording" is one proposal.
- Each proposal is concrete: the exact sections added, removed or rewritten (old → new text for anything short), and any new file. The judge can't score "make it clearer".
- One line each on the expected effect on cost, speed and accuracy, and the main risk.

## 3. Judge

The judge must not be the writer. Spawn **one fresh-context sub-agent** (Agent tool, general-purpose). If no sub-agent tool exists, judge in a separate pass and say in the report that it was self-judged.

Give the judge:
- The problem line and what the skill is for.
- The **original and all proposals as anonymous options** (Option A, B, C, ...), shuffled so the original isn't always first, each as the full resulting skill text or a precise diff.
- The rubric below. Not your reasoning or your favorite.

Rubric, each scored 1-5 with one line of evidence:
- **Cost**: tokens, sub-agents, paid API or generation calls per run. Fewer is better.
- **Speed**: wall time, number of steps and tool round-trips, and questions that make the user wait.
- **Accuracy**: does it produce the right result, follow its own rules, and avoid the failure modes the problem line names. New failure modes the change could add count against it.

Accuracy breaks ties and outweighs a 1-point gain in cost or speed, unless the user said cost or speed matters most. If the skill has evals or a cheap test prompt, the judge may run the top two options once and use the real numbers over estimates; skip this if a run would cost real money.

The judge returns: the score table, then one verdict.

## 4. Verdict

Exactly one of:
- **Keep original**: no option beats it clearly (at least 1 point total without losing accuracy). Change has a cost of its own, so a tie keeps the original.
- **Select proposal X**: one option wins outright.
- **Combine**: take named parts from named options, only if they don't conflict. Score the combination with the same rubric; it must beat every single option, or pick the best single one instead.

If the user asked for a jury, or the skill is high-stakes, run **3 judges** with differently shuffled orders and take the majority; report any dissent in one line.

## 5. Report

Keep it short, in this order:
1. Problem line.
2. Proposals: one line each (strategy + main change).
3. Score table: options x cost / speed / accuracy / total, with the original's real name revealed.
4. Verdict and the one-line reason.
5. The exact change to apply.

Then ask whether to apply it. On yes, edit the skill (in chat, propose it with `propose_skills` edits; in a repo, edit the files). If the skill lives in franks-skills, finish with `/franks-skills:upload-skills`.
