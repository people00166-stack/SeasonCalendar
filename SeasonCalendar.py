# -*- coding: utf-8 -*-
"""계절 달력 바탕화면 (2026년 12월 ~ 2027년 12월)

- 달마다 다른 그림 위에 그 달 날짜를 얹어 바탕화면으로 쓴다. 달이 바뀌면 그림도 바뀐다.
- 오늘은 금색 동그라미, 일요일·공휴일은 빨강, 토요일은 파랑.
- 메모: 날짜를 누르고 적으면 숫자 옆 금색 점 + 오른쪽에 오늘부터 가까운 5개.
  지난 메모는 화면에서만 빠지고 파일에는 남는다.

  SeasonCalendar.exe            메모 창 열기
  SeasonCalendar.exe --refresh  바탕화면만 새로 그리기 (예약 작업이 매일 0시 1분·로그인 때 부른다)
"""
import calendar, ctypes, datetime, json, os, sys, threading

from PIL import Image, ImageDraw, ImageFilter, ImageFont

APP_NAME = "SeasonCalendar"
APP_DIR = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
IMG_DIR = os.path.join(APP_DIR, "images")
DATA_DIR = os.path.join(os.environ.get("LOCALAPPDATA", APP_DIR), APP_NAME)
MEMO_FILE = os.path.join(DATA_DIR, "memos.json")
OUT_FILE = os.path.join(DATA_DIR, "wallpaper.png")
STYLE_FILE = os.path.join(DATA_DIR, "style.txt")
# 그림 스타일 — images/<폴더>/YYYY_MM.jpg . 폴더가 "" 이면 기본(우아한 그녀) images/YYYY_MM.jpg
# future·mountain·dog·cat 사진은 Unsplash(unsplash.com/license — 무료·상업 사용 가능·허락 불필요)
STYLES = [("", "우아한 그녀 (기본)"), ("future", "서울 — 옛것과 새것"), ("mountain", "우리나라 산과 계곡"),
          ("dog", "뛰노는 강아지"), ("cat", "귀여운 고양이")]
FONT_B = "C:/Windows/Fonts/malgunbd.ttf"
FONT_R = "C:/Windows/Fonts/malgun.ttf"
FIRST, LAST = (2026, 12), (2027, 12)
# 자동 업데이트 — 두 판(이진수·박양진)은 같은 번호로 올린다. 올릴 때마다 VERSION 을 올린 태그와 맞춘다.
VERSION = "1.6"
DEFAULT_REPO = "people00166-stack/SeasonCalendar"   # 박양진판은 프로그램 폴더의 repo.txt 로 자기 저장소를 가리킨다

# 관공서 공휴일 — 2027년은 우주항공청 월력요항(2026-06-29 발표)과 천문연·kbthink·kholidayz 네 곳이 같은 날짜
HOLIDAYS = {
    "2026-12-25": "성탄절",
    "2027-01-01": "신정",
    "2027-02-06": "설날 연휴", "2027-02-07": "설날", "2027-02-08": "설날 연휴", "2027-02-09": "대체공휴일",
    "2027-03-01": "3·1절",
    "2027-05-01": "노동절", "2027-05-03": "대체공휴일", "2027-05-05": "어린이날", "2027-05-13": "부처님오신날",
    "2027-06-06": "현충일",
    "2027-07-17": "제헌절", "2027-07-19": "대체공휴일",
    "2027-08-15": "광복절", "2027-08-16": "대체공휴일",
    "2027-09-14": "추석 연휴", "2027-09-15": "추석", "2027-09-16": "추석 연휴",
    "2027-10-03": "개천절", "2027-10-04": "대체공휴일", "2027-10-09": "한글날", "2027-10-11": "대체공휴일",
    "2027-12-25": "성탄절", "2027-12-27": "대체공휴일",
}
MONTH_EN = ["", "JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST",
            "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"]
SUB = {1: "Happy New Year", 3: "Hello Spring", 4: "Blossom Season", 5: "Azalea Hike", 6: "Early Summer",
       7: "Summer Breeze", 8: "Summer Sea", 9: "Harvest Moon", 10: "Maple Season", 11: "Ginkgo Road",
       2: "Waiting for Spring", 12: "Merry Christmas"}
