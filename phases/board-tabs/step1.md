# Step 1: memory-scan

## 읽어야 할 파일

- CLAUDE.md
- dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/board-tabs-2026-12-24/PRD.md: 「무엇을」 · 「키워드」 · 「상황별 동작」 · 「수용 조건」의 AC-14 · AC-3(자료 쪽)
- docs/plans/board-tabs-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-6 · R-8 · R-10 · R-12 · 「상세 설계」의 `memory` 칸 꼴 · 「값을 얻는 곳」 표의 프로젝트 이름 · 숨기는 프로젝트 · 노트 제목 · 종류 · 날짜 줄 · 「새로 두는 것」
- .claude/rules/dotfiles-non-obvious-patterns.md: 터미널 · 보안 줄과 터미널 화면 줄. 첫 파일을 쓰기 전에 읽는다
- 따를 기존 패턴(`dotfiles/herdr/seat/seat.py`에서 이름으로 찾는다): `LedgerState` · `UsageState`(뒤 스레드 상태의 꼴) · `BoardLoop._once` · `_write_model` · `project_dir` · `_projects_dir`

## 의도

- 채우는 수용 조건: AC-14 · AC-3(자료 쪽) — 메모리 탭이 그릴 목록을 상태판이 모아 `board.json`에 싣는다. 화면은 step 3이 그린다

## 작업

- `dotfiles/herdr/seat/seat.py`에만 쓴다. 화면 코드(`TABS` · `Viewer`)는 이 step에서 고치지 않는다
- 입출력 없는 함수: `note_head(글) -> {"name", "type"}`(노트 머리의 이름과 종류. 머리가 없거나 깨졌으면 둘 다 `None`) · `index_titles(목록 글) -> {파일 이름: 링크 글}`(목록 표시로 시작하고 링크가 그 파일 하나뿐인 줄만 센다)
- `scan_memory(프로젝트 폴더, 프로젝트 경로들) -> memory 칸`: 프로젝트 폴더는 `_projects_dir()`, 프로젝트 경로들은 Claude 설정 파일(`SEAT_CLAUDE_JSON`)의 `projects` 키다. 폴더 이름과 경로의 짝은 이미 있는 `project_dir(경로)`로 맞춘다
- 링크 판정은 `os.path.islink`로 한다. `isfile` · `exists`는 링크를 따라간다. 프로젝트 폴더나 메모리 폴더가 링크면 그 프로젝트는 `"link": true`로만 싣고 안을 훑지 않는다. 링크인 노트는 열지 않고 `type`을 `link`, `title`을 파일 이름으로 싣는다
- 노트는 머리만 읽는다(앞 4KB까지). 본문은 `board.json`에 싣지 않는다. 노트마다 싣는 것은 `file` · `title` · `type` · `mtime` 넷뿐이다
- 목록 파일(`MEMORY.md`)은 노트로 세지 않는다. 노트가 0개인 프로젝트는 싣지 않는다
- `MemoryState`: 이미 있는 `LedgerState`와 같은 꼴의 뒤 스레드 상태다. 30초마다 훑고 마지막 결과 하나만 든다. 한 번도 못 훑었으면 `ok`가 `None`, 프로젝트 폴더를 못 읽었으면 `ok` 거짓과 `why`다
- `BoardLoop._once`가 모형에 `memory` 칸을 싣는다. 뒤 스레드를 기다리지 않는다
- 가린 샘플(목록 파일): `- [저장소 경로](repo-paths.md) — 어디에 무엇이 있나`
- 가린 샘플(노트 머리): 첫 줄 `---`, 이어 `name: repo-paths` · `description: …` · `metadata:` · `  type: reference`, 닫는 `---`. 종류 값은 user · feedback · project · reference다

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
