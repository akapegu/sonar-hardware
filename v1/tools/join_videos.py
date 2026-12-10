#!/usr/bin/env python3
"""Join video clips in order into one mp4 (re-encoded to one size, frame rate and audio format).

    .venv/bin/python v1/tools/join_videos.py out.mp4 part1.mp4 part2.mov ...

Clips may differ in size, frame rate and audio rate: each is scaled to fit the first clip's size
(letterboxed if the shape differs), set to 30 fps and 48 kHz stereo, then joined. A clip with no
audio gets silence. Uses the ffmpeg bundled with imageio-ffmpeg (pip install imageio-ffmpeg).
"""
import json
import re
import subprocess
import sys

import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()


def probe(path):
    """(width, height, duration_s, has_audio) from ffmpeg's banner."""
    err = subprocess.run([FF, "-hide_banner", "-i", path], capture_output=True, text=True).stderr
    w, h = map(int, re.search(r"Video:.*?(\d{3,5})x(\d{3,5})", err).groups())
    hh, mm, ss = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    rot = re.search(r"rotation of (-?\d+)", err) or re.search(r"rotate\s*:\s*(-?\d+)", err)
    if rot and abs(int(rot.group(1))) in (90, 270):
        w, h = h, w
    return w, h, int(hh) * 3600 + int(mm) * 60 + float(ss), "Audio:" in err


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    out, clips = sys.argv[1], sys.argv[2:]
    info = [probe(c) for c in clips]
    W, H = info[0][0] // 2 * 2, info[0][1] // 2 * 2
    args, chains, ins = [FF, "-hide_banner", "-y"], [], []
    for c in clips:
        args += ["-i", c]
    n = len(clips)
    for i, (w, h, dur, has_a) in enumerate(info):
        chains.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,"
                      f"setsar=1,fps=30,format=yuv420p[v{i}]")
        if has_a:
            chains.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{dur:.3f}[a{i}]")
        else:
            chains.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{dur:.3f}[a{i}]")
        ins.append(f"[v{i}][a{i}]")
    chains.append("".join(ins) + f"concat=n={n}:v=1:a=1[v][a]")
    args += ["-filter_complex", ";".join(chains), "-map", "[v]", "-map", "[a]",
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
             "-movflags", "+faststart", out]
    print(json.dumps([dict(clip=c, size=f"{w}x{h}", secs=round(d, 1), audio=a) for c, (w, h, d, a) in zip(clips, info)],
                     indent=1))
    subprocess.run(args, check=True)
    print("wrote", out, f"({sum(d for _, _, d, _ in info):.1f} s, {W}x{H})")


if __name__ == "__main__":
    main()
