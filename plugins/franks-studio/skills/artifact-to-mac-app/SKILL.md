---
name: artifact-to-mac-app
description: Turn a Claude artifact into an installable desktop app (Mac/Windows/Linux) with a proper macOS-style app icon. Sets up the desktop capability (if not already), an Install/Open button, a Mac-style window, app menu and Dock badge, and designs the icon following current macOS icon principles, showing 2-3 concepts first. Use whenever the user wants to make an artifact an app, "install it as an app", put it in the Dock, give an artifact or app an icon, or redo an artifact app's icon, even if they don't say "desktop capability".
disable-model-invocation: true
---

# Artifact → Mac app

Goal: an artifact page that installs as a desktop app from the Claude desktop app, looks at home on a Mac, and has a good icon of its own. You can't install it for the user: installing is always their click (the in-page button or "Install as app" in the artifact's menu). Do everything up to that click.

Files in this skill:
- `references/icon-design.md`: macOS icon rules and the review checklist. Read it before designing.
- `references/app-shell.md`: the code to add to the page, and the declaration/publish order. Read it before editing the page.
- `assets/icon-template.svg`: the icon base (shape, padding, shadow, quiet glass). Copy it for every concept.
- `scripts/icon_tool.py`: `sheet` (concept comparison and small-size check) and `export` (final PNG + data URL under 256 KB). Needs `rsvg-convert` and Pillow.

## 1. Find the artifact and see what's already there
- Get the artifact: a link the user gave, one made earlier in the chat, or `list_artifacts` (ask which one if it's unclear). Read it with `read_artifact` (multi-file: `list_files` and `read_file` for index.html) and `read_declaration`.
- This works for hand-built HTML page artifacts. An artifact made from a type (Slides, Docs, Sheets, …) has no page you can edit; say so and stop.
- Check what's already done, and do only what's missing:
  - `desktop` in the declaration?
  - `dock.setIcon` in the code, and is the icon any good?
  - an Install/Open button?
  - window options and app menu?
- If an icon already exists, ask whether to redesign it rather than assuming.

## 2. Ask about extras (one question)
Use AskUserQuestion (multi-select) for extras that need a permission: global hotkey, menu bar item, notifications, file/command access. Suggest only the ones that fit what this app does, and say why in each option's description. "None" is a fine answer. For file/command access, the option text should say it lets the app change files and run commands without asking, and only works on artifacts from their own org.

You can ask this together with the icon pick in step 3 if the concepts are ready, to save a round trip.

## 3. Design the icon: 2-3 concepts first
Read `references/icon-design.md`. Then:
1. Work out what the app is about from its page (title, main feature, accent color). Write 2-3 genuinely different concepts: different focal objects or metaphors, not three color swaps of one idea.
2. For each, copy `assets/icon-template.svg` to a working folder (e.g. `icon-work/concept-a.svg`) and edit only the background stops and the FOREGROUND group. Keep the body path, shadow, sheen and rim as they are, because they carry the macOS shape and padding.
3. Render the comparison sheet:
   `python3 <skill>/scripts/icon_tool.py sheet icon-work/concept-*.svg -o icon-work/sheet.png`
4. Look at the sheet yourself (Read the PNG) and run the checklist from icon-design.md. Fix obvious failures (mushy at 32 px, unreadable in gray, thin lines, off-center) **before** the user sees it. They should choose between good options, not debug them.
5. Send the sheet with SendUserFile and ask which concept to use (AskUserQuestion: one option per concept with a one-line description, plus "Mix or change"). If nobody is there to answer, pick the strongest, say which, and carry on.
6. Apply any feedback, re-render the sheet for the chosen icon, and check it once more.
7. Export:
   `python3 <skill>/scripts/icon_tool.py export icon-work/final.svg -o icon-work/icon.png`
   This writes `icon.dataurl.txt`, the string for `APP_ICON`.

## 4. Wire the page
Read `references/app-shell.md` and add:
- **Install/Open button** in the page's existing header or toolbar, in the page's own button style. It's hidden where install isn't possible and inside the app itself.
- **App shell script**: icon (also as favicon), `in-app` class, window options, app menu.
- **Mac-style window**: `hiddenInset` title bar, traffic-light padding and a drag region on the page's own top bar, matching `backgroundColor`. Use vibrancy only if the page has a sidebar or a plain neutral background.
- **App menu**: `editMenu` + `windowMenu`, plus a menu for the page's real commands (things that already exist as buttons: New, Refresh, Export…) with sensible Cmd shortcuts. Don't invent features for the menu. Before wiring a menu item to an existing button, check that the button actually works in an artifact: `prompt()`, `alert()` and `confirm()` open nothing there, so a button built on them is dead. Replace that dialog with a small inline field or confirm step in the page's own style, and mention the fix.
- **Dock badge**: only if the app has a natural count (unread, due today). Otherwise skip it and don't mention it.
- **Extras** the user chose, with the manifest tag listing exactly their permissions. Ask for permission from a click, and handle "denied".
- Make sure `<title>` is a good app name (short, ≤50 chars, not another app's name).

Keep the page's design and behavior otherwise unchanged. This is wiring, not a redesign. Wrap new calls in `.catch` so the page keeps working in the browser and the mobile apps, where `desktop` is limited or null.

## 5. Declare and publish
Follow the order in app-shell.md section 6: merge `desktop: {}` into the existing declaration, declare first for an existing artifact, then publish (prefer `edit_version`; pass `shared_live` when the artifact is shared). Re-read the published version to check that the icon data URL and script made it in.

## 6. Tell the user
Short:
- what you set up, and which icon you used
- how to install: the **Install as app** button on the page, or "Install as app" in the artifact's menu in the Claude desktop app
- any extras that will ask for permission on first use
- anything you skipped (e.g. no badge because nothing to count)

Send the final `icon.png` too, so they have the icon file.
