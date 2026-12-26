# Step 4: full-cat

`tdd: false`. 이 레포에는 새 테스트를 쓰지 않는다(ADR-072). 확인은 훅 장면과 지난 명령 견주기로 한다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10, AC-11
- docs/plans/plugin-hook-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」 · 「코드 지도」의 이 step 파일 · 「상세 설계」의 「해석 모듈」
- docs/hook-authoring.md: 훅을 고치기 전에 읽는다. 이 파일은 고치지 않는다
- plugins/claude-harness/hooks/whole-read.sh · plugins/claude-harness/hooks/lib/whole_read.py
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md 「상황별 동작」의 `cat` 줄과 출력 한도 줄

## 의도

- 채우는 수용 조건: AC-10, AC-11 — 다 보이는 글을 막아 한 번 더 읽게 하는 일을 없앤다

## 작업

- `whole_read.py`의 셸 판정이 통째로 읽을 글을 찾아 막으려 할 때, 명령 전체가 「다 보이는 `cat`」이면 지나간다. 하나라도 어긋나면 지금 판정 그대로다
- 「다 보이는 `cat`」은 아래가 모두 맞는 것이다
  - 조각의 첫 낱말이 모두 `cat` · `cd` · `echo`이고, 조각 사이는 `;` · `&&` · 줄바꿈뿐이다
  - 따옴표 안을 가린 글에 `<` `>` `|` `(` `)` `{` `}`와 홑 `&`가 없고, 원문에 `$` · 백틱이 없다. `cat`의 인자에 옵션과 별표 무늬가 없다
  - `cat`의 인자가 모두 있는 파일이고 `cd`의 대상이 모두 있는 폴더다. 실패한 명령은 출력이 더 짧게 잘린다. 상대 경로는 `cd`를 따라간 폴더로 푼다
  - `cat`이 읽는 파일 전부의 바이트 수와 `echo`가 내는 바이트 수의 합이 한도 이하다. 글자가 아니라 바이트로 센다. 공식 문서는 글자라고 적었는데 지난 출력을 재니 바이트로 잘렸다
- 한도 `output_limit(project) -> int | None`: 차례대로 보고 처음 나온 값을 쓴다
  1. 설정 파일의 `bashOutputMaxChars`: 관리(`/Library/Application Support/ClaudeCode/managed-settings.json`) → 프로젝트의 `.claude/settings.local.json` → 프로젝트의 `.claude/settings.json` → 사용자의 `settings.json`(`CLAUDE_CONFIG_DIR`가 있으면 그 폴더, 없으면 `~/.claude`)
  2. 환경 변수 `BASH_MAX_OUTPUT_LENGTH`
  3. 아무 데도 없으면 30,000
  - 프로젝트는 `CLAUDE_PROJECT_DIR`이고, 없으면 지금 폴더의 git 최상위다
  - 보다가 만난 설정 파일이 깨졌거나, 값이 정수가 아니거나, 4,000~128,000을 벗어나면 None이고 막는다
- 막을 때 알림의 「여전히 되는 것」에 하나를 더한다: `cat만으로 다 보이게 읽기(cd · echo는 같이 있어도 된다. 크기의 합이 출력 한도(바이트) 안일 때)`. 「cat 으로 읽어도 뒤가 빠진다」는 글은 「한도를 넘으면 cat 으로 읽어도 뒤가 빠진다」로 고친다
- `whole-read.sh` 맨 위 설명에도 같은 예외를 한 줄 적는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포의 `verify.test`다. `verify`에 다른 칸은 없다)
- 새 장면(검증 세션): 한도 안의 `cat` · `cd`와 `echo`가 같이 있는 `cat`은 종료 0. 아래는 모두 종료 2다: 한도 넘음 · 파이프로 자름 · 다른 명령이 같이 있음 · `grep` · `sed` · `head` · 없는 파일이 섞임 · 설정의 한도가 글보다 작음 · 한도 값이 범위 밖 · 설정 파일이 깨짐
- 장면은 임시 HOME과 임시 레포에서 돌아, 이 컴퓨터의 진짜 설정을 읽지 않는다

## 검증 절차

1. 검증 세션이 위 확인을 돌린다. 구현 세션은 장면 검사 · 판정 스크립트 · 지난 명령 견주기를 돌리지 않는다. 문법 검사는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 대조한다
3. 결과는 검증 세션이 `phases/hook-shell-parse/index.json`에 적는다(성공 `completed` + `summary` · 상한을 넘으면 `error` · 판단 불가면 `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션이 넘기기 전에 고쳐 커밋한다. 구현 세션은 고치지 않는다
- 쌓기만 하는 기록(`docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 이름을 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 설치된 플러그인 폴더의 훅을 고치거나 끄지 않는다. 정규식과 막는 범위는 이 step이 적은 것 말고 바꾸지 않는다. 놓치는 꼴을 찾으면 고치지 말고 검증 세션에 보낸다
- 진짜 설정 파일을 열어 보지 않는다. 꼴은 `{"bashOutputMaxChars": 8000}`이다
