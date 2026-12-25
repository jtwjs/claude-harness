# Step 4: fold-when-short

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- .claude/rules/dotfiles-non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/dotfiles-board-tracks-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1, AC-2, AC-3, AC-4, AC-16
- docs/plans/dotfiles-board-tracks-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · 「코드 지도」 · 「줄 세우기와 접기」
- docs/plans/dotfiles-board-tracks-2026-12-25/DESIGN-DOC.md의 「전체 구조」 그림 둘은 화면 모양의 기준이다(화면을 그리는 step만)
- 고칠 자리: `Row` · `ROW_*` · `_hidden_text` · `fit_rows` · `_machine_rows` · `render_board` (모두 `dotfiles/herdr/seat/seat.py`. 함수 이름을 grep으로 찾아 그 부분만 연다)

## 의도

- 채우는 수용 조건: AC-1, AC-2, AC-3, AC-4, AC-16 — 모자랄 때 트랙이 통째로 빠지지 않는다
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(하네스 레포 ADR-072). 검증 세션이 지어낸 값으로 직접 돌려 확인한다

## 작업

- 바꿀 파일: `dotfiles/herdr/seat/seat.py`
- `fit_rows(rows, width, height) -> List[str]`를 PRD 「높이가 모자란다」의 ①~⑨ 차례로 바꾼다. 하나를 줄일 때마다 다 들어가는지 보고, 들어가면 멈춘다
- 접기는 한 트랙의 줄들을 앞 step의 한 줄 글로 바꾸는 것이다. `Row`에 필요한 칸을 더한다
- 급한 트랙을 접은 줄은 급한 까닭을 보인다. 승인 창 → 막힘 → 답 기다림 → 멈춤 차례로 처음 맞는 것이 상태말이다. 승인 창 · 답 기다림 · 멈춤은 그 칸의 시간을 붙인다. 막힌 step이나 장부의 「막힌 것」만으로 급하면 상태말 자리에 「막힘」을 쓰고 시간은 비운다. 급하지 않은 트랙은 PRD 「접은 줄」대로다(검증 세션이 PRD에 더함, 2026-12-25)
- 장부의 「막힌 것」에 있어 급한 칸 없는 트랙도 같은 규칙이다. 처음부터 한 줄이라 ⑨에서 더 접지 않는다
- ⑧은 대기 → 칸 없는 트랙 → 도는 트랙 차례로 아래부터 뺀다. 「트랙 n개 더」는 트랙 목록의 끝에 한 줄로 두고, 이 줄도 높이에 센다
- ⑨까지 해도 넘치면 위에서부터 보이고 「급한 트랙 n개 · 급한 줄 n개 더 있음」을 적는다. 0인 쪽은 뺀다. 급한 줄은 트랙이 아닌 줄만 센다. 「이 맥」의 첫 줄은 늘 남는다
- 다 줄인 뒤 자리가 남으면 빈 줄을 위에서부터 되돌린다
- 높이 1과 2에서도 죽지 않고 줄 수가 높이를 넘지 않는다

고정할 규칙

- 자료를 못 읽었으면 「없음」이나 빈 줄이 아니라 「모름」으로 보인다(지휘, 2026-12-25)
- 「비밀값 · 회사 식별자를 레포에 넣지 않는다.」 「홈 절대 경로를 쓰지 않는다.」(dotfiles/CLAUDE.md)
- 바깥 글을 터미널에 그릴 때 C0만 지우지 않고 C1도 지운다. 이 파일의 `_plain`을 거치면 된다
- 떠 있는 상태판 · 보는 칸 · 다른 세션의 칸을 끄거나 다시 띄우지 않는다. `seat.py`를 실제 상태 폴더로 돌리지 않는다. 돌려 볼 때는 `SEAT_STATE_DIR` · `SEAT_CONDUCTOR_CONF` · `SEAT_INBOX_DIR` · `SEAT_NOTIFY_LOG`를 임시 자리로 준다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. `verify.typecheck`는 이 레포에 없다
- 검증 세션이 레포 밖 임시 스크립트로 AC-1, AC-2, AC-3, AC-4, AC-16의 Given을 만들어 돌리고, 출력이 Then과 같다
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
