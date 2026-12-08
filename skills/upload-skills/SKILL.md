---
name: upload-skills
description: Publish changes in Frank's franks-skills plugin repo to GitHub, with an automatic commit and push. Can first import a skill he made in chat. Claude Code on Frank's Mac only.
argument-hint: "[name of a skill made in chat]"
disable-model-invocation: true
---

# Upload skills

Frank's skills live in `~/Projects/Skills/franks-skills`. That folder is the only copy he edits. It is also a Claude plugin, so a push to GitHub is what updates the skills Claude uses.

This skill checks the changes, commits and pushes **without asking**. Frank running it is his yes. The repo is **public**.

Run every command in that folder, whatever folder the session is in, and never edit the installed plugin copy. If the folder is missing, say this needs Claude Code on Frank's Mac and stop.

## Steps

1. Check that `origin` is `R-Twofold-Studio/franks-skills` and the branch is `main`; if not, stop. Run `git pull --ff-only`. If it fails, show the error and stop.
2. Only if Frank named a skill: import it (see below).
3. Run `git status --short -uall`. If nothing changed and no commit is waiting to be pushed, say so and stop.
4. Check each changed skill: it is at `skills/<name>/SKILL.md`, and its frontmatter has a `name` equal to the folder name and a `description`. Fix a wrong folder or name yourself and report it. A deleted skill is a normal change, but name it in the report.
5. Update the table in `README.md`: one row per skill in `skills/`, with a short description in plain words.
6. Run `claude plugin validate .` if the `claude` command exists. If it reports an error, fix it or stop.
7. Run `git add -A`, then read all of `git diff --cached`. Look for API keys, tokens, passwords, email addresses, home folder paths with a username, private facts about Frank or his family, and files that don't belong to a skill. His first name is fine. If you find any, run `git reset`, show what you found and stop: pushed text stays public.
8. Commit, then run `git push -u origin main`.
9. Report in a few lines: what was added, changed or removed, and the commit link. Remind him that Claude uses the new version after the plugin syncs, or right away with **Check for updates** on the Plugins page and a new session.

## Import a skill made in chat

A skill saved from a chat lives on Frank's Claude account, not in this repo. Import only the one he named.

1. If `git check-ignore -q skills/<name>/` matches, Frank keeps that skill private: say so and stop.
2. If `skills/<name>/` already exists, show how the two differ and ask which one to keep.
3. Find it under "My Uploads" in the desktop app's data: search `~/Library/Application Support/Claude` for `*/rpm/*/skills/<name>/SKILL.md`, and use the `manifest.json` in that `rpm` folder to confirm that the plugin is an account upload. If it isn't there, look in `~/.claude/skills/<name>/` and `~/.claude/skills/synced/*/<name>/`. If it isn't anywhere, say so and stop.
4. Copy the whole folder to `skills/<name>/`. Never change or delete the original.
5. In the report, tell Frank to delete the account copy once `/franks-skills:<name>` works, so there is only one.

## Commit message

Write it from the diff. Say what changed in the skill, not that files changed.

- Subject: imperative, under 72 characters, naming the skill. `Add clean-ponytail-board skill`, or `clean-ponytail-board: merge renamed projects`. Never `Update skills`.
- Several skills changed: a subject that covers them, then one bullet per skill in the body.

## Rules

- Never force-push, and never use `git add -f`.
- Never add a `version` to `plugin.json` or `marketplace.json`. Without one, every push counts as an update. With one, Claude ignores pushes until the number changes.
- If the push fails, show the error. The commit stays on this computer, and the next run pushes it.
