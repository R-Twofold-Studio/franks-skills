---
name: response-styles
description: View, tune, research and A/B-compare how the AI responds in each scenario (fixing bugs, explaining, teaching, feedback, brainstorming, decisions, summaries, drafting...). Use whenever the user wants to see their current response styles or preferences per scenario, change or personalize how answers are formatted, try example styles side by side, build a research-backed style preset, or compare an old style against a new one — even if they just say "make your answers better for X", "how do you currently answer Y", "set up how you teach me", or "is the new style actually better".
disable-model-invocation: true
---

# Response styles

Help the user decide, per scenario, how the AI should answer them — and keep those decisions saved as short, standing preferences. The point is answers that fit how this person thinks, without any drop in accuracy: a style changes the *shape* of an answer (order, length, what's included), never whether it's correct.

## Where preferences live

Find the store before doing anything else, because every mode reads from it:

- **Chat with memory tools** (`memory_read` etc.): the user's `/preferences.md`. Read it fresh each time; another surface may have changed it.
- **Claude Code**: the user-level `~/.claude/CLAUDE.md` (or the project `CLAUDE.md` if the user says the style is project-specific).
- **Neither available**: work from what the user tells you, and at the end give them the rules as text to paste wherever they keep preferences.

Saving rules:
- Ask before every save, showing the exact line(s) you'll write. People often tweak a style two or three times before it's right; saving early means saving a version they'll reject.
- One line per scenario. When a new rule covers the same scenario as an old one, **replace** the old line rather than adding a second — two overlapping rules make the AI pick one inconsistently.
- Write the rule as the instruction itself, with the scenario that triggers it ("when teaching him something: …"), not as a log of what was discussed.
- Record what the user explicitly rejected inside the rule ("no quizzes unless asked", "no tomorrow line") — otherwise a later research preset will quietly re-add it.
- Never save a rule that would make answers less honest (e.g. "don't point out problems", "always agree"). Say plainly you're leaving that part out.
- If the preference file grows past ~4 KB or ~15 rules, suggest moving detailed formats and sample answers into a skill and keeping only one-line routing rules in preferences — long rule lists get followed less consistently.

## Mode 1 — List current styles

Read the store, then map each saved rule onto the scenario catalog below. Output one table per group with columns: **Scenario | Current style | Set up?** Use ✓ (has a specific rule), "default" (only general preferences apply) or ✗ (nothing). Paraphrase rules in a few words; don't paste them.

End with the 2–3 unset scenarios that would matter most for this user, based on what they actually do (their classes, projects, job search), and one line on why.

### Scenario catalog

| Group | Scenarios |
|---|---|
| Understanding | quick fact · explain X · teach me X · deep dive / ins-and-outs · X vs Y (concepts) |
| Getting things done | fix a bug / error · how-to / setup · write code · draft a message · edit my writing |
| Deciding | small choice ("which library?") · big decision · feedback on my work |
| Creating & thinking | brainstorm · stress-test an idea · plan a project |
| Information | summarize · research · organize messy info |
| Personal | advice · stuck / procrastinating · venting |

Add scenarios the user names that aren't here.

## Mode 2 — Adjust a style with examples

This is the core loop. Keep it moving; the user dislikes conversations that keep growing, so batch choices into each turn.

1. **Pick one realistic sample question** for the scenario, ideally from the user's own world (their courses, stack, projects). Use the *same* question for every option so differences are only style.
2. **Show 4–6 distinct styles** answering it. For "explain", that might be: one-line core idea, analogy, worked example, zoom levels, compare-to-what-I-know, common gotcha. Every option must be correct and complete for what it claims to do.
   - Under each: **Best for** and **Tradeoff** — one line each, honest. Name what the style loses (edge cases, retention, speed).
   - If an inline widget tool is available, render the options as selectable cards (pick in order → that order becomes the combo) plus a few modifiers (tone, length, format, how it ends) and a button that sends the selection back. Otherwise list them as text and ask which to combine.
3. **Build the combo.** Write a full sample answer to the same question in the chosen combo, then:
   - **Conflicts** with existing rules (e.g. a new "explain" rule vs. the existing "fix-it" rule — say which wins when a question is both).
   - **Quality risks** — what could get worse, and how you'll guard against it (e.g. "if a fix depends on a gotcha I'll still include it as a one-line warning").
   - The exact rule line you'd save, then ask to save.
4. **Iterate on the sample, not the abstract rule.** Users react to concrete output ("the comments look messy", "don't tell me the mental model"). Apply each correction to the sample, re-show only what changed, and fold it into the rule.
   - Format details that render in chat matter: language-tagged code blocks give comments a different color; comments on their own line above a step read cleaner than long inline ones; code only for coding topics — math/stats get numbers or plain steps.

## Mode 3 — Research a preset

Use when the user wants the "best" way to handle a scenario rather than picking from examples.

1. Run research. Prefer the `deep-research` skill if it's available (frame the question around evidence for that scenario — e.g. retention and clarity for teaching, decision quality for choices). Otherwise do focused web searches, favoring meta-analyses and replicated studies.
2. Convert findings into a short evidence-ranked rule set for **a single chat message** — separate what one message can do from what needs the user's own follow-up (e.g. spaced self-testing), and say which is which.
3. **Filter against the user's saved rejections and constraints** before proposing. Research may recommend quizzes or a "re-do tomorrow" line; if the user rejected those, leave them out and note the cost in one line instead of re-adding them.
4. Show a before/after (Mode 4) using the current rule as "before" and the research preset as "after", with a "What changed and why" list citing the evidence (effect sizes where known). Ask what to keep, then save.

## Mode 4 — Compare old vs new

A fair comparison needs the "old" answer written by something that has never seen the new style — otherwise the old version comes out as a strawman. So:

1. **Generate both answers independently.** If a subagent/agent tool exists, spawn two fresh agents with no tools, in parallel:
   - Old: given only the user's *old* rules (verbatim, as they were before the change), relevant profile basics, and the question. Ask for only the reply.
   - New: same, with the *new* rules.
   If no subagent tool exists, write the old version yourself strictly from the old rules, and tell the user it wasn't independently generated.
2. **Optional blind judge** — for big changes, or when the user asks "is it actually better": spawn a third agent with both answers labeled A/B (randomize which is which), the user's goals, and ask it to rate accuracy, clarity, and fit, and to say which it prefers and why. Unblind afterwards.
3. **Present**: both answers in full under "Old style" / "New style", then a compact table (length, what's included/dropped), then a blunt verdict — including **where the old style is better** (e.g. "old is better for exams because it keeps the formula"). A comparison that only praises the new version isn't useful.
4. Check that both answers are factually correct; if either has an error, fix it and say so — the comparison is about style, not about one version being wrong.

## Output conventions

Follow the user's general preferences for these meta-conversations too (length, bullets, bluntness). Keep reasoning out of the reply; show samples, tradeoffs, and the exact rule to save.
