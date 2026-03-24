# SNS Auto Post (FB / IG)

텔레그램 채팅방 기반으로 Facebook / Instagram에 자동으로 게시물을 올려주는 자동화 봇입니다.

---

## 개요

사용자가 텔레그램 채팅방에 사진(또는 영상)을 업로드하면:

1. **Nova(봇)** 가 사진 내용을 분석해 FB / IG 게시 초안을 작성
2. 사용자가 **승인 또는 피드백** 을 메시지로 전달
3. 승인되면 **Playwright** 로 Facebook / Instagram에 자동 업로드

---

## 기술 스택

| 항목 | 내용 |
|------|------|
| 언어 | Python 3 |
| 자동화 | Playwright (Chromium) |
| 메신저 연동 | Telegram Bot API |
| 클라우드 | Google Drive API (보조) |
| 설정 | `config.json` (셀렉터/경로) |

---

## 프로젝트 구조

```
sns-auto-post/
├── app/
│   ├── main.py                 # 봇 진입점
│   ├── telegram/
│   │   └── bot.py              # 텔레그램 봇 핸들러
│   ├── posting/
│   │   ├── drafter.py          # FB/IG 초안 작성
│   │   └── poster.py           # Playwright 업로드 자동화
│   └── drive/
│       └── google_drive.py     # Google Drive 연동 (보조)
├── config.json                 # 셀렉터 / 경로 / 업로드 설정
├── requirements.txt            # Python 의존성
├── OPERATIONS.md               # 운영 기준 문서
├── .env                        # 환경변수 (Git 제외)
└── logs/                       # 단계별 스크린샷 (Git 제외)
```

---

## 설치 방법

### 1. 의존성 설치

```bash
pip install -r requirements.txt
pip install playwright
playwright install
```

### 2. 환경변수 설정

`.env` 파일을 프로젝트 루트에 생성합니다 (`.env.example` 참고):

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

### 3. Chrome 자동화 프로필 준비

```
/Users/{사용자명}/Library/Application Support/Google/Chrome-Automation
```

이 프로필에 **Facebook / Instagram 로그인**이 유지되어 있어야 합니다.

### 4. 봇 실행

```bash
python app/main.py
```

---

## 사용 방법

1. 텔레그램 채팅방에 **사진 또는 영상** 업로드
2. 봇이 FB/IG 초안을 자동 작성해서 보여줌
3. 수정이 필요하면 피드백 메시지 전송 (예: "더 짧게", "해시태그 줄이기")
4. 초안이 마음에 들면 **승인** 메시지 전송 (예: `승인`, `OK`, `ㅇㅋ`)
5. 봇이 자동으로 Facebook / Instagram에 업로드

---

## 플랫폼 지원 상태

| 플랫폼 | 상태 |
|--------|------|
| Facebook | 실제 게시 가능 |
| Instagram | 공유 버튼 클릭까지 동작 (UI 변경 시 셀렉터 재점검 필요) |

---

## 설정 (`config.json`)

UI가 바뀌어서 자동화가 실패하면 `config.json`의 `selectors` 섹션을 먼저 수정합니다.

```json
{
  "selectors": {
    "facebook": { ... },
    "instagram": { ... }
  }
}
```

---

## 문제 발생 시 체크리스트

1. Python / Playwright 설치 여부 확인
2. Chrome-Automation 프로필 로그인 유지 여부 확인
3. `config.json` 셀렉터 유효 여부 확인
4. `logs/` 폴더의 스크린샷으로 어느 단계에서 막혔는지 확인

자세한 내용은 [OPERATIONS.md](OPERATIONS.md) 참고.

---

## 주의사항

- `.env` 파일은 **절대 커밋하지 마세요** (Bot Token 포함)
- Instagram UI는 자주 변경되므로 셀렉터가 주기적으로 깨질 수 있음
- Chrome-Automation 프로필은 별도 백업 필요
