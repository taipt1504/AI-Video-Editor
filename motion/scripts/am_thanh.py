"""Tạo lời đọc, nhạc nền và hiệu ứng từ loi-doc.json. App chạy file này trước khi kiểm tra video.
Chạy tay: cd motion && uv run --no-project --no-build --exclude-newer 2026-12-28 --with numpy --with scipy --with vieneu==3.9.2 python scripts/am_thanh.py
Ra assets/am-thanh/: <id cảnh>.mp3, nen.mp3, moc.json. Giọng đọc VieNeu-TTS chạy trên máy này, lời không gửi đi đâu.
Lần đầu tải model khoảng 700 MB từ Hugging Face; các lần sau không cần mạng."""
import difflib, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile, unicodedata
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

GOC = pathlib.Path(__file__).resolve().parent.parent
VAO, RA, BANG = GOC / "loi-doc.json", GOC / "assets/am-thanh", GOC / "phong-cach/am-thanh.json"
TRUOC = 0.4   # khoảng lặng trước lời đọc của mỗi cảnh, giây
SR = 44100
# Nhạc tự tổng hợp nên không vướng bản quyền. Số là nốt MIDI; phách tính trong ô 8 phách.
NHAC = {
    "ban-tin":   dict(bpm=104, hop=[(50, 57, 65), (46, 53, 62), (41, 48, 57), (48, 55, 64)], nen=.13, rai=.17, tat=.09, tram=(0, 1.5, 4, 5.5), trong=.5, xeng=.05),
    "nghiem":    dict(bpm=72,  hop=[(50, 57, 65), (46, 53, 62), (43, 50, 58), (45, 52, 60)], nen=.19, rai=.09, tat=.25, tram=(0, 4), trong=0, xeng=0),
    "cong-nghe": dict(bpm=112, hop=[(45, 52, 60), (41, 48, 57), (48, 55, 64), (43, 50, 59)], nen=.11, rai=.19, tat=.07, tram=(0, 2, 4, 6), trong=.28, xeng=.05),
    "nhe":       dict(bpm=96,  hop=[(48, 55, 64), (45, 52, 60), (41, 48, 57), (43, 50, 59)], nen=.12, rai=.17, tat=.16, tram=(0, 4), trong=.18, xeng=.03),
    "hung-khoi": dict(bpm=120, hop=[(48, 55, 64), (43, 50, 59), (45, 52, 60), (41, 48, 57)], nen=.15, rai=.18, tat=.12, tram=(0, 1, 2, 3, 4, 5, 6, 7), trong=.55, xeng=.07),
    "di-dom":    dict(bpm=126, hop=[(48, 52, 55), (45, 48, 52), (50, 53, 57), (43, 47, 50)], nen=0,   rai=.26, tat=.05, tram=(0, 2, 4, 6), trong=.15, xeng=.05, lac=.17),
    "am-ap":     dict(bpm=66,  hop=[(48, 55, 64), (41, 48, 57), (45, 52, 60), (43, 50, 59)], nen=.18, rai=.13, tat=.4,  tram=(0,), trong=0, xeng=0),
}

if not VAO.exists():
    print("Không có loi-doc.json: video không có tiếng.")
    sys.exit(0)
D, bang = json.loads(VAO.read_text()), json.loads(BANG.read_text())
if D.get("phong_cach") not in bang:
    sys.exit(f"loi-doc.json: phong_cach phải là một trong {', '.join(bang)}.")
PC = bang[D["phong_cach"]] | {k: D[k] for k in ("nhac",) if k in D}
CANH = D["canh"]
ids = [c["id"] for c in CANH]
if len(set(ids)) != len(ids) or not all(re.fullmatch(r"[a-z0-9-]+", i) and i != "nen" for i in ids):
    sys.exit("loi-doc.json: id cảnh phải khác nhau, chỉ gồm a-z, 0-9, dấu gạch ngang, và không phải 'nen'.")
if PC["nhac"] not in NHAC and PC["nhac"] != "khong" and not (GOC / PC["nhac"]).is_file():
    sys.exit(f"loi-doc.json: nhac là khong, {', '.join(NHAC)}, hoặc đường dẫn file có thật; không phải {PC['nhac']!r}.")

RA.mkdir(parents=True, exist_ok=True)
dau = hashlib.sha256(VAO.read_bytes() + BANG.read_bytes() + pathlib.Path(__file__).read_bytes()).hexdigest()
MOC = RA / "moc.json"
if MOC.exists() and json.loads(MOC.read_text())["dau"] == dau:
    print("Âm thanh đã khớp loi-doc.json, giữ nguyên.")
    sys.exit(0)

def dai(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))

def loc(x, kieu, hz):
    return sosfilt(butter(2, hz, kieu, fs=SR, output="sos"), x)

