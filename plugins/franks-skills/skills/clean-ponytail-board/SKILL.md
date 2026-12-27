---
name: "clean-ponytail-board"
description: "Clean up the ponytail board: refile spare-* and scratch-* sessions and merge renamed projects. Use only when Frank types /clean-ponytail-board or asks to clean up the ponytail board. Claude Code only."
disable-model-invocation: true
---

# Clean ponytail board

Since the update that groups sessions under projects (tested with ponytail 5.4.0), the board picks a session's project in this order:

1. The folder in the Claude desktop app's own record of the session. The board rereads it on every **Board** click, so editing the CSVs or the index cannot override it.
2. The board's index, `board-threads.json`, when the desktop record is gone.
3. The CSV row, when neither has a project.

So most spare and scratch sessions now file themselves, and the script leaves those alone. It fixes what is left:

- **Renamed project.** `--rename OLD=NEW` merges the old name into the new one. For sessions with a desktop record it puts a link (symlink) at the old folder's path, pointing to the current folder. Ponytail asks git for the real repo, follows the link and shows the current name. This survives later Board clicks and needs the current folder to be a git repo. Other sessions are moved in the index and CSV.
- **Leftover spare or scratch row.** It goes to the project its transcript shows. If it never reached a project, or ran under 30 seconds with no transcript, it goes to `No project`, the board's own name for these.
- **Time hint.** If such a session started between two sessions of the same project, each within a day, the script leaves it and prints that project as a hint for Frank to confirm.

It needs `~/.claude/projects` and `~/.config/ponytail/band` on Frank's own computer. If either is missing (a cloud or chat session), say so and stop.

## Known renames

The current folder is `learn-anyway`. It was `cramlab` and `braincell` before. Frank confirmed these are one project. If the board shows either old name, use these from the first preview on:

`--rename cramlab=learn-anyway --rename braincell=learn-anyway`

Leave out a name that is no longer on the board, because the script refuses it.

## Steps

1. Ask Frank to click **Board** once, so the index is fresh.
2. Write the script below, unchanged, to a new temporary folder as `fix_board.py`.
3. Run `python3 fix_board.py`, with `--rename` for each known or newly named rename that is on the board. This is a preview and changes nothing. If it cannot find ponytail, add `--ponytail FOLDER` with the plugin's folder.
4. Show Frank the preview as short tables: rows to move (session name, current label, new project, note), links to create (old path, current folder), and skipped rows with the reason and any hint. If there is nothing to move or link and no hint, say so and stop.
5. Ask once whether to apply. Say that each link is a small shortcut left in his projects folder, and that deleting it splits the project again. For each hint, ask whether the row belongs to that project or to `No project`. For a correction add `--set "ID=project"` (ID is the 8 characters shown; repeatable) and preview again. `--set` also takes a row out of `No project`.
6. After his yes, run the same command with the same options plus `--apply`.
7. Report what was moved, linked, skipped or failed, and the backup path. Tell him to click **Board** to rebuild the page.

## Rules

- Never guess a project from a session's title. Only the board's own data, the transcript or Frank decides.
- A hint is not proof. Never turn it into `--set` without Frank's yes for that row.
- Never guess a rename from similar names. Use `--rename` only for a known rename above or a pair Frank named.
- If a link is refused because the old folder still exists, never move or delete that folder. Tell Frank.
- If the current folder is not a git repo, the merge cannot work. Tell Frank, and don't run `git init` without his yes.
- Don't edit the desktop app's session records, the ponytail plugin or the transcripts.
- Don't delete rows to tidy the sidebar: the totals would lose them.
- Rows the board lists under Unassigned have no confirmed chat. Moving them changes their project name, not that section.
- If the script fails, show the error. Don't move rows by hand.
- To undo, copy the CSVs and `board-threads.json` from the backup folder back into the `band` folder, delete any project CSV that the run created, and remove the links listed in the backup's `links.txt` with `unlink` (never `rm -r`).

## Script