DAYS_KO = ["일", "월", "화", "수", "목", "금", "토"]
T = dict(tint=(20, 10, 12), title="#e8c77a", title2="#e8c77a", sub="#d9c4a8", head="#f3e4c4", memo="#ffd98a",
         num="#f7ecd6", sun="#ff7b7b", sat="#9cc2ff", line=(201, 164, 92, 170), ring="#e8c77a")


# ---------------- 메모 ----------------
def load_memos():
    if os.path.exists(MEMO_FILE):
        with open(MEMO_FILE, encoding="utf-8") as fp:
            return json.load(fp)
    return {}


def save_memos(m):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(MEMO_FILE, "w", encoding="utf-8") as fp:
        json.dump({k: v for k, v in sorted(m.items()) if v.strip()}, fp, ensure_ascii=False, indent=1)


def key(y, m, d):
    return "%04d-%02d-%02d" % (y, m, d)


def shown_month(today=None):
    today = today or datetime.date.today()
    ym = (today.year, today.month)
    return min(max(ym, FIRST), LAST)


# ---------------- 그리기 ----------------
def weeks(y, m):
    calendar.setfirstweekday(calendar.SUNDAY)
    return calendar.monthcalendar(y, m)


def text_sh(d, xy, s, font, fill, anchor="mm", sh=4):
    x, y = xy
    if sh:
        d.text((x + sh, y + sh), s, font=font, fill=(0, 0, 0, 170), anchor=anchor)
    d.text(xy, s, font=font, fill=fill, anchor=anchor)


def fit(d, s, font, width):
    if d.textlength(s, font=font) <= width:
        return s
    while s and d.textlength(s + "…", font=font) > width:
        s = s[:-1]
    return s + "…"


def get_style():
    try:
        sty = open(STYLE_FILE, encoding="utf-8").read().strip()
    except OSError:
        return ""
    return sty if sty and os.path.isdir(os.path.join(IMG_DIR, sty)) else ""


def set_style(sty):
    os.makedirs(DATA_DIR, exist_ok=True)
    open(STYLE_FILE, "w", encoding="utf-8").write(sty)


def picture_path(y, m, sty=None):
    sty = get_style() if sty is None else sty
    p = os.path.join(IMG_DIR, sty, "%04d_%02d.jpg" % (y, m))
    return p if os.path.exists(p) else os.path.join(IMG_DIR, "%04d_%02d.jpg" % (y, m))


def picture(y, m, W, H):
    p = picture_path(y, m)
    if os.path.exists(p):
        return Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
    return Image.new("RGB", (W, H), (40, 22, 26))


