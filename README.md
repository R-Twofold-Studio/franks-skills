# franks-skills

Custom [Claude](https://claude.com) skills I made, packaged as a plugin.

| Skill | What it does |
|---|---|
| [artifact-to-mac-app](skills/artifact-to-mac-app/SKILL.md) | Turns a Claude artifact into an installable desktop app: install button, Mac-style window, menus, and a macOS-style icon (shows 2-3 concepts first) |
| [clean-ponytail-board](skills/clean-ponytail-board/SKILL.md) | Cleans up the ponytail board in Claude Code: refiles misplaced sessions and merges renamed projects |
| [detox](skills/detox/SKILL.md) | Audits a Claude setup (chats, memory, skills, connectors, scheduled tasks) and builds a checklist page; changes only what you tick. Not made by me |
| [extract-aesthetic](skills/extract-aesthetic/SKILL.md) | Extracts a visual style from real examples and writes a guide to recreate it, tested with a cheap Contrast climb, a blind forced-choice Certify and a 3-minute check by you. A leaner fork of Charles's charles-extract-aesthetic |
| [find-skills](skills/find-skills/SKILL.md) | Finds the best existing skill for a task you describe: checks what you already have, searches skills.sh and the official plugin marketplace, then ranks picks by fit and trust with install commands. Search logic based on [vercel-labs/skills](https://github.com/vercel-labs/skills) |
| [interview-me](skills/interview-me/SKILL.md) | Interviews you one question at a time, then hands back a ready-to-paste prompt (job, why, guardrails, done means). Not made by me |
| [research-library](skills/research-library/SKILL.md) | Saves deep research as sourced, dated notes written for Claude to read, and looks them up before answering "what do pros do" or best-practice questions |
| [response-styles](skills/response-styles/SKILL.md) | Lists, tunes, researches and A/B-compares how Claude answers in each scenario (explain, teach, fix, feedback...) and saves them as preferences |
| [session-review](skills/session-review/SKILL.md) | Grades how well you used AI in a chat, Claude Code session or project: scores each message, the overall approach and token use, with exact fixes |
| [skill-judge](skills/skill-judge/SKILL.md) | Proposes 3+ different fixes for a skill, has a fresh-context judge score them blind against the original on cost, speed and accuracy, then keeps it, picks one or combines them |
| [style-recipe](skills/style-recipe/SKILL.md) | Extracts a style from reference images, iterates on what you dislike, and saves the approved look to an Obsidian vault as a recipe an AI can reproduce |
| [upload-skills](skills/upload-skills/SKILL.md) | Checks, commits and pushes changes to this repo. Set up for my Mac, so change the folder and remote to use it for yours |
| [youtube-transcript](skills/youtube-transcript/SKILL.md) | Grabs a YouTube video's transcript in the built-in browser with one script instead of clicking around |

To install, add `R-Twofold-Studio/franks-skills` as a marketplace on the Plugins page in Claude, then install `franks-skills` from it.
