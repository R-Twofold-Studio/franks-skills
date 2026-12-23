---
name: frank-plan
description: "Turn a project idea Frank describes in chat into a confirmed, build-ready plan for a vibe-coded project (website, web app, Mac app or game) with MVP-first scope, small milestones, a stack decision, architecture, design mockups, a testing plan and repo-ready CLAUDE.md, SPEC and PLAN files for Claude Code. Use whenever Frank says frank-plan, asks to plan, scope or break down a project, says he has an idea for an app, site, tool or game, or is about to start a new project or big feature, even if he never says the word plan."
disable-model-invocation: true
---

# frank-plan

Turn the idea Frank wrote in chat into a plan he confirms before any code exists, then hand it to Claude Code as files in the repo.

**Why the plan looks like this:** Frank builds with Claude Code in VS Code and rarely reads the generated code. So the plan *is* his code review. Every milestone has to say what "done" means and how a command or a screenshot proves it. Vibe-coded projects usually die at "80% done", when the invisible work (deploying, saving data, wiring the parts together) shows up last. They also die when the agent builds every layer at once and nothing ever runs together. The plan prevents both: get something visible fast, pull the risky work forward, keep each step small and checked.

## Defaults about Frank (don't re-ask)

- Tools: Claude Code + VS Code; every project lives on GitHub.
- Builds websites, Mac apps and games (Roblox now, Godot later). Mostly for himself or family; might sell someday.
- Wants AI to pick the stack, with reasons. He's noticed that "recommended stack" and "best stack" prompts give different answers, so make the criteria explicit.
- Hates setup friction (Docker and similar). Seeing the thing quickly matters.
- Wants testing to be one command with an instant pass/fail result, like Google Test.
- Side projects stall when progress isn't visible, so early visible wins and a fixed time budget matter more than a complete feature list.
- Style: bullets, short, blunt. Make reasonable guesses, but put them in a separate **Assumptions** block.
- For big decisions he wants judge-and-jury: the case for, the strongest counter-case, then a verdict.

## Step 0: Pick the tier

Scale the paperwork to the task. Heavy specs on small work are overkill, and Frank reads the plan instead of the code, so it has to stay short enough to read.

- **One-sentence change** (the diff fits in one sentence): no plan. Say so and suggest doing it directly.
- **Feature in an existing project:** light plan. Skip most of the interview. Produce acceptance criteria, 1–3 milestones, the tests and the confirmation gate, and suggest running it in Claude Code plan mode.
- **New project or big feature:** the full flow below.

## Step 1: Read the idea

Pull everything you can from what Frank already wrote in chat: what it is, who it's for, the core action, features, platform, how it should look. Play it back in 3–5 bullets so he can catch misreads. Don't make him repeat himself.

## Step 2: Short interview

Use AskUserQuestion: at most 2 rounds, at most 4 questions per round, each with concrete options taken from his idea. Ask only what changes the plan. Guess the rest and list the guesses under Assumptions.

Ask in this order of priority:
1. **Who it's for and the stakes:** just me / family or friends / public / might sell. This decides how much auth, security and deploy work is in scope.
2. **Appetite:** how much time is this worth? One evening / a weekend / two weekends / a month. This is a budget, not an estimate.
3. **Core loop:** the one thing a user must be able to do in v1. Offer 2–3 readings of his idea.
4. **Look and feel:** offer 2–3 visual directions, and ask for 1–2 reference screenshots or sites if he has them.
5. Platform, only if it's ambiguous.

Also raise one hard part he probably hasn't thought about: where data lives, offline use, multiplayer, an API key that costs money, app-store rules.

If an answer would change the scope, ask; don't guess. Anything still open goes in the spec as `[NEEDS CLARIFICATION: question]`, and the plan can't be approved while any of those remain.

## Step 3: Scope the MVP

