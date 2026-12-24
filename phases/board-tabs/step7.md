# Step 7: herdr-check-doc

## 읽어야 할 파일

- CLAUDE.md
- dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/board-tabs-2026-12-24/PRD.md: 「무엇을」 · 「키워드」 · 「상황별 동작」 · 「수용 조건」의 AC-1 · AC-4(사람이 볼 것)
- docs/plans/board-tabs-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-12 · 「코드 지도」의 `HERDR-CHECK.md` 줄 · 「상세 설계」의 `SEAT_TRASH_CMD`
- .claude/rules/dotfiles-non-obvious-patterns.md: 터미널 · 보안 줄과 터미널 화면 줄. 첫 파일을 쓰기 전에 읽는다
- 따를 기존 패턴(`dotfiles/herdr/seat/seat.py`에서 이름으로 찾는다): `dotfiles/herdr/seat/HERDR-CHECK.md` 전체 · `dotfiles/README.md`의 아래 칸 설명과 `sv` 별칭 줄

## 의도

- 채우는 수용 조건: AC-1 · AC-4(사람이 볼 것) — 손 확인 목록에 새 탭 둘과 지우기 항목을 더하고, 이 PR로 틀리게 되는 안내 글을 맞춘다

## 작업

- `dotfiles/herdr/seat/HERDR-CHECK.md`와 `dotfiles/README.md`에 쓴다. `seat.py`는 주석만 고친다. 이미 있는 항목의 글은 고치지 않는다.
- `dotfiles/README.md`: 「아래 칸의 키」와 그 아래 탭 설명에 새 탭 둘의 키(`↑ ↓` · Enter · Esc · `x` 다음 `y`)와 무엇을 보이는지를 더한다. `sv` 별칭의 탭 이름 목록을 여섯 탭과 새 순서로 맞춘다. 있는 줄을 고치는 데까지만 한다. 새 절을 만들지 않는다
- 「아래 칸은 읽기만 한다」 · 「어떤 파일에도 쓰지 않는다」는 뜻의 글을 `dotfiles/README.md`와 `seat.py` 주석에서 찾아, 쓰기 예외(ARCHITECTURE R-1)에 맞춰 고친다. 찾은 글자와 고친 줄을 끝 메시지에 적는다. 못 찾았으면 「못 찾음: 찾은 글자」로 적는다 탭 수나 탭 순서를 적은 줄만 여섯 탭에 맞춘다
- 머리의 환경 변수 목록에 `SEAT_TRASH_CMD`를 더하고, 시험에서만 쓰는 것이라고 적는다
- 더하는 항목 셋: 워크트리 탭(보기만 · 값과 변수 이름이 안 보임) · 메모리 탭(두 칸 · 폭 50 아래 한 칸씩) · 지우기(지어낸 메모리 폴더로만 · `x` 다음 `y` · 휴지통에서 되돌려 놓기)
- 지우기 항목에는 실제 메모리 폴더로 시험하지 말라는 말과 `SEAT_CLAUDE_PROJECTS`로 지어낸 폴더를 가리키는 법을 적는다
- 사람 이름 · 홈 경로 · 실제 프로젝트 이름을 쓰지 않는다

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
