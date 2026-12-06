# App dịch video tiếng Trung → tiếng Việt

App này lấy một video có chữ Trung (Douyin, phim Trung Quốc...) và:

1. **Tìm chữ Trung** trong video: phụ đề, tiêu đề, chữ trên màn hình. Biết chữ hiện lúc nào, ở chỗ nào.
2. **Dịch sang tiếng Việt** (Google Dịch, miễn phí). Bạn xem lại và sửa bản dịch ngay trong app.
3. **Xóa sạch chữ Trung** và **viết chữ Việt vào đúng chỗ đó**.
4. **Lồng tiếng Việt khớp thời gian**: mỗi câu bắt đầu đúng lúc phụ đề hiện. Câu nào dài quá thì máy tự đọc
   nhanh hơn cho vừa. Tiếng gốc nhỏ lại khi có lời Việt (hoặc tắt hẳn, tùy bạn chọn).

Tất cả đều miễn phí. Cần có mạng internet cho phần dịch và giọng đọc.

## Cách mở app

- **Windows:** nhấp đúp vào `Mo_App_Windows.bat`
- **Mac / Linux:** chạy `bash dich_video/Mo_App_Mac_Linux.sh`

Lần đầu máy sẽ tự cài các thứ cần thiết (mất vài phút). Sau đó app tự mở trong trình duyệt.
Nếu báo thiếu Python: cài từ https://www.python.org/downloads/ (trên Windows nhớ tick ô **Add Python to PATH**).

## Cách dùng

1. Kéo video vào ô **"Chọn video tiếng Trung"**.
2. Bấm **Bước 1: Tìm chữ Trung và dịch**. Đợi một chút.
3. Xem bảng bản dịch. Bấm vào ô nào để sửa. Bỏ dấu ở cột **Lồng tiếng** cho những câu không cần đọc
   (ví dụ tiêu đề nằm suốt video, máy đã tự bỏ dấu sẵn).
4. Chọn giọng (nữ / nam), cách xóa chữ, màu chữ, tiếng gốc.
5. Bấm **Bước 2: Làm video tiếng Việt**.

Video xong nằm trong thư mục `dich_video/ket_qua/`, kèm 2 file phụ đề `.vi.srt` (tiếng Việt) và `.zh.srt` (tiếng Trung).

## Mẹo

- Nếu máy xóa nhầm chữ không phải phụ đề ở phía trên video, chọn **"Chỉ nửa dưới (phụ đề)"**.
- Chỗ xóa trông bị lem? Thử **"Làm mờ vùng chữ"**.
- Giọng đọc nhanh quá? Kéo **Tốc độ đọc** xuống, hoặc sửa câu Việt cho ngắn lại.
- Tiếng gốc là tiếng người Trung nói. Chọn **"Tắt hẳn tiếng gốc"** nếu không muốn nghe lẫn
  (nhưng sẽ mất cả nhạc nền).

## Dùng bằng dòng lệnh (không cần mở app)

```
python dich_video/dich.py video.mp4
python dich_video/dich.py video.mp4 --giong nam --tieng-goc tat
python dich_video/dich.py video.mp4 --ban-dich dich_video/ket_qua/video_bandich.json
```

Phông chữ: Be Vietnam Pro (giấy phép SIL OFL, xem `fonts/OFL-BeVietnamPro.txt`).
