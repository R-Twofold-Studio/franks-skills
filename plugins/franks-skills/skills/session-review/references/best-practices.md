# What the best AI users do (research-backed)

Compiled Dec 2026. Each practice lists the evidence behind it and how strong that evidence is:
**[data]** = large-sample or controlled study · **[official]** = Anthropic docs / Claude Code creator · **[practitioner]** = popular creators (useful, unverified, often selling something).

## Contents
1. The headline finding
2. The 12 practices
3. Anti-patterns (what weak users do)
4. Token economy rules
5. Sources and how much to trust them

---

## 1. The headline finding

The gap between strong and weak AI users is mostly **understanding the problem and communicating it**, not coding skill or job title.

- Anthropic's study of ~400K Claude Code sessions (~235K people) rated "expertise" from three signals only: how precisely the user framed directions, what they asked Claude to verify, and whether the user corrected Claude or Claude corrected the user. **[data]**
- Novices: 15% verified success. Intermediate+: 28–33%. Most of the jump is novice → intermediate; intermediate → expert adds little. So the basics are where nearly all the gain is. **[data]**
- Experts' prompts drove ~12 actions and ~3,200 words of output per prompt vs ~5 actions / ~600 words for novices — experts hand off bigger chunks of work per message. **[data]**
- Across occupations, verified success in code-producing sessions was within ~7 points of software engineers. **[data]**

## 2. The 12 practices

### Communicating the task
1. **Brief it like a manager briefs a new hire: job, why, guardrails, what "done" looks like.** The "why" lets the model make small decisions the way you would; "done" tells it when to stop. **[official + practitioner]**
2. **Decide the *what*, delegate the *how*.** Users made ~70% of planning decisions (what to build, approach, definition of done) but only ~20% of execution decisions. Micromanaging steps lowers how much work each prompt gets done. **[data]**
3. **Tell Claude what it can't see.** Name the file, describe the symptom, say what fixed looks like, state preferences between two reasonable options, attach examples of good output. Don't explain things it can read itself (e.g., repo layout). **[official]**
4. **If you can't explain it, get interviewed first.** Ask Claude to interview you / brainstorm before building when you don't know exactly what you want. **[official + practitioner]**
5. **Plan before big builds.** Explore → plan → implement → verify → commit. Skipping plan is how you get code that solves the wrong problem. Small, obvious tasks don't need a plan. **[official]**

### Verifying
6. **Give it a check to run, and ask for evidence, not claims.** Tests, screenshots, a one-page limit, "every claim links a source." Boris Cherny (Claude Code creator): letting it see its result and iterate 2–3 times gets near-perfect results. **[official]**
7. **Stay skeptical of confident output, especially outside your expertise.** Higher confidence in AI → less critical thinking (Microsoft/CMU, 319 workers). BCG/Harvard (758 consultants): AI boosted quality ~40% on tasks inside its "jagged frontier" but made people worse on a task just outside it, because they stopped thinking. Experienced devs in METR's RCT were 19% *slower* with AI while believing they were 20% faster — feeling productive ≠ being productive. **[data]**

### Steering and recovery
8. **Correct early and well; after two failed corrections, rewind instead of a third.** Watch the first minute, Esc when it drifts. Corrections pile failed attempts into context; rewinding (Esc Esc / /rewind) or /clear plus one better prompt beats a third correction. **[official]**
9. **Treat a bad output as feedback on your prompt.** Good feedback = what's off + why + what good looks like. Ask Claude *why* it did something unexpected, then fix the original prompt. Ask for 2–3 variations when taste matters. **[official + practitioner]**
10. **Don't give up — steer.** When sessions hit trouble, novices abandoned 19% of the time vs 5–7% for others, and intermediate+ users still reached at least partial success ~80% of the time vs 60%. **[data]**

### Leverage and setup
11. **Turn repeated instructions into reusable setup, and keep it lean.** Anything corrected twice → CLAUDE.md / project instructions / a skill. Anthropic staff's standing instructions grew from a few hundred to ~8,500 in a year; meta-work (skills, specs, reviews, monitors) went from 10% → 22% of sessions. But keep CLAUDE.md short, drop stale rules, no ALL-CAPS "IMPORTANT" (current models over-apply it). **[data + official]**
12. **Make the human the smaller bottleneck.** ~80% of Anthropic interactive-session time is the agent waiting for a human; reading all output would take half a work week. Ask for outputs that are fast to review (lead with what needs you, did it succeed, what went wrong; visual/one-page formats), keep decisions written where the agent can see them, and use AI for work you'd never have gotten to. **[data + practitioner]**