def nap_giong():
    """Dùng model đã tải; chưa có hoặc tải dở thì bật mạng rồi chạy lại từ đầu."""
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    from vieneu import Vieneu
    try:
        return Vieneu(backend="onnx")
    except Exception:
        if os.environ["HF_HUB_OFFLINE"] == "0":
            raise
        print("Đang tải model giọng đọc, chỉ cần một lần.", flush=True)
        os.execve(sys.executable, [sys.executable, *sys.argv], os.environ | {"HF_HUB_OFFLINE": "0"})

def may_nghe():
    """Bộ nhận chữ và model của nó, hoặc None. Bản sao repo của task không có models/ nên tìm cả ở repo gốc."""
    lenh = shutil.which("whisper-cli") or "/Applications/Bridge.app/Contents/MacOS/whisper-cli"
    chung = subprocess.run(["git", "-C", str(GOC), "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True).stdout.strip()
    for g in (GOC.parent, pathlib.Path(chung or GOC).parent):
        if (m := g / "models/ggml-large-v3-turbo.bin").is_file() and pathlib.Path(lenh).is_file():
            return lenh, str(m)

def nghe(am):
    """Nhận chữ các bản đọc: {tên: [[từ, giây], ...]}; từ trong một con số không có giây riêng."""
    with tempfile.TemporaryDirectory() as t:
        ten = {k: pathlib.Path(t) / f"{k}.wav" for k in am}
        for k, x in am.items():
            subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ar", "16000", str(ten[k])], input=x.astype(np.float32).tobytes(), check=True)
        subprocess.run([MAY[0], "-m", MAY[1], "-l", "vi", "-np", "-ojf", "-nfa", "-dtw", "large.v3.turbo", *map(str, ten.values())], capture_output=True, check=True)
        from sea_g2p import Normalizer   # đi kèm vieneu: "12" -> "mười hai", để so được với lời viết bằng chữ
        doc_so, ra = Normalizer(), {}
        for k, p in ten.items():
            tu = []
            for c in (c for d in json.loads(pathlib.Path(f"{p}.json").read_text(errors="replace"))["transcription"] for c in d["tokens"]):
                if c["text"].startswith("[_") or c.get("t_dtw", -1) < 0:
                    continue
                if c["text"].startswith(" ") or not tu:
                    tu.append(["", max(0, c["t_dtw"] / 100 - .09)])   # mốc DTW trễ đều khoảng 0,09 giây
                tu[-1][0] += c["text"].strip()
            ra[k] = [[v, None if so else s] for w, s in tu for so in [re.search(r"\d", w)] for v in (doc_so.normalize(w) if so else w).split()]
        return ra

def am_tiet(w):
    """Bỏ khác biệt vùng miền mà máy hay nhận lẫn: r/d/gi, tr/ch, s/x."""
    w = re.sub(r"\W", "", unicodedata.normalize("NFC", w.lower()))
    return re.sub(r"^(tr|s|r|gi)(?=.)", lambda m: {"tr": "ch", "s": "x", "r": "d", "gi": "d"}[m[1]], w)

def so_khop(loi, nhan):
    return difflib.SequenceMatcher(None, [am_tiet(w) for w in loi], [am_tiet(w) for w, _ in nhan], autojunk=False)

def chu(loi):
    return re.findall(r"\w+", re.sub(r"\[.*?\]", " ", loi))

def moc_tu(c, nhan, x):
    """Giây bắt đầu từng từ: neo vào từ máy nghe đúng, phần còn lại chia đều theo thời gian có tiếng."""
    loi, dau_the = chu(c["loi"]), c["loi"].lstrip().startswith("[")   # cảnh mở bằng [cười] thì từ đầu không ở giây 0
    buoc = SR // 100
    to = np.sqrt((x[:len(x) // buoc * buoc].reshape(-1, buoc) ** 2).mean(1)) > .012
    co = np.concatenate([[0], np.cumsum(to + 1e-4)])   # giây thường -> lượng tiếng đã phát
    gio = np.arange(len(co)) / 100
    neo = [(-1e-6, 0.0)]
    for a, b, n in so_khop(loi, nhan).get_matching_blocks():
        for k in range(n):
            if (a + k or dau_the) and (nhan[b + k][1] or 0) > neo[-1][1]:
                neo.append((a + k, nhan[b + k][1]))
    neo.append((len(loi), gio[-1]))
    i, s = zip(*neo)
    luong = np.interp(np.arange(len(loi)), i, np.interp(s, gio, co))
    return [[w, float(t)] for w, t in zip(loi, np.interp(luong, co, gio))]

def doc(c, lan):
    """Một bản đọc của cảnh. Cùng lời, cùng giọng, cùng lần thì ra đúng bản cũ."""
    np.random.seed(int(hashlib.sha256(f"{c['giong']}|{c['loi']}|{lan}".encode()).hexdigest()[:8], 16))
    x = V.infer(c["loi"], voice=c["giong"]).astype(float)
    co = np.flatnonzero(np.abs(x) > .01)
    x = resample_poly(x[max(0, co[0] - 1500):co[-1] + 6000], 147, 160)   # 48 kHz về 44,1 kHz
    return x * .13 / np.sqrt((x[np.abs(x) > .01] ** 2).mean())

def doc_het():
    """Đọc mọi cảnh, cho máy nghe lại; cảnh nào sai lời thì đọc lại tối đa hai lần rồi giữ bản đúng nhất."""
    co = {c["id"]: c for c in CANH if c.get("loi")}
    tot, can = {}, list(co)
    for lan in range(3):
        am = {i: doc(co[i], lan) for i in can}
        nhan = nghe(am) if MAY and am else {i: [] for i in am}
        for i in can:
            diem = so_khop(chu(co[i]["loi"]), nhan[i]).ratio()
            if i not in tot or diem > tot[i][0]:
                tot[i] = diem, am[i], nhan[i]
        can = [i for i in can if tot[i][0] < .9] if MAY else []
    tu = {}
    for i, (diem, x, nhan) in tot.items():
        if MAY and diem < .8:
            print(f"Cảnh {i}: máy nghe lại chỉ khớp {diem:.0%}, người nên nghe lại. Máy nghe ra: {' '.join(w for w, _ in nhan)}")
        tu[i] = moc_tu(co[i], nhan, x)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af",
                        "highpass=f=60,acompressor=threshold=-20dB:ratio=2:attack=15:release=180:makeup=1.4,alimiter=limit=0.7:level=false",
                        "-ar", str(SR), "-b:a", "192k", str(RA / f"{i}.mp3")], input=x.astype(np.float32).tobytes(), check=True)
    return tu

def tach(s):
    return re.findall(r"\w+", s.lower())

def tim(cum, tu):
    """Giây bắt đầu của cụm từ trong lời đọc."""
    can, co = tach(cum), [(x, s) for w, s in tu for x in tach(w)]
    for i in range(len(co) - len(can) + 1):
        if [x for x, _ in co[i:i + len(can)]] == can:
            return co[i][1]
    sys.exit(f"loi-doc.json: không thấy cụm {cum!r} trong lời đọc của cảnh.")

# Lời đọc quyết định độ dài cảnh; "giay" chỉ là độ dài tối thiểu.
if any(c.get("loi") for c in CANH):
    V, MAY = nap_giong(), may_nghe()
    if not MAY:
        print("Không có bộ nhận chữ: không nghe lại được lời đọc, mốc từng từ chỉ là ước lượng.")
    ten = [v for _, v in V.list_preset_voices()]
    # Không chọn giọng thì mỗi video một giọng trong nhóm của phong cách.
    chung = D.get("giong") or PC["giong"][int(dau[:8], 16) % len(PC["giong"])]
    for c in CANH:
        c["giong"] = c.get("giong", chung)
        if c["giong"] not in ten:
            sys.exit(f"loi-doc.json: không có giọng {c['giong']!r}. Các giọng: {', '.join(ten)}.")
loi = doc_het() if any(c.get("loi") for c in CANH) else {}
t, moc = 0.0, []
for c in CANH:
    m = {"id": c["id"], "bat_dau": round(t, 2)}
    d = c.get("giay", 2)
    if c["id"] in loi:
        g = dai(RA / f"{c['id']}.mp3")
        d = max(d, TRUOC + g + c.get("nghi", PC["nghi"]))
        m |= {"loi_bat_dau": round(t + TRUOC, 2), "loi_dai": round(g, 2),
              "tu": [[w, round(t + TRUOC + s, 2)] for w, s in loi[c["id"]]]}
        if c.get("nhan"):
            m["nhan"] = [round(tim(x, m["tu"]), 2) for x in c["nhan"]]
    d = np.ceil(d * 10) / 10
    m["dai"] = round(float(d), 2)
    moc.append(m)
    t += d
TONG = round(float(t), 2)
N = int(TONG * SR)
rng = np.random.default_rng(7)

def dat(bus, x, luc, to=1.0, lech=0.0):
    i = max(0, int(luc * SR))
    x = x[: max(0, N - i)]
    bus[i:i + len(x), 0] += x * to * (1 - max(0, lech))
    bus[i:i + len(x), 1] += x * to * (1 + min(0, lech))

def not_nhac(m, d, vao, ra, tat=None):
    s = np.arange(int(d * SR)) / SR
    f = 440 * 2 ** ((m - 69) / 12)
    x = sum(np.sin(2 * np.pi * f * k * (1 + l) * s) / k ** 1.6 for k in (1, 2, 3, 4) for l in (-.0015, .0015)) / 2
    return x * np.minimum(1, s / vao) * np.minimum(1, (d - s) / ra) * (np.exp(-s / tat) if tat else 1)

def truot(tu, den, d, tat):
    """Âm trượt cao độ: tiếng trống, tiếng bụp."""
    s = np.arange(int(d * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(den + (tu - den) * np.exp(-s / .03)) / SR) * np.exp(-s / tat) * np.minimum(1, s / .002)

def on(d, dai_tan):
    L = int(d * SR)
    return loc(rng.normal(size=L), "band", dai_tan)

nhac = np.zeros((N, 2))
if PC["nhac"] in NHAC:
    k = NHAC[PC["nhac"]]
    phach = 60 / k["bpm"]
    o = phach * 8
    tieng_xeng = on(.05, (6000, 12000)) * np.exp(-np.arange(int(.05 * SR)) / SR / .012)
    for v in range(int(np.ceil(TONG / o))):
        h = k["hop"][v % 4]
        if k["nen"]:
            for j, m in enumerate(h):
                dat(nhac, not_nhac(m + 12, o + 1, 1.0, 1.0), v * o, k["nen"], (j - 1) * .5)
        for b in range(16):
            luc = v * o + (b / 2 + (k.get("lac", 0) if b % 2 else 0)) * phach
            if not k.get("lac") or b % 8 not in (3, 6):
                dat(nhac, not_nhac((*h, h[1] + 12)[(0, 2, 1, 3)[b % 4]] + 12, .9, .004, .3, k["tat"]), luc, k["rai"], .35 if b % 2 else -.35)
            if k["xeng"]:
                dat(nhac, tieng_xeng, luc, k["xeng"] * (1.6 if b % 2 else 1), .2)
        for b in k["tram"]:
            dat(nhac, not_nhac(h[0] - (12 if h[0] > 47 else 0), min(1.6, phach * 3), .008, .3, .5), v * o + b * phach, .24)
            if k["trong"]:
                dat(nhac, truot(150, 52, .3, .09), v * o + b * phach, k["trong"] * .5)
elif PC["nhac"] != "khong":
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(GOC / PC["nhac"]), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
    nhac = np.tile(x, (int(np.ceil(N / len(x))), 1))[:N].copy()
if nhac.any():
    nhac *= .16 / np.sqrt((nhac ** 2).mean())

# Hạ nhạc dưới lời đọc.
co_loi = np.zeros(N)
for m in moc:
    if "loi_dai" in m:
        co_loi[int((m["loi_bat_dau"] - .2) * SR):int((m["loi_bat_dau"] + m["loi_dai"] + .1) * SR)] = 1
cua = np.hanning(int(.5 * SR))
nen = nhac * (1 - .88 * fftconvolve(co_loi, cua / cua.sum(), "same").clip(0, 1))[:, None]

# Tiếng chuyển cảnh theo phong cách, luân phiên ba bản; đỉnh rơi đúng lúc cắt.
for i, m in enumerate(moc[1:]):
    v = i % 3
    if PC["chuyen"] == "gio":
        x = on(.6, [(400, 2200), (600, 3200), (300, 1700)][v])
        dat(nen, x * np.sin(np.pi * np.linspace(0, 1, len(x))) ** 3, m["bat_dau"] - .3, .22, (-.2, .2, 0)[v])
    elif PC["chuyen"] == "tach":
        x = on(.07, [(1200, 5000), (900, 4000), (1500, 6000)][v])
        dat(nen, x * np.exp(-np.arange(len(x)) / SR / .012), m["bat_dau"], .3)
    elif PC["chuyen"] == "bup":
        dat(nen, truot((300, 380, 340)[v], (620, 760, 690)[v], .22, .05), m["bat_dau"], .22)
# Điểm nhấn: một tiếng ngắn đúng lúc cụm từ được đọc.
for m in moc:
    for s in m.get("nhan", []):
        dat(nen, truot(520, 190, .3, .06) if PC["chuyen"] == "bup" else truot(170, 60, .5, .13), s, .3)

mo, dong = int(.3 * SR), min(N, int(1.5 * SR))
nen[:mo] *= np.linspace(0, 1, mo)[:, None]
nen[-dong:] *= np.linspace(1, 0, dong)[:, None]
tam = RA / "nen.wav"
wavfile.write(tam, SR, (np.tanh(nen) * 32000).astype(np.int16))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tam), "-b:a", "192k", str(RA / "nen.mp3")], check=True)
tam.unlink()
for p in RA.glob("*.mp3"):
    if p.stem != "nen" and p.stem not in loi:
        p.unlink()

MOC.write_text(json.dumps({"dau": dau, "tong": TONG, "canh": moc}, ensure_ascii=False, indent=1) + "\n")
print(f"Đã tạo âm thanh, video dài {TONG} giây. Mốc từng cảnh ở assets/am-thanh/moc.json.")
