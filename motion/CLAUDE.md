# Video bằng HyperFrames

Thư mục `motion/` là project HyperFrames: `index.html` cùng các cảnh trong `compositions/`, ảnh và font trong `assets/`. Mọi đường dẫn trong file này tính từ `motion/`. Phần còn lại của repo, như `remotion/`, không thuộc project này: đừng sửa. Nhánh `main` chỉ có khung trống, mỗi task làm một video trên nhánh riêng.

| Có sẵn, không sửa | Mỗi task viết |
|---|---|
| `phong-cach/`: các phong cách video, bắt đầu từ `README.md` | `ho-so/nghien-cuu.md`: dữ kiện và nguồn |
| `scripts/`: tạo âm thanh, xuất và đo phim | `ho-so/kich-ban.md`: kịch bản |
| `package.json`, `hyperframes.json`, `.gitignore`, file này, và `.claude/` ở gốc repo | `loi-doc.json`, `index.html`, `compositions/`, `assets/` |

Người dùng nhờ thêm hoặc sửa phong cách thì được sửa `phong-cach/`.

## Luật chung

Đọc skill `hyperframes` trước khi dựng. Khi skill và file này nói khác nhau thì theo file này:

- Không chạy lệnh `hyperframes`, `npx` hoặc `npm` qua Bash: Chrome và mạng không chạy được trong sandbox của session. App chạy kiểm tra và xuất video thay bạn. Bỏ qua các bước `memory`, `doctor`, `events`, `history`, `preview`, `feedback`, `init` và registry của skill. `ho-so/kich-ban.md` thay cho `STORYLINES.md`, `SPEC.md`; không cần `REVIEW.md`.
- Tạo, sửa và đọc file bằng tool Write, Edit, Read, Glob, Grep. Không dùng Bash cho việc này: mỗi lệnh Bash phải chờ người dùng cho phép.
- Muốn kiểm tra: gọi `mcp__bridge__run_tests`, để trống `tests`. Tool tạo âm thanh, chạy `check` rồi chụp khung hình vào `renders/anh/`: đầu và giữa mỗi cảnh, và dải khung quanh mỗi chỗ cắt. Đọc các ảnh đó bằng tool Read để xem video trông thế nào.
- Lỗi do `check` báo có dòng `Fix:`. Sửa hết lỗi; cảnh báo thì cân nhắc.
- Dữ kiện, số và trích dẫn chỉ lấy từ `ho-so/nghien-cuu.md`. Ảnh và âm thanh chỉ dùng file có trong task, tài liệu gắn kèm hoặc repo. Thiếu thì vẽ bằng HTML và CSS. Không bịa số liệu, logo hoặc lời trích dẫn.
- Chữ tiếng Việt phải hiện đủ dấu.

## Âm thanh

Video có lời đọc tiếng Việt, nhạc nền và tiếng chuyển cảnh, trừ khi task ghi rõ là không có tiếng. Khi đó không tạo `loi-doc.json`.

Bạn chỉ viết `loi-doc.json`. App chạy `scripts/am_thanh.py` mỗi lần gọi `mcp__bridge__run_tests` để tạo file trong `assets/am-thanh/`; đừng tự tạo hay sửa file trong đó.

```json
{
  "phong_cach": "thoi-su",
  "canh": [
    { "id": "mo-dau", "giay": 4, "loi": "Lời đọc của cảnh, viết đúng như khi nói.", "nhan": ["khi nói"] },
    { "id": "ket", "giay": 5 }
  ]
}
```

