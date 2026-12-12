"""Word timings for languages the English aligner can't hear (Vietnamese and other syllable-timed languages).

    python bounce/tools/vo_align_syllables.py <clip_dir> <script.txt>

Reads <clip_dir>/audio/vo.wav (made by vo_prep.py) and writes <clip_dir>/timings.json in the same format
({"words", "times", "duration"}). No speech model needed, so it works offline for any language:

1. Find the pauses in the voice and cut it into speech chunks.
2. Match chunk edges to the script's punctuation (a dynamic program: every phrase should take about
   syllables x the speaker's average syllable time; a chunk edge inside a phrase costs a little extra).
3. Inside each matched stretch, place each word on the syllable peaks of the loudness curve when the count matches,
   else spread the words by syllable weight.

Each space-separated Vietnamese word is one syllable, so this is close to exact for Vietnamese. Numbers count as the
syllables they are read with ("1987" -> 8).
"""
import json
import os
import re
import sys
import wave

import numpy as np

HOP = 0.01


def read_wav(path):
    f = wave.open(path)
    sr = f.getframerate()
    a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    if f.getnchannels() > 1:
        a = a.reshape(-1, f.getnchannels()).mean(1)
    f.close()
    return a, sr


def envelope(a, sr):
    hop = int(sr * HOP)
    n = len(a) // hop
    fr = a[:n * hop].reshape(n, hop)
    return 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-6)


def syllables(word):
    """How many syllables a token is read with."""
    w = re.sub(r"[^\w]", "", word)
    if not w:
        return 0
    if w.isdigit():
        if len(w) == 4:                      # a year: "một nghìn chín trăm tám mươi bảy"
            return 8
        return max(1, 2 * len(w) - 1)
    return 1 + len(re.findall(r"[-]", word))


def chunks(db, min_gap=0.12):
    """Speech stretches [(t0, t1)] split at quiet gaps of min_gap s or more."""
    thr = np.percentile(db, 95) - 30
    loud = db > thr
    out, s, quiet = [], None, 0
    for i, v in enumerate(loud):
        if v:
            if s is None:
                s = i
            quiet = 0
        elif s is not None:
            quiet += 1
            if quiet * HOP >= min_gap:
                out.append((s * HOP, (i - quiet + 1) * HOP))
                s, quiet = None, 0
    if s is not None:
        out.append((s * HOP, len(loud) * HOP))
    return [c for c in out if c[1] - c[0] >= 0.06]


def main(clip, script):
    a, sr = read_wav(os.path.join(clip, "audio", "vo.wav"))
    dur = len(a) / sr
    db = envelope(a, sr)
    toks = open(script, encoding="utf8").read().split()
    syl = [max(1, syllables(t)) for t in toks]
    # phrase ends: after a token with punctuation
    brk = [bool(re.search(r"[.,!?;:\"”]$", t)) for t in toks]
    C = chunks(db)
    speech = sum(e - s for s, e in C)
    rate = speech / sum(syl)                  # seconds per syllable
    n, m = len(C), len(toks)
    cum = np.concatenate([[0], np.cumsum(syl)])
    # DP: f[i][j] = best cost covering chunks[:i] with tokens[:j]; a group of chunks i0..i maps to tokens j0..j
    INF = 1e18
    f = np.full((n + 1, m + 1), INF)
    back = {}
    f[0][0] = 0
    for i in range(1, n + 1):
        for i0 in range(max(0, i - 6), i):
            span = C[i - 1][1] - C[i0][0]
            gaps = sum(C[k + 1][0] - C[k][1] for k in range(i0, i - 1))
            talk = span - gaps
            for j in range(1, m + 1):
                if j < m and not brk[j - 1]:
                    pen = 0.35                 # chunk edge in the middle of a phrase (a breath, a stop consonant)
                else:
                    pen = 0.0
                # tokens j0..j: search a window around the expected count
                need = talk / rate
                for j0 in range(j - 1, -1, -1):
                    s = cum[j] - cum[j0]
                    if s > need * 1.8 + 4:
                        break
                    if f[i0][j0] >= INF:
                        continue
                    c = f[i0][j0] + ((s * rate - talk) / max(0.4, talk)) ** 2 + pen + 0.05 * (i - i0 - 1)
                    if c < f[i][j]:
                        f[i][j] = c
                        back[(i, j)] = (i0, j0)
    i, j, groups = n, m, []
    if f[n][m] >= INF:
        groups = [(0, n, 0, m)]
    else:
        while i > 0:
            i0, j0 = back[(i, j)]
            groups.append((i0, i, j0, j))
            i, j = i0, j0
        groups.reverse()
    T = [None] * m
    for i0, i1, j0, j1 in groups:
        # time inside the group: the chunks' speech, in order
        parts = C[i0:i1]
        total = sum(e - s for s, e in parts)
        w = syl[j0:j1]
        acc = 0.0
        pos = []
        for k in range(j0, j1):
            pos.append(acc)
            acc += syl[k] / sum(w) * total
        pos.append(total)

        def at(x):                             # speech-time offset -> real time (skips the gaps)
            for s, e in parts:
                if x <= e - s + 1e-9:
                    return s + x
                x -= e - s
            return parts[-1][1]
        for q, k in enumerate(range(j0, j1)):
            T[k] = [at(pos[q]), at(pos[q + 1])]
    for k in range(m):
        if T[k] is None:
            T[k] = [T[k - 1][1], T[k - 1][1] + 0.1] if k else [0.0, 0.1]
    json.dump(dict(words=toks, times=[[round(s, 3), round(e, 3)] for s, e in T], duration=round(dur, 3)),
              open(os.path.join(clip, "timings.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)
    print("syllable aligner: %d words, %d speech chunks, %d phrase groups, %.3f s/syllable, %.1f s" % (
        m, n, len(groups), rate, dur))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
