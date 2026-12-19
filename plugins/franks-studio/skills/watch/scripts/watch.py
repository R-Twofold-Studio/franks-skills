#!/usr/bin/env python3
"""Watch a video (URL or local file) and print a Markdown report for the agent.

Lean recreation of the `watch` skill from bradautomates/claude-video (MIT, (c) 2026 Bradley Bonanno):
https://github.com/bradautomates/claude-video. The Gemini request shape is adapted from its gemini.py.

Engines:
  gemini  Google's video model watches the whole video (picture + sound) and answers. Needs GEMINI_API_KEY.
  local   ffmpeg pulls timestamped frames, yt-dlp pulls captions; the agent reads both.

Standard library only. Needs ffmpeg/ffprobe (local engine), yt-dlp (any non-YouTube URL, or local engine on a URL).
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

CONFIG = Path.home() / '.config' / 'watch' / '.env'  # same file the original uses, so one key serves both
API = 'https://generativelanguage.googleapis.com'
YOUTUBE = re.compile(r'^https?://(?:(?:www\.|m\.|music\.)?youtube\.com/(?:watch\?\S*\bv=|shorts/|live/)|youtu\.be/)\S+$', re.I)
CAPS = {'transcript': 0, 'balanced': 60, 'dense': 150}
DEFAULT_Q = ('Give a thorough summary of this video: what is shown, any on-screen text or code, '
             'and what is said, in chronological order.')
SUFFIX = ('\n\nCite an MM:SS timestamp for every claim about a specific moment. Separate what is seen from '
          'what is heard when it matters. If the video does not show or say something, say so instead of guessing.')


# ---------- small helpers ----------

def seconds(text: str | None) -> float | None:
    """'90', '1:30' or '0:01:30' -> 90.0"""
    if text in (None, ''):
        return None
    total = 0.0
    for part in str(text).split(':'):
        total = total * 60 + float(part)
    return total


def clock(t: float) -> str:
    t = int(t)
    h, rest = divmod(t, 3600)
    m, s = divmod(rest, 60)
    return f'{h}:{m:02d}:{s:02d}' if h else f'{m:02d}:{s:02d}'


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def gemini_key() -> str:
    key = os.environ.get('GEMINI_API_KEY', '').strip()
    if not key and CONFIG.exists():
        for line in CONFIG.read_text().splitlines():
            if line.startswith('GEMINI_API_KEY='):
                key = line.split('=', 1)[1].strip().strip('"\'')
    return key


def is_url(source: str) -> bool:
    return source.startswith(('http://', 'https://'))


# ---------- captions ----------

def parse_vtt(text: str) -> list[tuple[float, str]]:
    """WebVTT or SRT -> [(start_seconds, line)], with auto-caption roll-up repeats removed."""
    cues, seen_last = [], ''
    stamp = re.compile(r'(\d+:)?(\d{1,2}):(\d{2})[.,](\d{3})\s*-->')
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        m = stamp.search(lines[i])
        if not m:
            i += 1
            continue
        start = int((m.group(1) or '0:')[:-1]) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4)) / 1000
        i += 1
        while i < len(lines) and lines[i].strip():
            line = re.sub(r'<[^>]+>', '', lines[i]).strip()
            if line and line != seen_last:  # YouTube auto-captions repeat each line in the next cue
                cues.append((start, line))
                seen_last = line
            i += 1
    return cues


def captions_for_url(url: str, work: Path) -> tuple[str, str] | None:
    """Return (vtt_text, source_label), preferring human captions over auto ones."""
    for flag, label in (('--write-subs', 'uploaded captions'), ('--write-auto-subs', 'auto captions')):
        run(['yt-dlp', '--skip-download', flag, '--sub-langs', 'en.*,en', '--sub-format', 'vtt/best',
             '--convert-subs', 'vtt', '-o', str(work / 'subs'), url])
        found = sorted(work.glob('subs*.vtt'))
        if found:
            return found[0].read_text(errors='replace'), label
    return None


def captions_for_file(path: Path, work: Path) -> tuple[str, str] | None:
    for ext in ('.vtt', '.srt', '.en.vtt', '.en.srt'):
        side = path.with_suffix(ext)
        if side.exists():
            return side.read_text(errors='replace'), f'sidecar {side.name}'
    out = work / 'embedded.vtt'
    if run(['ffmpeg', '-v', 'error', '-y', '-i', str(path), '-map', '0:s:0', str(out)]).returncode == 0 and out.exists():
        return out.read_text(errors='replace'), 'embedded subtitle track'
    return None


# ---------- frames ----------

def duration_of(video: Path) -> float:
    r = run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(video)])
    try:
        return float(r.stdout.strip())
    except ValueError:
        sys.exit(f'ffprobe could not read {video.name}: {r.stderr.strip()[:300]}')


def ffmpeg_frames(video: Path, out: Path, vf: str, start: float, end: float | None, prefix: str) -> list[tuple[float, Path]]:
    cmd = ['ffmpeg', '-hide_banner', '-y', '-ss', str(start)]
    if end is not None:
        cmd += ['-to', str(end)]
    # -ss before -i makes pts start at 0, so add `start` back; -fps_mode vfr keeps one file per selected frame.
    cmd += ['-i', str(video), '-vf', vf + ',showinfo', '-fps_mode', 'vfr', '-q:v', '4', str(out / f'{prefix}_%04d.jpg')]
    r = run(cmd)
    if r.returncode:
        sys.exit(f'ffmpeg failed: {r.stderr.strip()[-400:]}')
    times = [float(t) for t in re.findall(r'pts_time:([\d.]+)', r.stderr)]
    files = sorted(out.glob(f'{prefix}_*.jpg'))
    return [(start + t, f) for t, f in zip(times, files)]


def extract_frames(video: Path, out: Path, cap: int, width: int, start: float, end: float | None) -> list[tuple[float, Path]]:
    scale = f'scale={width}:-2'
    frames = ffmpeg_frames(video, out, f"select='eq(n\\,0)+gt(scene\\,0.3)',{scale}", start, end, 'scene')
    if len(frames) < min(8, cap):  # nearly static clip: scene cuts too sparse, sample evenly instead
        for _, f in frames:
            f.unlink()
        span = (end if end is not None else duration_of(video)) - start
        frames = ffmpeg_frames(video, out, f'fps={min(2.0, cap / max(span, 1)):.6f},{scale}', start, end, 'even')
    if len(frames) > cap:  # thin evenly down to the cap
        keep = {round(i * (len(frames) - 1) / (cap - 1)) for i in range(cap)} if cap > 1 else {0}
        for i, (_, f) in enumerate(frames):
            if i not in keep:
                f.unlink()
        frames = [fr for i, fr in enumerate(frames) if i in keep]
    return frames


def cue_frames(video: Path, out: Path, stamps: list[float], width: int) -> list[tuple[float, Path]]:
    result = []
    for i, t in enumerate(stamps):
        f = out / f'cue_{i:03d}.jpg'
        if run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', str(video), '-frames:v', '1',
                '-vf', f'scale={width}:-2', '-q:v', '3', str(f)]).returncode == 0 and f.exists():
            result.append((t, f))
    return result


def download(url: str, work: Path) -> Path:
    r = run(['yt-dlp', '-f', 'bv*[height<=720]+ba/b[height<=720]/b', '--merge-output-format', 'mp4',
             '-o', str(work / 'video.%(ext)s'), url])
    found = [p for p in work.glob('video.*') if p.suffix not in ('.part', '.ytdl')]
    if r.returncode or not found:
        sys.exit(f'yt-dlp download failed: {(r.stderr or r.stdout).strip()[-400:]}\n'
                 'Try updating yt-dlp (brew upgrade yt-dlp / pipx upgrade yt-dlp) and retry once.')
    return found[0]


# ---------- gemini ----------

def _call(method: str, url: str, key: str, data=None, headers=None, timeout=60.0):
    req = Request(url, data=data, method=method, headers={'x-goog-api-key': key, **(headers or {})})
    try:
        with urlopen(req, timeout=timeout) as resp:
            return dict(resp.headers), resp.read()
    except HTTPError as e:
        body = e.read().decode('utf-8', 'replace')[:400].replace(key, '[key]')
        hint = {401: 'check GEMINI_API_KEY', 403: 'check GEMINI_API_KEY', 429: 'rate-limited or out of quota'}.get(e.code, '')
        sys.exit(f'Gemini HTTP {e.code} {hint}: {body}\nNo local fallback was run; rerun with --engine local if wanted.')
    except (URLError, TimeoutError, OSError) as e:
        sys.exit(f'Could not reach Gemini ({e}). No local fallback was run; rerun with --engine local if wanted.')


def gemini_upload(path: Path, key: str) -> dict:
    size = path.stat().st_size
    mime = mimetypes.guess_type(path.name)[0] or 'video/mp4'
    headers, _ = _call('POST', f'{API}/upload/v1beta/files', key,
                       data=json.dumps({'file': {'display_name': 'watch-upload'}}).encode(),
                       headers={'X-Goog-Upload-Protocol': 'resumable', 'X-Goog-Upload-Command': 'start',
                                'X-Goog-Upload-Header-Content-Length': str(size),
                                'X-Goog-Upload-Header-Content-Type': mime, 'Content-Type': 'application/json'})
    session = {k.lower(): v for k, v in headers.items()}.get('x-goog-upload-url')
    if not session:
        sys.exit('Gemini Files API gave no upload URL.')
    with path.open('rb') as stream:
        _, body = _call('POST', session, key, data=stream, timeout=3600,
                        headers={'Content-Length': str(size), 'X-Goog-Upload-Offset': '0',
                                 'X-Goog-Upload-Command': 'upload, finalize'})
    info = json.loads(body)['file']
    for _ in range(450):  # up to ~15 minutes of processing
        if info.get('state') != 'PROCESSING':
            break
        time.sleep(2)
        info = json.loads(_call('GET', f"{API}/v1beta/{info['name']}", key)[1])
    if info.get('state') != 'ACTIVE':
        gemini_delete(info['name'], key)
        sys.exit(f"Gemini could not process the upload (state {info.get('state')}).")
    return {'name': info['name'], 'uri': info['uri'], 'mime_type': info.get('mimeType') or mime}


def gemini_delete(name: str, key: str) -> None:
    try:
        _call('DELETE', f'{API}/v1beta/{name}', key)
    except SystemExit:
        print(f'_Note: could not delete {name} from Google; it expires on its own within 48 hours._')


def gemini_ask(video: dict, question: str | None, key: str, start: float | None, end: float | None) -> str:
    processing: object = 'agentic'
    if start is not None or end is not None:
        processing = {'type': 'static'}  # offsets only work in static mode
        if start is not None:
            processing['start_offset'] = f'{int(start)}s'
        if end is not None:
            processing['end_offset'] = f'{int(end) + 1}s'
    model = os.environ.get('WATCH_GEMINI_MODEL', 'gemini-3.7-flash')
    payload = {'model': model, 'input': [{'type': 'video', **video, 'processing': processing},
                                         {'type': 'text', 'text': (question or DEFAULT_Q) + SUFFIX}]}
    _, body = _call('POST', f'{API}/v1beta/interactions', key, data=json.dumps(payload).encode(),
                    headers={'Content-Type': 'application/json'}, timeout=float(os.environ.get('WATCH_GEMINI_TIMEOUT', 600)))
    data = json.loads(body)
    parts = [p['text'] for s in data.get('steps', []) if s.get('type') == 'model_output'
             for p in s.get('content', []) if p.get('type') == 'text' and p.get('text')]
    if not parts:
        sys.exit(f'Gemini returned no answer (status {data.get("status")}).')
    return f'## Answer (from Gemini, model {model})\n\n' + '\n'.join(parts).strip()


# ---------- main ----------

def save_key(key: str, path: Path = CONFIG) -> None:
    """Write GEMINI_API_KEY into the .env file, keeping every other line; owner-only permissions."""
    lines = [l for l in (path.read_text().splitlines() if path.exists() else []) if not l.startswith('GEMINI_API_KEY=')]
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w') as f:
        f.write('\n'.join(lines + [f'GEMINI_API_KEY={key}']) + '\n')
    os.chmod(path, 0o600)


def set_key() -> int:
    """Ask for the key outside the chat (Mac popup, else hidden terminal prompt), test it, save it."""
    prompt = 'Paste your Gemini API key (free at aistudio.google.com/apikey):'
    if sys.platform == 'darwin' and shutil.which('osascript'):
        r = run(['osascript', '-e', 'on run argv', '-e',
                 'display dialog (item 1 of argv) default answer "" with hidden answer with title "watch"',
                 '-e', 'return text returned of result', '-e', 'end run', prompt])
        if r.returncode:
            sys.exit('Cancelled; no key saved.')
        key = r.stdout.strip()
    elif sys.stdin.isatty():
        import getpass
        key = getpass.getpass(prompt + ' ').strip()
    else:
        sys.exit(f'No way to ask privately here. Run this yourself in a terminal:\n  python3 "{Path(__file__).resolve()}" --set-key')
    if not key:
        sys.exit('Empty key; nothing saved.')
    _call('GET', f'{API}/v1beta/models?pageSize=1', key)  # exits with a redacted error if the key is bad
    save_key(key)
    print(f'Gemini key works and is saved to {CONFIG}.')
    return 0


def check() -> int:
    missing = [b for b in ('ffmpeg', 'ffprobe', 'yt-dlp') if not shutil.which(b)]
    print(json.dumps({'missing_binaries': missing, 'gemini_key_present': bool(gemini_key()),
                      'config_file': str(CONFIG)}))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Watch a video and print a report.')
    ap.add_argument('source', nargs='?')
    ap.add_argument('--question')
    ap.add_argument('--engine', choices=['auto', 'gemini', 'local'], default=os.environ.get('WATCH_ENGINE', 'auto'))
    ap.add_argument('--detail', choices=list(CAPS), default='balanced')
    ap.add_argument('--max-frames', type=int)
    ap.add_argument('--start')
    ap.add_argument('--end')
    ap.add_argument('--timestamps', help='comma list of exact moments to grab, e.g. 4:32,7:10')
    ap.add_argument('--resolution', type=int, default=512)
    ap.add_argument('--out-dir')
    ap.add_argument('--check', action='store_true', help='print missing tools and whether a Gemini key is set')
    ap.add_argument('--set-key', action='store_true', help='paste a Gemini key in a private popup; tests and saves it')
    a = ap.parse_args(argv)
    if a.check:
        return check()
    if a.set_key:
        return set_key()
    if not a.source:
        ap.error('give a URL or a local video path')

    start, end = seconds(a.start), seconds(a.end)
    key = gemini_key()
    engine = a.engine if a.engine != 'auto' else ('gemini' if key else 'local')
    url = is_url(a.source)
    path = None if url else Path(a.source).expanduser()
    if path is not None and not path.exists():
        sys.exit(f'No such file: {path}')
    work = Path(tempfile.mkdtemp(prefix='watch-', dir=a.out_dir))
    print(f'# Watch report\n\n- Source: {a.source}\n- Engine: {engine}\n- Work dir: {work}\n')

    if engine == 'gemini':
        if not key:
            sys.exit('No GEMINI_API_KEY. Run watch.py --set-key to add one (free at https://aistudio.google.com/apikey).')
        if url and YOUTUBE.match(a.source):
            print(gemini_ask({'uri': a.source}, a.question, key, start, end))
            return 0
        video = download(a.source, work) if url else path
        up = gemini_upload(video, key)
        try:
            print(gemini_ask({'uri': up['uri'], 'mime_type': up['mime_type']}, a.question, key, start, end))
        finally:
            gemini_delete(up['name'], key)
        return 0

    # local engine
    need = ['ffmpeg', 'ffprobe'] + (['yt-dlp'] if url else [])
    if missing := [b for b in need if not shutil.which(b)]:
        sys.exit(f'Missing: {", ".join(missing)}. On a Mac: brew install {" ".join(sorted(set(m.replace("ffprobe", "ffmpeg") for m in missing)))}')
    cap = a.max_frames if a.max_frames else CAPS[a.detail]
    stamps = [seconds(t) for t in a.timestamps.split(',')] if a.timestamps else []

    subs = captions_for_url(a.source, work) if url else captions_for_file(path, work)
    video = None
    if cap or stamps or not url:
        video = download(a.source, work) if url else path
    if video is not None:
        print(f'- Duration: {clock(duration_of(video))}\n- Local video: {video}\n')

    frames = extract_frames(video, work, cap, a.resolution, start or 0.0, end) if cap else []
    frames += cue_frames(video, work, stamps, a.resolution) if stamps else []
    frames.sort()
    print(f'## Frames ({len(frames)})\n')
    print('\n'.join(f'- {clock(t)} {f}' for t, f in frames) or '_None (transcript detail)._')

    print('\n## Transcript\n')
    if subs:
        cues = [(t, s) for t, s in parse_vtt(subs[0]) if (start is None or t >= start) and (end is None or t <= end)]
        print(f'_Source: {subs[1]}_\n')
        print('\n'.join(f'[{clock(t)}] {s}' for t, s in cues) or '_No speech in this range._')
    else:
        print('_No captions found. This lean version has no speech-to-text fallback; '
              'use the Gemini engine (it hears the audio) or the original skill for WhisperX._')
    return 0


if __name__ == '__main__':
    sys.exit(main())
