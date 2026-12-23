---
name: "clean-ponytail-board"
description: "Clean up the ponytail board: refile spare-* and scratch-* sessions and merge renamed projects. Use only when Frank types /clean-ponytail-board or asks to clean up the ponytail board. Claude Code only."
disable-model-invocation: true
---

# Clean ponytail board

The ponytail board names a session's project once, at session start. The desktop app sometimes starts a session in a placeholder folder (`spare-XXXXXX`) and moves it afterwards, so the row stays filed under the placeholder. This skill moves those rows to the project the session's transcript shows, and merges a spare row that already has a twin in its real project.

Three more cases:

- **No project at all.** Spare and scratch sessions that never reached a project, and spares under 30 seconds with no transcript left, go to one shared `no-project` row. The board lists every project name it finds and has no hide option, so one shared row is the closest to hidden that keeps them in the totals.
- **Time hint.** If such a session started between two sessions of the same project, each within a day, the script leaves it and prints that project as a hint for Frank to confirm.
- **Renamed project.** The board knows a project only by its folder name, so a renamed folder shows up twice. `--rename OLD=NEW` moves all rows of the old name to the new one.

It needs `~/.claude/projects` and `~/.config/ponytail/band` on Frank's own computer. If either is missing (a cloud or chat session), say so and stop.

## Steps

1. Write the script below, unchanged, to a new temporary folder as `fix_spares.py`.
2. Run `python3 fix_spares.py`. This is a preview and changes nothing.
3. Show Frank the preview as a short table: session name, current label, new project, note. List the skipped rows and why, with any hint. If nothing can move and no row has a hint, say so and stop. If Frank says a project was renamed, add `--rename OLD=NEW` (the current folder name is NEW; repeatable) from the first preview on.
4. Ask once whether to apply, and for each hint whether the row belongs to that project or to `no-project`. If he corrects a project, or knows where a row without a transcript belongs, add `--set ID=project` (ID is the 8 characters shown; repeatable) and preview again. `--set ID=no-project` files a skipped row there, and `--set` also takes a row back out of `no-project`.
5. After his yes, run the same command, with the same `--set` and `--rename` options, plus `--apply`.
6. Report how many rows moved or merged, what was skipped and the backup path. Tell him to click **Board** to rebuild the page.

## Rules

- Never guess a project from a session's title. Only an existing row for the same session, the transcript or Frank decides. A short session with a known project goes to that project, not to `no-project`.
- A hint is not proof: two projects in one evening can make it wrong. Never turn it into `--set` without Frank's yes for that row.
- Never guess a rename from similar names. Use `--rename` only for a pair Frank named.
- Don't delete rows to tidy the sidebar: the totals would lose them, and `/ponytail band import` can bring them back.
- A row noted as a duplicate is the same session counted twice on the board. Applying merges them into one row with the higher of each total, so board totals go down. Tell Frank which rows these are.
- Never move a row marked as open: ponytail rewrites it every turn, which would create a duplicate. He can close that session and run this again.
- A row of 30 seconds or more without a transcript stays where it is until Frank says where it belongs.
- Don't edit the ponytail plugin or the transcripts.
- If the script fails, show the error. Don't move rows by hand.
- To undo, copy the CSVs from the backup folder back into the `band` folder, and delete any project CSV that the run created.

## Script