def render(y, m, today=None, memos=None, W=3840, H=2160):
    S = W / 2560
    p = lambda v: int(v * S)
    F = lambda path, size: ImageFont.truetype(path, p(size))
    today = today or datetime.date.today()
    tday = today.day if (today.year, today.month) == (y, m) else None
    memos = memos if memos is not None else load_memos()
    month_memos = {int(k[8:]): v for k, v in memos.items() if k.startswith("%04d-%02d-" % (y, m)) and v.strip()}

    img = picture(y, m, W, H).filter(ImageFilter.UnsharpMask(2, 50, 2)).convert("RGBA")
    TOP = p(1440 * 0.56)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    start = TOP - p(220)
    for yy in range(start, H):
        a = min(1, (yy - start) / p(300))
        dl.line((0, yy, W, yy), fill=T["tint"] + (int(255 * 0.82 * a),))
    img = Image.alpha_composite(img, lay)
    d = ImageDraw.Draw(img)

    # 오른쪽: 달 이름 · 메모 · 공휴일
    lx = W - p(620)
    text_sh(d, (lx, TOP + p(95)), str(m), F(FONT_B, 190), T["title"], "lm", p(5))
    nx = lx + p(150 if m < 10 else 250)
    text_sh(d, (nx, TOP + p(70)), MONTH_EN[m], F(FONT_B, 54 if len(MONTH_EN[m]) < 8 else 46), T["title2"], "lm", p(3))
    text_sh(d, (nx + p(2), TOP + p(125)), "%d · %s" % (y, SUB[m]), F(FONT_R, 32), T["sub"], "lm", p(2))
    mf, mfb = F(FONT_R, 32), F(FONT_B, 32)
    yy = TOP + p(225)
    cut = tday or (1 if (y, m) > (today.year, today.month) else 99)
    for dd in [k for k in sorted(month_memos) if k >= cut][:5]:
        text_sh(d, (lx, yy), "%d일" % dd, mfb, T["memo"], "lm", p(2))
        text_sh(d, (lx + p(85), yy), fit(d, " ".join(month_memos[dd].split()), mf, p(400)), mf, T["num"], "lm", p(2))
        yy += p(46)
    hol = [(int(k[8:]), v) for k, v in sorted(HOLIDAYS.items()) if k.startswith("%04d-%02d-" % (y, m))]
    if hol:
        parts, i = [], 0
        while i < len(hol):
            j = i
            base = hol[i][1].replace(" 연휴", "")
            while j + 1 < len(hol) and hol[j + 1][0] == hol[j][0] + 1 and (
                    hol[j + 1][1].replace(" 연휴", "") == base or hol[j + 1][1] == "대체공휴일" and base in ("설날", "추석")):
                j += 1
            parts.append(("%d~%d일 %s" % (hol[i][0], hol[j][0], base)) if j > i else "%d일 %s" % (hol[i][0], hol[i][1]))
            i = j + 1
        hf = F(FONT_R, 27)
        line, lines = "", []
        for s in parts:
            t = (line + " · " + s) if line else s
            if d.textlength(t, font=hf) > p(540):
                lines.append(line); line = s
            else:
                line = t
        lines.append(line)
        hy = H - p(70) - p(40) * (len(lines) - 1)
        for ln in lines:
            text_sh(d, (lx, hy), ln, hf, T["sun"], "lm", p(2))
            hy += p(40)

    # 왼쪽: 날짜
    gx0, gx1 = p(620), W - p(700)
    cw = (gx1 - gx0) / 7
    hy = TOP + p(30)
    hf = F(FONT_B, 40)
    for i, name in enumerate(DAYS_KO):
        col = T["sun"] if i == 0 else T["sat"] if i == 6 else T["head"]
        text_sh(d, (gx0 + cw * (i + 0.5), hy), name, hf, col, sh=p(3))
    d.line((gx0, hy + p(36), gx1, hy + p(36)), fill=T["line"], width=p(3))
    rows = weeks(y, m)
    gy0 = hy + p(60)
    rh = (H - p(100) - gy0) / len(rows)
    nf = F(FONT_B, 62 if len(rows) <= 5 else 54)
    rr = min(p(56), int(rh * 0.6))
    for r, wk in enumerate(rows):
        for c, day in enumerate(wk):
            if not day:
                continue
            cx, cy = gx0 + cw * (c + 0.5), gy0 + rh * r + rh * 0.42
            holi = key(y, m, day) in HOLIDAYS
            col = T["sun"] if (c == 0 or holi) else T["sat"] if c == 6 else T["num"]
            if day == tday:
                glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
                ImageDraw.Draw(glow).ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 210, 110, 255), width=p(14))
                img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(p(10))))
                d = ImageDraw.Draw(img)
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=T["ring"], width=p(6))
            text_sh(d, (cx, cy), str(day), nf, col, sh=p(4))
            if day in month_memos:
                r_ = p(8)
                ox, oy = (rr * 1.25, rr * 0.8) if day == tday else (p(46), p(32))
                d.ellipse((cx + ox - r_, cy - oy - r_, cx + ox + r_, cy - oy + r_), fill=T["memo"])
    return img.convert("RGB")


