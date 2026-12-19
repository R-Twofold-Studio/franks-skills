#!/usr/bin/env python3
"""Summarize Claude Code session transcripts (.jsonl) for grading.

Usage: python session_stats.py <file.jsonl | folder> [--max-prompt-chars 600]

Claude Code keeps sessions in ~/.claude/projects/<project-folder>/<session-id>.jsonl.
Prints, per session: the human prompts in order (with tool calls each one
triggered), token usage, model switches, likely correction loops, and cache misses.
"""
import json, sys, re
from pathlib import Path

CORRECTION = re.compile(r"^\s*(no\b|nope|still\b|that'?s (wrong|not)|wrong|again|try again|you (forgot|didn'?t|missed)|not what i|doesn'?t work|it'?s broken|same (error|issue))", re.I)


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return ""


def is_tool_result(content):
    return isinstance(content, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content)


def summarize(path, max_chars):
    prompts, models, usage = [], [], {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}
    cur = None
    for line in path.read_text(errors="replace").splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if e.get("isSidechain"):
            continue  # subagent traffic; counted separately by Claude Code
        msg = e.get("message") or {}
        if e.get("type") == "user" and not is_tool_result(msg.get("content")):
            t = text_of(msg.get("content")).strip()
            if not t or t.startswith("<local-command") or t.startswith("<command-"):
                if "/clear" in t or "/compact" in t or "/model" in t:
                    prompts.append({"text": t[:80], "tools": 0, "meta": True})
                continue
            cur = {"text": t, "tools": 0, "meta": False}
            prompts.append(cur)
        elif e.get("type") == "assistant":
            m = msg.get("model")
            if m and (not models or models[-1] != m):
                models.append(m)
            u = msg.get("usage") or {}
            usage["input"] += u.get("input_tokens", 0)
            usage["output"] += u.get("output_tokens", 0)
            usage["cache_read"] += u.get("cache_read_input_tokens", 0)
            usage["cache_write"] += u.get("cache_creation_input_tokens", 0)
            if cur and isinstance(msg.get("content"), list):
                cur["tools"] += sum(1 for b in msg["content"] if isinstance(b, dict) and b.get("type") == "tool_use")

    human = [p for p in prompts if not p["meta"]]
    corrections = [i for i, p in enumerate(human, 1) if CORRECTION.match(p["text"])]
    out = [f"## {path.name}",
           f"- human prompts: {len(human)} · tool calls: {sum(p['tools'] for p in human)} · "
           f"avg tool calls/prompt: {sum(p['tools'] for p in human) / max(len(human), 1):.1f}",
           f"- tokens: input {usage['input']:,} · output {usage['output']:,} · cache read {usage['cache_read']:,} · cache write {usage['cache_write']:,}",
           f"- models used (in order): {' -> '.join(models) or 'unknown'}" + ("  ⚠ switched mid-session" if len(models) > 1 else ""),
           f"- likely corrections at prompt #: {corrections or 'none'}" + ("  ⚠ 3+ corrections" if len(corrections) >= 3 else ""),
           "", "### Prompts"]
    n = 0
    for p in prompts:
        if p["meta"]:
            out.append(f"   · [command] {p['text']}")
            continue
        n += 1
        t = p["text"].replace("\n", " ")
        out.append(f"{n}. ({p['tools']} tool calls) {t[:max_chars]}{'…' if len(t) > max_chars else ''}")
    return "\n".join(out)


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    max_chars = 600
    if "--max-prompt-chars" in args:
        i = args.index("--max-prompt-chars")
        max_chars = int(args[i + 1])
        del args[i:i + 2]
    target = Path(args[0]).expanduser()
    files = sorted(target.glob("*.jsonl"), key=lambda f: f.stat().st_mtime) if target.is_dir() else [target]
    for f in files:
        print(summarize(f, max_chars), "\n")


if __name__ == "__main__":
    main()
