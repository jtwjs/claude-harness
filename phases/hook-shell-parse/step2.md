# Step 2: broken-module

`tdd: false`. 이 레포에는 새 테스트를 쓰지 않는다(ADR-072). 확인은 훅 장면과 지난 명령 견주기로 한다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-15, AC-16
- docs/plans/plugin-hook-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」 · 「코드 지도」의 이 step 파일 · 「상세 설계」의 「해석 모듈」
- docs/hook-authoring.md: 훅을 고치기 전에 읽는다. 이 파일은 고치지 않는다
- plugins/claude-harness/hooks/identifier-check.sh · plugins/claude-harness/hooks/lib/identifier_check.py의 `names_push` · `raw_exits` · `main_contract_unreadable` · `main` · `run_pre_push`
- docs/plans/plugin-hook-slim-2026-12-26/DESIGN-DOC.md 「10. 상세 설계」의 방향표(ARCHITECTURE가 이 표를 그대로 쓴다고 적었다)

## 의도

- 채우는 수용 조건: AC-15, AC-16 — 모듈 하나에 여러 훅이 기대므로, 그 파일이 깨져도 훅마다 정한 방향대로 끝나야 한다

## 작업

- `identifier_check.py`는 `shell_parse`를 못 불러와도(문법 오류 포함) 스스로는 불러와져야 한다. 못 불러온 것을 기억해 두고, 명령을 보는 두 길(`main`의 명령 쪽 · `--contract-unreadable`)에서 쓴다
- 못 불러왔으면 글자만 보고 가른다: `sends_out(cmd) -> bool`. 셋 가운데 하나면 내보내는 명령이다
  - `names_push(cmd)`
  - `raw_exits(cmd)`의 어느 하나
  - 원문 낱말에 `git`과 `commit`이 둘 다 있다
- 내보내는 명령이면 종료 2, 아니면 종료 0이다. 글자만 보므로 `commit`을 찾는 검색도 막힌다. 모듈이 깨진 동안만이라 받아들인다
- 알림: `🚫 [identifier-check] 차단됨:`으로 시작하고, 셸 해석 파일을 못 불러와 내보낼 글을 검사하지 못했다는 것 · 플러그인을 다시 깔라는 것 · 내보내지 않는 명령은 그대로 된다는 것을 적는다. 훅 기록의 결과는 `error`다
- 모듈이 멀쩡하면 두 길의 판정은 지금과 한 글자도 다르지 않다. 판정 중 오류면 막는 것(종료 2)도 그대로다
- push 직전 검사(`--pre-push`)는 옮긴 함수를 쓰지 않는다. 모듈이 깨져도 지금처럼 끝까지 검사해야 한다
- 나머지 훅 8개는 방향표대로 끝나는지 읽어 확인한다. 어긋난 것이 있을 때만 고친다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포의 `verify.test`다. `verify`에 다른 칸은 없다)
- 새 장면: 모듈에 문법 오류가 있는 훅 사본에서 커밋 · push · PR 만들기는 종료 2, `ls`는 종료 0, push 직전 검사는 판정이 그대로다(검증 세션)
- 새 장면: 모듈이 판정 중에 오류를 내는 훅 사본에서 훅 9개가 방향표대로 끝난다(검증 세션)

## 검증 절차

1. 검증 세션이 위 확인을 돌린다. 구현 세션은 장면 검사 · 판정 스크립트 · 지난 명령 견주기를 돌리지 않는다. 문법 검사는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/hook-shell-parse/index.json`에 적는다(성공 `completed` + `summary` · 상한을 넘으면 `error` · 판단 불가면 `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션이 넘기기 전에 고쳐 커밋한다. 구현 세션은 고치지 않는다
- 쌓기만 하는 기록(`docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 이름을 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 설치된 플러그인 폴더의 훅을 고치거나 끄지 않는다. 정규식과 막는 범위는 이 step이 적은 것 말고 바꾸지 않는다. 놓치는 꼴을 찾으면 고치지 말고 검증 세션에 보낸다