```python
import argparse, csv, json, os, re, shutil, subprocess, sys, tempfile, time
from collections import Counter
from pathlib import Path

HOME = Path.home()
CLAUDE = Path(os.environ.get("CLAUDE_CONFIG_DIR") or HOME / ".claude")
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config")
BAND = CONFIG / "ponytail" / "band"
INDEX = BAND / "board-threads.json"
DESKTOP = (HOME / "Library" / "Application Support" if sys.platform == "darwin" else CONFIG) / "Claude" / "claude-code-sessions"
PLACEHOLDER = re.compile(r"^(spare-[A-Za-z0-9]{6}|scratch-\d{4}-\d\d-\d\d-\w+)$")
TEMP = ("/tmp/", "/private/tmp/", "/var/folders/", "/private/var/folders/")
RECENT = 10 * 60  # seconds
NO_PROJECT = "No project"  # the board's own name for sessions without a project
SHORT = 0.5  # agent minutes
DAY = 24 * 60 * 60 * 1000  # milliseconds, as in the row keys
# Edits the board's index under ponytail's own lock.
PATCH = """const { updateLedger } = require(process.argv[1]);
const names = JSON.parse(process.argv[3]);
updateLedger(process.argv[2], text => {
  const index = JSON.parse(text);
  for (const id in names) if (index[id]) index[id].project = names[id];
  return JSON.stringify(index);
}, 0o600);"""


def ledger_script(given):
    """ponytail's own ledger writer, from the newest installed version that can move a row."""
    found = []
    for f in Path(given or CLAUDE / "plugins").expanduser().rglob("hooks/band/ledger.js"):
        if "adoptTask" in f.read_text(encoding="utf-8"):
            try:
                info = json.loads((f.parents[2] / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                info = {}
            found.append(([int(n) for n in re.findall(r"\d+", info.get("version", ""))], str(f)))
    if not found:
        raise SystemExit("Found no ponytail with the new board. Update it, or pass its folder with --ponytail.")
    return max(found)[1]


def open_sessions():
    """Session ids that a running Claude Code process has registered."""
    ids = set()
    for f in (CLAUDE / "sessions").glob("*.json"):
        try:
            info = json.loads(f.read_text(encoding="utf-8"))
            pid = int(info.get("pid") or f.stem)
            if pid <= 0:
                continue
            os.kill(pid, 0)  # signal 0 only checks that the process exists
        except PermissionError:
            pass
        except (OSError, ValueError, AttributeError, TypeError):
            continue
        ids.add(str(info.get("sessionId", ""))[:8])
    return ids


def transcripts(sid):
    return list((CLAUDE / "projects").glob(f"*/{sid}*.jsonl"))


def repo_root(cwd):
    """The main repo for a folder, worktrees included. Same rule as ponytail's projectOf."""
    root = re.split(r"/\.claude/worktrees/", cwd)[0].rstrip("/") or cwd
    if os.path.isdir(root):
        git = subprocess.run(
            ["git", "-C", root, "rev-parse", "--path-format=absolute", "--git-common-dir"],
            capture_output=True, text=True)
        common = git.stdout.strip()
        if git.returncode == 0 and common.endswith("/.git"):
            root = str(Path(common).parent)
    return root


def desktop_folders():
    """Session id -> folder from the desktop app's records. The board trusts these over the CSVs."""
    folders = {}
    for f in DESKTOP.glob("*/*/*.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            if f.stem == d["sessionId"] and d.get("recordKind", "ccd") == "ccd" and d["cliSessionId"] and d["cwd"]:
                folders[d["cliSessionId"]] = d["cwd"]
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            continue
    return folders


def find_project(row):
    """(project, note) from the transcript; project is None when it cannot be told."""
    files = transcripts(row["key"][:8])
    if not files:
        if row.get("agent_minutes") and float(row["agent_minutes"]) < SHORT:
            return NO_PROJECT, "under 30 seconds, no transcript"
        return None, "no transcript (probably expired)"
    if len({f.name for f in files}) > 1:
        return None, "several sessions share this ID"
    roots = Counter()
    for f in files:
        with open(f, encoding="utf-8", errors="replace") as lines:
            for line in lines:
                try:
                    cwd = json.loads(line).get("cwd")
                except (ValueError, AttributeError):
                    continue
                if isinstance(cwd, str):
                    roots[cwd] += 1
    real = Counter()
    for cwd, n in roots.items():
        root = repo_root(cwd)
        if Path(root) != HOME and not (root + "/").startswith(TEMP) and not any(map(PLACEHOLDER.match, Path(root).parts)):
            real[Path(root).name] += n
    if not real:
        return NO_PROJECT, "never left a placeholder, temp or home folder"
    project = real.most_common(1)[0][0]
    others = ", ".join(p for p in real if p != project)
    return project, f"also worked in {others}: check this one" if others else ""


def time_hint(key, filed):
    """The project of the sessions just before and after this one, if both agree, or None."""
    def start(k):
        return int(k.rpartition("-")[2])
    before = max((k for k in filed if start(k) <= start(key)), key=start, default=None)
    after = min((k for k in filed if start(k) > start(key)), key=start, default=None)
    if before is None or after is None or filed[before] != filed[after]:
        return None
    near = start(key) - start(before) <= DAY and start(after) - start(key) <= DAY
    return filed[before] if near else None


def plan_link(old_root, new, folders):
    """(target, problem) for a link from a renamed folder's old path to the current repo."""
    if os.path.lexists(old_root):
        return None, "that folder still exists, so it was not renamed"
    parent = os.path.dirname(old_root)
    if not os.path.isdir(parent):
        return None, "the folder that held it is gone"
    places = [*folders.values(), os.path.join(parent, new)]
    targets = {os.path.realpath(r) for r in map(repo_root, places)
               if os.path.basename(r) == new and os.path.isdir(os.path.join(r, ".git"))}
    if len(targets) != 1:
        return None, f"found {len(targets)} git repos named {new}, need exactly 1"
    return targets.pop(), None


def pairs(ap, items, flag):
    out = {}
    for item in items:
        left, _, right = (part.strip() for part in item.partition("="))
        if not left or not right or left == right or PLACEHOLDER.match(right):
            ap.error(f"{flag} needs two different values and a real project name, got {item!r}")
        out[left] = right
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--set", action="append", default=[], metavar="ID=project")
    ap.add_argument("--rename", action="append", default=[], metavar="OLD=NEW")
    ap.add_argument("--ponytail", metavar="FOLDER", help="ponytail's plugin folder, if it is not found")
    args = ap.parse_args()
    chosen, renames = pairs(ap, args.set, "--set"), pairs(ap, args.rename, "--rename")
    if set(renames) & set(renames.values()):
        ap.error("--rename: a project cannot be both an old and a new name")
    if not BAND.is_dir() or not (CLAUDE / "projects").is_dir():
        raise SystemExit(f"Need both {BAND} and {CLAUDE / 'projects'} on this computer.")
    ledger = ledger_script(args.ponytail)

    folders = desktop_folders()
    index = json.loads(INDEX.read_text(encoding="utf-8")) if INDEX.exists() else {}
    names = {cwd: NO_PROJECT if "/Claude/scratch-workspaces/" in cwd else os.path.basename(repo_root(cwd))
             for cwd in set(folders.values())}
    rows = []  # (row, full session id, project the board shows, where that name comes from)
    for f in sorted(BAND.glob("*.csv")):
        with open(f, encoding="utf-8", newline="") as lines:
            for row in csv.DictReader(lines):
                session = row["key"].rpartition("-")[0]
                full = [i for i in {*folders, *index} if i == session or (len(session) == 8 and i.startswith(session))]
                sid = full[0] if len(full) == 1 else session
                if sid in folders:
                    shown = (names[folders[sid]], "desktop")
                elif index.get(sid, {}).get("project"):
                    shown = (index[sid]["project"], "index")
                else:
                    shown = (row["project"], "csv")
                rows.append((row, sid, *shown))
    on_board = {shown for _, _, shown, _ in rows}
    for old, new in renames.items():
        if old not in on_board or new not in on_board:
            ap.error(f"--rename: {old!r} and {new!r} must both be on the board now: {', '.join(sorted(on_board))}")
    unknown = set(chosen) - {row["key"][:8] for row, *_ in rows}
    if unknown:
        ap.error(f"--set: no row has this ID: {', '.join(sorted(unknown))}")

    running = open_sessions()
    filed = {row["key"]: renames.get(shown, shown) for row, _, shown, _ in rows
             if not PLACEHOLDER.match(shown) and shown != NO_PROJECT}
    moves, links, skipped = [], {}, []
    for row, sid, shown, source in rows:
        key, short = row["key"], row["key"][:8]
        if shown not in renames and not PLACEHOLDER.match(shown) and not (shown == NO_PROJECT and short in chosen):
            continue
        label = f"{short}  {row.get('name') or '(untitled)'}  [{shown}]"
        if source == "desktop":
            if shown not in renames:
                skipped.append((label, "the desktop app itself files it there"))
                continue
            old_root = re.split(r"/\.claude/worktrees/", folders[sid])[0].rstrip("/")
            if old_root not in links:
                links[old_root] = (renames[shown], *plan_link(old_root, renames[shown], folders), [])
            links[old_root][3].append(label)
            continue
        if short in running or any(time.time() - f.stat().st_mtime < RECENT for f in transcripts(short)):
            skipped.append((label, "open or used in the last 10 minutes"))
            continue
        if shown in renames:
            project, note = renames[shown], "renamed project"
        elif short in chosen:
            project, note = chosen[short], "set by hand"
        else:
            project, note = find_project(row)
            if project in (None, NO_PROJECT):
                hint = time_hint(key, filed)
                if hint:
                    project = None
                    note += f"; HINT: the sessions before and after are both {hint} (--set {short}={hint})"
            if project is None:
                skipped.append((label, note))
                continue
            project = renames.get(project, project)
        # Reuse the board's spelling, so a different letter case does not split a project.
        project = next((p for p in sorted(on_board) if p.lower() == project.lower()), project)
        moves.append((key, sid, source, project, label, note))

    print(f"{'MOVING' if args.apply else 'WOULD MOVE'}: {len(moves)}")
    for *_, project, label, note in moves:
        print(f"  {label} -> {project}" + (f"  ({note})" if note else ""))
    good = {root: link for root, link in links.items() if link[1]}
    print(f"{'LINKING' if args.apply else 'WOULD LINK'}: {len(good)}")
    for root, (new, to, _, labels) in good.items():
        print(f"  {root} -> {to}  (shows these under {new})")
        for label in labels:
            print(f"    {label}")
    for root, (_, _, problem, labels) in links.items():
        if problem:
            skipped += [(label, f"cannot link {root}: {problem}") for label in labels]
    print(f"SKIPPED: {len(skipped)}")
    for label, why in skipped:
        print(f"  {label}: {why}")
    if not args.apply or not (moves or good):
        print("Nothing changed.")
        return

    # Outside the band folder, so the board never reads it.
    backups = BAND.parent / "band-backups"
    backups.mkdir(exist_ok=True)
    backup = Path(tempfile.mkdtemp(prefix=time.strftime("%Y%m%d-%H%M%S-"), dir=backups))
    for f in [*BAND.glob("*.csv"), *BAND.glob(INDEX.name)]:
        shutil.copy2(f, backup)
    (backup / "links.txt").write_text("".join(f"{root}\n" for root in good), encoding="utf-8")
    print(f"Backup: {backup}")

    failed = 0
    patches = {}
    for key, sid, source, project, label, _ in moves:
        # ponytail moves the row itself: its lock, its columns, and it refuses to drop a conflicting copy.
        file = BAND / (re.sub(r"[^A-Za-z0-9_.-]", "_", project) + ".csv")
        session, _, start = key.rpartition("-")
        request = {"read": True, "claimLegacy": True, "file": str(file), "key": key,
                   "legacyKey": f"{session[:8]}-{start}", "project": project}
        done = subprocess.run(["node", ledger], input=json.dumps(request), capture_output=True, text=True)
        if done.returncode:
            failed += 1
            print(f"FAILED {label}: {done.stderr.strip()}")
        elif source == "index":
            patches[sid] = project
    if patches:
        subprocess.run(["node", "-e", PATCH, ledger, str(INDEX), json.dumps(patches)], check=True)
    for root, (new, to, _, _) in good.items():
        os.symlink(to, root)
        if os.path.basename(repo_root(root)) != new:
            os.unlink(root)
            failed += 1
            print(f"FAILED link {root}: git does not lead to {new}. Removed it again.")
    print(f"Done, {failed} failed.")
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
```
