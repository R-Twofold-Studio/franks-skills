"""Run: python3 -m pytest plugins/franks-studio/skills/watch/scripts (or python3 test_watch.py)."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import watch  # noqa: E402


def test_time_helpers():
    assert watch.seconds('1:02:03') == 3723 and watch.seconds('90') == 90
    assert watch.clock(3723) == '1:02:03' and watch.clock(65) == '01:05'


def test_vtt_drops_tags_and_rollup_repeats():
    vtt = 'WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nhi <c>there</c>\n\n00:00:02.000 --> 00:00:03.000\nhi there\nnext\n'
    assert watch.parse_vtt(vtt) == [(1.0, 'hi there'), (2.0, 'next')]


def test_local_clip_end_to_end(capsys):
    if not shutil.which('ffmpeg'):
        return
    d = Path(tempfile.mkdtemp())
    clip = d / 'clip.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=red:s=160x120:d=3',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(clip)], check=True)
    (d / 'clip.srt').write_text('1\n00:00:01,000 --> 00:00:02,000\nhello\n')
    assert watch.main([str(clip), '--engine', 'local', '--timestamps', '0:02', '--out-dir', str(d)]) == 0
    out = capsys.readouterr().out
    assert '[00:01] hello' in out and 'cue_000.jpg' in out and 'even_0001.jpg' in out


def test_save_key_keeps_other_lines_and_is_private():
    import os
    f = Path(tempfile.mkdtemp()) / 'sub' / '.env'
    watch.save_key('old', f)
    f.write_text(f.read_text() + 'GROQ_API_KEY=g\n')
    watch.save_key('new', f)
    assert f.read_text().splitlines() == ['GROQ_API_KEY=g', 'GEMINI_API_KEY=new']
    assert oct(os.stat(f).st_mode & 0o777) == '0o600'


if __name__ == '__main__':
    test_time_helpers()
    test_vtt_drops_tags_and_rollup_repeats()
    print('ok')
