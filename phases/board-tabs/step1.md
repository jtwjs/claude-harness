# Step 1: small-fixes

## 읽어야 할 파일

- CLAUDE.md
- dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/dotfiles-board-view-2026-12-27/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-6 · AC-7 · AC-18
- docs/plans/dotfiles-board-view-2026-12-27/ARCHITECTURE.md: 「불변 규칙」 전부 · 「코드 지도」의 이 step 함수 · 「상세 설계」
- .claude/rules/dotfiles-non-obvious-patterns.md: 첫 파일을 고치기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-6 · AC-7 · AC-18. 작은 칸과 한글 입력 상태에서도 키와 표시가 먹는다

## 작업

- 바꿀 파일: dotfiles/herdr/seat/seat.py (시험 파일은 검증 세션)
- 이 step은 메모리 노트 지우기 앞의 판정을 고친다. 검증 세션이 `dotfiles/tests/test_seat.py`를 먼저 고쳐 커밋한 뒤 넘긴다: 한글 글쇠 두 벌이 지우기까지 가는 시험, 다른 한글 글쇠면 그만두는 시험, 시험의 PATH를 가짜 명령 폴더와 시스템 폴더로 바꾸기
- `parse_keys`: 두벌식 한글 글쇠를 같은 자리의 영문 글쇠로 읽는다. `ㅓ` `ㅏ` `ㅇ` `ㅌ` `ㅛ` `ㅂ`이 `j` `k` `d` `x` `y` `q`와 같다. UTF-8 세 바이트가 나뉘어 오면 남은 바이트로 돌려준다. 다른 여러 바이트 글자는 한 글자에 `other` 하나다. 깨진 바이트에서 멈추지 않는다
- `_narrow_tabs`: 사용량 탭의 `!`는 이름과 다른 수보다 나중에 뺀다. 실수노트의 이름은 줄일 때 「실수노」가 아니라 「실수」로 쓴다
- 폭 30의 목록 탭 안내와 폭 40의 메모리 노트 층 안내: 들어가기와 나오기를 먼저 남기고 다른 말을 줄인다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(`.claude/harness.json`의 `verify.test`)
- `python3 -m unittest discover -s dotfiles/tests -p 'test_seat.py'` 통과(검증 세션이 돌린다)
- 폭 30에서 다른 탭을 고르면 탭 줄에 `!`가 있다. 폭 30 목록 탭과 폭 40 노트 층의 안내에 → 와 ← 가 있다
- `tdd: false`. 사유: ADR-072(이 레포는 새 테스트를 쓰지 않는다. 상태판에서 밖을 바꾸는 곳과 그 앞의 판정만 예외)

## 검증 절차

1. 검증 세션이 위 명령을 실행하고, 위에 적은 확인을 지어낸 자료로 한다. 구현 세션은 테스트를 돌리지 않는다. `bash scripts/syntax-check.sh`와 직접 그려 보기는 해도 된다.
2. ARCHITECTURE 「불변 규칙」과 견준다.
3. 결과는 검증 세션이 `phases/board-tabs/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정(`dotfiles/tests/**`는 검증 세션이 고친다) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 깔린 `~/.config/herdr/seat/seat.py`를 고치지 않는다. 떠 있는 상태판을 끄거나 다시 띄우지 않는다. `~/.local/state/herdr-seat/`를 읽거나 쓰지 않는다. 그려 볼 때는 지어낸 자료로 그리는 함수를 바로 부른다.
- 이 레포는 공개다. 실제 할 일 이름 · 노트 이름 · 세션 이름 · 사람 이름 · 홈 경로를 코드, 주석, 커밋 메시지에 넣지 않는다.
- `plugins/**`를 고치지 않는다.