def screen_size():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass
    u = ctypes.windll.user32
    w, h = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
    if w < 800:
        return 3840, 2160
    # 16:9 로 맞추되 너무 작지 않게
    return (max(w, 1920), max(w, 1920) * 9 // 16)


def set_wallpaper(path):
    import winreg
    k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop", 0, winreg.KEY_SET_VALUE)
    winreg.SetValueEx(k, "WallpaperStyle", 0, winreg.REG_SZ, "10")
    winreg.SetValueEx(k, "TileWallpaper", 0, winreg.REG_SZ, "0")
    winreg.CloseKey(k)
    return bool(ctypes.windll.user32.SystemParametersInfoW(20, 0, os.path.abspath(path), 3))


ICON_STATE = os.path.join(DATA_DIR, "icon_month.txt")


def empty_cell(y, m, W, H):
    """그 달 달력의 빈 칸(마지막 날 바로 뒤 · 없으면 1일 앞) 가운데 좌표(바탕화면 그림 기준)"""
    S = W / 2560
    p = lambda v: int(v * S)
    rows = weeks(y, m)
    TOP = p(1440 * 0.56)
    gx0, gx1 = p(620), W - p(700)
    cw = (gx1 - gx0) / 7
    gy0 = TOP + p(30) + p(60)
    rh = (H - p(100) - gy0) / len(rows)
    last = len(rows) - 1
    cand = [(last, c) for c in range(7) if rows[last][c] == 0] or            [(0, c) for c in range(6, -1, -1) if rows[0][c] == 0]
    if not cand:
        return None
    r, c = cand[0]
    return gx0 + cw * (c + 0.5), gy0 + rh * r + rh * 0.42


def desktop_dir():
    buf = ctypes.create_unicode_buffer(260)
    ctypes.windll.shell32.SHGetFolderPathW(None, 0x10, None, 0, buf)
    return buf.value


def place_icon(y, m, W, H):
    """달력 메모 아이콘을 빈 칸으로 옮긴다(달이 바뀔 때만 · 그 뒤엔 사용자가 옮겨도 그대로)"""
    import subprocess
    pt = empty_cell(y, m, W, H)
    lnk = os.path.join(desktop_dir(), "달력 메모.lnk")
    ps1 = os.path.join(APP_DIR, "place_icon.ps1")
    if not pt or not os.path.exists(lnk) or not os.path.exists(ps1):
        return False
    u = ctypes.windll.user32
    sw, sh = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
    vx, vy = u.GetSystemMetrics(76), u.GetSystemMetrics(77)
    sc = max(sw / W, sh / H)
    x = pt[0] * sc - (W * sc - sw) / 2 - vx
    y_ = pt[1] * sc - (H * sc - sh) / 2 - vy
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1,
                        "-Path", lnk, "-X", str(int(x)), "-Y", str(int(y_)), "-Center"],
                       capture_output=True, text=True, creationflags=0x08000000)
    return r.returncode == 0


def refresh(memos=None, force_icon=False, ym=None):
    """ym 을 주면 그 달을 잠깐 바탕화면에 띄운다(메모 창에서 달 넘기기). 아이콘은 이번 달일 때만 옮긴다."""
    os.makedirs(DATA_DIR, exist_ok=True)
    y, m = ym or shown_month()
    W, H = screen_size()
    render(y, m, memos=memos, W=W, H=H).save(OUT_FILE)
    ok = set_wallpaper(OUT_FILE)
    if ym and tuple(ym) != shown_month():
        return ok
    ym = "%04d-%02d" % (y, m)
    try:
        done = open(ICON_STATE, encoding="utf-8").read().strip()
    except OSError:
        done = ""
    if force_icon or done != ym:
        try:
            if place_icon(y, m, W, H):
                open(ICON_STATE, "w", encoding="utf-8").write(ym)
        except Exception:
            pass
    return ok


