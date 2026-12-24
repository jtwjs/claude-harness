# Step 3: memory-tab

## 읽어야 할 파일

- CLAUDE.md
- dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/board-tabs-2026-12-24/PRD.md: 「무엇을」 · 「키워드」 · 「상황별 동작」 · 「수용 조건」의 AC-1(탭 순서와 메모리 탭) · AC-2 · AC-3
- docs/plans/board-tabs-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-6 · R-8 · R-11 · 「상세 설계」의 `memory` 칸 꼴 · 「새로 두는 것」의 `_MemoryView` · 「화면의 폭」 · 「공통 관심사」의 보안 줄
- .claude/rules/dotfiles-non-obvious-patterns.md: 터미널 · 보안 줄과 터미널 화면 줄. 첫 파일을 쓰기 전에 읽는다
- 따를 기존 패턴(`dotfiles/herdr/seat/seat.py`에서 이름으로 찾는다): `TABS` · `Tab` · `tab_line` · `_narrow_tabs` · `_ListView` · `_WaitingView` · `_draw_waiting_tab` · `Viewer.key` · `Viewer.frame` · `_VIEW_KEYS` · `_columns` · `_fit` · `safe_term`

## 의도

- 채우는 수용 조건: AC-1(탭 순서와 메모리 탭) · AC-2 · AC-3 — 탭을 여섯으로 늘리고 메모리 탭을 그린다. 지우기는 step 4다

## 작업

- `TABS`를 상태판 · 워크트리 · 메모리 · 지휘 대기 · 실수노트 · 사용량 순서로 바꾼다. 워크트리 탭은 이 step에서 「읽는 중」 한 줄만 그리는 자리로 둔다(step 5가 채운다)
- 좁은 폭의 탭 줄(`tab_line` · `_narrow_tabs`)이 탭 여섯에서도 칸 폭을 넘지 않게 한다
- `_MemoryView`: 프로젝트 칸과 노트 칸의 고른 자리, 내용을 넘긴 자리를 든다. 고른 것은 줄 번호가 아니라 프로젝트 폴더 이름과 파일 이름으로 기억한다. `board.json`이 새로 와도 같은 노트를 고른 채다
- 키: `↑ ↓` 줄 고르기 · Enter로 프로젝트 칸에서 노트 칸으로 · Esc로 돌아가기 · `PgUp PgDn` 내용 넘기기. `_VIEW_KEYS`에 esc를 더한다. `x` `y`는 step 4다
- 화면 꼴은 PRD 「상황별 동작」의 메모리 표와 지시문의 메모리 탭 그림(폭 81 두 칸)이다. 폭에 따른 꼴은 ARCHITECTURE 「화면의 폭」이다
- 고른 노트의 내용은 보는 칸이 그때 읽는다(앞 64KB, 넘으면 「뒤는 잘림」). 읽기 전에 `os.path.islink`로 노트 · 메모리 폴더 · 프로젝트 폴더를 본다. 링크면 열지 않는다. 읽을 때의 표식(고친 시각 ns와 크기)을 들고 있는다(step 4가 쓴다)
- 프로젝트의 `notes`가 `null`이면 그 프로젝트 줄에 「모름 (까닭)」을 그린다. 노트 0개로 그리지 않는다. `link`가 참이면 「링크라 읽지 않음」 한 줄이다
- 색이 든 동그라미나 체크 그림 글자를 새로 쓰지 않는다. 오래된 노트가 있는 프로젝트의 노란 `●` 하나만 쓴다. 종류는 풀어 쓴 말(나 · 프로젝트 · 지침 · 참고 · 모름 · 링크)이다
- 노트 제목 · 내용 · 파일 이름은 바깥 글이다. 이미 있는 거름(`safe_term` · `clip_ansi`)을 지나 그린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`). 검증 세션이 판정한다
- `tdd: false`. 사유: 이 레포는 테스트를 새로 쓰지 않는다(하네스 레포 ADR-072). 검증 세션이 지어낸 폴더에서 손으로 돌린 출력이 증거다
- 바뀐 파일이 「작업」에 적힌 파일뿐이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 검증 세션이 「의도」의 수용 조건을 지어낸 폴더(환경 변수로 돌린 상태 폴더 · 메모리 폴더 · 레포)에서 돌려 보고, `docs/plans/board-tabs-2026-12-24/ARCHITECTURE.md`의 불변 규칙과 대조한다.
3. 결과는 검증 세션이 `phases/board-tabs/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `plugins/` 아래 파일은 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 메모리 폴더)를 읽지도 쓰지도 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다. 돌려 볼 때는 환경 변수(`SEAT_CLAUDE_PROJECTS` · `SEAT_CLAUDE_JSON` · `SEAT_STATE_DIR` · `SEAT_CONDUCTOR_CONF`)로 지어낸 폴더를 가리킨다.
- 실제 휴지통에 파일을 보내지 않는다. 떠 있는 상태판 칸을 닫거나 깔린 상태판 파일을 손으로 바꾸지 않는다.
- 코드 주석 · 시험 자료에 사람 이름 · 홈 경로 · 실제 프로젝트 이름 · 실제 노트의 제목과 내용을 쓰지 않는다(공개 레포).
