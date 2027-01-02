# franks-skills

Custom [Claude](https://claude.com) skills I made, packaged as two plugins in one marketplace.

To install, add `R-Twofold-Studio/franks-skills` as a marketplace on the Plugins page in Claude, then install one or both plugins.

## franks-skills: running Claude itself

Setup audits, finding and judging skills, prompts, response styles, research notes, and publishing this repo.

| Skill | What it does |
|---|---|
| [clean-ponytail-board](plugins/franks-skills/skills/clean-ponytail-board/SKILL.md) | Cleans up the ponytail board in Claude Code: refiles misplaced sessions and merges renamed projects |
| [detox](plugins/franks-skills/skills/detox/SKILL.md) | Audits a Claude setup (chats, memory, skills, connectors, scheduled tasks) and builds a checklist page; changes only what you tick. Not made by me |
| [find-skills](plugins/franks-skills/skills/find-skills/SKILL.md) | Finds the best existing skill for a task you describe: checks what you already have, searches skills.sh and the official plugin marketplace, then ranks picks by fit and trust with install commands. Search logic based on [vercel-labs/skills](https://github.com/vercel-labs/skills) |
| [interview-me](plugins/franks-skills/skills/interview-me/SKILL.md) | Interviews you one question at a time, then hands back a ready-to-paste prompt (job, why, guardrails, done means). Not made by me |
| [research-library](plugins/franks-skills/skills/research-library/SKILL.md) | Saves deep research as sourced, dated notes written for Claude to read, and looks them up before answering "what do pros do" or best-practice questions |
| [response-styles](plugins/franks-skills/skills/response-styles/SKILL.md) | Lists, tunes, researches and A/B-compares how Claude answers in each scenario (explain, teach, fix, feedback...) and saves them as preferences |
| [session-review](plugins/franks-skills/skills/session-review/SKILL.md) | Grades how well you used AI in a chat, Claude Code session or project: scores each message, the overall approach and token use, with exact fixes |
| [skill-judge](plugins/franks-skills/skills/skill-judge/SKILL.md) | Proposes 3+ different fixes for a skill, has a fresh-context judge score them blind against the original on cost, speed and accuracy, then keeps it, picks one or combines them |
| [upload-skills](plugins/franks-skills/skills/upload-skills/SKILL.md) | Checks, commits and pushes changes to this repo. Set up for my Mac, so change the folder and remote to use it for yours |

## franks-studio: making things and working with media

Project plans, desktop apps, visual styles, scale tank models, and reading or watching videos.

| Skill | What it does |
|---|---|
| [artifact-to-mac-app](plugins/franks-studio/skills/artifact-to-mac-app/SKILL.md) | Turns a Claude artifact into an installable desktop app: install button, Mac-style window, menus, and a macOS-style icon (shows 2-3 concepts first) |
| [frank-plan](plugins/franks-studio/skills/frank-plan/SKILL.md) | Turns a project idea into a build-ready plan you confirm first: MVP scope, stack pick with reasons, architecture, mockups, a one-command test plan, small milestones, and CLAUDE.md/SPEC/PLAN files for Claude Code |
| [extract-aesthetic](plugins/franks-studio/skills/extract-aesthetic/SKILL.md) | Extracts a visual style from real examples and writes a guide to recreate it, tested with a cheap Contrast climb, a blind forced-choice Certify and a 3-minute check by you. A leaner fork of Charles's charles-extract-aesthetic |
| [scale-tank](plugins/franks-studio/skills/scale-tank/SKILL.md) | Models the exterior of a real tank to scale in Blender from photos, drawings and data sheets, then measures the error in inches on photos it never used. Tested on the M3A1 Stuart and M24 Chaffee |
| [style-recipe](plugins/franks-studio/skills/style-recipe/SKILL.md) | Extracts a style from reference images, iterates on what you dislike, and saves the approved look to an Obsidian vault as a recipe an AI can reproduce |
| [watch](plugins/franks-studio/skills/watch/SKILL.md) | Watches a video (URL or file) and answers with timestamps: Gemini watches it with a free key, or it pulls frames and captions for Claude. A leaner recreation of [bradautomates/claude-video](https://github.com/bradautomates/claude-video)'s watch skill (MIT) |
| [youtube-transcript](plugins/franks-studio/skills/youtube-transcript/SKILL.md) | Grabs a YouTube video's transcript in the built-in browser with one script instead of clicking around |
