#!/usr/bin/env python3
"""Send a recognised music command to the Spotify desktop app (macOS, AppleScript; no API key).

    .venv/bin/python v1/experiments/echospeech/spotify.py Next      # try one command by hand

The demo server calls act(word) for each music-set result when started with --spotify.
Spotify has no stop, so Stop pauses; Volume toggles between a quiet and a normal level.
The first call makes macOS ask once to let the terminal/editor control Spotify.
"""
import subprocess
import sys
import time

QUIET, NORMAL = 25, 70
SCRIPTS = {
    "Play": 'tell application "Spotify" to play',
    "Resume": 'tell application "Spotify" to play',
    "Pause": 'tell application "Spotify" to pause',
    "Stop": 'tell application "Spotify" to pause',
    "Next": 'tell application "Spotify" to next track',
    "Previous": 'tell application "Spotify" to previous track',
    "Volume": f'tell application "Spotify"\nif sound volume > {(QUIET + NORMAL) // 2} then\n'
              f'set sound volume to {QUIET}\nelse\nset sound volume to {NORMAL}\nend if\nend tell',
}
NOW = ('tell application "Spotify" to return (player state as text) & " | " & '
       '(name of current track) & " | vol " & (sound volume as text)')


def now():
    r = subprocess.run(["osascript", "-e", NOW], capture_output=True, text=True)
    return r.stdout.strip() or f"not reachable ({r.stderr.strip()})"


def act(word, timeout=3):
    """Run the command for word; returns Spotify's state afterwards, or an error string."""
    if word not in SCRIPTS:
        return f"no Spotify action for {word}"
    try:
        subprocess.run(["osascript", "-e", SCRIPTS[word]], check=True, capture_output=True, timeout=timeout)
        time.sleep(0.4)  # Spotify reports the old state if asked straight away
        return subprocess.run(["osascript", "-e", NOW], check=True, capture_output=True, text=True,
                              timeout=timeout).stdout.strip()
    except subprocess.CalledProcessError as e:
        return f"spotify error: {e.stderr.decode(errors='replace').strip()}"
    except subprocess.TimeoutExpired:
        return "spotify error: timed out"


if __name__ == "__main__":
    print(act(sys.argv[1]) if len(sys.argv) > 1 else now())