# ---------------- 메모 창 ----------------
def memo_window():
    import tkinter as tk
    from tkinter import font as tkfont
    BG, PANEL, GOLD, TXT, RED, BLUE = "#1c0f12", "#2a1418", "#c9a45c", "#f3e4c4", "#ff7b7b", "#9cc2ff"
    root = tk.Tk()
    root.title("계절 달력 메모")
    root.configure(bg=BG)
    root.resizable(False, False)
    fn = tkfont.Font(family="맑은 고딕", size=13, weight="bold")
    fs = tkfont.Font(family="맑은 고딕", size=9)
    st = {"ym": shown_month(), "sel": None, "memos": load_memos()}

    top = tk.Frame(root, bg=BG)
    top.grid(row=0, column=0, pady=(10, 4))
    title = tk.Label(top, font=tkfont.Font(family="맑은 고딕", size=16, weight="bold"), fg=GOLD, bg=BG, width=18)
    grid = tk.Frame(root, bg=BG)
    grid.grid(row=1, column=0, padx=10)
    label = tk.Label(root, text="날짜를 누르세요", font=fn, fg=GOLD, bg=BG)
    label.grid(row=2, column=0, pady=(10, 4), padx=14, sticky="w")  # 메모칸 바로 위 왼쪽
    text = tk.Text(root, height=4, width=56, font=("맑은 고딕", 11), bg=PANEL, fg=TXT, insertbackground=TXT,
                   relief="flat", wrap="word")
    mid = tk.Frame(root, bg=BG)
    mid.grid(row=3, column=0, padx=12, sticky="we")
    text.pack(in_=mid, side="left", fill="y")  # 명함 높이에 맞춰 늘어남
    text.lift(mid)  # 틀이 나중에 만들어져 메모칸을 덮지 않게
    # 개인 명함 — 이 컴퓨터의 DATA_DIR\card.png 가 있을 때만 메모칸 오른쪽(스타일 고르기 위)에 보인다. 배포본엔 없음.
    card_p = os.path.join(DATA_DIR, "card.png")
    if not os.path.exists(card_p):  # 명함 넣은 배포판(예: 박양진판)은 프로그램 폴더에 card.png 를 같이 싣는다
        card_p = os.path.join(APP_DIR, "card.png")
    if os.path.exists(card_p):
        try:
            from PIL import ImageTk
            ci = Image.open(card_p).convert("RGB")
            ci.thumbnail((200, 113), Image.LANCZOS)
            from PIL import ImageEnhance
            ci = ImageEnhance.Brightness(ci).enhance(0.85)  # 어두운 창에서 덜 튀게 — 크게 보기는 원래 밝기
            st["card"] = ImageTk.PhotoImage(ci)
            cl = tk.Label(mid, image=st["card"], bg=BG, bd=0, cursor="hand2", highlightthickness=2,
                          highlightbackground=GOLD, highlightcolor=GOLD)  # 금색 테두리
            cl.pack(side="right", padx=(12, 0))

            def big_card(e=None):  # 누르면 크게 — 아무 데나 누르거나 Esc 로 닫힘
                w = tk.Toplevel(root)
                w.title("명함")
                w.configure(bg=BG)
                bi = Image.open(card_p).convert("RGB")
                bi.thumbnail((400, 226), Image.LANCZOS)  # 작은 명함(200)의 두 배
                w.ph = ImageTk.PhotoImage(bi)
                lb = tk.Label(w, image=w.ph, bg=BG, bd=0, cursor="hand2")
                lb.pack(padx=10, pady=10)
                for x in (w, lb):
                    x.bind("<Button-1>", lambda e: w.destroy())
                w.bind("<Escape>", lambda e: w.destroy())
                w.transient(root)
                w.update_idletasks()  # 화면 가운데에 띄운다
                w.geometry("+%d+%d" % ((w.winfo_screenwidth() - w.winfo_width()) // 2,
                                       (w.winfo_screenheight() - w.winfo_height()) // 2))
                w.focus_set()
            cl.bind("<Button-1>", big_card)
        except Exception:
            pass
    # 빈 메모칸 안내 글씨 — 글자를 쓰면 사라진다(메모 내용에는 안 들어감)
    hint = tk.Label(text, text="날짜를 누르고 메모를 여기에 적으세요", font=("맑은 고딕", 11), fg="#f2ece4", bg=PANEL,
                    cursor="xterm")
    hint.bind("<Button-1>", lambda e: text.focus_set())

    def update_hint(e=None):
        if text.get("1.0", "end-1c"):
            hint.place_forget()
        else:
            hint.place(x=4, y=2)
    for ev in ("<KeyPress>", "<KeyRelease>", "<<Paste>>", "<FocusIn>", "<FocusOut>"):
        text.bind(ev, lambda e: text.after(1, update_hint), add="+")
    update_hint()
    bar = tk.Frame(root, bg=BG)
    bar.grid(row=4, column=0, pady=10)
    status = tk.Label(root, text="", font=fs, fg="#bfa58a", bg=BG)
    status.grid(row=5, column=0, pady=(0, 10))

    def move(step):
        y, m = st["ym"]
        m += step
        if m == 0: y, m = y - 1, 12
        if m == 13: y, m = y + 1, 1
        if FIRST <= (y, m) <= LAST:
            st["ym"], st["sel"] = (y, m), None
            label.configure(text="날짜를 누르세요"); text.delete("1.0", "end")
            update_hint()
            draw()
            show_wall()

    def show_wall():  # 넘긴 달을 바탕화면에도 — 빨리 여러 번 눌러도 마지막 달만 그린다
        if st.get("job"):
            root.after_cancel(st["job"])
        st["job"] = root.after(350, lambda: wall(st["ym"]))

    def wall(ym, done=None):
        st["job"] = None
        status.configure(text="바탕화면을 %d년 %d월로 바꾸는 중…" % ym)
        memos = dict(st["memos"])

        def work():
            ok = refresh(memos, ym=ym)
            def fin():
                if done:
                    done(); return
                if not ok:
                    status.configure(text="바탕화면 바꾸기 실패")
                elif ym == shown_month():
                    status.configure(text="바탕화면: 이번 달")
                else:
                    status.configure(text="바탕화면: %d년 %d월 (창을 닫으면 이번 달로 돌아갑니다)" % ym)
            root.after(0, fin)
        threading.Thread(target=work, daemon=True).start()

    def close():
        if st["ym"] != shown_month():
            root.withdraw()
            wall(shown_month(), done=root.destroy)
        else:
            root.destroy()

    tk.Button(top, text="◀", command=lambda: move(-1), bg=PANEL, fg=GOLD, relief="flat", font=fn, width=3).pack(side="left")
    title.pack(side="left", padx=8)
    tk.Button(top, text="▶", command=lambda: move(1), bg=PANEL, fg=GOLD, relief="flat", font=fn, width=3).pack(side="left")

    def pick(d):
        st["sel"] = d
        y, m = st["ym"]
        label.configure(text="%d년 %d월 %d일 메모%s" % (y, m, d, "  · " + HOLIDAYS[key(y, m, d)] if key(y, m, d) in HOLIDAYS else ""))
        text.delete("1.0", "end")
        text.insert("1.0", st["memos"].get(key(y, m, d), ""))
        update_hint()
        text.focus_set()
        draw()

    def draw():
        for w in grid.winfo_children():
            w.destroy()
        y, m = st["ym"]
        title.configure(text="%d년 %d월" % (y, m))
        for c, name in enumerate(DAYS_KO):
            tk.Label(grid, text=name, font=fn, fg=RED if c == 0 else BLUE if c == 6 else TXT, bg="#5a1a22",
                     width=9).grid(row=0, column=c, sticky="we", padx=1)
        today = datetime.date.today()
        for r, wk in enumerate(weeks(y, m)):
            for c, d in enumerate(wk):
                if not d:
                    tk.Label(grid, bg=BG, width=9, height=3).grid(row=r + 1, column=c, padx=2, pady=2)
                    continue
                k = key(y, m, d)
                note = st["memos"].get(k, "")
                fg = RED if c == 0 or k in HOLIDAYS else BLUE if c == 6 else TXT
                extra = note or HOLIDAYS.get(k, "")
                is_today = (y, m, d) == (today.year, today.month, today.day)
                b = tk.Button(grid, width=9, height=3, relief="solid" if is_today else "flat", bd=2 if is_today else 0,
                              bg="#5a1a22" if d == st["sel"] else ("#3b2a1e" if note else PANEL),
                              activebackground="#5a1a22", fg=fg, font=fs, wraplength=90, cursor="hand2",
                              highlightbackground=GOLD, text="%d%s\n%s" % (d, "  오늘" if is_today else "", extra[:14]),
                              command=lambda d=d: pick(d))
                b.grid(row=r + 1, column=c, padx=2, pady=2)

    def apply():
        save_memos(st["memos"])
        st["memos"] = load_memos()
        draw()
        status.configure(text="바탕화면에 넣는 중…")

        def work():
            ok = refresh(st["memos"], ym=st["ym"])
            root.after(0, lambda: status.configure(text="바탕화면에 넣었습니다" if ok else "바탕화면 바꾸기 실패"))
        threading.Thread(target=work, daemon=True).start()

    def save():
        if not st["sel"]:
            status.configure(text="먼저 날짜를 누르세요"); return
        y, m = st["ym"]
        st["memos"][key(y, m, st["sel"])] = text.get("1.0", "end").strip()
        apply()

    def clear():
        if not st["sel"]:
            return
        y, m = st["ym"]
        st["memos"].pop(key(y, m, st["sel"]), None)
        text.delete("1.0", "end")
        update_hint()
        apply()

    tk.Button(bar, text="저장하고 바탕화면에 넣기 (Ctrl+Enter)", command=save, bg=GOLD, fg=BG, font=fn, relief="flat",
              padx=12).pack(side="left", padx=6)
    tk.Button(bar, text="이 날 메모 지우기", command=clear, bg="#5a1a22", fg=TXT, font=fn, relief="flat",
              padx=12).pack(side="left", padx=6)
    def choose_style():
        from PIL import ImageTk
        win = tk.Toplevel(root)
        win.title("스타일 고르기")
        win.configure(bg=BG)
        win.resizable(False, False)
        win.transient(root)
        y, m = st["ym"]
        tk.Label(win, text="바탕화면 그림을 고르세요 (메모는 그대로)", font=fn, fg=GOLD, bg=BG).grid(
            row=0, column=0, columnspan=3, pady=(12, 6))
        now = get_style()
        win.imgs = []

        def pick_style(sty):
            set_style(sty)
            win.destroy()
            status.configure(text="그림 스타일을 바꿨습니다")
            wall(st["ym"])

        n = 0
        for sty, name in STYLES:
            if sty and not os.path.isdir(os.path.join(IMG_DIR, sty)):
                continue
            try:
                im = Image.open(picture_path(y, m, sty)).convert("RGB").resize((320, 180), Image.LANCZOS)
            except OSError:
                im = Image.new("RGB", (320, 180), (40, 22, 26))
            ph = ImageTk.PhotoImage(im)
            win.imgs.append(ph)
            cell = tk.Frame(win, bg=GOLD if sty == now else BG, padx=3, pady=3)
            r, c = 1 + (n // 3) * 2, n % 3
            cell.grid(row=r, column=c, padx=10, pady=(6, 0))
            tk.Button(cell, image=ph, relief="flat", bd=0, cursor="hand2",
                      command=lambda s=sty: pick_style(s)).pack()
            tk.Label(win, text=name + ("  ✓" if sty == now else ""), font=fs, fg=TXT, bg=BG).grid(
                row=r + 1, column=c, pady=(4, 12))
            n += 1
        win.bind("<Escape>", lambda e: win.destroy())

    tk.Button(bar, text="스타일 고르기", command=choose_style, bg=PANEL, fg=GOLD, font=fn, relief="flat",
              padx=12).pack(side="left", padx=6)
    foot = tk.Frame(root, bg=BG, cursor="hand2")  # 「지원하기 ☞ 주소」 — 어디를 눌러도 홈페이지로
    foot.grid(row=5, column=0, sticky="e", padx=8, pady=(0, 4))
    go_btn = tk.Label(foot, text="천안법인지점 삼성생명 GFC 지원하기 ☞", font=("맑은 고딕", 9, "bold"), fg=GOLD, bg=BG, cursor="hand2")
    home = tk.Label(foot, text="https://slifegfc.kr", font=("맑은 고딕", 9, "underline"), fg="#bfa58a", bg=BG,
                    cursor="hand2")
    go_btn.pack(side="left", padx=(0, 4)); home.pack(side="left")
    for x in (foot, go_btn, home):
        x.bind("<Button-1>", lambda e: __import__("webbrowser").open("https://slifegfc.kr"))
        x.bind("<Enter>", lambda e: home.configure(fg=GOLD))
        x.bind("<Leave>", lambda e: home.configure(fg="#bfa58a"))
    root.bind("<Control-Return>", lambda e: (save(), "break")[1])
    root.bind("<Escape>", lambda e: close())
    root.bind("<Prior>", lambda e: move(-1))  # Page Up = 앞 달
    root.bind("<Next>", lambda e: move(1))    # Page Down = 다음 달
    root.protocol("WM_DELETE_WINDOW", close)
    draw()
    root.mainloop()


def _repo():
    try:
        r = open(os.path.join(APP_DIR, "repo.txt"), encoding="utf-8").read().strip()
        return r or DEFAULT_REPO
    except OSError:
        return DEFAULT_REPO


def _ver(s):
    import re
    return tuple(int(x) for x in re.findall(r"\d+", s)[:3])


def check_update(force=False):
    """하루 한 번 깃허브에 새 판이 있는지 본다. 있으면 숨은 PowerShell 이 zip 을 받아
    (프로그램이 다 꺼지길 기다렸다가) 프로그램 폴더만 바꿔 끼운다. 메모(DATA_DIR)는 손대지 않는다."""
    if not getattr(sys, "frozen", False) and not force:
        return
    log = os.path.join(DATA_DIR, "update.log")
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        stamp = os.path.join(DATA_DIR, "update_check.txt")
        today = datetime.date.today().isoformat()
        if not force and os.path.exists(stamp) and open(stamp, encoding="utf-8").read().strip() == today:
            return
        open(stamp, "w", encoding="utf-8").write(today)
        import urllib.request, subprocess
        repo = _repo()
        req = urllib.request.Request("https://api.github.com/repos/%s/releases/latest" % repo,
                                     headers={"User-Agent": "SeasonCalendar-updater", "Accept": "application/vnd.github+json"})
        tag = json.load(urllib.request.urlopen(req, timeout=20))["tag_name"]
        if _ver(tag) <= _ver(VERSION):
            return
        work = os.path.join(DATA_DIR, "update")
        os.makedirs(work, exist_ok=True)
        ps1 = os.path.join(work, "update.ps1")
        url = "https://github.com/%s/releases/latest/download/SeasonCalendar.zip" % repo
        script = r"""$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$app  = '%(app)s'
$work = '%(work)s'
$log  = '%(log)s'
function Say($m) { Add-Content -Path $log -Value ((Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + ' ' + $m) -Encoding UTF8 }
try {
  Say 'update %(old)s -> %(tag)s start'
  $zip = Join-Path $work 'new.zip'; $new = Join-Path $work 'new'
  if (Test-Path $new) { Remove-Item $new -Recurse -Force }
  [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
  Invoke-WebRequest -Uri '%(url)s' -OutFile $zip -UseBasicParsing
  Expand-Archive -Path $zip -DestinationPath $new -Force
  if (-not (Test-Path (Join-Path $new 'SeasonCalendar.exe'))) { throw 'zip has no SeasonCalendar.exe' }
  $n = 0
  while ((Get-Process SeasonCalendar -ErrorAction SilentlyContinue) -and $n -lt 1800) { Start-Sleep 2; $n += 2 }
  if (Get-Process SeasonCalendar -ErrorAction SilentlyContinue) { Say 'still running - try again tomorrow'; exit 0 }
  robocopy $new $app /MIR /R:3 /W:2 /NFL /NDL /NJH /NJS /NP | Out-Null
  if ($LASTEXITCODE -ge 8) { throw ('robocopy failed ' + $LASTEXITCODE) }
  Remove-Item $zip, $new -Recurse -Force -ErrorAction SilentlyContinue
  Say 'update done'
  Start-Process -FilePath (Join-Path $app 'SeasonCalendar.exe') -ArgumentList '--refresh' -WorkingDirectory $app
} catch { Say ('update failed: ' + $_) }
""" % {"app": APP_DIR, "work": work, "log": log, "url": url, "old": VERSION, "tag": tag}
        open(ps1, "w", encoding="utf-8-sig").write(script)
        args = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File", ps1]
        flags = 0x08000000 | 0x00000200   # NO_WINDOW · NEW_PROCESS_GROUP (DETACHED 를 붙이면 PowerShell 이 안 뜬다)
        try:  # 예약 작업이 끝나도 같이 꺼지지 않게
            subprocess.Popen(args, creationflags=flags | 0x01000000, close_fds=True)
        except OSError:
            subprocess.Popen(args, creationflags=flags, close_fds=True)
    except Exception as e:  # 인터넷이 없거나 깃허브가 막혀도 달력은 그대로 돈다
        try:
            open(log, "a", encoding="utf-8").write("%s check failed: %r\n" % (datetime.datetime.now(), e))
        except OSError:
            pass


if __name__ == "__main__":
    if "--refresh" in sys.argv:
        refresh(force_icon="--place-icon" in sys.argv)
        check_update(force="--check-update" in sys.argv)
    elif "--preview" in sys.argv:  # --preview 2027 5 out.png [오늘 yyyy-mm-dd]
        i = sys.argv.index("--preview")
        y, m, out = int(sys.argv[i + 1]), int(sys.argv[i + 2]), sys.argv[i + 3]
        td = datetime.date.fromisoformat(sys.argv[i + 4]) if len(sys.argv) > i + 4 else None
        render(y, m, today=td, W=2560, H=1440).save(out)
    else:
        memo_window()
