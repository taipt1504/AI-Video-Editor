# Video bằng HyperFrames

Thư mục `motion/` là project HyperFrames: `index.html` cùng các cảnh trong `compositions/`, ảnh và font trong `assets/`. Mọi đường dẫn trong file này tính từ `motion/`. Phần còn lại của repo, như `remotion/`, không thuộc project này: đừng sửa. Nhánh `main` chỉ có khung trống, mỗi task làm một video trên nhánh riêng.

Đọc skill `hyperframes` trước khi viết. Khi skill và file này nói khác nhau thì theo file này:

- Không chạy lệnh `hyperframes`, `npx` hoặc `npm` qua Bash: Chrome và mạng không chạy được trong sandbox của session. App chạy kiểm tra và xuất video thay bạn. Bỏ qua các bước `memory`, `doctor`, `events`, `history`, `preview`, `feedback`, `init` và registry của skill.
- Tạo, sửa và đọc file bằng tool Write, Edit, Read, Glob, Grep. Không dùng Bash cho việc này: mỗi lệnh Bash phải chờ người dùng cho phép.
- Muốn kiểm tra: gọi `mcp__bridge__run_tests`, để trống `tests`. Tool chạy `check` rồi chụp các khung hình vào `renders/anh/`. Đọc các ảnh đó bằng tool Read để xem video trông thế nào.
- Lỗi do `check` báo có dòng `Fix:`. Sửa hết lỗi; cảnh báo thì cân nhắc.
- Chỉ dùng ảnh, âm thanh, số liệu có trong task, trong tài liệu gắn kèm hoặc trong repo. Thiếu thì vẽ bằng HTML và CSS. Không bịa số liệu, logo hoặc lời trích dẫn.
- Video không có tiếng, trừ khi task có kèm file âm thanh.
- Chữ tiếng Việt phải hiện đủ dấu.
- Không sửa `package.json`, `hyperframes.json`, `.gitignore`, `CLAUDE.md` và `.claude/` ở gốc repo.
