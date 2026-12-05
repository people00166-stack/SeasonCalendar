# 계절 달력 바탕화면 (SeasonCalendar)

달마다 그림이 바뀌는 윈도우 바탕화면 달력입니다. (2026년 12월 ~ 2027년 12월)

![4월](preview/2027_04.jpg)

- 달이 바뀌면 바탕화면 그림과 달력이 저절로 바뀝니다.
- 오늘 날짜에 금색 동그라미가 매일 옮겨 갑니다.
- 공휴일·대체공휴일은 빨간색, 아래에 공휴일 이름이 나옵니다.
- **Ctrl+Alt+M** (또는 바탕화면 「달력 메모」 아이콘) → 날짜를 눌러 메모를 적으면 달력에 점과 함께 표시됩니다. 오늘부터 가까운 메모 5개가 오른쪽에 보입니다. 지난 메모도 지워지지 않습니다.

## 설치 (Windows 10/11)

시작 메뉴에서 **PowerShell** 을 열고 아래 한 줄을 붙여 넣은 뒤 Enter:

```powershell
irm https://github.com/people00166-stack/SeasonCalendar/releases/latest/download/install.ps1 | iex
```

## 지우기

```powershell
& ([scriptblock]::Create((irm https://github.com/people00166-stack/SeasonCalendar/releases/latest/download/install.ps1))) -Uninstall
```

메모는 `%LOCALAPPDATA%\SeasonCalendar\memos.json` 에 남습니다.

![7월](preview/2027_07.jpg)
![10월](preview/2027_10.jpg)
