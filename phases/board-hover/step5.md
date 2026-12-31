# Step 5: measure-real-board

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/board-hover-2026-12-31/PRD.md: 「수용 조건」 전부 · 「가정」
- docs/plans/board-hover-2026-12-31/ARCHITECTURE.md: 「불변 규칙」 전부
- .claude/rules/dotfiles-non-obvious-patterns.md: local-terminal-new-text, shell-pipe-exit-code. 재기 전에 읽는다
- dotfiles/docs/screens/demo/env.sh · dotfiles/docs/screens/demo/mock_home.py: 격리하는 법과 지어낸 자료

## 의도

- 채우는 수용 조건: AC-1 ~ AC-18 — 실제 상태판과 실제 herdr에서만 드러나는 것을 리뷰 앞에 찾는다
- `tdd: false`. 사유: 재기만 하고 바꿀 파일이 없다

## 작업

- 검증 세션이 한다. 구현 세션에 넘기지 않는다
- 격리한 herdr에 78칸 · 20줄 칸으로 실제 상태판을 띄우고, 그 옆에 다른 칸을 둔다. 가짜 터미널로 마우스 신호를 넣어 AC-1 ~ AC-18을 하나씩 잰다. AC-9 · AC-10은 원래 herdr와 클릭 패치판 둘에서 잰다. 원래 herdr는 링크 한 번 클릭이 원래 없으니 그 줄은 패치판만 본다
- 바퀴가 도는 중에 Ctrl-C와 SIGTERM으로 여러 번 끝내 `board.json`이 온전한지, 끝나는 데 얼마나 걸리는지 잰다. 어긋나면 AC-12에 더하고 지휘에 알린다
- 가짜 `pbcopy` · `open`을 앞에 두어 실제 클립보드와 브라우저를 건드리지 않는다
- 실제 자료: 지금 있는 `board.json` 한 벌을 읽기만 해서 새 코드로 그려 본다. 막대마다 칸 수와 작업 수가 같은지, 오류가 없는지 본다. `summary`에는 개수와 통과 여부만 적고 이름은 적지 않는다
- PRD 「가정」의 열린 줄(실제 상태판에 붙였을 때도 시험과 같은가)을 이 결과로 닫는다
- 멈춤 조건: 상태판의 첫 선택 말고 글자 선택 · 링크 한 번 클릭 · 스크롤이 전과 다르면 `blocked`로 적고 지휘에 알린다. herdr를 고쳐야만 풀리는 것도 같다
- 시험용 herdr와 창은 PID로 끄고, 남은 프로세스가 0개인 것을 확인한다
- `summary`에 돌린 명령과 AC마다 통과 여부를 적는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. `verify.typecheck` · `verify.build`는 비어 있다
- AC-1 ~ AC-18마다 잰 값이 있다. 못 잰 것은 「미확인: 까닭」이다
- `python3 -m unittest discover -s dotfiles/tests -p 'test_*.py'` 통과(AC-16)
- 바뀐 파일 0개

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
