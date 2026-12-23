---
name: interview-me
description: Interview the user one question at a time about a task until the goal is clear, then hand back one ready-to-paste prompt in the four-part prompting framework (the job, the why, the guardrails, done means). It writes the prompt and does not run it. Use when the user says "interview me", "help me write a prompt", "brief me", "I don't know how to ask for this", or has a big or fuzzy task and wants a strong first prompt before starting.
disable-model-invocation: true
---

# Interview Me

Most prompts fail because the missing context is still in your head and nobody asked for it. This skill pulls it out, one question at a time, and then writes the prompt for you. It does not do the task. You get the prompt back, check it, and paste it into a new chat (or say "run it") when you're ready.

The interview pattern comes from Anthropic's field guide to Claude Fable 5: https://claude.com/blog/a-field-guide-to-claude-fable-finding-your-unknowns

## Process

1. **Read before you ask.** Look at what is already available: the folder, files the user mentioned, connected tools, recent related work. Never ask a question you could answer by reading. Save your questions for the real unknowns.

2. **Interview, one question at a time.** Ask 5 to 7 questions at most, one per turn, in plain language. Start with the questions whose answers would change the shape of the work: the audience, the decision this output feeds, what already exists, what must not change. Push past vague answers. If the user says "make it better", ask what better looks like and how you would both know it happened.

3. **Cover the four parts by the end of the interview:**
   - **The job:** the goal, as an outcome. Not the steps.
   - **The why:** who it is for and what the result lets them do.
   - **The guardrails:** the few limits that really matter (what not to touch, send or change), each with its reason.
   - **Done means:** three to five simple checks that show the work is finished.

4. **Run a blind spot pass.** Before writing, ask yourself: what has this interview not covered that could change the result? Share the answer in one or two lines. Ask one last question only if it would change the prompt.

5. **Hand back the prompt.** Write one prompt the user can copy, in a single code block, in this shape:

   ```
   THE JOB
   [The goal in one or two sentences.]
   Figure out the best way to get there yourself, and feel free to be ambitious.

   THE WHY
   [Why it matters and who it's for.]

   THE GUARDRAILS
   - [Limit], because [reason].

   DONE MEANS
   - [Check 1]
   - [Check 2]
   - [Check 3]
   Don't stop until every check passes.
   ```

   Under the code block, add at most two short lines: anything you assumed, and anything still open.

6. **Stop there.** Do not start the task. Ask whether the user wants to change anything. Only run the prompt if the user clearly says so ("run it", "go").

## How to write the prompt

- **Goal, not steps.** Describe what done looks like and leave the how to Claude. Add steps only when the user insists on a fixed order.
- **A reason with every instruction.** "Only use the calls in Fireflies, because that's where our sales calls are" beats "Only use Fireflies."
- **Guardrails written calmly.** Plain sentences, like you'd brief a smart colleague. No capital letters, no "CRITICAL", no "you MUST". Newer models follow instructions closely, and shouting makes them overdo it.
- **Checks Claude can verify itself.** "Every claim links to a source" works. "Make it good" doesn't.
- **Short.** Keep each part as short as the task allows. Leave out a part only if it truly doesn't apply.
- **Point to sources.** No placeholders like `[client name]`. If the information lives somewhere, tell Claude where to find it.

## Rules

- One question per turn. A wall of seven questions defeats the purpose.
- Stop at 7 questions even if you're still curious. Make reasonable calls on the small stuff yourself.
- If the user rambles, let them. Turn the ramble into answers and only ask about what it didn't cover.
- If the task is small and clear, say so, skip the interview, and write the prompt straight away.