```python
import argparse, csv, json, os, re, shutil, subprocess, tempfile, time
from collections import Counter
from pathlib import Path

HOME = Path.home()
CLAUDE = Path(os.environ.get("CLAUDE_CONFIG_DIR") or HOME / ".claude")
BAND = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config") / "ponytail" / "band"
PLACEHOLDER = re.compile(r"^(spare-[A-Za-z0-9]{6}|scratch-\d{4}-\d\d-\d\d-\w+)$")
TEMP = ("/tmp/", "/private/tmp/", "/var/folders/", "/private/var/folders/")
RECENT = 10 * 60  # seconds
NO_PROJECT = "no-project"  # one shared board row for sessions without a project
SHORT = 0.5  # agent minutes
DAY = 24 * 60 * 60 * 1000  # milliseconds, as in the row keys


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        header = reader.fieldnames or []
    if "key" not in header or "project" not in header:
        raise ValueError(f"{path.name} is not a ponytail ledger")
    return header, rows


def write_csv(path, header, rows):
    # Replace in one step, so an interrupted run never leaves half a file.
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, header, restval="", lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    os.replace(tmp, path)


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


def project_root(cwd):
    """The main repo for a folder (worktrees and subfolders included), or None."""
    root = cwd.split("/.claude/worktrees/")[0].rstrip("/")
    if not root or Path(root) == HOME or (root + "/").startswith(TEMP):
        return None
    if any(PLACEHOLDER.match(part) for part in Path(root).parts):
        return None
    if os.path.isdir(root):
        git = subprocess.run(
            ["git", "-C", root, "rev-parse", "--path-format=absolute", "--git-common-dir"],
            capture_output=True, text=True)
        common = git.stdout.strip()
        if git.returncode == 0 and common.endswith("/.git") and Path(common).parent != HOME:
            root = str(Path(common).parent)
    return root


def find_project(row):
    """(root, note) from the transcript; root is None when it cannot be told."""
    sid = row["key"][:8]
    files = list((CLAUDE / "projects").glob(f"*/{sid}*.jsonl"))
    if not files:
        if row.get("agent_minutes") and number(row, "agent_minutes") < SHORT:
            return NO_PROJECT, "under 30 seconds, no transcript"
        return None, "no transcript (probably expired)"
    if len({f.name for f in files}) > 1:
        return None, "several sessions share this ID"
    if any(time.time() - f.stat().st_mtime < RECENT for f in files):
        return None, "open or used in the last 10 minutes"
    cwds = Counter()
    for f in files:
        with open(f, encoding="utf-8", errors="replace") as lines:
            for line in lines:
                try:
                    cwd = json.loads(line).get("cwd")
                except (ValueError, AttributeError):
                    continue
                if isinstance(cwd, str):
                    cwds[cwd] += 1
    roots = Counter()
    for cwd, n in cwds.items():
        root = project_root(cwd)
        if root:
            roots[root] += n
    if not roots:
        return NO_PROJECT, "never left a placeholder, temp or home folder"
    root = roots.most_common(1)[0][0]
    notes = []
    if len(roots) > 1:
        others = ", ".join(Path(r).name for r in roots if r != root)
        notes.append(f"also worked in {others}: check this one")
    if not os.path.isdir(root):
        notes.append("folder no longer exists")
    return root, "; ".join(notes)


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


def ledger_name(project):
    return re.sub(r"[^A-Za-z0-9_.-]", "_", project) + ".csv"


def target(project):
    """(file, project name), reusing an existing ledger whatever its letter case."""
    want = ledger_name(project)
    for f in sorted(BAND.glob("*.csv")):
        if f.name.lower() == want.lower():
            rows = read_csv(f)[1]
            return f, (rows[0]["project"] if rows else project)
    return BAND / want, project


def number(row, col):
    try:
        return float(row.get(col) or 0)
    except ValueError:
        return 0.0


def merge(a, b):
    """One row for a session filed twice: the later copy, with the higher of each total."""
    # Cost only grows within a session. Some other counters restart when it is reopened,
    # and adding them could count a turn twice, so take the higher one.
    later = b if number(b, "cost_usd") >= number(a, "cost_usd") else a
    merged = dict(later)
    for col in ("turns", "agent_minutes", "tokens_total", "tokens_output"):
        merged[col] = max(a, b, key=lambda r: number(r, col)).get(col, "")
    return merged


def move(src, key, project):
    src_header, src_rows = read_csv(src)
    row = next(r for r in src_rows if r["key"] == key)
    dest, name = target(project)
    header, rows = read_csv(dest) if dest.exists() else (src_header, [])
    header = header + [c for c in src_header if c not in header]
    row = {**row, "project": name}
    twin = next((r for r in rows if r["key"] == key), None)
    if twin:
        row = merge(row, twin)
    write_csv(dest, header, [r for r in rows if r["key"] != key] + [row])
    # The row is safe in its new file before it leaves the old one.
    left = [r for r in src_rows if r["key"] != key]
    if left:
        write_csv(src, src_header, left)
    else:
        src.unlink()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--set", action="append", default=[], metavar="ID=project")
    ap.add_argument("--rename", action="append", default=[], metavar="OLD=NEW")
    args = ap.parse_args()
    chosen = {}
    for item in args.set:
        sid, sep, project = item.partition("=")
        if not sep or len(sid) != 8 or not project.strip() or PLACEHOLDER.match(project.strip()):
            ap.error(f"--set needs an 8-character ID and a real project name, got {item!r}")
        chosen[sid] = project.strip()
    if not BAND.is_dir() or not (CLAUDE / "projects").is_dir():
        raise SystemExit(f"Need both {BAND} and {CLAUDE / 'projects'} on this computer.")

    renames = {}  # old ledger file -> current project name
    for item in args.rename:
        old, _, new = item.partition("=")
        (old_file, _), (new_file, name) = target(old.strip()), target(new.strip())
        if not old_file.exists() or not new_file.exists() or old_file == new_file or PLACEHOLDER.match(name):
            ap.error(f"--rename needs two different projects that are on the board, got {item!r}")
        renames[old_file] = name
    if any(target(name)[0] in renames for name in renames.values()):
        ap.error("--rename: a project cannot be both an old and a new name")

    running = open_sessions()
    # A session that was reopened later can already have a row in its real project.
    filed = {}
    for f in BAND.glob("*.csv"):
        if not PLACEHOLDER.match(f.stem) and f.stem != NO_PROJECT:
            filed.update((row["key"], renames.get(f, row["project"])) for row in read_csv(f)[1])
    moves, skipped, seen = [], [], set()
    for src in sorted(BAND.glob("*.csv")):
        shared = src.stem == NO_PROJECT
        if not PLACEHOLDER.match(src.stem) and not shared and src not in renames:
            continue
        for row in read_csv(src)[1]:
            sid = row["key"][:8]
            if src not in renames:
                seen.add(sid)
            # A row stays in the shared project until Frank or a row in a real project says otherwise.
            if shared and sid not in chosen and row["key"] not in filed:
                continue
            label = f"{sid}  {row.get('name') or '(untitled)'}  [{src.stem}]"
            if sid in running or (not shared and time.time() - src.stat().st_mtime < RECENT):
                skipped.append((label, "open or used in the last 10 minutes"))
                continue
            if src in renames:
                project, note = renames[src], "renamed project"
                if any(r["key"] == row["key"] for r in read_csv(target(project)[0])[1]):
                    note += "; duplicate: already filed there, will merge"
            elif row["key"] in filed:
                project, note = filed[row["key"]], "duplicate: already filed there, will merge"
            elif sid in chosen:
                project, note = chosen[sid], "set by hand"
            else:
                root, note = find_project(row)
                if root in (None, NO_PROJECT) and not note.startswith("open"):
                    hint = time_hint(row["key"], filed)
                    if hint:
                        root = None
                        note += f"; HINT: the sessions before and after are both {hint} (--set {sid}={hint})"
                if root is None:
                    skipped.append((label, note))
                    continue
                project = Path(root).name
            project = renames.get(target(project)[0], project)
            if target(project)[0] == src:  # already there; moving a row onto itself would delete it
                continue
            moves.append((src, row["key"], project, label, note))
    unknown = set(chosen) - seen
    if unknown:
        raise SystemExit(f"No spare row has this ID: {', '.join(sorted(unknown))}. Nothing changed.")

    print(f"{'MOVING' if args.apply else 'WOULD MOVE'}: {len(moves)}")
    for _, _, project, label, note in moves:
        print(f"  {label} -> {target(project)[1]}" + (f"  ({note})" if note else ""))
    print(f"SKIPPED: {len(skipped)}")
    for label, why in skipped:
        print(f"  {label}: {why}")
    if not args.apply or not moves:
        print("Nothing changed.")
        return

    # Outside the band folder, so the board never reads it.
    backups = BAND.parent / "band-backups"
    backups.mkdir(exist_ok=True)
    backup = Path(tempfile.mkdtemp(prefix=time.strftime("%Y%m%d-%H%M%S-"), dir=backups))
    for f in BAND.glob("*.csv"):
        shutil.copy2(f, backup)
    print(f"Backup: {backup}")
    for src, key, project, _, _ in moves:
        move(src, key, project)
    print(f"Done: {len(moves)} moved.")


if __name__ == "__main__":
    main()
```
