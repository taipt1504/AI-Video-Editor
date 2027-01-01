"""Xuất MP4 rồi đo chính file đó. Lỗi kỹ thuật thì thoát với mã 1; cảnh báo để đạo diễn xem.
Chạy: cd motion && uv run --no-project --with numpy python scripts/xuat_phim.py nhap|that
Ra renders/nhap.mp4 hoặc renders/video.mp4, và renders/phim/: bao-cao.md, canh-<số>-<id>.jpg."""
import json, os, pathlib, re, shutil, subprocess, sys
import numpy as np

GOC = pathlib.Path(__file__).resolve().parent.parent
os.chdir(GOC)
KIEU = sys.argv[1]
PHIM, KQ = pathlib.Path({"nhap": "renders/nhap.mp4", "that": "renders/video.mp4"}[KIEU]), pathlib.Path("renders/phim")

def chay(*a):
    return subprocess.run(a, capture_output=True, text=True)

if "--chi-do" not in sys.argv:
    subprocess.run(["npx", "--yes", "hyperframes@0.10.84", "render", "--quality", {"nhap": "draft", "that": "looks"}[KIEU], "--quiet", "-o", str(PHIM)],
                   check=True, env=os.environ | {"HYPERFRAMES_NO_TELEMETRY": "1", "HYPERFRAMES_SKIP_SKILLS": "1"})
CO_TIENG = pathlib.Path("loi-doc.json").exists()
loi, canh_bao = [], []

