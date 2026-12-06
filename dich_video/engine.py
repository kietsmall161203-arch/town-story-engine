"""Dịch video tiếng Trung sang tiếng Việt.

Các bước:
  1. scan()       đọc chữ Trung trong video (phụ đề, tiêu đề...) và biết nó hiện lúc nào, ở đâu
  2. translate()  dịch từng câu sang tiếng Việt (Google Dịch, miễn phí)
  3. render()     xóa chữ Trung, viết chữ Việt vào đúng chỗ, lồng tiếng Việt khớp thời gian

Dùng từ app (app.py) hoặc dòng lệnh (dich.py).
"""
import asyncio
import collections
import difflib
import os
import re
import shutil
import subprocess
import tempfile

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "BeVietnamPro-Bold.ttf")
OUT_DIR = os.path.join(HERE, "ket_qua")
HAN = re.compile(r"[㐀-鿿豈-﫿]")
SR = 44100

VOICES = {"Nữ (Hoài My)": "vi-VN-HoaiMyNeural", "Nam (Nam Minh)": "vi-VN-NamMinhNeural"}
ORIG_AUDIO = {"Nhỏ lại khi có lời Việt": 0.12, "Tắt hẳn tiếng gốc": 0.0, "Giữ nguyên": 1.0}
ERASE_MODES = ["Xóa sạch (tô lại nền)", "Làm mờ vùng chữ"]
COLORS = {"Trắng": (255, 255, 255), "Vàng": (255, 230, 40)}
REGIONS = ["Cả khung hình", "Chỉ nửa dưới (phụ đề)"]


def _noop(frac, msg):
    pass


# ---------------------------------------------------------------- ffmpeg

def ffmpeg_exe():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg  # bundles its own ffmpeg, so beginners need not install one
    return imageio_ffmpeg.get_ffmpeg_exe()