## 3. Anti-patterns (what weak users do)
- **Kitchen-sink session:** unrelated tasks in one chat; each new turn pays for and is confused by old history. Fix: /clear or new chat per task.
- **Correction spiral:** "no, friendlier"… "not that friendly"… "you forgot the deadline". Fix: rewind, fold all of it into the first prompt.
- **Vague one-liner for a high-stakes task** with no done-criteria, then blaming the model.
- **Step-by-step micromanagement** of execution (Claude is usually better at the path).
- **Trust-then-verify gap:** accepting "done!" with no test, no evidence.
- **Using AI outside its frontier without extra checking** (novel judgment calls, facts it can't look up, your own private context it doesn't have).
- **Prompt-magic superstitions:** "think harder", "IMPORTANT", "don't be lazy, loop until done". Current models: effort setting is the control; these mostly cause over-work.
- **Bloated setup:** huge CLAUDE.md, piles of unused skills/connectors loading into every chat.
- **Giving up** after the first bad answer instead of steering.
- **Outsourcing the thinking you're trying to learn** (for a student: grade-relevant understanding).

## 4. Token economy rules
Every request re-sends the whole conversation (cheap while the prompt cache is warm, full price once it expires or the model changes).

**Ways people waste tokens**
- Unrelated tasks in one long session (pays for old history every turn).
- Correction spirals (each failed attempt re-read on every later turn).
- Switching models mid-chat (cache lost → whole chat re-read at full price). Better: ask for a handoff summary, start fresh on the new model.
- Max/xhigh effort on trivial tasks (overthinks, often no better).
- Subagents for work the main session already has context for (they re-gather context; same model ≠ smarter answer).
- Re-pasting the same context every chat instead of a project / CLAUDE.md / skill.
- Long outputs nobody reads; asking for full rewrites when a targeted edit would do.
- Bloated always-loaded setup.

**Times spending MORE tokens is the right call**
- Hard or easy-to-get-wrong work (unfamiliar code, flaky test, schema change, security): raise effort one step.
- An exploration/plan pass before a big build.
- A fresh, independent reviewer (subagent or second session) for high-stakes output — the value is it hasn't seen the reasoning.
- Several variations when taste matters.
- Parallel sessions for genuinely independent work.
- A verification loop (tests/screenshots) — cheaper than you discovering the bug later.

## 5. Sources and how much to trust them
| Source | Type | Trust notes |
|---|---|---|
| Anthropic, "Claude Code expertise" (~400K sessions, Oct 2025–Apr 2026) | Observational, classifier-scored | Large; expertise and success are model-judged; real-world code retention not observed. |
| Anthropic, "How employment is changing at Anthropic" (Oct 2026) | Internal data + 17 interviews | Company studying itself; adoption non-random. |
| code.claude.com/docs/en/best-practices | Official docs | Current and specific; product-oriented. |
| Boris Cherny, "Mastering Claude Code in 30 minutes" (Anthropic, 1.9M views) | Creator talk | First-hand; some details dated (e.g., older keybindings). |
| METR RCT (16 devs, 246 tasks, early-2025 tools) | Randomized trial | Small sample; older tools; strong evidence that perceived ≠ actual speedup. |
| Dell'Acqua et al., "Jagged Technological Frontier" (758 BCG consultants) | Pre-registered field experiment | GPT-4-era; strong on "inside vs outside the frontier". |
| Microsoft/CMU, critical thinking survey (319 workers, 936 tasks) | Survey | Self-reported; correlational. |
| Ben AI, "How the Top 1% Uses AI differently" (~450K views) | Practitioner, summarizes the two Anthropic studies | Mostly faithful; rounds some stats up (e.g., "managers scored highest" — the study says *slightly* highest with a measurement caveat). Sells a course. |
| Sandeep Swadia, "How To Use Claude Better Than 99% Of People" (2.8M views) | Practitioner | PRIME framework (purpose, research, interview, mechanics, examples); sponsored segment (Higgsfield). |
| Futurepedia, "Use Claude Better Than 99% of People" (785K views) | Practitioner | Model/effort choice, context interview, default to pushing back; projects + skills. |

Common thread across all of them: clear brief → right context → a way to check → steer early → turn repeats into reusable setup.
