# Step 2: panel-table

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/sbd-board-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5 · AC-6 · 「상황별 동작」
- docs/plans/sbd-board-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-5 · R-6 · 「코드 지도」 · 「상세 설계」의 「모형에 더하는 값」(`checklists.items[].project`) · 「내 차례 묶기」 · 「체크리스트」 · 「아래 칸을 절로 나누기」
- docs/plans/sbd-board-2026-12-22/screens.md: 「후」 화면(지어낸 자료로 그린 목표 꼴)
- .claude/rules/dotfiles-non-obvious-patterns.md: 「터미널 · 보안」 · 「터미널 화면」 줄. 첫 파일을 쓰기 전에 읽는다
- dotfiles/herdr/seat/seat.py: 「상태판의 줄」 · 「오른쪽 칸: 내 일과 지난 일」 절과 `bar_text`

## 의도

- 채우는 수용 조건: AC-5 · AC-6 — 아래 칸의 내 차례와 체크리스트를 바꾸는 묶음이다

## 작업

- 바꿀 파일: `dotfiles/herdr/seat/seat.py` 하나. 앞 step(`board-labels`)이 끝난 코드 위에서 한다
- `turn_groups(my_turn) -> List[List[dict]]`를 더한다(입출력 없음). `bar_text`와 `render_panel`이 이 함수로 「내 차례 n」을 센다
- `render_panel(model, width, rows, now) -> Tuple[List[str], List[Optional[str]]]`: 돌려주는 꼴은 그대로다. 내 차례는 스레드 하나가 한 줄인 표로 그리고 질문 글 · PR 제목의 둘째 줄은 없앤다. 링크(`\x1b]8;;…`)와 숫자 키 · 맨 아래 안내 줄은 그대로다
- `render_panel`의 몸통을 절마다 함수로 뺀다(내 차례 · 최근 일 · 볼트와 릴리스). 「최근 일」 · 「볼트와 릴리스」가 내는 글은 바꾸지 않는다. 절을 고르는 틀 · 탭 · 등록 목록은 만들지 않는다
- `pick_checklists(projects, links, now)`: `(보일 이름, 프로젝트)` 목록을 받아 항목마다 `project`를 넣는다. 부르는 곳(`BoardLoop`) 한 줄을 같이 고친다
- `render_checklists` · `_checklist_views`: 머리 줄 오른쪽 이름표와 같은 이름 뒤의 프로젝트 이름. 못 읽음 글(「n줄 못 읽음」 등)과 접는 규칙은 그대로다
- 「알아 두지 않으면 어기게 되는 것」에서: 「커밋하기 전에 더한 줄을 확인하고, 사람 이름 · 개인 컴퓨터의 실제 경로 · 실제 지휘 자리나 세컨드브레인의 내용을 뺀다.」

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck`: 비어 있다(이 레포에는 타입 검사가 없다)
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- tdd: false. 사유: 이 레포에는 테스트가 없다(ADR-072). 화면은 마지막 step(`real-screen`)이 지어낸 모형으로 그려 본다

## 검증 절차

1. 이 세션이 위 AC 명령을 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/plans/sbd-board-2026-12-22/ARCHITECTURE.md`의 「불변 규칙」, `.claude/rules/`의 판정.
3. 결과를 `phases/sbd-board/index.json`의 해당 step에 적는다:
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: `plugins/**` · 버전 파일 · 훅 · 장부 스크립트를 고쳐야 하면 blocked로 적고 지휘에 보고한다
