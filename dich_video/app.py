"""App dịch video tiếng Trung -> tiếng Việt. Chạy:  python dich_video/app.py  (mở trong trình duyệt)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gradio as gr  # noqa: E402

import engine  # noqa: E402

HEADERS = ["Bắt đầu (giây)", "Kết thúc (giây)", "Chữ Trung", "Tiếng Việt (sửa được)", "Lồng tiếng"]


def _rows(cues):
    return [[c["start"], c["end"], c["zh"], c["vi"], bool(c["dub"])] for c in cues]


def _table_to_list(table):
    if table is None:
        return []
    if hasattr(table, "values"):  # pandas DataFrame
        return table.values.tolist()
    if isinstance(table, dict):
        return table.get("data", [])
    return list(table)


def do_scan(video, region, progress=gr.Progress()):
    if not video:
        raise gr.Error("Hãy chọn một video trước nhé.")
    try:
        cues, _ = engine.scan(video, region=region, progress=lambda f, m: progress(0.85 * f, desc=m))
        if not cues:
            return [], [], "Không thấy chữ Trung nào trong video này."
        engine.translate(cues, progress=lambda f, m: progress(0.85 + 0.15 * f, desc=m))
    except RuntimeError as e:
        raise gr.Error(str(e))
    return cues, _rows(cues), ("Tìm thấy %d câu. Xem lại bản dịch bên dưới, sửa chỗ nào chưa hay, "
                               "rồi bấm bước 2." % len(cues))


def do_render(video, cues, table, erase_mode, color, dub, voice, orig_mode, rate, progress=gr.Progress()):
    if not video or not cues:
        raise gr.Error("Hãy làm bước 1 trước nhé.")
    rows = _table_to_list(table)
    if len(rows) == len(cues):  # take the user's edits from the table
        for c, r in zip(cues, rows):
            try:
                c["start"], c["end"] = float(r[0]), float(r[1])
            except (TypeError, ValueError):
                pass
            c["vi"] = "" if r[3] is None else str(r[3])
            c["dub"] = bool(r[4]) and str(r[4]).lower() != "false"
    try:
        out = engine.render(video, cues, erase_mode=erase_mode, color=color, dub=dub, voice=voice,
                            orig_mode=orig_mode, rate=int(rate), progress=lambda f, m: progress(f, desc=m))
    except RuntimeError as e:
        raise gr.Error(str(e))
    base = os.path.splitext(out)[0]
    return out, [out, base + ".vi.srt", base + ".zh.srt"], "Xong! Video đã lưu ở: " + out


with gr.Blocks(title="Dịch video Trung → Việt") as demo:
    gr.Markdown("# Dịch video tiếng Trung → tiếng Việt\n"
                "Xóa chữ Trung, chèn chữ Việt đúng chỗ, và lồng tiếng Việt khớp thời gian.")
    cues_state = gr.State([])
    with gr.Row():
        with gr.Column():
            video_in = gr.Video(label="1. Chọn video tiếng Trung", sources=["upload"])
            region = gr.Radio(engine.REGIONS, value=engine.REGIONS[0], label="Tìm chữ ở đâu?")
            scan_btn = gr.Button("Bước 1: Tìm chữ Trung và dịch", variant="primary")
        with gr.Column():
            video_out = gr.Video(label="Video tiếng Việt")
            files_out = gr.File(label="Tải về (video + phụ đề .srt)", file_count="multiple")
    status = gr.Markdown()
    table = gr.Dataframe(headers=HEADERS, datatype=["number", "number", "str", "str", "bool"],
                         label="Bản dịch: bấm vào ô để sửa. Bỏ dấu ở cột 'Lồng tiếng' nếu câu đó không cần đọc.",
                         interactive=True, wrap=True)
    with gr.Accordion("Cài đặt", open=True):
        with gr.Row():
            erase_mode = gr.Radio(engine.ERASE_MODES, value=engine.ERASE_MODES[0], label="Cách xóa chữ Trung")
            color = gr.Radio(list(engine.COLORS), value="Trắng", label="Màu chữ Việt")
        with gr.Row():
            dub = gr.Checkbox(value=True, label="Lồng tiếng Việt")
            voice = gr.Radio(list(engine.VOICES), value="Nữ (Hoài My)", label="Giọng đọc")
            orig_mode = gr.Radio(list(engine.ORIG_AUDIO), value="Nhỏ lại khi có lời Việt", label="Tiếng gốc")
            rate = gr.Slider(-30, 50, value=0, step=5, label="Tốc độ đọc (%)")
    render_btn = gr.Button("Bước 2: Làm video tiếng Việt", variant="primary")

    scan_btn.click(do_scan, [video_in, region], [cues_state, table, status])
    render_btn.click(do_render, [video_in, cues_state, table, erase_mode, color, dub, voice, orig_mode, rate],
                     [video_out, files_out, status])

if __name__ == "__main__":
    os.makedirs(engine.OUT_DIR, exist_ok=True)
    demo.queue().launch(inbrowser=True, allowed_paths=[engine.OUT_DIR])
