# Step 2: add-shell-parse

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md (통째로. 훅을 고치기 전에 읽는다)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2 · AC-3 · AC-18 · 「결정」
- docs/plans/plugin-hook-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-3 · R-5 · 「상세 설계」의 「해석 모듈」 · 「코드 지도」의 이 step의 파일
- docs/plans/plugin-hook-slim-2026-12-26/ADR.md: 훅의 구조
- plugins/claude-harness/hooks/lib/shell_parse.py (새로)
- plugins/claude-harness/hooks/lib/identifier_check.py: `mask_quotes` · `_heredoc_delim` · `segments` · `words_of` · `strip_prefix` (가져다 쓴다. 고치지 않는다)
- plugins/claude-harness/hooks/lib/worktree_session.py: `_unclosed_heredoc` (본보기로만 본다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-18 — 실행되는 글과 글 속 글자를 가르는 일을 한 자리에 둔다. 판정이 바뀌는 것은 다음 step이다

## 작업

- 새 파일 `shell_parse.py`에 함수 둘과 자료 꼴 하나를 둔다
  - `Piece`: `text`(조각의 원문)와 `next`(같은 파이프에서 이 조각 뒤에 오는 조각들의 원문 목록)를 가진다. 파이프가 없으면 `next`는 빈 목록이다
  - `runnable(cmd) -> list[Piece] | None`: 셸이 실제로 실행하는 조각의 목록. 나누지 못하면 `None`
  - `head_words(text) -> list[str]`: 조각의 원문에서 앞에 붙는 낱말을 뗀 낱말 목록. 첫 낱말이 명령 자리의 프로그램이다. 첫 낱말에서 경로와 맨 앞의 역슬래시는 뗀다
- `runnable`의 규칙
  - 줄 이음(역슬래시와 줄바꿈)을 먼저 붙인다
  - 주석(`#`) 안의 `<<`는 여러 줄 본문의 시작이 아니다. 끝 표시는 따옴표가 섞인 꼴(`EOF'X'`)도 셸처럼 읽는다. 지금 장면 `bdb-keep-*`가 본다
  - 여러 줄 본문은 글로만 받는 명령이 받을 때만 비운다. 글로만 받는 명령은 `cat` · `tee` · 파이썬(`python` · `python3` · `python3.12` 꼴)이다. 목록은 상수로 둔다. 파이프로 이어지면 뒤의 명령까지 모두 이 목록에 있어야 비운다
  - 그 밖의 명령이 받는 본문은 셸이 돌리는 글로 보고 `runnable`로 나눠 더한다. 셸(`bash` · `fish` · `sudo -s` 등)도 모르는 명령도 같다. 본문을 나누지 못하면 전체가 `None`이다
  - 비운 본문이라도 끝 표시에 따옴표가 없으면, 안의 명령 치환 `$( )`과 백틱은 나눠 더한다
  - 따옴표 밖과 큰따옴표 안의 명령 치환, `<( )` · `>( )` 안도 나눠 더한다. 작은따옴표 안은 더하지 않는다
  - 셸에 글자로 넘긴 명령(`bash -c '…'` · `eval '…'` · `ssh 호스트 '…'`)의 인자도 나눠 더한다
  - 끝 표시가 없는 여러 줄 본문, 짝이 안 맞는 따옴표 · 괄호면 `None`이다
  - 겹이 스무 번을 넘으면 `None`이다. 끝없이 돌지 않게 한다
- `head_words`는 `VAR=값` · `sudo` · `time` · `xargs` · `env` · `nohup` · `command` · `exec` · `then` · `do` · `else` · `!` · `if` · `while` · `until`과 그 옵션을 뗀다. 변수 대입뿐인 조각이면 빈 목록이다. 옵션이 값을 받는지 모르면 옵션만 떼고, 남은 첫 낱말을 그대로 낸다. 부르는 쪽은 모르는 낱말이면 막으므로 덜 막지 않는다
- 파일을 읽거나 프로그램을 띄우지 않는다. 무엇이 위험한지는 이 파일에 적지 않는다
- 이 step에서는 아무 훅도 이 모듈을 부르지 않는다. 판정은 그대로다
- `tdd: false` 사유: 하네스 레포 ADR-072(플러그인에는 테스트를 두지 않는다). 장면은 검증 세션이 `scripts/hook-scenes.py`에 먼저 쓴다. 구현 세션은 그 파일을 고치지 않는다
- 막는 훅이 놓치는 길을 찾으면 레포 글과 커밋에 쓰지 않는다. 개수만 쓰고, 내용은 검증 세션에 메시지로 보낸다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션이 고른 장면이 모두 통과한다. 고르지 않은 장면의 결과는 바뀌지 않는다

## 검증 절차

1. 검증 세션이 장면과 판정 스크립트를 돌린다. 구현 세션은 `syntax-check.sh`만 돌린다
2. ARCHITECTURE.md의 의존 방향과 불변 규칙을 대 본다
3. 결과는 검증 세션이 `phases/hook-slim-danger/index.json`에 적는다

## 금지사항

- hook 우회 · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 파일과 `docs/hook-authoring.md`를 고치지 않는다. 고쳐야 하면 멈추고 알린다.