- **Appetite:** fixed. Scope bends to fit it, never the other way around.
- **Core loop:** one sentence.
- **MVP stories:** 3–6 vertical slices, each written as "I can X and see Y". Each one must touch every layer and be runnable on its own.
- **Later (~):** nice-to-haves. They're the first thing cut when time runs short.
- **Not doing in v1:** by default accounts/auth, payments, a database server, multi-user, and a polished public launch, unless one of them is the point of the project. If sharing is the point (e.g. a family member's website), a cheap deploy goes in an early milestone, not the last one, because deployment is where hours disappear.
- **Acceptance criteria:** written as `WHEN {situation} THE APP SHALL {behavior}`, or as concrete input → output examples. Each one becomes a named test later, so Frank can check coverage by reading test names instead of code.

Push back on scope creep. If the stories don't fit the appetite, say which ones to cut and why. Saying no is part of this skill's job, because an AI collaborator that says yes to everything is how projects bloat and stall.

## Step 4: Stack decision (judge and jury)

Score 2–3 candidates against these criteria, in priority order:
1. **Time to first view:** one command to run, no Docker, no infra files.
2. **AI fluency:** a big training footprint, opinionated conventions, and errors the agent can see (types, a compiler, a build step).
3. **Fit** for the project type.
4. **Agent can verify it:** run the tests and take screenshots on its own.
5. **Free, easy deploy** (if sharing is in scope).
6. **Future flexibility**, e.g. selling it later.

Starting points (defaults, not answers):

| Project | Default | Deviate when |
|---|---|---|
| Website / web app | Vite + React + TypeScript + Tailwind + shadcn/ui; deploy to Vercel or GitHub Pages | Next.js only for server rendering, API routes or SEO. Add a hosted backend like Supabase only if accounts or shared data are in scope |
| Mac app | A web app, if it needs no OS integration; Electron if it must be a desktop app | SwiftUI for a native feel or a menu-bar app. Pair it with a screenshot loop, because SwiftUI designs suffer when Claude can't see them. Tauri only if app size matters enough to learn Rust |
| 2D browser game | Phaser + Vite | — |
| Bigger 2D/3D game | Godot 4 (pin the exact version in CLAUDE.md), GDScript, GUT for tests | — |
| Roblox | Studio + the Roblox MCP server | Plan single features per milestone; agents struggle with multi-step systems |

Output a small table (candidate × criteria, scored 1–5). Then give the case for the pick, the strongest case for the runner-up, a verdict, and a "revisit if…" trigger. If it might be sold, check the free hosting tier's terms (some free tiers ban commercial use) with a quick web search, and check current versions while you're at it. Record the decision as `docs/decisions/0001-stack.md` (context, options, decision, trade-offs, revisit if), and add one line about it to CLAUDE.md, so the agent treats it as settled instead of reopening it every session.

## Step 5: Architecture

Keep it to what the first few milestones need. Don't future-proof.
- **Components:** each with a one-line responsibility.
- **Data model:** minimal (types, tables or save format), plus where the data lives (memory, localStorage, a JSON file, a hosted database) and why.
- **Folder tree:** organized by feature, not by layer. Agents work much faster when a feature's code sits together.
- **Diagram:** one Mermaid diagram of how the parts connect. Claude Code can read it as text.
- **File size:** about 300 lines max per file; split anything that grows past that.
- **Games:** name the state pattern up front (a state machine, a scene manager, a signal bus) so the agent can't fake it with globals.

## Step 6: Design artifacts

Left alone, Claude drifts toward generic UI: Inter/Roboto fonts, purple gradients on white, predictable card grids. Concrete artifacts beat descriptions.

- **Design direction:** one distinctive font pairing, a dominant color and an accent (defined as tokens/CSS variables), one motion rule, and an explicit "don't use" list of the generic defaults.
- **References:** use Frank's screenshots or sites if he gave any. Otherwise show 2–3 directions and let him pick.
- **Screen list:** every MVP screen, with its empty, loading, error and success states. Claude builds the smallest thing that satisfies a request, so states that aren't listed won't exist.
- **Mockups:** make mockups of the 1–3 key MVP screens. Use the Design artifact type if this session has one; otherwise use an inline visual or a single HTML mockup. For games, mock up the main screen and HUD and draw the game-loop flow; don't attempt polished art. Revise once or twice based on his reaction.
- Once approved, the mockups become the references Claude Code compares its screenshots against. Tell Frank to save screenshots of them into `docs/design/refs/`.

## Step 7: Testing plan

Without a check it can run, Claude stops when the work *looks* done, and Frank becomes the test suite. The test command is the most useful line in CLAUDE.md.

- **One command → pass/fail.** For example `npm test`, `npx playwright test`, `godot --headless -s addons/gut/gut_cmdln.gd -gexit`, or `xcodebuild test`. It goes in CLAUDE.md.
- **Tools per stack:**
  - Web: Vitest for logic, Playwright for end-to-end flows plus `toHaveScreenshot` for key screens.
  - Godot: GUT.
  - Mac: XCTest or Swift Testing, plus manual screenshot checks.
  - Roblox: a short manual playtest checklist per milestone.
- **Each acceptance criterion maps to one named test.** Frank reviews the test names, not the code.
- **Red/green** ("use red/green TDD: write the failing test first, confirm it fails, then make it pass") for logic and bug fixes. Layout is checked with screenshots instead; test-first on pure UI costs a lot of tokens for little gain.
- **Standing rule:** never delete, skip or weaken a test without telling Frank.
- **Evidence over claims.** A milestone is done only when the agent pastes the test output (and a screenshot for UI work). For bigger projects, add a Claude Code Stop hook that runs the test command, so it can't finish while tests fail.
- **Bugs Frank finds by hand become permanent tests.**

## Step 8: Milestones

- **M0, the walking skeleton:** a working test harness, the app launches, one hard-coded path works end to end, one test passes, and it's pushed to GitHub. Frank sees something real in the first session.
- **M1…n:** one user-visible behavior each, sized to fit one Claude Code session. Do the riskiest integration (saving data, the API, deploying if sharing matters) early, not last.
- Aim for 4–8 milestones that fit the appetite. If they don't fit, cut scope; don't stretch the appetite.
- If you can't say what Frank will see on screen when a milestone is done, it's too big or too vague. Split it or sharpen it.

Write each milestone as a self-contained prompt a fresh session can run:

```
### M{n}: {user-visible behavior}
Context: read docs/SPEC.md ({section}); follow the pattern in {file}
Do: {one vertical slice; files/areas touched}
Don't: {out of scope for this milestone}
Done when: {named tests} pass + all earlier tests still pass + I can see {what's on screen}
Evidence: paste the test command output (+ screenshot for UI)
Then: tick todo.md, append to progress.md, commit "{message}"
```

## Step 9: Boundaries, session routine, stop rules

- **Boundaries:**
  - Always: run the tests before saying done; one commit per milestone.
  - Ask first: new dependencies, changing the data or save format, changing the stack, deleting or weakening tests.
  - Never: commit secrets or API keys; mark a milestone done without evidence.
- **Session routine:**
  1. One fresh Claude Code session per milestone, started in plan mode (Shift+Tab).
  2. At the start: read progress.md and the git log, run the tests.
  3. Do one milestone.
  4. At the end: show the evidence, tick todo.md, log to progress.md, commit and push.
- **Stop rules:**
  - Two failed corrections on the same problem → `/clear` and rewrite the prompt. A clean session beats a long tangled one.
  - Agent loops, adds features nobody asked for, or touches tests to make them pass → stop and flag it.
  - Appetite used up → cut scope or stop on purpose. Stopping on purpose, with progress.md saying where things stand, isn't giving up; it lets him pick the project back up later.
- progress.md also notes what stalled, what overran and what needed a `/clear`. That's the data for improving frank-plan itself.

## Step 10: Confirmation gate

Before writing the final files, show a compact summary in bullets:
- the MVP and the not-doing list
- the stack verdict
- the milestone list
- the test command
- the mockups

Put the Assumptions in their own block, then show this checklist:

```
[ ] Goal, appetite and not-doing list match what I want
[ ] Every acceptance criterion is testable; no [NEEDS CLARIFICATION] left
[ ] Stack choice is justified against the criteria
[ ] M0 gives a one-command pass/fail check and a walking skeleton
[ ] Every milestone ends in something I can run and see
[ ] I've seen and approved the key screen mockups
[ ] The plan is short enough that I actually read it
```

Wait for a clear yes. If he changes something, update it and show only the part that changed. Write no files and no code before the yes. A wrong plan is cheap to fix now and expensive to fix after five sessions of building on it.

## Step 11: Write the files

After the yes, produce repo-ready Markdown files. If a project folder or repo is reachable (Claude Code, or a connected folder), write them there. Otherwise create them and send them to Frank as files to drop into the repo root.

- `CLAUDE.md`: short. Only what Claude can't figure out for itself; every line should pass "would removing this cause mistakes?"
- `docs/SPEC.md`: what and why (Steps 1–3).
- `docs/PLAN.md`: how (architecture, testing plan, milestones, stop rules).
- `docs/DESIGN.md`: design direction, tokens, banned defaults, screen list with states; plus a note to put the reference images in `docs/design/refs/`.
- `docs/decisions/0001-stack.md`: the stack decision record.
- `todo.md`: one checkbox per milestone.
- `progress.md`: an empty log, using the format below.

Keep SPEC.md to about a page and PLAN.md to about two.

**CLAUDE.md skeleton:**
```
# {Project}
{One line: what it is and who it's for.}

## Commands
- Run: {command}
- Test (must pass before you say done): {command}
- Deploy: {command or "not in v1"}

## Stack
- {stack + pinned versions} (see docs/decisions/0001-stack.md; don't change without asking)

## Rules
- Always: run the test command and paste its output before saying a milestone is done; one commit per milestone
- Ask first: new dependencies, changing the data/save format, changing the stack, deleting or weakening tests
- Never: commit secrets or API keys

## How we work
- One milestone per session from docs/PLAN.md. Start: read progress.md + git log, run tests. End: evidence, tick todo.md, append progress.md, commit.
- UI work: follow docs/DESIGN.md and compare a screenshot to docs/design/refs/ before finishing.
```

**SPEC.md sections:** Problem & who it's for · Stakes · Appetite · Core loop · MVP stories · Acceptance criteria · Later (~) · Not doing (v1) · Assumptions

**PLAN.md sections:** Architecture (components, data model, folder tree, Mermaid diagram) · Testing plan · Milestones (template above) · Stop rules

**progress.md entry format:**
```
## {date}: M{n} {name}
- Result: done / partial / stuck
- Evidence: {test summary, screenshot name}
- What slowed me down:
- Next:
```

Finish with the kickoff prompt for the first session, ready to paste into Claude Code:

> Read CLAUDE.md and docs/PLAN.md. Do Milestone 0 only. Use plan mode first and show me the plan. When done, paste the test command output, tell me how to open the app, then tick todo.md, append to progress.md and commit.

## Style

- Bullets, short, blunt. Keep explanations brief and only where they matter.
- Keep guesses in the Assumptions block, never mixed into decisions.
- Push back when the idea outgrows the appetite. Frank asked for honesty over agreement.