- `phong_cach`: mã trong `phong-cach/am-thanh.json`. Mã này quyết định nhóm giọng, nhạc và tiếng chuyển cảnh.
- `canh` theo thứ tự chiếu. `giay` là độ dài tối thiểu; lời dài hơn thì cảnh tự dài ra. Cảnh không có `loi` chỉ có nhạc.
- `nghi`, tuỳ chọn trong cảnh: số giây lặng sau lời đọc.
- `nhan`, tuỳ chọn trong cảnh: các cụm từ có một tiếng nhấn đúng lúc được đọc, chép y nguyên từ `loi`.
- `giong`, tuỳ chọn, ở ngoài cùng hoặc trong một cảnh: tên giọng trong bảng dưới. Không ghi thì mỗi video tự lấy một giọng trong nhóm của phong cách. Có hai nhân vật hoặc hai người dẫn thì mỗi cảnh ghi một giọng.
- `nhac`, tuỳ chọn, ở ngoài cùng: nhận `ban-tin`, `nghiem`, `cong-nghe`, `nhe`, `hung-khoi`, `di-dom`, `am-ap`, `khong`, hoặc file nhạc người dùng gắn, ví dụ `assets/nhac.mp3`.
- Giọng đọc cả đoạn liền mạch và tự lên xuống theo dấu câu, nên dấu câu là chỉ đạo diễn xuất: xen câu ngắn với câu dài, tách ý cần nhấn thành câu riêng, dùng `…` khi ngập ngừng.
- Chèn được `[cười]`, `[thở dài]`, `[hắng giọng]` vào `loi`. Chỉ dùng khi người thật cũng làm thế ở đúng chỗ đó, tối đa hai lần mỗi video, và không dùng trong tin có người chết hoặc bị thương.
- Viết như người nói: có từ nối ("thế mà", "nhưng", "vậy là"), không chuỗi danh từ dài, không ba câu liền cùng độ dài hoặc cùng cách mở đầu.
- Trong `loi`, viết số, ngày, đơn vị và chữ tắt thành chữ đọc được: "hai mươi tám tháng mười hai", "bảy mươi lăm phần trăm".
- Người dùng gắn sẵn file lời đọc thì không viết `loi`: đặt file đó thành thẻ `<audio>` riêng.

| Giọng | Bắc | Trung | Nam |
|---|---|---|---|
| Nam, tự nhiên | Adam bựa, Hải Đăng, Phạm Tuyên, Xuân Vĩnh, Quốc Tuấn | Quang Sơn | Adam |
| Nam, tin tức | Minh Đức | | Minh Triết |
| Nam, kể chuyện | Thiện Minh, Thiền Tâm Đức, Thanh Bình | | Thái Sơn, Đức Trí |
| Nữ, tự nhiên | Trúc Ly, Ngọc Huyền, Đoan Trang | Ngọc Trân | |
| Nữ, tin tức | Mai Anh | | Thùy Dung |
| Nữ, kể chuyện | Ngọc Linh, Quỳnh Anh | | Thục Đoan, Mỹ Duyên, Kim Thanh |

Chọn giọng theo người đang nói và nơi câu chuyện diễn ra. Script cho máy nghe lại từng cảnh và đọc lại nếu sai lời. Nếu nó vẫn báo một cảnh khớp thấp thì sửa cách viết của từ bị nghe sai, thường là tên riêng hoặc chữ nước ngoài, rồi chạy lại.

Sau mỗi lần chạy, đọc `assets/am-thanh/moc.json`. Lời đọc quyết định nhịp video:

- `tong` là `data-duration` của root. `bat_dau` và `dai` là `data-start` và `data-duration` của từng cảnh.
- `tu` là giây bắt đầu của từng từ, tính từ đầu video. Cho chữ và hình hiện đúng lúc từ tương ứng được đọc; trong file cảnh thì trừ đi `bat_dau`.
- Đặt mọi thẻ `<audio>` trong `index.html`, mỗi cảnh có lời một thẻ và một thẻ cho nhạc:

```html
<audio id="nen" class="clip" src="assets/am-thanh/nen.mp3" data-start="0" data-duration="{tong}" data-track-index="10" data-volume="1"></audio>
<audio id="loi-mo-dau" class="clip" src="assets/am-thanh/mo-dau.mp3" data-start="{loi_bat_dau}" data-duration="{loi_dai}" data-track-index="11" data-volume="1"></audio>
```

`nen.mp3` đã gồm nhạc, tiếng chuyển cảnh, tiếng nhấn, và tự hạ xuống khi có lời: giữ `data-volume="1"`, không thêm hiệu ứng khác. Sửa `loi-doc.json` thì chạy lại, đọc lại `moc.json` và chỉnh các mốc theo.