def thong_tin():
    return json.loads(chay("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(PHIM)).stdout)

tt = thong_tin()
co_audio = any(s["codec_type"] == "audio" for s in tt["streams"])
if co_audio and "--chi-do" not in sys.argv:
    # Đưa độ to về mức chung của mạng xã hội.
    tam = PHIM.with_suffix(".tam.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(PHIM), "-map", "0:v", "-map", "0:a", "-c:v", "copy",
                    "-af", "loudnorm=I=-15:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", str(tam)], check=True)
    tam.replace(PHIM)
    tt = thong_tin()

hinh = next(s for s in tt["streams"] if s["codec_type"] == "video")
rong, cao, dai = hinh["width"], hinh["height"], float(hinh.get("duration") or tt["format"]["duration"])
goc = pathlib.Path("index.html").read_text()
the = re.search(r'<[^>]*data-composition-id="[^"]*"[^>]*data-width[^>]*>', goc, re.S)
def so(ten, s):
    m = re.search(rf'{ten}="([\d.]+)"', s)
    return float(m[1]) if m else None
if the and (so("data-width", the[0]), so("data-height", the[0])) != (rong, cao):
    loi.append(f"Khung {rong}x{cao} khác khung khai trong index.html.")

canh = []
if CO_TIENG:
    moc = json.loads(pathlib.Path("assets/am-thanh/moc.json").read_text())
    canh = [(c["id"], c["bat_dau"], c["dai"]) for c in moc["canh"]]
    if abs(dai - moc["tong"]) > .2:
        loi.append(f"Video dài {dai:.2f} giây, moc.json là {moc['tong']} giây.")
    if not co_audio:
        loi.append("Có loi-doc.json nhưng MP4 không có tiếng.")
    for c in moc["canh"]:
        if "loi_dai" in c:
            m = re.search(rf'<audio[^>]*am-thanh/{c["id"]}\.mp3[^>]*>', goc, re.S)
            if not m:
                loi.append(f"index.html thiếu thẻ audio cho cảnh {c['id']}.")
            elif so("data-start", m[0]) is None or abs(so("data-start", m[0]) - c["loi_bat_dau"]) > .05:
                loi.append(f"Lời cảnh {c['id']} phải bắt đầu ở {c['loi_bat_dau']} giây.")
    if not re.search(r"<audio[^>]*am-thanh/nen\.mp3", goc, re.S):
        loi.append("index.html thiếu thẻ audio cho nen.mp3.")
else:
    for m in re.finditer(r"<[^>]*data-composition-src=[^>]*>", goc, re.S):
        canh.append(((re.search(r'data-composition-src="[^"]*?([^/"]+)\.html"', m[0]) or [0, "canh"])[1], so("data-start", m[0]) or 0, so("data-duration", m[0]) or 0))
if not canh:
    canh = [("phim", 0, dai)]

# Hình: đoạn đen, đoạn đứng hình.
do = chay("ffmpeg", "-hide_banner", "-i", str(PHIM), "-vf", "scale=480:-2,blackdetect=d=0.3:pix_th=0.04,freezedetect=n=0.0005:d=4", "-an", "-f", "null", "-").stderr
for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", do):
    canh_bao.append(f"Màn hình đen từ {float(a):.1f} tới {float(b):.1f} giây.")
bat = re.findall(r"freeze_start: ([\d.]+)", do)
ket = re.findall(r"freeze_end: ([\d.]+)", do) + [str(dai)]
for a, b in zip(bat, ket):
    canh_bao.append(f"Hình đứng yên từ {float(a):.1f} tới {float(b):.1f} giây.")

# Tiếng: độ to, đỉnh, khoảng lặng.
am = "không có tiếng"
if co_audio:
    do = chay("ffmpeg", "-hide_banner", "-i", str(PHIM), "-vn", "-af", "silencedetect=n=-45dB:d=1.5,ebur128=peak=true", "-f", "null", "-").stderr
    cuoi = do[do.rfind("Summary:"):]
    to, dinh = float(re.search(r"I:\s+(-?[\d.]+|-inf)", cuoi)[1]), float(re.search(r"Peak:\s+(-?[\d.]+|-inf)", cuoi)[1])
    am = f"{to:.1f} LUFS, đỉnh {dinh:.1f} dBTP"
    if not -18 <= to <= -13:
        loi.append(f"Độ to {to:.1f} LUFS, cần từ -18 tới -13.")
    if dinh > -.5:
        loi.append(f"Đỉnh {dinh:.1f} dBTP, tiếng có thể bị vỡ.")
    for a, b in re.findall(r"silence_start: (-?[\d.]+).*?silence_end: ([\d.]+)", do, re.S):
        canh_bao.append(f"Im lặng hoàn toàn từ {float(a):.1f} tới {float(b):.1f} giây.")

# Mỗi cảnh ba khung: vừa vào, giữa, trước khi cắt. Đo phần khung hình có nội dung.
shutil.rmtree(KQ, ignore_errors=True)
KQ.mkdir(parents=True)
nho = (160, 90) if rong >= cao else (90, 160)
bang = []
for i, (ten, dau, d) in enumerate(canh, 1):
    cuoi_canh = min(dau + d, dai)
    luc = [min(dau + .5, cuoi_canh - .1), dau + (cuoi_canh - dau) / 2, cuoi_canh - .3]
    day = []
    for t in luc:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", str(PHIM), "-frames:v", "1", "-vf", f"scale={nho[0]}:{nho[1]}",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        a = np.frombuffer(raw, np.uint8).reshape(nho[1], nho[0], 3).astype(int)
        # Ô 10x10 có chênh lệch sáng bên trong, hoặc khác màu nền, là ô có nội dung.
        o = a.reshape(nho[1] // 10, 10, nho[0] // 10, 10, 3).swapaxes(1, 2)
        nen = np.median(a.reshape(-1, 3), 0)
        day.append(int(100 * (((o.max((2, 3)) - o.min((2, 3))).max(-1) > 40) | (np.abs(o.mean((2, 3)) - nen).max(-1) > 25)).mean()))
    if day[1] < 30:
        canh_bao.append(f"Cảnh {i} ({ten}): giữa cảnh, giây {luc[1]:.1f}, chỉ {day[1]}% khung hình có nội dung.")
    bang.append(f"| {i} | {ten} | {dau:.1f} | {d:.1f} | {luc[0]:.1f} / {luc[1]:.1f} / {luc[2]:.1f} | {day[0]}% / {day[1]}% / {day[2]}% |")
    vao = [x for t in luc for x in ("-ss", f"{max(0, t):.3f}", "-i", str(PHIM))]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *vao, "-filter_complex",
                    ";".join(f"[{j}:v]trim=end_frame=1,scale={960 if rong >= cao else 540}:-2[v{j}]" for j in range(3)) + ";[v0][v1][v2]hstack=3",
                    "-frames:v", "1", "-update", "1", str(KQ / f"canh-{i:02d}-{ten}.jpg")], check=True)

bc = [f"# Đo file {PHIM}", "", f"{rong}x{cao}, {hinh['r_frame_rate']} fps, {dai:.2f} giây, {am}.", "",
      "## Lỗi kỹ thuật", *([f"- {x}" for x in loi] or ["Không có."]), "",
      "## Cảnh báo để đạo diễn xem", *([f"- {x}" for x in canh_bao] or ["Không có."]), "",
      "## Từng cảnh", "| Cảnh | Tên | Bắt đầu | Dài | Ba khung ở giây | Khung có nội dung |", "|---|---|---|---|---|---|", *bang]
(KQ / "bao-cao.md").write_text("\n".join(bc) + "\n")
print("\n".join(bc))
sys.exit(1 if loi else 0)
