# Step 7: open-design-docs

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-11 · AC-12 · AC-13
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-4 · R-5 · R-6 · R-7 · R-8 · R-9 · 「상세 설계」의 「설계서 화면 읽기」 · 「기술 결정」의 「승인 화면을 읽는 법」
- .claude/rules/dotfiles-non-obvious-patterns.md: 「[터미널 · 보안]」 줄
- dotfiles/herdr/seat/seat.py: `BoardLoop.__init__` · `BoardLoop._once` · `BoardLoop._repo` · `BoardLoop._visible` · `_run` · `_epoch_of` · `link_threads` · `turn_groups` · `_turn_what` · `_turn_wait` · `_panel_turn` · `_turn_count` · `bar_text` · `_bare_model`

## 의도

- 채우는 수용 조건: AC-11 · AC-12 · AC-13. 열려 있는 설계서를 「내 차례」에 센다

## 작업

- 맡는 쪽: 구현 세션
- `_once`가 10초마다 `plannotator sessions --json`을 2초 제한으로 부르고, 사이의 바퀴는 앞 결과를 쓴다. 지휘 설정이 없으면 부르지 않는다(지금 시험은 지휘 설정이 없어 진짜 명령을 부르지 않는다)
- 가린 샘플(출력은 배열이다): `[{"pid": 1, "port": 50001, "url": "http://localhost:50001", "mode": "annotate", "project": "shop", "startedAt": "2026-12-26T01:02:03.000Z", "label": "annotate-DESIGN-DOC.md", "target": "/work/shop-a/docs/plans/x/DESIGN-DOC.md, /work/shop-a/README.md"}]`. `target`이 없는 항목도 있다
- `target`을 `, `로 나눠 파일 이름이 `DESIGN-DOC.md`인 경로만 본다. 실제 경로로 푼 뒤, 그 폴더의 레포가 지휘 설정의 레포이거나 지휘 자리 안이면 센다. 같은 경로는 한 번만 센다
- 스레드는 보관되지 않은 보이는 스레드 가운데 `paths`에 그 경로가 있는 것 → 그 파일이 든 폴더에서 도는 트랙의 스레드(`thread_of`) → 없음 차례로 찾는다. `my_turn`에 `kind: "doc"` · `since`(화면을 연 때) · `project` · `thread` · `track`으로 싣는다. 주소와 파일 경로는 싣지 않는다. 세지 않는 화면의 것은 아무것도 싣지 않는다
- `_turn_wait`가 설계서의 `since`도 센다. 이름을 알 스레드와 트랙이 없으면 레포 이름(지휘 자리면 「지휘」)이다. 묶음에 설계서가 둘이어도 「설계서」 한 번이다
- 명령이 없음 · 실패 · 시간 초과 · 배열이 아님 · 항목 꼴이 다름이면 모형의 `docs_ok`가 거짓이다. 성공이면 참이고, 그 칸이 없는 옛 모형은 모름으로 본다. 모름이면 `_turn_count`가 수 뒤에 「?」를 붙이고 할 일 탭의 「내 차례」 아래에 「열린 설계서 모름」이 있다. 실패한 바퀴는 앞 결과를 쓰지 않는다
- 탭 줄 오른쪽 글(`bar_text`)도 `_turn_count`를 쓴다. 그 밖의 꼴은 그대로다
- 이 기능 때문에 는 줄 수를 커밋 본문에 적는다
- `tdd: false` 사유: 화면 모양은 시험하지 않는다(ADR-072 · CLAUDE.md 「검증」). 그린 화면으로 판정한다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 가짜 `plannotator`(정한 글을 내는 실행 파일)와 임시 폴더 · 임시 지휘 설정 · 가짜 herdr로 한 바퀴를 돌려 AC-11 ~ AC-13의 Then이 맞다. 검증 세션이 돌린다
- `board.json`에 화면 주소, 세지 않는 화면의 경로 · 이름이 없다
- 위 상태판 첫 줄 · 할 일 탭 이름 · 탭 줄 오른쪽 글의 「내 차례」 수가 같다
- `python3 -m unittest discover -s dotfiles/tests -p 'test_seat.py'` 종료 0이고, 도는 동안 진짜 `plannotator`가 불리지 않는다

## 검증 절차

1. 검증 세션이 위 명령을 실행하고 화면을 그린다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. 문법 검사와, 넘기는 글이 알려 준 그림 도구는 돌려도 된다.
2. ARCHITECTURE의 경계 규칙과 `.claude/rules/`에 대 본다.
3. 결과는 검증 세션이 `phases/board-merge/index.json`에 적는다: 성공 `completed` + `summary` · 상한을 넘으면 `error` + `error_message` · 막히면 `blocked` + `blocked_reason`.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 세션) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 켜진 상태판 · 실제 상태 폴더 · `dotfiles/sync.sh`를 건드리지 않는다. `seat.py board`와 `seat.py view`를 실제 홈에서 띄우지 않는다.
- 밖을 바꾸는 곳(입력 줄에 글 넣기 · 폴더 신뢰 설정 · 메모리 노트 지우기)과 그 앞의 판정을 고치지 않는다. 고쳐야만 되면 멈추고 알린다.
- 사람 이름 · 홈 절대 경로 · 실제 순서 파일이나 장부의 글을 레포에 쓰지 않는다.
- 이 step만의 멈춤 조건: 설계서를 세느라 는 줄은 따로 센다(PRD 비기능 수치 · AC-15). 이 step에서 는 줄을 뺀 수가 6,950줄 이상이면 멈추고 검증 세션에 알린다
