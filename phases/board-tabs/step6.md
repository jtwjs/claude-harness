# Step 6: board-status-fixes

## 읽어야 할 파일

- CLAUDE.md
- dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/board-tabs-2026-12-24/PRD.md: 「무엇을」 · 「키워드」 · 「상황별 동작」 · 「수용 조건」의 AC-15 · AC-16 · AC-17 · AC-18
- docs/plans/board-tabs-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-8 · 「코드 지도」의 `seat.py` 줄
- .claude/rules/dotfiles-non-obvious-patterns.md: 터미널 · 보안 줄과 터미널 화면 줄. 첫 파일을 쓰기 전에 읽는다
- 따를 기존 패턴(`dotfiles/herdr/seat/seat.py`에서 이름으로 찾는다): `track_words` · `track_phase` · `parse_progress` · `_now_steps` · `_progress_band` · `progress_rows` · `NAME_RE` · `WORD_IDLE`

## 의도

- 채우는 수용 조건: AC-15 · AC-16 · AC-17 · AC-18 — 위 상태판의 끝난 트랙 말과 표시 문제 넷을 고친다

## 작업

- `dotfiles/herdr/seat/seat.py`에만 쓴다
- 끝난 트랙: 트랙 칸이 쉬고, 장부 현황에서 그 트랙의 PR이 하나 이상이고 모두 머지됐고, 단계 글이 「마무리」면 상태말이 흐린 「끝남」이다. 하나라도 아니거나 모르면 지금처럼 「쉼」이다(`track_words` · `track_phase`)
- 「트랙」 칸(`parse_progress`): 백틱을 벗긴 글이 트랙 이름 꼴(소문자로 시작하는 영숫자 · `-` · `_`)이 아니면 빈 칸으로 본다. 빈 칸은 지금처럼 「할 일」의 노트 링크로 상태를 가른다. 백틱으로 싼 이름은 벗긴 이름으로 그 트랙을 찾는다
- 좁은 폭(`progress_rows`): 수와 상태 말이 다 안 들어가면 수를 먼저 빼고 상태 말을 남긴다
- 모르는 다음 단계(`_progress_band`): 지금 단계 뒤의 단계가 상태를 모르면 띠 밑 오른쪽 이름 뒤에 「모름」을 붙인다
- 지금 단계가 둘 이상(`progress_rows` · `_now_steps`): 목록에서 단계마다 흐린 단계 이름 줄을 두고 그 아래에 그 단계의 일을 둔다. 지금 단계가 하나면 지금 그대로다
- 이 다섯 밖의 상태판 · 지휘 대기 · 실수노트 · 사용량 탭 본문은 글자 하나도 바꾸지 않는다(AC-19가 전후를 견준다)
- 가린 샘플(순서 파일의 줄): 「트랙」 칸에 백틱으로 싼 `web-pay`가 든 줄 하나와, 「트랙」 칸에 `지휘가 직접`이 든 줄 하나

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