def has_audio(path):
    p = subprocess.run([ffmpeg_exe(), "-hide_banner", "-i", path], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return "Audio:" in p.stderr


def decode_audio(path, channels):
    """Any audio/video file -> float32 array (samples, channels) at SR."""
    p = subprocess.run([ffmpeg_exe(), "-v", "error", "-i", path, "-vn", "-f", "f32le", "-ac", str(channels),
                        "-ar", str(SR), "-"], capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8", "replace")[-400:])
    return np.frombuffer(p.stdout, dtype=np.float32).reshape(-1, channels).copy()


def write_wav(path, audio):
    ch = audio.shape[1]
    p = subprocess.run([ffmpeg_exe(), "-v", "error", "-y", "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-i", "-",
                        path], input=audio.astype(np.float32).tobytes(), capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8", "replace")[-400:])


def video_info(path):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise RuntimeError("Không mở được video này.")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
    return dict(fps=fps, frames=n, w=w, h=h, duration=n / fps)


# ---------------------------------------------------------------- 1. scan

def _clean(t):
    return "".join(ch for ch in t if ch.isalnum())


def _sim(a, b):
    a, b = _clean(a), _clean(b)
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def _same_place(a, b):
    """Two boxes [x0,y0,x1,y1] are on the same line if they overlap vertically and horizontally."""
    h = min(a[3] - a[1], b[3] - b[1])
    vy = min(a[3], b[3]) - max(a[1], b[1])
    vx = min(a[2], b[2]) - max(a[0], b[0])
    return vy > 0.4 * h and vx > -0.5 * h


def scan(video, step=0.2, region=REGIONS[0], min_score=0.6, progress=_noop):
    """Find every piece of Chinese text: returns (cues, info). A cue is one subtitle (one or more lines)."""
    from rapidocr_onnxruntime import RapidOCR
    info = video_info(video)
    fps, W, H = info["fps"], info["w"], info["h"]
    ocr = RapidOCR()
    scale = min(1.0, 960.0 / max(W, H))
    every = max(1, int(round(step * fps)))
    step = every / fps
    total = max(1, info["frames"])

    samples = []  # (time, [(box, text, score)])
    cap = cv2.VideoCapture(video)
    idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % every == 0:
            img = cv2.resize(frame, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale < 1 else frame
            res, _ = ocr(img)
            dets = []
            for pts, text, score in res or []:
                score = float(score)
                if score < min_score or not HAN.search(text):
                    continue
                pts = np.array(pts, dtype=np.float32) / scale
                box = [float(pts[:, 0].min()), float(pts[:, 1].min()), float(pts[:, 0].max()), float(pts[:, 1].max())]
                if region == REGIONS[1] and (box[1] + box[3]) / 2 < H * 0.5:
                    continue
                dets.append((box, text.strip(), score))
            samples.append((idx / fps, dets))
            progress(0.95 * idx / total, "Đang tìm chữ Trung... %d%%" % (100 * idx / total))
        idx += 1
    cap.release()
    info["duration"] = max(info["duration"], idx / fps)

    # follow each line of text from sample to sample
    gap = max(2, int(round(0.5 / step)))
    tracks = []
    for si, (t, dets) in enumerate(samples):
        used = set()
        for box, text, score in sorted(dets, key=lambda d: -d[2]):
            best, best_s = None, 0.0
            for k, tr in enumerate(tracks):
                if k in used or si - tr["last"] > gap or not _same_place(tr["box"], box):
                    continue
                s = _sim(tr["texts"][-1][0], text)
                if s >= 0.6 and s > best_s:
                    best, best_s = k, s
            if best is None:
                tracks.append(dict(first=si, last=si, box=box, boxes=[box], texts=[(text, score)]))
                used.add(len(tracks) - 1)
            else:
                tr = tracks[best]
                tr["last"], tr["box"] = si, box
                tr["boxes"].append(box)
                tr["texts"].append((text, score))
                used.add(best)

    lines = []
    for tr in tracks:
        if len(tr["texts"]) == 1 and tr["texts"][0][1] < 0.85:
            continue  # seen once, not sure: probably a misread
        counts = collections.Counter(t for t, _ in tr["texts"])
        text = max(counts, key=lambda t: (counts[t], max(s for tt, s in tr["texts"] if tt == t)))
        b = np.array(tr["boxes"])
        start = max(0.0, samples[tr["first"]][0] - step / 2)
        end = min(info["duration"], samples[tr["last"]][0] + step / 2)
        lines.append(dict(start=start, end=end, text=text,
                          box=[float(b[:, 0].min()), float(b[:, 1].min()), float(b[:, 2].max()), float(b[:, 3].max())],
                          line_h=float(np.median(b[:, 3] - b[:, 1]))))

    # lines that show and hide together, one under the other, are one subtitle
    lines.sort(key=lambda l: (l["start"], l["box"][1]))
    parent = list(range(len(lines)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, a in enumerate(lines):
        for j in range(i + 1, len(lines)):
            b = lines[j]
            if b["start"] - a["start"] > 1.5 * step:
                break
            if abs(a["end"] - b["end"]) > 1.5 * step:
                continue
            lh = max(a["line_h"], b["line_h"])
            vgap = max(a["box"][1], b["box"][1]) - min(a["box"][3], b["box"][3])
            cx = abs((a["box"][0] + a["box"][2]) - (b["box"][0] + b["box"][2])) / 2
            if vgap < 1.2 * lh and cx < 0.3 * W:
                parent[root(j)] = root(i)
    groups = collections.defaultdict(list)
    for i in range(len(lines)):
        groups[root(i)].append(lines[i])

    cues = []
    for g in groups.values():
        g.sort(key=lambda l: l["box"][1])
        box = [min(l["box"][0] for l in g), min(l["box"][1] for l in g),
               max(l["box"][2] for l in g), max(l["box"][3] for l in g)]
        start, end = min(l["start"] for l in g), max(l["end"] for l in g)
        cues.append(dict(start=round(start, 2), end=round(end, 2), zh="".join(l["text"] for l in g), vi="",
                         box=box, line_h=float(np.median([l["line_h"] for l in g])),
                         lines=[l["box"] for l in g],
                         dub=(end - start) < 8.0))  # text that stays on for long is a title, not speech
    cues.sort(key=lambda c: (c["start"], c["box"][1]))
    progress(1.0, "Tìm xong %d câu chữ Trung." % len(cues))
    return cues, info


# ---------------------------------------------------------------- 2. translate

def translate_texts(texts):
    """Chinese -> Vietnamese with free Google Translate. Sends many lines per request."""
    from deep_translator import GoogleTranslator
    tr = GoogleTranslator(source="zh-CN", target="vi")

    def one(t):
        for _ in range(3):
            try:
                return (tr.translate(t) or "").strip()
            except Exception:
                continue
        raise RuntimeError("Không dịch được (cần có mạng internet).")

    out = [None] * len(texts)
    i = 0
    while i < len(texts):
        j, size = i, 0
        while j < len(texts) and size + len(texts[j]) < 1500 and j - i < 40:
            size += len(texts[j]) + 1
            j += 1
        j = max(j, i + 1)
        chunk = texts[i:j]
        try:
            res = one("\n".join(chunk)).split("\n")
        except RuntimeError:
            res = []
        if len(res) == len(chunk):
            out[i:j] = [r.strip() for r in res]
        else:
            out[i:j] = [one(t) for t in chunk]
        i = j
    return out


def translate(cues, progress=_noop):
    todo = [c for c in cues if not c.get("vi")]
    if todo:
        progress(0.0, "Đang dịch sang tiếng Việt...")
        for c, vi in zip(todo, translate_texts([c["zh"] for c in todo])):
            c["vi"] = vi
    progress(1.0, "Dịch xong.")
    return cues


# ---------------------------------------------------------------- 3a. erase Chinese text

def _text_mask(roi, inner, line_h):
    """Pixels of the letters (fill + outline + shadow) inside `inner` (x0,y0,x1,y1 in roi coords)."""
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    k = max(3, int(line_h * 0.4)) | 1
    ker = cv2.getStructuringElement(cv2.MORPH_RECT, (k, k))
    contrast = np.maximum(cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, ker), cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, ker))
    x0, y0, x1, y1 = inner
    sub = contrast[y0:y1, x0:x1]
    mask = np.zeros(gray.shape, np.uint8)
    if sub.size == 0:
        return mask
    thr, _ = cv2.threshold(sub, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    mask[y0:y1, x0:x1] = (sub > max(35, thr * 0.8)).astype(np.uint8) * 255
    d = max(2, int(line_h * 0.12)) * 2 + 1
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d)))
    if mask[y0:y1, x0:x1].mean() > 255 * 0.55:  # letters cover most of it: just fill the whole box
        mask[y0:y1, x0:x1] = 255
    return mask


def erase_box(frame, box, line_h, mode):
    H, W = frame.shape[:2]
    px, py = 0.3 * line_h, 0.3 * line_h
    x0, y0 = max(0, int(box[0] - px)), max(0, int(box[1] - py))
    x1, y1 = min(W, int(box[2] + px)), min(H, int(box[3] + py))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    m = int(line_h * 0.6) + 4  # extra border so the fill has background to copy from
    rx0, ry0, rx1, ry1 = max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m)
    roi = frame[ry0:ry1, rx0:rx1]
    mask = _text_mask(roi, (x0 - rx0, y0 - ry0, x1 - rx0, y1 - ry0), line_h)
    if not mask.any():
        return
    if mode == ERASE_MODES[1]:
        k = max(5, int(line_h)) | 1
        blur = cv2.GaussianBlur(roi, (k * 2 + 1, k * 2 + 1), 0)
        soft = cv2.GaussianBlur(mask, (k, k), 0).astype(np.float32)[..., None] / 255.0
        frame[ry0:ry1, rx0:rx1] = (roi * (1 - soft) + blur * soft).astype(np.uint8)
    else:
        # fill at a small size (much faster, and a fill is smooth anyway), then put back only the letter pixels
        s = min(1.0, 16.0 / max(1.0, line_h))
        small = cv2.resize(roi, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else roi
        smask = cv2.resize(mask, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_NEAREST) if s < 1 else mask
        smask = cv2.dilate(smask, np.ones((3, 3), np.uint8))
        filled = cv2.inpaint(small, smask, 4, cv2.INPAINT_TELEA)
        if s < 1:
            filled = cv2.resize(filled, (roi.shape[1], roi.shape[0]), interpolation=cv2.INTER_CUBIC)
        k = max(5, int(line_h * 0.3)) | 1
        soft = cv2.GaussianBlur(cv2.dilate(mask, np.ones((3, 3), np.uint8)), (k, k), 0)
        soft = soft.astype(np.float32)[..., None] / 255.0
        frame[ry0:ry1, rx0:rx1] = (roi * (1 - soft) + filled * soft).astype(np.uint8)


# ---------------------------------------------------------------- 3b. Vietnamese text

def _wrap(text, font, max_w, sw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if not cur or font.getlength(t) + 2 * sw <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_sprite(text, line_h, W, H, color):
    """Vietnamese text with a black outline, as an RGBA array. Shrinks until it fits in 2-3 lines."""
    size = int(np.clip(line_h * 0.85, H * 0.022, H * 0.06))
    max_w = W * 0.92
    while True:
        font = ImageFont.truetype(FONT, size)
        sw = max(2, size // 9)
        lines = _wrap(text, font, max_w, sw)
        if len(lines) <= 2 or size <= H * 0.02:
            break
        size = int(size * 0.92)
    asc, desc = font.getmetrics()
    lh = asc + desc + 2 * sw
    width = int(max(font.getlength(l) for l in lines) + 2 * sw + 4)
    img = Image.new("RGBA", (width, lh * len(lines) + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        d.text((width / 2, 2 + i * lh + sw + asc), l, font=font, fill=color + (255,), anchor="ms",
               stroke_width=sw, stroke_fill=(0, 0, 0, 255))
    return np.array(img)


def paste(frame, spr, cx, cy):
    H, W = frame.shape[:2]
    h, w = spr.shape[:2]
    x = int(np.clip(cx - w / 2, 0, max(0, W - w)))
    y = int(np.clip(cy - h / 2, 0, max(0, H - h)))
    w, h = min(w, W - x), min(h, H - y)
    s = spr[:h, :w]
    a = s[..., 3:4].astype(np.float32) / 255.0
    region = frame[y:y + h, x:x + w].astype(np.float32)
    frame[y:y + h, x:x + w] = (region * (1 - a) + s[..., 2::-1].astype(np.float32) * a).astype(np.uint8)


# ---------------------------------------------------------------- 3c. Vietnamese voice

async def _edge_save(text, voice, rate, path):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate="%+d%%" % rate).save(path)


def tts(text, voice, rate, work):
    """Vietnamese speech for one line -> mono float32 at SR. rate is a percent (+20 = 20% faster)."""
    path = os.path.join(work, "tts_%d.mp3" % (abs(hash((text, voice, rate))) % 10**12))
    if not os.path.exists(path):
        last = None
        for _ in range(3):
            try:
                asyncio.run(_edge_save(text, voice, rate, path))
                if os.path.getsize(path) > 1000:
                    break
            except Exception as e:  # noqa: BLE001
                last = e
        else:
            raise RuntimeError("Không tạo được giọng đọc (cần có mạng internet). %s" % (last or ""))
    return decode_audio(path, 1)[:, 0]


def _trim(a, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    if len(idx) == 0:
        return a[:0]
    return a[max(0, idx[0] - int(0.02 * SR)):idx[-1] + int(0.05 * SR)]


def _speed_up(a, factor, work):
    src, dst = os.path.join(work, "st_in.wav"), os.path.join(work, "st_out.wav")
    write_wav(src, a[:, None])
    subprocess.run([ffmpeg_exe(), "-v", "error", "-y", "-i", src, "-filter:a", "atempo=%.4f" % factor, dst],
                   check=True, capture_output=True)
    return decode_audio(dst, 1)[:, 0]


def build_audio(video, cues, duration, work, voice, orig_mode, rate=0, progress=_noop):
    """Original sound + Vietnamese voice. Each line starts when its subtitle shows, and is sped up
    if it would run past the next line, so the voice stays in time with the picture."""
    n = int(duration * SR) + SR
    orig = decode_audio(video, 2) if has_audio(video) else np.zeros((n, 2), np.float32)
    n = max(n, len(orig))
    orig = np.pad(orig, ((0, n - len(orig)), (0, 0)))
    duck_level = ORIG_AUDIO.get(orig_mode, 0.12)
    gain = np.ones(n, np.float32) * (0.0 if duck_level == 0 else 1.0)
    voice_track = np.zeros(n, np.float32)

    lines = sorted([c for c in cues if c.get("dub") and c.get("vi", "").strip()], key=lambda c: c["start"])
    free_from = 0.0
    for i, c in enumerate(lines):
        progress(i / max(1, len(lines)), "Đang lồng tiếng câu %d/%d..." % (i + 1, len(lines)))
        start = max(c["start"], free_from)
        nxt = lines[i + 1]["start"] if i + 1 < len(lines) else duration
        room = max(0.4, min(nxt, c["end"] + 0.6, duration) - start)
        a = _trim(tts(c["vi"], voice, rate, work))
        if len(a) / SR > room * 1.03:
            # too long: ask for faster speech first (sounds natural), then squeeze what is left
            need = len(a) / SR / room
            a = _trim(tts(c["vi"], voice, int(min(rate + (need - 1) * 100 + 5, 80)), work))
            if len(a) / SR > room * 1.03:
                a = _speed_up(a, min(len(a) / SR / room, 1.6), work)
        s = int(start * SR)
        a = a[:max(0, n - s)]
        voice_track[s:s + len(a)] += a
        free_from = start + len(a) / SR + 0.05
        if duck_level < 1.0:
            f = int(0.12 * SR)
            lo, hi = max(0, s - f), min(n, s + len(a) + f)
            env = np.full(hi - lo, duck_level, np.float32)
            ramp = np.linspace(1.0, duck_level, min(f, len(env) // 2), dtype=np.float32)
            if duck_level > 0:
                env[:len(ramp)] = ramp
                env[len(env) - len(ramp):] = ramp[::-1]
            gain[lo:hi] = np.minimum(gain[lo:hi], env)

    mix = orig * gain[:, None] + voice_track[:, None] * 1.1
    peak = float(np.abs(mix).max()) if len(mix) else 0.0
    if peak > 0.98:
        mix *= 0.98 / peak
    path = os.path.join(work, "mix.wav")
    write_wav(path, mix[:int(duration * SR) + 1])
    return path


# ---------------------------------------------------------------- 3. render

def srt_time(t):
    ms = int(round(t * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def write_srt(path, cues, key):
    with open(path, "w", encoding="utf-8") as f:
        k = 0
        for c in sorted(cues, key=lambda c: c["start"]):
            if c.get(key, "").strip():
                k += 1
                f.write("%d\n%s --> %s\n%s\n\n" % (k, srt_time(c["start"]), srt_time(c["end"]), c[key].strip()))


def render(video, cues, out_path=None, erase=True, erase_mode=ERASE_MODES[0], subs=True, color="Trắng",
           dub=True, voice="Nữ (Hoài My)", orig_mode="Nhỏ lại khi có lời Việt", rate=0, step=0.2,
           progress=_noop):
    info = video_info(video)
    fps, W, H = info["fps"], info["w"], info["h"]
    os.makedirs(OUT_DIR, exist_ok=True)
    name = os.path.splitext(os.path.basename(video))[0]
    out_path = out_path or os.path.join(OUT_DIR, name + "_tiengviet.mp4")
    work = tempfile.mkdtemp(prefix="dichvideo_")
    try:
        audio = None
        if dub:
            audio = build_audio(video, cues, info["duration"], work, VOICES.get(voice, voice), orig_mode, rate,
                                progress=lambda f, m: progress(0.25 * f, m))
        elif has_audio(video):
            audio = video

        rgb = COLORS.get(color, COLORS["Trắng"])
        sprites = {}
        for i, c in enumerate(cues):
            if subs and c.get("vi", "").strip():
                sprites[i] = text_sprite(c["vi"].strip(), c["line_h"], W, H, rgb)
        pad = step * 0.6

        cmd = [ffmpeg_exe(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "%dx%d" % (W, H),
               "-r", repr(fps), "-i", "-"]
        if audio:
            cmd += ["-i", audio, "-map", "0:v", "-map", "1:a?", "-c:a", "aac", "-b:a", "192k"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", "-shortest", out_path]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

        cap = cv2.VideoCapture(video)
        total = max(1, info["frames"])
        idx = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            t = idx / fps
            for i, c in enumerate(cues):
                if erase and c["start"] - pad <= t <= c["end"] + pad:
                    for box in c.get("lines") or [c["box"]]:
                        erase_box(frame, box, c["line_h"], erase_mode)
            for i, c in enumerate(cues):
                if i in sprites and c["start"] <= t < c["end"]:
                    b = c["box"]
                    cx = (b[0] + b[2]) / 2
                    if abs(cx - W / 2) < 0.15 * W:
                        cx = W / 2
                    paste(frame, sprites[i], cx, (b[1] + b[3]) / 2)
            try:
                proc.stdin.write(frame.tobytes())
            except BrokenPipeError:
                break
            idx += 1
            if idx % 10 == 0:
                progress(0.25 + 0.75 * idx / total, "Đang làm video... %d%%" % (100 * idx / total))
        cap.release()
        proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", "replace")
        if proc.wait() != 0:
            raise RuntimeError("Lỗi khi ghi video: " + err[-400:])

        base = os.path.splitext(out_path)[0]
        write_srt(base + ".vi.srt", cues, "vi")
        write_srt(base + ".zh.srt", cues, "zh")
        progress(1.0, "Xong!")
        return out_path
    finally:
        shutil.rmtree(work, ignore_errors=True)
