# 이진수가 만든 달력 (계절 바탕화면 달력)

달마다 그림이 바뀌는 바탕화면 달력입니다. (2026년 12월 ~ 2027년 12월)

> **윈도우 PC 전용** (Windows 10·11). 휴대폰·맥에서는 설치되지 않습니다.

![4월](preview/2027_04.jpg)

- 달이 바뀌면 바탕화면 그림과 달력이 저절로 바뀝니다.
- 오늘 날짜에 금색 동그라미가 매일 옮겨 갑니다.
- 공휴일·대체공휴일은 빨간색, 아래에 공휴일 이름이 나옵니다.
- **Ctrl+Alt+M** (또는 바탕화면 「달력 메모」 아이콘) → 날짜를 눌러 메모를 적으면 달력에 점과 함께 표시됩니다. 오늘부터 가까운 메모 5개가 오른쪽에 보입니다. 지난 메모도 지워지지 않습니다.
- **스타일 고르기** — 메모 창 아래 「스타일 고르기」를 누르면 그림 다섯 가지 중에서 고를 수 있습니다: 우아한 그녀(기본) · 서울 — 옛것과 새것 · 우리나라 산과 계곡 · 뛰노는 강아지 · 귀여운 고양이. 골라도 메모는 그대로입니다.
- 메모 창 오른쪽에 명함이 있고, 누르면 크게 볼 수 있습니다. 아래 「천안법인지점 삼성생명 GFC 지원하기 ☞」를 누르면 홈페이지(slifegfc.kr)로 갑니다.
- 새 판이 나오면 하루 한 번 확인해서 **자동으로 업데이트**됩니다. (v1.6부터 · 메모는 그대로)
- 메모 창에서 ◀ ▶ (PageUp/PageDown) 으로 달을 넘기면 바탕화면도 그 달로 바뀝니다. 창을 닫으면 이번 달로 돌아옵니다.

## 설치 (Windows 10/11) — 더블클릭 한 번

1. 👉 **[설치 파일 받기 (LeeJinsu_Calendar_Setup.exe)](https://github.com/people00166-stack/SeasonCalendar/releases/latest/download/LeeJinsu_Calendar_Setup.exe)** 를 누릅니다.
2. 받은 파일을 **더블클릭**합니다.
   - 「Windows의 PC 보호」 창이 뜨면 **추가 정보 → 실행** 을 누릅니다. (서명 없는 개인 프로그램이라 뜨는 안내입니다)
3. 「설치가 끝났습니다」 창과 **메모 창**이 뜨면 끝!

<details><summary>PowerShell 로 설치하기 (다른 방법)</summary>

```powershell
irm https://github.com/people00166-stack/SeasonCalendar/releases/latest/download/install.ps1 | iex
```
</details>

## 지우기

```powershell
& ([scriptblock]::Create((irm https://github.com/people00166-stack/SeasonCalendar/releases/latest/download/install.ps1))) -Uninstall
```

메모는 `%LOCALAPPDATA%\SeasonCalendar\memos.json` 에 남습니다.

![7월](preview/2027_07.jpg)
![10월](preview/2027_10.jpg)

---
「서울 — 옛것과 새것」「우리나라 산과 계곡」「뛰노는 강아지」「귀여운 고양이」 사진은 [Unsplash](https://unsplash.com) 무료 사진입니다 ([Unsplash 라이선스](https://unsplash.com/license)). 사진을 찍어 나눠 주신 분들께 고맙습니다.
