# Step 4: update-board-docs

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/board-hover-2026-12-31/PRD.md: 「무엇을」 · 「상황별 동작」 · 「결정」
- docs/plans/board-hover-2026-12-31/ARCHITECTURE.md: 「코드 지도」
- .claude/rules/dotfiles-non-obvious-patterns.md: local-terminal-strip-c1, local-terminal-write-all. 첫 파일을 쓰기 전에 읽는다
- .claude/rules/non-obvious-patterns.md: local-git-no-private-lines. 첫 파일을 쓰기 전에 읽는다
- dotfiles/docs/glossary.md: 「상태판」 줄
- dotfiles/README.md: 「트랙의 막대」 절
- dotfiles/herdr/seat/HERDR-CHECK.md: 맨 앞의 준비 글 · 23번 · 25번(항목의 꼴)

## 의도

- 채우는 수용 조건: 없음. PRD 「범위」의 목표 「용어집 · README · herdr 손 확인 목록을 새 동작에 맞춘다」를 채운다
- `tdd: false`. 사유: 글만 고친다

## 작업

- 바꿀 파일: `dotfiles/docs/glossary.md` · `dotfiles/README.md` · `dotfiles/herdr/seat/HERDR-CHECK.md`
- glossary 「상태판」 줄: 지금 글자 「트랙 세션 상태를 2초마다 다시 그린다」 뒤에 「막대 칸에 마우스를 올리면 그 작업의 이름을 보인다」를 더한다. 다른 줄은 그대로 둔다
- README 「트랙의 막대」: 표 아래 목록에 아래를 더한다. 이름이 보일 때의 그림 하나를 같은 절의 지어낸 이름으로 넣는다
  - 칸에 마우스를 올리면 오른쪽에 이름 · 상태 · 때가 보이고, 막대를 벗어나거나 5초 동안 안 움직이면 사라진다
  - 하는 중과 기다림의 때는 그 상태가 된 때다. 좁으면 때부터 뺀다
  - 체크리스트가 없으면 step 이름을 보이고, 이름의 짝을 모르면 「이름 모름」이다
  - 상태판에서 글자를 고를 때 첫 드래그나 첫 두 번 클릭은 안 되고 두 번째부터 된다. 다른 칸을 고르거나 누른 지 10초가 지나면 이름 보기가 돌아온다
  - 상태판이 강제로 꺼져(SIGKILL) 움직일 때마다 글자가 찍히면 그 칸을 닫거나 상태판을 다시 띄운다
- HERDR-CHECK에 `## 26. 막대 칸의 이름`을 더한다. 25번과 같은 꼴로 준비 · 하는 법 · 통과(켜지는 때) · 통과(안 켜지는 때)를 쓴다. 넣을 것: 칸마다 올리기 · 막대 밖으로 옮기기 · 옆 칸으로 바로 나가기 · 드래그 두 번 · 옆 칸에서 드래그 · 링크 한 번 클릭 · 다른 칸을 골랐다 돌아오기 · Ctrl-C로 끝낸 뒤 셸에서 마우스 움직이기
- 같은 말을 하는 줄을 찾은 글자(2026-12-31): `2초마다` · `마우스`(`dotfiles/` 전체, `dotfiles/docs/observations.md` 빼고). README 522와 535, `aliases.zsh` 12는 그대로 맞아서 고치지 않는다
- 🔴 CRITICAL(`dotfiles/CLAUDE.md`): 「**비밀값 · 회사 식별자를 레포에 넣지 않는다.**」 · 「**홈 절대 경로를 쓰지 않는다.** `__HOME__` 자리표시로 저장한다」
- 파이썬 3.9에서도 돌게 쓴다(`seat.py` 머리 글). 표준 라이브러리만 쓴다
- 주석은 이 파일의 꼴을 따른다: 한국어로, 코드만 봐서는 모르는 까닭만 쓴다. `phases/`와 step 번호를 주석에 쓰지 않는다. 마무리에서 지워진다
- 지어낸 이름만 쓴다. 사람 이름 · 회사 이름 · 실제 작업 이름을 쓰지 않는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. `verify.typecheck` · `verify.build`는 비어 있다
- 검증 세션: 고친 글의 문장을 새 코드의 동작과 하나씩 견준다. 다른 문장이 0개다
- `git diff --name-only`에 위 세 파일만 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `bash scripts/syntax-check.sh`만 돌린다. `dotfiles/tests/`의 시험과 상태판 띄우기는 검증 세션이 한다.
2. 아키텍처 체크리스트 대조 — `docs/plans/board-hover-2026-12-31/ARCHITECTURE.md`의 「경계 · 의존 방향」과 「불변 규칙」, `.claude/rules/`의 판정.
3. 결과는 검증 세션이 `phases/board-hover/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `.claude/rules/dotfiles-non-obvious-patterns.md`를 고치지 않는다. 다른 트랙이 고치고 있다.
- 지금 떠 있는 상태판 · herdr 세션 · herdr 설정을 띄우거나 끄거나 시험에 쓰지 않는다. `sync.sh`를 돌리지 않는다.
