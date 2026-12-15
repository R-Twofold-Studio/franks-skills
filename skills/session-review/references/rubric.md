# Grading rubric

Score each dimension 1–5. Score only what the transcript shows; if a dimension didn't come up (e.g., no verification was possible in a quick question), mark it **N/A** instead of guessing. Weight the overall grade toward the dimensions that mattered for *this* task — a one-line factual question shouldn't be marked down for lacking a plan.

Anchors: **5** = what the best users do · **3** = works but leaves results or tokens on the table · **1** = actively hurt the result.

## 1. Brief quality (job · why · guardrails · done)
- 5: Goal, reason, the constraints that matter, and a concrete definition of done/check — in about as few words as possible.
- 3: Goal is clear but no "why" or no done-criteria; the model had to guess when to stop or which way to lean.
- 1: Vague one-liner for a non-trivial task, or contradictory instructions.

## 2. Context supplied
- 5: Gave what the model couldn't see (files, examples of good output, audience, preferences, prior decisions); left out what it could find itself.
- 3: Some key context missing, discovered only after a bad output.
- 1: Model worked blind, or user dumped irrelevant material that diluted the task.

## 3. Delegation split (decide what, delegate how)
- 5: User owned goals/approach/done; let the model choose the execution path. Handed off sizeable chunks per message.
- 3: Some step-by-step micromanaging, or tiny one-step prompts where one bigger brief would do.
- 1: User dictated every step, or handed off the *decisions* they needed to own (e.g., "just pick whatever").

## 4. Verification & critical thinking
- 5: Built in a check (tests, screenshots, sources, constraints) and asked for evidence; actually read/questioned the result; extra skepticism on facts and judgment calls.
- 3: Spot-checked, or verified only after something broke.
- 1: Accepted "done"/confident claims untested; shipped or submitted unchecked output.

## 5. Steering & recovery
- 5: Caught drift early; feedback said what's off + why + what good looks like; after ~2 failed corrections, rewound/restarted with a better prompt; asked "why did you do X?" when surprised.
- 3: Several vague corrections ("no", "try again", "make it better") before it landed.
- 1: Correction spiral, frustration, or gave up/abandoned.

## 6. Approach fit (was this even the right way?)
- 5: Right tool and mode (chat vs agent vs artifact; plan for big work; research tool for current facts); task was inside the AI's strengths or the user compensated with checks; AI used where it adds leverage.
- 3: Workable but a clearly better route existed (e.g., hand-built something a skill/connector does; chat when an agent should run it; built before clarifying).
- 1: Fundamentally wrong approach — e.g., asked AI to recall facts it should look up, outsourced the learning they needed, or built the wrong thing because requirements were never pinned down.

## 7. Token economy
- 5: Focused session per task; no wasted re-reads; effort/model matched difficulty; spent extra only where it buys quality (plan pass, independent review, verification loop).
- 3: Some waste (long mixed session, a few redundant re-pastes) or under-spent on a hard problem.
- 1: Heavy waste (model switch mid-chat, kitchen-sink session, max effort on trivia, subagent fan-out for no reason) or cheaped out where it caused a failure.

## 8. Reuse & setup
- 5: Repeated instructions captured once (CLAUDE.md, project instructions, a skill, memory); setup is lean and current.
- 3: Re-explained the same preferences/context across turns or chats.
- 1: Same correction made 3+ times with no attempt to make it stick, or a bloated/contradictory setup fighting the task.

## Overall grade
Weighted average of the applicable dimensions → letter: 4.5+ A · 3.8–4.4 B · 3.0–3.7 C · 2.0–2.9 D · <2 F. Then sanity-check: if the approach was fundamentally wrong (dimension 6 = 1), cap the grade at D no matter how polished the prompts were — good prompting of the wrong plan is still the wrong plan.
