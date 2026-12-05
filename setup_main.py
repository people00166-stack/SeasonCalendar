# -*- coding: utf-8 -*-
"""계절 달력 설치 파일(SeasonCalendar_Setup.exe) — 더블클릭 한 번으로 설치.
안에 payload/ (SeasonCalendar.exe · images · place_icon.ps1 · install.ps1) 를 품고 있다가
%LOCALAPPDATA%\\SeasonCalendar\\app 에 풀고 install.ps1 -Local 로 바로가기·자동 실행을 만든다.
메모(memos.json)는 건드리지 않는다."""
import os, sys, shutil, subprocess, ctypes

NOWIN = 0x08000000


def box(text, title="이진수가 만든 달력", flags=0x40):
    ctypes.windll.user32.MessageBoxW(None, text, title, flags | 0x10000)  # 맨 앞에


def main():
    src = os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), "payload")
    root = os.path.join(os.environ["LOCALAPPDATA"], "SeasonCalendar")
    app = os.path.join(root, "app")
    os.makedirs(root, exist_ok=True)
    subprocess.run(["taskkill", "/f", "/im", "SeasonCalendar.exe"], capture_output=True, creationflags=NOWIN)
    if os.path.isdir(app):
        shutil.rmtree(app, ignore_errors=True)
    shutil.copytree(src, app, dirs_exist_ok=True)
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                        os.path.join(app, "install.ps1"), "-Local"],
                       capture_output=True, text=True, creationflags=NOWIN)
    if r.returncode != 0:
        box("설치 중 문제가 생겼습니다.\n\n" + (r.stderr or r.stdout)[-600:], flags=0x10)
        return
    box("설치가 끝났습니다! 🎄\n\n"
        "• 바탕화면이 이번 달 달력으로 바뀌었습니다.\n"
        "• 메모 쓰기: Ctrl + Alt + M  (또는 바탕화면 「달력 메모」 아이콘)\n"
        "   → 날짜를 누르고 적으면 달력에 점이 찍힙니다.\n"
        "• 오늘 날짜는 금색 동그라미, 공휴일은 빨간색.\n"
        "• 달이 바뀌면 그림도 저절로 바뀝니다.\n\n"
        "메모 창도 열어 두었습니다.\n\n"
        "                                                    만든이 이진수")


if __name__ == "__main__":
    main()
