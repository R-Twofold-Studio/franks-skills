---
name: upload-skills
description: Back up Frank's own skills to his public franks-skills GitHub repo, with an automatic commit and push. Use only when Frank types /upload-skills or asks to upload or back up his skills. Claude Code only.
disable-model-invocation: true
---

# Upload skills

Copies Frank's own skills into `skills/<name>/` in his franks-skills repo, then commits and pushes **without asking**. Frank running this skill is his yes. Copy only, one way: never change, move or delete the originals, because Claude loads those.

The repo is `~/Projects/Skills/franks-skills` (remote `R-Twofold-Studio/franks-skills`, branch `main`) and it is **public**. Run every git command there, whatever folder the session is in. If that folder is missing (a chat or cloud session), say this needs Claude Code on Frank's Mac and stop.

## Steps

1. Check that `origin` is the remote above and the branch is `main`; if not, stop. Run `git status -sb` and `git ls-remote --heads origin`. If `origin` has a `main` branch, run `git pull --ff-only`. If the pull fails, show the error and stop.
2. Find Frank's own skills:
   - Saved to his Claude account: in each `~/.claude/skills/synced/*/manifest.json`, the entries with `"isOwn": true`. The folder next to the manifest has the same name. If there is no such file, search `~/.claude` and `~/Library/Application Support/Claude` for a `manifest.json` that contains `"isOwn"`.
   - Made on this computer: folders in `~/.claude/skills/` with a `SKILL.md`, except `synced`. Copy only those already in this repo. The others may be downloaded, so skip them and list them in the report.
   - Leave out plugin skills, skills that have their own repo (such as `image-skill`), and every skill that `git check-ignore -q skills/<name>/` matches. Frank keeps those private.
3. Copy each one: `rsync -a --delete <source>/ skills/<name>/`. On any run after the first commit, skip a skill with uncommitted edits in `skills/<name>/` and report it, because the copy would overwrite them. A skill that is in the repo but no longer found stays in the repo.
4. If `upload-skills` was copied from his Claude account, delete the repo's older copy in `.claude/skills/upload-skills/`, so there is only one.
5. Update the table in `README.md`: one row per skill in `skills/`, with a short description in plain words.
6. Stage only `skills/` (without the skills skipped in step 3), `README.md`, `.gitignore` and `.claude/skills/upload-skills/` (including its deletion). Read all of `git diff --cached`. Look for API keys, tokens, passwords, email addresses, home folder paths with a username, and private facts about Frank or his family. His first name is fine. If you find any, unstage everything, show what you found and stop: pushed text stays public.
7. If nothing is staged and no local commit is waiting to be pushed, say so and stop. Otherwise commit what is staged and run `git push -u origin main`.
8. Report in a few lines: what was added or updated, what was skipped and why, and the commit link.

## Commit message

Write it from the diff, not from a template. Say what changed in the skill, not that files changed.

- Subject: imperative, under 72 characters, naming the skill. `Add clean-ponytail-board skill`, or `clean-ponytail-board: merge renamed projects`. Never `Update skills`.
- Several skills changed: a subject that covers them, then one bullet per skill in the body.

## Rules

- Ask nothing on a normal run. Stop only where a step says so.
- Never force-push, and never use `git add -f`.
- If the push fails, show the error. The commit stays on this computer, so nothing is lost, and the next run pushes it.
- If Frank edited a skill here in the repo, that does not change the skill Claude uses. Tell him so.
