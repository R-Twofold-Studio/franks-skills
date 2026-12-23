---
name: skill-judge
description: Proposes 3 (or as many as asked) genuinely different fixes or improvements for an existing skill, then has a fresh-context judge compare them blind against the original on cost, speed and accuracy, and returns one verdict - keep the original, pick one proposal, or combine parts. Use when the user says /skill-judge, asks to improve, fix, optimize or rethink a skill, asks "is there a better way to do this skill", or wants options for a skill weighed against each other.
disable-model-invocation: true
---

# Skill judge

Find out whether a skill can be made cheaper, faster or more accurate, without trusting the same mind that wrote the ideas to grade them.

## 1. Read the skill and the problem

- Read the whole skill: `SKILL.md` plus every file in `references/`, `scripts/` and `evals/`. A fix that ignores a reference file is a fix to a skill that doesn't exist.
- Name the problem in one line. Use what the user said; if they gave none, look for evidence (their feedback in this chat, failing evals, steps that repeat or waste tool calls). If there is still no clear problem, ask one short question: "What bugs you about it: too slow, too expensive, or wrong results?"
- Note how the skill runs today: roughly how many tool calls, sub-agents, paid API calls and questions to the user per run. This is the baseline every proposal is scored against. Measure it where you can (a real run, or the free commands the skill runs), and label any number you estimated.
- The problem line names the problem, never a fix. "Small asks cost too much" is fine; "the breakdown should use one agent" already picks the winner.

## 2. Write the proposals

Default **3**; use the number the user gives.

- Each proposal takes a **different strategy**, not a reworded version of another. Good spreads: cut steps or text / restructure the flow / move work into a script / add a check or a sub-agent / change when it triggers. Three variations of "shorten the wording" is one proposal.
- Each proposal is concrete: the exact sections added, removed or rewritten (old → new text for anything short), and any new file. The judge can't score "make it clearer".
- One line each on the expected effect on cost, speed and accuracy, and the main risk.

## 3. Judge

The judge must not be the writer. Spawn **one fresh-context sub-agent** (Agent tool, general-purpose). If you are yourself a sub-agent without the Agent tool, stop before writing proposals and tell the session that started you to run skill-judge itself, since a self-judged verdict is weak. Only if no session can spawn sub-agents, judge in a separate pass and say in the report that it was self-judged.

Never give the judge your reasoning or your favorite. It works in two messages to the same sub-agent:

**Step A: lock the tests.** First message: only the problem line, what the skill is for, the baseline counts, and the skill's existing evals (if any). The judge writes **2 test cases**, each an input prompt plus a pass/fail check anyone could apply to the output. At least one must hit the problem line. These tests are final before any option is shown.
- If the skill has evals, **one test is an existing eval, word for word**, with its own grader. The writer of the proposals never picks or edits it.
- Cost and speed checks are **relative to the original's run on the same test** (for example "at least 20% fewer tool calls than the original"), never absolute numbers. An absolute limit can be written to fit one option.
- Save the tests to a file before any option exists.

**Step B: score.** Second message (SendMessage to the same judge): the **original and all proposals as anonymous options** (Option A, B, C, ...), shuffled, each as the **full resulting skill text, never a diff** (the one option without a diff would give the original away), plus the rubric and section 4 word for word.

Rubric, each scored 1-5 with one line of evidence:
- **Cost**: tokens, sub-agents, paid API or generation calls per run. Fewer is better.
- **Speed**: wall time, number of steps and tool round-trips, and questions that make the user wait.
- **Accuracy**: does it produce the right result, follow its own rules, and avoid the failure modes the problem line names. New failure modes the change could add count against it.

Paper scores only decide **which option gets tested**. They never decide the verdict.

**Step C: test the leader.** You run the tests, not the judge, because a sub-agent often can't start its own sub-agents. Run the highest-scoring non-original option and the original on each locked test, **twice each**. A version passes a test only if both runs pass; one run is noise. Each run gets its own fresh sub-agent that sees only that version of the skill and the test input, and **describes, never performs**, any send, delete, publish or paid call. Give the outputs back to the judge shuffled as "Run 1, Run 2, ..." with no version labels. The judge grades each one against the pass/fail checks. If the leader fails the bar in section 4, test the next-highest option the same way. Test at most 2 challengers per verdict.

If full runs are impossible (no sub-agent tool, or every run would spend real money or credits):
- Still run for real **every part that is free**: the skill's own scripts and kit commands, eval fixtures, a measurement on the eval's input. Real numbers beat traces.
- The judge traces each version step by step on each test and grades the traces.
- **Save every trace, score table and real output to files**, and list them in the report. A trace nobody can reread is not evidence.
- The verdict is **provisional**: the report says **"dry-run only"**, and the original stays in use until the leader passes one real run.

The judge returns the score table, the test results (pass/fail per run), then one verdict by the rules in section 4.

## 4. Verdict

Exactly one of:
- **Select proposal X**: only if X passes **every test the original passes**, and also does one of these:
  - passes at least one test the original fails;
  - or, when the problem line is cost or speed, passes the same tests with **at least 20% fewer tool calls or steps** across the tests.
- **Keep original**: in every other case, however well an option scored on paper. Change has a cost of its own.
- **Combine**: the judge may suggest this after Step B, naming parts from named options that don't conflict. You build the combined text. It goes through Step C as a challenger with the same bar, and must also beat every single option that passed.

**Jury**: run **3 judges**, each its own fresh sub-agent with a differently shuffled order, when the user asks for a jury, or when the skill spends money, sends messages, or deletes or changes files. All three use the same locked tests (written by the first judge) and the same runs. Only the scoring and grading are repeated. Take the majority. If all three differ, keep the original. Report any dissent in one line.
- A jury needs independent judges. If you can't spawn three separate sub-agents, skip the jury (three passes by one mind are one vote) and say so in the report.

## 5. Report

Keep it short, in this order:
1. Problem line, and whether the verdict is **real-run** or **dry-run only (provisional)**, and **blind-judged** or **self-judged**.
2. Proposals: one line each (strategy + main change).
3. Score table: options x cost / speed / accuracy / total, with the original's real name revealed.
4. Verdict and the one-line reason.
5. The exact change to apply.

Then ask whether to apply it. On yes, edit the skill (in chat, propose it with `propose_skills` edits; in a repo, edit the files). If the skill lives in franks-skills, finish with `/franks-skills:upload-skills`.
