# Step 7: deny-row-hook-key

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

승인 뒤 더한 step이다(주체: 지휘, 2026-12-29). 관측 도구가 목록을 훅 단위로 묶는데, 규칙 값이 막는 패턴의 id뿐인 거절 줄에는 어느 훅이 막았는지가 없다.

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md (훅을 고치기 전에 통째로 읽는다)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「수용 조건」의 AC-50 · 「상황별 동작」의 「호출을 막은 훅의 이름이 정한 글자 꼴 밖이다」 행
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-9 · 「상세 설계」의 「거절 줄에는 막은 훅의 이름 키」 줄
- docs/plans/plugin-observe-2026-12-29/ADR.md: D5 「빠진 칸과 줄을 싣는 자리」
- plugins/claude-harness/hooks/lib/rule_log.py (`deny()` · 파일 위 글자 꼴 상수 · 머리 주석의 「거절 줄의 칸」)
- plugins/claude-harness/hooks/lib/hook-log.sh (`hook_log()`가 훅 칸에 쓰는 값 · `hook_log_deny()`가 넘기는 인자)
- scripts/hook-scenes.py: step 2에서 더한 `dny-` 장면과 `dny()` 도우미

## 의도

- 채우는 수용 조건: AC-50(규칙 값이 막는 패턴의 id뿐인 거절에서도, 거절 줄의 `hook`이 훅 기록의 훅 칸과 같은 글자다)
- 도구는 거절 줄의 `hook`과 훅 기록의 훅 칸을 글자로 잇는다. 그래서 값을 고쳐 쓰지 않는다

## 작업

- `plugins/claude-harness/hooks/lib/rule_log.py`
  - 거절 줄에 `hook` 키를 더한다. 값은 `deny()`가 받은 훅 이름 그대로다. `hook_log_deny()`가 훅 기록의 훅 칸에 쓰는 것과 같은 변수(`HOOK_NAME`)를 넘긴다
  - 이름이 정한 글자 꼴(영문 소문자 · 숫자 · `-`, 1 ~ 80자) 밖이면 키를 뺀다. 자르거나 바꿔 쓰지 않는다. 고쳐 쓴 값은 훅 기록과 글자가 달라 도구가 잇지 못한다. 꼴은 파일 위 상수 하나로 둔다. 규칙 id의 상수(`RULE_ID`)와 글자는 같지만 뜻이 달라 따로 둔다
  - 모든 거절 줄에 더한다. 규칙 값이 `훅/상세`이거나 훅 이름뿐인 줄에도 더한다
  - 이미 있는 키의 이름과 뜻을 바꾸지 않는다(R-1). `rule`을 만드는 법도 그대로다. `source`의 값 `hook`과 새 키 `hook`은 다른 것이다
  - git을 더 부르지 않는다(R-9). 프로세스를 늘리지 않는다
  - 머리 주석의 「거절 줄의 칸」에 `hook`을 더한다. 키가 없는 두 경우를 적는다: 이 칸이 생기기 전의 줄 · 이름이 꼴 밖인 줄
- `plugins/claude-harness/hooks/lib/hook-log.sh`는 고치지 않는다. 고쳐야 한다고 보면 구현하지 않고 까닭을 알린다
- 하네스 레포 `scripts/hook-scenes.py`에 장면을 더한다
  - AC-50: 하네스 훅이 막는 패턴으로 호출 하나를 막는다(규칙 값이 패턴의 id뿐이다). 거절 줄에 `hook`이 있고, 그 값이 같은 실행이 훅 기록에 남긴 줄의 훅 칸과 같은 글자다. 훅 기록의 줄을 읽어 견준다. 이름을 장면에 글자로만 적어 견주지 않는다
  - 규칙 값이 `훅/상세`인 거절 줄에도 `hook`이 있다
  - 이름이 꼴 밖(대문자 · 공백 · 81자)이면 `hook` 키가 없고 줄은 남는다. 꼴 밖의 이름이 줄의 어느 값에도 새로 들어가지 않는다(전부터 `rule`에 들어가던 것은 그대로 둔다. 바꾸지 않는다)
  - step 2의 장면이 단언하는 전부터 있던 키는 그대로다
- 구현 세션은 `bash scripts/syntax-check.sh`와 `python3 scripts/hook-scenes.py`를 돌려도 된다. 장면 모음은 시간 제한 10분으로 부른다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 — 검증 세션이 판정한다
- `python3 scripts/hook-scenes.py` 종료 0이고, 위 장면이 출력에 통과로 나온다
- `hook`을 더하는 줄을 지운 사본과, 꼴 검사를 지운 사본은 위 장면이 실패한다(검증 세션이 `python3 scripts/undo-check.py`나 손으로 본다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 장면의 단언이 AC-50의 Then 문장(훅 기록의 훅 칸과 같은 글자)을 그대로 보는지 읽는다. `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 경계 규칙(R-1 · R-9)과 대조한다.
3. 결과는 검증 세션이 `phases/observe-judge/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다.
- 거절 줄에 훅 파일의 경로 · 명령 글 · 까닭 글을 더하지 않는다. `hook`은 훅의 이름뿐이다.
- 훅 기록의 한 줄 꼴(칸 일곱)은 이 step에서 바꾸지 않는다.
