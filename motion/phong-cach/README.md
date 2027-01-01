# Phong cách video

Mỗi video theo đúng một phong cách. File của phong cách quy định giọng văn, cấu trúc, hình, âm thanh, và điều đạo diễn soi thêm. Thông số giọng đọc và nhạc nằm trong `am-thanh.json`.

## Chọn phong cách

1. Task có dòng `Phong cách: <mã>` thì dùng đúng mã đó. Chỉ đổi khi mục "Không dùng khi" cấm, và ghi lý do.
2. Task không ghi thì hỏi: xem xong, người xem cần **làm được gì**?

| Người xem cần | Mã |
|---|---|
| Biết chuyện gì vừa xảy ra | `thoi-su` |
| Hiểu vì sao và điều gì sắp tới | `phan-tich` |
| Đi cùng một con người, một nơi có thật | `phong-su` |
| Nắm cơ chế, đánh đổi, ở mức người trong nghề | `ky-thuat` |
| Hiểu một khái niệm lần đầu nghe | `giai-thich` |
| Nhớ một phát hiện từ số liệu | `so-lieu` |
| Tự tay làm được | `huong-dan` |
| Muốn dùng thử, tham gia | `gioi-thieu` |
| Cười, rồi nghĩ lại | `hai-huoc` |
| Xúc động, đồng cảm | `ke-chuyen` |

3. Phân vân giữa hai mã thì chọn mã hợp với dữ liệu đang có, không chọn mã phải bịa thêm chất liệu.
4. Chủ đề có người chết, chiến sự, thảm hoạ, bệnh nặng: không dùng `hai-huoc`, `gioi-thieu`.

Khung dọc, video ngắn hay dài là định dạng, không phải phong cách: phong cách nào cũng làm được. Khung dọc 1080x1920 thì cảnh ngắn đi một nửa, một chủ thể ở giữa, và có phụ đề vì nhiều người xem tắt tiếng.

## Luật chung cho mọi phong cách

- **Đúng trước, hay sau.** Dữ kiện, số, trích dẫn chỉ lấy từ `ho-so/nghien-cuu.md`. Phong cách đổi cách kể, không đổi sự thật.
- **Viết cho tai.** Lời đọc lên phải trôi. Ước lượng 3,5 tới 4,5 tiếng mỗi giây lời đọc, tính cả chỗ ngắt câu. Hình không lặp lại y nguyên lời; hình cho thấy, lời giải nghĩa.
- **5 giây đầu có lý do để xem tiếp.** Khung hình đầu tiên đã có nội dung, không đen, không chỉ có tiêu đề.
- **Khung hình đầy đặn.** Hình chính chiếm ít nhất 40% bề ngang hoặc bề cao. Không để khung hoặc thẻ trống chờ chữ hiện. Hạn chế nền tối phẳng với chữ nhỏ trôi giữa.
- **Mỗi cảnh một bố cục riêng, một động tác chính.** Cứ 2 tới 4 giây có điều mới, trừ khoảng lặng có chủ ý.
- **Màu mặc định là điểm xuất phát.** Có màu thương hiệu, hoặc chất liệu của chủ đề gợi màu khác, thì đổi và ghi trong kịch bản. Giữ độ tương phản.
- Chỉ dùng font có đủ dấu tiếng Việt: Inter, Montserrat, Nunito, Oswald, EB Garamond, Playfair Display, Open Sans, Roboto, JetBrains Mono. Không dùng Poppins, Lato, Outfit, Archivo Black cho chữ tiếng Việt.

## Thêm phong cách

Chép file của phong cách gần nhất, sửa đủ các mục, thêm một dòng vào `am-thanh.json` và một dòng vào bảng trên. Phong cách mới phải khác phong cách cũ ở điều người xem cần, không chỉ khác màu.
