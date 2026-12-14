"""Helpers around an episode build: narration (Kokoro am_onyx), mux + checks, blog preview clip.

    python3 tools.py voices <episode_dir> <speed> < lines.txt     (lines: id|text)
    python3 tools.py mux <episode_dir> <slug> <video.mp4> <mix.wav> [preview_start]
"""
import os
import subprocess
import sys

TTS = os.environ.get("KOKORO_DIR", "/tmp/claude-0/s/587004292090/scratchpad/tts")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def voices(ep, speed):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(TTS, "kokoro-v1.0.onnx"), os.path.join(TTS, "voices-v1.0.bin"))
    os.makedirs(os.path.join(ep, "voices"), exist_ok=True)
    tot = 0
    for line in sys.stdin:
        if "|" not in line:
            continue
        pid, text = line.strip().split("|", 1)
        a, sr = k.create(text, voice="am_onyx", speed=float(speed), lang="en-us")
        sf.write(os.path.join(ep, "voices", f"{pid}.wav"), a, sr)
        tot += len(a) / sr
        print(pid, round(len(a) / sr, 2))
    print("total", round(tot, 2))


def run(*cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def mux(ep, slug, video, mix, prev_start="0.5"):
    out = os.path.join(ep, f"no-way-{slug}.mp4")
    run("ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", video, "-i", mix, "-map", "0:v", "-map", "1:a",
        "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:v", "libx264", "-preset", "slow", "-crf", "25",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
    info = run("ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate",
               "-show_entries", "format=duration", "-of", "compact=p=0", out).stdout
    lufs = subprocess.run(["ffmpeg", "-nostdin", "-i", out, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = [l for l in lufs.splitlines() if l.strip().startswith("I:")][-1].strip()
    peak = subprocess.run(["ffmpeg", "-nostdin", "-i", out, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    peak = [l for l in peak.splitlines() if "max_volume" in l][-1].split("]")[-1].strip()
    size = os.path.getsize(out) / 1e6
    media = os.path.join(ROOT, "blog", "media")
    run("ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", prev_start, "-t", "5", "-i", out, "-an", "-vf",
        "scale=288:512,fps=24", "-c:v", "libx264", "-crf", "31", "-preset", "slow", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", os.path.join(media, f"{slug}.mp4"))
    run("ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", str(float(prev_start) + 1.5), "-i", out,
        "-frames:v", "1", "-vf", "scale=288:512", "-q:v", "5", os.path.join(media, f"{slug}.jpg"))
    print(out, f"{size:.1f} MB")
    print(info.strip())
    print(lufs, "|", peak)


if __name__ == "__main__":
    if sys.argv[1] == "voices":
        voices(sys.argv[2], sys.argv[3])
    else:
        mux(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], *(sys.argv[6:7] or []))
