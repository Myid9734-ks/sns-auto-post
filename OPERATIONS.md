# SNS Auto Post 운영 문서

이 문서는 OpenClaw를 다시 설치하거나 세션이 초기화되어도, 같은 방식으로 프로젝트를 다시 운영할 수 있도록 만든 운영 기준 문서입니다.

## 1. 프로젝트 목적
텔레그램 채팅방에 사진(또는 영상)을 올리면,
1) Nova가 사진 내용을 보고
2) Facebook / Instagram 초안을 각각 작성하고
3) 사용자가 승인/피드백을 주고
4) 승인되면 실제 업로드를 진행합니다.

## 2. 현재 운영 방식
현재 기준 운영 채널은 **이 텔레그램 채팅방**입니다.

### 기본 흐름
1. 사용자가 이 채팅방에 사진 업로드
2. Nova가 사진을 보고 FB/IG 초안 작성
3. 사용자가 수정 요청 또는 승인
4. 승인되면 업로드 진행

### 승인 키워드 예시
- 승인
- OK
- ㅇㅋ

### 피드백 예시
- 더 개인적인 톤으로
- 더 짧게
- 해시태그 줄이기

## 3. 플랫폼별 현재 상태

### Facebook
현재 테스트 기준으로 아래가 동작 확인됨:
- 사진 여러 장 첨부
- 본문 텍스트 입력
- `다음` 버튼 클릭
- 게시 직전 화면 진입
- 실제 게시까지 실행 가능

### Instagram
현재 테스트 기준으로 아래가 동작 확인됨:
- 새 게시물 시작
- 사진 여러 장 첨부
- `다음` → `다음`
- 캡션 입력
- `공유하기` 버튼 직전 도달
- 실제 공유 버튼 클릭까지 시도 가능

주의:
- Instagram은 UI가 자주 바뀌므로 셀렉터가 흔들릴 수 있음
- 특히 `캡션 입력칸`, `공유하기` 버튼은 재점검이 필요할 수 있음

## 4. 파일 위치

### 프로젝트 폴더
`/Volumes/corsair/scripts/sns-auto-post`

### 주요 파일
- `README.md` : 프로젝트 개요
- `OPERATIONS.md` : 운영 문서 (이 문서)
- `config.json` : 셀렉터/경로/설정
- `requirements.txt` : Python 의존성
- `app/posting/poster.py` : 실제 업로드 자동화 핵심 코드
- `logs/` : 단계별 스크린샷 로그

### 백업 파일
바탕화면 압축본:
`/Users/mypc/Desktop/sns-auto-post-backup.zip`

## 5. 재설치/복구 시 체크리스트
OpenClaw를 다시 설치해도 아래만 맞추면 운영 재개 가능:

### 필수 1) 프로젝트 복구
- `/Volumes/corsair/scripts/sns-auto-post` 폴더 유지 또는 복원
- 없으면 바탕화면 백업 ZIP에서 복원

### 필수 2) Python / Playwright
```bash
python3 -m pip install -r /Volumes/corsair/scripts/sns-auto-post/requirements.txt
python3 -m pip install playwright
python3 -m playwright install
```

### 필수 3) Chrome 자동화 프로필
현재 자동화용 크롬 프로필:
`/Users/mypc/Library/Application Support/Google/Chrome-Automation`

이 프로필에:
- Facebook 로그인
- Instagram 로그인
이 유지되어 있어야 함

### 필수 4) OpenClaw/권한
필요 권한:
- 접근성
- 화면 기록
- 브라우저 제어 관련 권한

## 6. 설정값 기준
현재 핵심 설정은 `config.json` 기준:
- 최대 이미지 수: `10`
- Facebook 셀렉터 포함
- Instagram 셀렉터 포함

UI가 바뀌면 **config.json의 selector부터 먼저 수정**합니다.

## 7. 운영 원칙
- 사용자는 이 채팅방에 사진만 올리면 됨
- Nova는 초안 작성 후 승인 받음
- 승인 전에는 업로드하지 않음
- 승인 후 업로드 진행
- 문제가 생기면 스크린샷/HTML 셀렉터를 확인해서 고침

## 8. 문제 발생 시 우선 확인 순서
1. 프로젝트 폴더 존재 여부
2. Python / Playwright 설치 여부
3. Chrome-Automation 로그인 유지 여부
4. `config.json` 셀렉터 유효 여부
5. `logs/` 스크린샷으로 어느 단계에서 막혔는지 확인

## 9. 현재 이해해야 할 핵심
이 프로젝트는 이제 **Google Drive 감지 기반이 아니라**,
**이 텔레그램 채팅방 업로드 기반 운영**을 우선으로 합니다.

즉, 실제 운영 시 가장 중요한 인터페이스는:
- 텔레그램 채팅방
- 승인/피드백 메시지
- Playwright 기반 업로드 자동화

## 10. 운영 재개용 한 줄 요약
"이 채팅방에 사진 업로드 → 초안 작성 → 승인 → FB/IG 업로드"
