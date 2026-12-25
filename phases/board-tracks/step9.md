# Step 9: update-board-docs

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- .claude/rules/dotfiles-non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/dotfiles-board-tracks-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1, AC-6, AC-9
- docs/plans/dotfiles-board-tracks-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 없음 · 「코드 지도」 · 「코드 지도」
- docs/plans/dotfiles-board-tracks-2026-12-25/DESIGN-DOC.md의 「전체 구조」 그림 둘은 화면 모양의 기준이다(화면을 그리는 step만)
- 고칠 자리: `dotfiles/README.md`의 상태판 절 · `dotfiles/herdr/seat/HERDR-CHECK.md` · `dotfiles/docs/glossary.md`

## 의도

- 채우는 수용 조건: AC-1, AC-6, AC-9 — 바뀐 화면과 명령을 글이 맞게 말한다
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(하네스 레포 ADR-072). 검증 세션이 지어낸 값으로 직접 돌려 확인한다

## 작업

- 바꿀 파일: `dotfiles/README.md` · `dotfiles/herdr/seat/HERDR-CHECK.md` · `dotfiles/docs/glossary.md`
- README: 탭 목록과 키, 상태판의 트랙 차례와 접는 차례, 「끝난 일」, 「진행」 설명, `seat.py hold`, 자동 받기 깨움, 「옮긴 것」, 「지울 폴더」가 세는 것을 고친다. 없어진 화면(「하는 중」 · 「바로 다음」 · 「그 앞 n개 끝남」 등)을 말하는 줄을 지운다
- HERDR-CHECK: 높이 차례와 `Tab` 누르는 횟수를 새 화면에 맞춘다. 대기 · 자동 받기 깨움 · 「트랙」 탭 확인 항목을 더한다
- 고치기 전에 `git grep -nE "사용자 기다림|탭 여섯|바로 다음|그 앞 |머지 기다림|높이 모자라|지울 폴더" -- dotfiles`로 같은 말을 하는 줄을 찾는다. 쌓기만 하는 기록(`dotfiles/docs/sync-auto-*` 등)은 고치지 않는다
- 용어집에 「대기 트랙」 한 줄을 더하고, 「보는 칸」 줄이 새 탭과 맞는지 본다
- 예시에는 지어낸 이름만 쓴다

고정할 규칙

- 「비밀값 · 회사 식별자를 레포에 넣지 않는다.」 「홈 절대 경로를 쓰지 않는다.」(dotfiles/CLAUDE.md)
- 바깥 글을 터미널에 그릴 때 C0만 지우지 않고 C1도 지운다. 이 파일의 `_plain`을 거치면 된다
- 떠 있는 상태판 · 보는 칸 · 다른 세션의 칸을 끄거나 다시 띄우지 않는다. `seat.py`를 실제 상태 폴더로 돌리지 않는다. 돌려 볼 때는 `SEAT_STATE_DIR` · `SEAT_CONDUCTOR_CONF` · `SEAT_INBOX_DIR` · `SEAT_NOTIFY_LOG`를 임시 자리로 준다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. `verify.typecheck`는 이 레포에 없다
- 검증 세션이 레포 밖 임시 스크립트로 AC-1, AC-6, AC-9의 Given을 만들어 돌리고, 출력이 Then과 같다
- `git diff --name-only`에 위 「바꿀 파일」 밖의 파일이 없다

## 검증 절차

1. 검증 세션이 위 AC를 돌린다. 나눔 모드의 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다
2. 검증 세션이 docs/plans/dotfiles-board-tracks-2026-12-25/ARCHITECTURE.md의 「불변 규칙」과 「경계와 의존 방향」에 대조한다
3. 결과는 검증 세션이 `phases/board-tracks/index.json`의 해당 step에 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정과 새 테스트 파일 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다
- 이 step만의 멈춤 조건: `dotfiles/` 밖을 고쳐야 하면 멈추고 검증 세션에 알린다
