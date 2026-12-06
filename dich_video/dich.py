"""Dịch một video tiếng Trung sang tiếng Việt bằng một lệnh (không cần mở app).

    python dich_video/dich.py video.mp4
    python dich_video/dich.py video.mp4 --giong nam --tieng-goc tat --khong-long-tieng

Kết quả: dich_video/ket_qua/<tên>_tiengviet.mp4 (+ phụ đề .vi.srt và .zh.srt)
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine  # noqa: E402

GIONG = {"nu": "Nữ (Hoài My)", "nam": "Nam (Nam Minh)"}
TIENG_GOC = {"nho": "Nhỏ lại khi có lời Việt", "tat": "Tắt hẳn tiếng gốc", "giu": "Giữ nguyên"}


def show(frac, msg):
    print("\r[%3d%%] %-50s" % (frac * 100, msg), end="", flush=True)


def main():
    ap = argparse.ArgumentParser(description="Dịch video tiếng Trung sang tiếng Việt")
    ap.add_argument("video")
    ap.add_argument("--giong", choices=GIONG, default="nu", help="giọng đọc: nu / nam")
    ap.add_argument("--tieng-goc", choices=TIENG_GOC, default="nho", help="tiếng gốc: nho / tat / giu")
    ap.add_argument("--toc-do", type=int, default=0, help="tốc độ đọc, %% (vd 10 = nhanh hơn 10%%)")
    ap.add_argument("--khong-long-tieng", action="store_true", help="chỉ đổi chữ, không lồng tiếng")
    ap.add_argument("--lam-mo", action="store_true", help="làm mờ chữ Trung thay vì xóa sạch")
    ap.add_argument("--nua-duoi", action="store_true", help="chỉ tìm chữ ở nửa dưới video")
    ap.add_argument("--mau", choices=list(engine.COLORS), default="Trắng")
    ap.add_argument("--ban-dich", help="file .json bản dịch đã sửa (từ lần chạy trước)")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()

    if a.ban_dich:
        with open(a.ban_dich, encoding="utf-8") as f:
            cues = json.load(f)
    else:
        cues, _ = engine.scan(a.video, region=engine.REGIONS[1 if a.nua_duoi else 0], progress=show)
        print()
        engine.translate(cues, progress=show)
        print()
        os.makedirs(engine.OUT_DIR, exist_ok=True)
        saved = os.path.join(engine.OUT_DIR, os.path.splitext(os.path.basename(a.video))[0] + "_bandich.json")
        with open(saved, "w", encoding="utf-8") as f:
            json.dump(cues, f, ensure_ascii=False, indent=1)
        print("Bản dịch (sửa được, rồi chạy lại với --ban-dich):", saved)
    for c in cues:
        print("  %6.2f-%6.2f  %s  ->  %s" % (c["start"], c["end"], c["zh"], c["vi"]))

    out = engine.render(a.video, cues, out_path=a.out, erase_mode=engine.ERASE_MODES[1 if a.lam_mo else 0],
                        color=a.mau, dub=not a.khong_long_tieng, voice=GIONG[a.giong],
                        orig_mode=TIENG_GOC[a.tieng_goc], rate=a.toc_do, progress=show)
    print("\nXong! Video ở đây:", out)


if __name__ == "__main__":
    main()
