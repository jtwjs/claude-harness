# Step 5: seat-solo-long-name

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-7
- docs/plans/doctor-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-10 · 「상세 설계」의 「상태판 도구」
- docs/plans/doctor-2026-12-25/ADR.md: 「긴 칸 이름」
- .claude/rules/dotfiles-non-obvious-patterns.md
- dotfiles/herdr/seat/seat.py: `open_tracks` · `_ROLE_LABEL` · `_name_role` · `recent_lines` · `ROLES` · `NAME_RE` · `_ledger_start` · `_track_name` · `cmd_track` · `main`
- dotfiles/herdr/seat/HERDR-CHECK.md: 「2. 트랙 칸」

## 의도

- 채우는 수용 조건: AC-7 — 혼자 하는 세션과 뜻이 보이는 긴 트랙 이름을 그대로 열 수 있게 한다
- `tdd: false` — 이 레포에는 새 테스트를 쓰지 않는다(ADR-072).

## 작업

- `solo`를 받는다. `ROLES` · `_ROLE_LABEL`(「하나」) · `open_tracks`의 역할 거르기 · `_name_role`의 꼬리 식 · `main`의 거절 글에 더한다. 역할을 글자로 적은 자리가 더 있는지 파일 전체에서 찾는다.
- `solo`의 칸 자리는 `verify`와 같다. 트랙 탭이 없으면 새 탭의 첫 칸, 있으면 그 탭을 나눈 칸이다. `cmd_track`의 지금 갈래(`impl`이냐 아니냐)를 그대로 쓴다.
- 칸 이름을 짓는 함수를 하나로 둔다: `pane_name(track, tail) -> str`. `tail`은 `-verify` · `-impl` · `-impl2` · `-solo` 같은 꼬리다. 합쳐 32자를 넘으면 트랙 이름을 앞에서부터 `32 - len(tail)`자로 자르고, 끝에 남은 `-`와 `_`를 떼고 꼬리를 붙인다. 32자까지는 지금 이름과 글자까지 같다. 32는 `NAME_RE`와 같은 상수에서 나온다.
- `_track_name`이 이 함수를 쓴다. `cmd_track`이 같은 트랙의 검증 칸을 찾는 자리도 이 함수로 이름을 짓는다. 검증 칸이 없으면 지금처럼 탭의 첫 칸 옆이다.
- `claude_args`의 `-n` 값(세션 이름)은 건드리지 않는다. 탭 라벨은 줄이지 않은 트랙 이름이다. `_ledger_start`는 `name`에 칸 이름을, `track`에 줄이지 않은 트랙 이름을 적는다.
- 줄인 이름이 이미 있으면 신뢰 파일과 탭을 건드리기 전에 끝낸다. 지금의 「에이전트가 이미 있다」 자리다. 줄인 이름이면 그 글에 원래 이름을 같이 낸다.
- `recent_lines`가 칸 이름에서 트랙과 역할을 알아낼 때, 넘겨받은 장부의 시작 기록에서 같은 `name`의 줄을 먼저 찾는다. 이름은 다시 쓰이므로 그 일의 시각보다 늦지 않은 시작 기록 가운데 가장 늦은 것을 쓴다. 시작 기록이 없으면 32자보다 짧은 이름만 지금처럼 꼬리를 떼어 읽고, 32자인 이름은 그대로 보인다. 32자면 줄인 것일 수 있어 짐작하지 않는다.
- 역할 검사는 그대로 남긴다. 이름 검사는 줄이기 전 이름으로 글자 규칙을 보고(길이만 빼고 `NAME_RE`와 같다), 줄인 이름은 `NAME_RE`로 본다. 잘려 나간 뒷부분에 틀린 글자가 있어도 지금처럼 거절한다.
- `HERDR-CHECK.md` 「2. 트랙 칸」에 `--role solo`와 32자를 넘는 트랙 이름을 여는 법과 통과 기준을 더한다. 원래 트랙 이름이 상태판에 보이는 것이 통과다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- 검증 세션이 `pane_name`에 32자 · 33자 · 꼬리 넷 · 자른 자리가 `-`인 이름을 넣어 길이가 32 이하이고 꼬리가 남는 것을 본다
- 검증 세션이 따로 연 터미널 세션과 임시 상태 폴더에서 `solo` 칸과 긴 이름의 검증 · 구현 칸을 연다(step 7)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트와 `scripts/hook-scenes.py`를 돌리지 않는다. `bash scripts/syntax-check.sh`와, 고친 파일을 임시 폴더에서 한두 번 불러 보는 것은 해도 된다.
2. 검증 세션이 ARCHITECTURE.md 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/doctor-blocks/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 · `.claude/harness.json` 수정 금지. 버전 파일 셋은 검증 세션이 마지막에 올린다.
- 쌓기만 하는 기록(`docs/plans/` · ADR 본문 · `phases/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다.
- 가드를 비켜 가는 꼴을 찾으면 코드 주석 · 커밋 메시지에 쓰지 않는다. 검증 세션에 메시지로 보낸다.
- 실제로 도는 상태판 · 지휘 칸 · 다른 트랙 칸을 상대로 `seat.py`를 돌리지 않는다.
