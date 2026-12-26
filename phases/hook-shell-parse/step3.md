# Step 3: skip-word-bodies

`tdd: false`. 이 레포에는 새 테스트를 쓰지 않는다(ADR-072). 확인은 훅 장면과 지난 명령 견주기로 한다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-19
- docs/plans/plugin-hook-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」 · 「코드 지도」의 이 step 파일 · 「상세 설계」의 「해석 모듈」
- docs/hook-authoring.md: 훅을 고치기 전에 읽는다. 이 파일은 고치지 않는다
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md 「결정」의 「검사를 끄는 글자를 찾는 범위」 줄
- plugins/claude-harness/hooks/lib/shell_parse.py의 `_Cmd.takes_text` · `rest_quiet` · `quiet` · `_Reader.settle` · `runnable`
- plugins/claude-harness/hooks/lib/identifier_check.py의 `readings` · `names_push` · `skip_word` · `main`

## 의도

- 채우는 수용 조건: AC-19 — 글을 파일에 적다가 막히는 일을 푼다. 범위는 사용자가 정했다

## 작업

- `shell_parse.py`에 `without_file_bodies(cmd) -> str | None`을 더한다. 원문에서 `cat` · `tee`가 끝까지 글로만 받는 여러 줄 본문만 비운 글이다. 나머지 글자(주석 · 따옴표 안 · 다른 본문)는 그대로 둔다. 못 나누면 None이다
  - 「끝까지 글로만」은 `quiet()`과 같은 뜻이되, 받는 명령을 `cat` · `tee`로만 센다. 파이프 뒤에 파이썬이나 셸이 있으면 비우지 않는다
  - 리뷰 스크립트 막기가 쓰는 `runnable`의 뜻(파이썬도 글로 받는 명령으로 센다)은 바꾸지 않는다. 전역 값을 잠깐 바꾸는 식으로 하지 않는다
  - 끝 표시에 따옴표가 없는 본문 안에 셸이 실행하는 명령 치환이 있으면 비우지 않는다
  - 본문을 비워도 앞뒤 줄이 붙지 않게 줄바꿈을 남긴다
  - `git commit -m "$(cat <<'EOF' … )"`처럼 치환의 결과를 다른 명령이 받으면 비우지 않는다. `quiet()`이 바깥 명령까지 보기 때문이다
- `main`의 명령 쪽에서 `skip_word`에 원문 대신 이 글을 넣는다. None이면 원문을 넣는다. push 글자를 찾는 `names_push`와 목록의 이름을 찾는 검사는 지금처럼 원문을 본다
- 직전 검사가 없는 세션은 지금처럼 뒤의 판정이 막는다. 이 길은 고치지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포의 `verify.test`다. `verify`에 다른 칸은 없다)
- 새 장면(검증 세션): 직전 검사가 있는 세션에서 본문 안에만 있으면 종료 0이고, 아래는 모두 종료 2다: push에 직접 · 셸이 받는 본문 · 파이썬이 받는 본문 · 파이프 뒤 셸 · 본문과 push에 둘 다 · 본문 안 명령 치환 · 못 나누는 명령 · 직전 검사가 없는 세션
- 새 장면(검증 세션): 커밋 글을 치환 안의 `cat`으로 넘기는 명령은 종료 2로 지금과 같다. 파일에 적는 본문에 목록의 이름이 있고 PR 글쓰기가 같이 있으면 이름 검사가 원문을 보고 막는다
- 지난 명령에서 새로 풀린 것이 모두 이 까닭이고, 새로 막힌 것이 0개다(검증 세션). 계획 때 센 값은 서로 다른 명령 217개 가운데 84개다

## 검증 절차

1. 검증 세션이 위 확인을 돌린다. 구현 세션은 장면 검사 · 판정 스크립트 · 지난 명령 견주기를 돌리지 않는다. 문법 검사는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/hook-shell-parse/index.json`에 적는다(성공 `completed` + `summary` · 상한을 넘으면 `error` · 판단 불가면 `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션이 넘기기 전에 고쳐 커밋한다. 구현 세션은 고치지 않는다
- 쌓기만 하는 기록(`docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 이름을 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 설치된 플러그인 폴더의 훅을 고치거나 끄지 않는다. 정규식과 막는 범위는 이 step이 적은 것 말고 바꾸지 않는다. 놓치는 꼴을 찾으면 고치지 말고 검증 세션에 보낸다
- 새는 꼴을 더 찾아도 조건을 더하지 않는다. 사용자가 고른 범위보다 넓게 지나가게 될 때만 `blocked`로 알린다
