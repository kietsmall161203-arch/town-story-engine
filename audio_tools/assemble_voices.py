"""Join narration parts spoken by different characters into one voice file.

    python audio_tools/assemble_voices.py <clip_dir> [gap_seconds=0.45]

Reads <clip_dir>/audio/parts/*.mp3 in name order (1_su.mp3, 2_ba_minh.mp3, 3_su.mp3 ...: the part after the number
is the character, whose ElevenLabs voice is in audio_tools/cast_voices.json), trims the silence at both ends of
each part, puts gap_seconds of silence between them and writes <clip_dir>/audio/vo_raw.wav.
Then run bounce/tools/vo_prep.py (or make_video.py voice) to align the words.
"""
import glob
import os
import subprocess
import sys
import wave

import numpy as np

SR = 48000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def trim(a, thr=0.012, pad=0.06):
    loud = np.nonzero(np.abs(a) > thr)[0]
    if not len(loud):
        return a
    p = int(pad * SR)
    return a[max(0, loud[0] - p): loud[-1] + p]


def main():
    clip = sys.argv[1]
    gap = float(sys.argv[2]) if len(sys.argv) > 2 else 0.45
    parts = sorted(glob.glob(os.path.join(clip, "audio", "parts", "*.mp3")),
                   key=lambda p: int(os.path.basename(p).split("_")[0]))
    if not parts:
        sys.exit("no parts in %s/audio/parts" % clip)
    out, t = [], 0.0
    for i, p in enumerate(parts):
        a = trim(load(p))
        peak = np.abs(a).max() or 1.0
        a = a * min(1.0, 0.89 / peak)
        out.append(a)
        print("%5.2fs  %-16s %.2fs" % (t, os.path.basename(p), len(a) / SR))
        t += len(a) / SR
        if i < len(parts) - 1:
            out.append(np.zeros(int(gap * SR), np.float32))
            t += gap
    a = np.concatenate(out)
    path = os.path.join(clip, "audio", "vo_raw.wav")
    w = wave.open(path, "w")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    print("voice -> %s (%.1fs)" % (path, len(a) / SR))


if __name__ == "__main__":
    main()
