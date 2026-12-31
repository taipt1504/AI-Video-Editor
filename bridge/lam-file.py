"""Tạo bridge.cluster.json để nhập vào Bridge. Chạy lại sau khi sửa workflow ở đây."""
import json, pathlib

goc = pathlib.Path(__file__).resolve().parent
REPO = "https://github.com/taipt1504/AI-Video-Editor.git"
HF = "HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_SKIP_SKILLS=1 npx --yes hyperframes@0.10.84"
# Tờ ảnh ghép của lần trước không tự mất, nên xoá cả thư mục trước khi chụp.
kiem = f"cd motion && rm -rf renders/anh && {HF} check && {HF} snapshot --frames 9 -o renders/anh"
xuat = (f"cd motion && {HF} render --quality looks -o renders/video.mp4"
        " && ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration,size -of default=nw=1 renders/video.mp4"
        ' && mkdir -p "$HOME/Movies/Bridge"'
        ' && cp renders/video.mp4 "$HOME/Movies/Bridge/video-$(date +%Y%m%d-%H%M%S).mp4"')

def ai(id, ten, prompt, access, output):
    return {"id": id, "name": ten, "kind": "agent", "prompt": prompt, "access": access, "output": output, "on_fail": {"do": "fix"}}

def lenh(id, ten, command):
    return {"id": id, "name": ten, "kind": "command", "command": command, "on_fail": {"do": "fix"}}

def duyet(id, ten, subject, text=""):
    return {"id": id, "name": ten, "kind": "approve", "subject": subject, "text": text, "on_fail": {"do": "fix"}}

kich_ban = """Đọc {task_id} và tài liệu gắn kèm, rồi lập kịch bản cho một video. Chưa viết code.

Hỏi người dùng nếu thiếu một trong các điểm sau mà task không cho phép tự chọn: người xem là ai, thông điệp chính, thời lượng, khung ngang hay dọc.
Không nêu gì thì dùng: 20 giây, 1920x1080, 30 fps, không có tiếng.

Trong report:
- Mỗi cảnh là một yêu cầu, theo thứ tự chiếu. Ghi mốc bắt đầu và kết thúc bằng giây, chữ hiện trên màn hình đúng từng chữ, hình ảnh, chuyển động.
- Tiêu chí nghiệm thu là điều nhìn thấy được trên khung hình, ví dụ "giây 3 tới 6 hiện đủ dòng chữ X".
- Tổng thời lượng các cảnh bằng thời lượng video. Chữ phải kịp đọc: ít nhất 1 giây cho mỗi 3 từ.
- Ghi màu nền, màu chữ, font và tỉ lệ khung hình thành một yêu cầu riêng.
- Chỉ có một phần việc, thuộc repo ai-editor, chỉ sửa trong thư mục motion/."""

dung = """Dựng video theo report đã duyệt của {task_id}. Gọi skill hyperframes và đọc motion/CLAUDE.md trước. Chỉ sửa trong thư mục motion/; đường dẫn dưới đây tính từ thư mục đó.

- Tạo và sửa file bằng tool Write và Edit, không ghi file bằng lệnh Bash: mỗi lệnh Bash phải chờ người dùng cho phép.
- Viết index.html, và compositions/ khi có nhiều cảnh. Thay hết nội dung mẫu, kể cả chữ "Title".
- File ảnh và âm thanh người dùng gắn vào task thì chép vào assets/.
- Kiểm tra bằng mcp__bridge__run_tests với tests để trống, rồi mở từng ảnh trong renders/anh/ bằng tool Read. Sửa tới khi check đạt và ảnh đúng kịch bản.
- Tiêu chí nghiệm thu ở đây kiểm bằng ảnh, không viết test và không cần link_test."""

xem = """Đọc report của {task_id} để biết kịch bản, rồi mở từng ảnh trong motion/renders/anh/ bằng tool Read. Tên ảnh có mốc thời gian.

Đối chiếu ảnh với từng cảnh. Kết luận không đạt khi có một trong các lỗi:
- thiếu cảnh, sai thứ tự, hoặc chữ khác kịch bản;
- chữ mất dấu tiếng Việt, tràn khung, chồng nhau, quá nhỏ hoặc chìm vào nền;
- khung hình trống giữa cảnh, hoặc còn nội dung mẫu như chữ "Title". Ảnh rơi vào nửa giây đầu của một cảnh thì chữ chưa hiện hết là bình thường.

Mỗi lỗi nêu tên ảnh, mốc giây và cần sửa gì. Không đánh trượt vì gu thẩm mỹ. Ảnh chỉ là một số thời điểm: cảnh nào không có ảnh thì đọc code của cảnh đó."""

buoc = [
    ai("report", "Viết kịch bản", kich_ban, "read", "report"),
    duyet("ok-report", "Duyệt kịch bản", "report"),
    ai("code", "Dựng video", dung, "write", "none"),
    lenh("verify", "Kiểm tra và chụp khung hình", "{lenh_kiem_chung}"),
    ai("look", "AI xem lại khung hình", xem, "read", "verdict"),
    lenh("render", "Xuất MP4", xuat),
    duyet("ok-video", "Xem video", "text", "Mở file mới nhất trong thư mục Movies/Bridge và xem hết. Cần đổi gì thì ghi rõ giây thứ mấy."),
    {"id": "handoff", "name": "Bàn giao", "kind": "handoff", "mode": "local", "on_fail": {"do": "fix"}},
]

cum = {
    "bridge": 1,
    "name": "AI Editor",
    "config": {
        "workflows": [{"id": "video", "name": "Tạo video", "steps": buoc}],
        "workflow": "video",
        "handoff": "local",
        "max_fix": 3,
        "parallel": 1,
        "branch": "video/{task_id}",
    },
    "repos": [{"name": "ai-editor", "remote_url": REPO, "verify_cmd": kiem}],
}
(goc / "bridge.cluster.json").write_text(json.dumps(cum, ensure_ascii=False, indent=2) + "\n")
