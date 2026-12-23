# Step 4: deny-reset-hard-review-fixes

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md
- docs/plans/p6-structure-rules-2026-12-23/ARCHITECTURE.md: 「상세 설계」의 「막는 패턴」 줄
- plugins/claude-harness/hooks/deny-patterns.yaml: 머리의 `ignore_quoted` 설명과 `reset-hard` 항목
- plugins/claude-harness/hooks/block-dangerous-bash.sh: `ignore_quoted`가 따옴표 안을 비우는 자리(읽기만 한다)
- scripts/hook-scenes.py: `rsh-`로 시작하는 장면(읽기만 한다)

## 의도

- step 1의 글이 승인된 설계와 달랐다. 설계는 따옴표 안 글자를 비우고 본다(이미 있는 `ignore_quoted`). 커밋 메시지에 그 글자를 적는 명령은 지나가야 한다. step 1은 `ignore_quoted`를 쓰지 말라고 했다. 검증 세션의 잘못이다. 설계대로 되돌린다
- 코드 리뷰 1회차 db56442-1: 전역 옵션의 값이 따옴표 없는 명령 치환이고 그 안에 공백이 있으면 강제 리셋이 지나간다
- 코드 리뷰 1회차 🟢: git은 긴 옵션의 앞 글자만 쳐도 받는다. `--hard`를 줄여 쓴 꼴이 지나간다
- 채우는 수용 조건: AC-28
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면은 검증 세션이 고쳤고 지금은 넷이 어긋난다(`rsh-subst-dir` · `rsh-short-flag` · `rsh-pass-in-message` · `rsh-pass-in-quotes`)

## 작업

판정 낱말

- 따옴표 안 글자: 작은따옴표나 큰따옴표로 싼 글. 비우고 견준다. 그래서 따옴표 안에만 강제 리셋 글자가 있는 명령은 지나간다
- 줄여 쓴 꼴: `--ha` · `--har`. 뒤 조건(끝이거나 영문 · 숫자 · `_` · `-`가 아닌 글자)은 `--hard`와 같다

1. `reset-hard` 항목에 `ignore_quoted: true`를 더한다
2. 따옴표를 비운 뒤에도 `git -C "<공백 든 폴더>" reset --hard` 꼴이 막히는지 본다(장면 `rsh-quoted-dir`). 안 막히면 이 항목의 패턴에서만 고친다
3. 이 항목의 패턴에서 `-C` · `-c` 값 갈래가 따옴표 없는 명령 치환 `$(...)`(안에 공백이 있어도)을 값 하나로 받게 한다. 리뷰가 낸 조각은 `\$\([^()]*\)`다. 같은 앞부분을 쓰는 다른 세 항목은 고치지 않는다
4. `--hard` 자리가 줄여 쓴 꼴 `--ha` · `--har`도 받게 한다
5. 항목 위 주석을 고친다: 「따옴표 안 글자도 막는다」를 「따옴표 안 글자는 비우고 본다. 그래서 따옴표 안에만 있는 것은 지나간다」로. 놓치는 꼴의 글자를 새로 늘어놓지 않는다(공개 레포다). 지금 있는 구절은 둔다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `python3 scripts/hook-scenes.py` 가 「장면 170개 · 사본 짝 3개 · 어긋남 0」으로 끝난다
- `git diff --name-only HEAD~1` 이 `plugins/claude-harness/hooks/deny-patterns.yaml` 한 파일이다

## 검증 절차

1. 위 명령을 돌려 결과를 보고에 적는다
2. 커밋 하나로 담는다. push는 하지 않는다

## 금지사항

- 장면의 기대값과 `block-dangerous-bash.sh`를 고치지 않는다. 이유: 앞의 것은 검증 세션의 것이고, 뒤의 것은 이 PR에서 고치지 않기로 했다
- 다른 세 항목의 앞부분을 같이 고치지 않는다. 이유: 이 PR의 범위는 강제 리셋 항목이다. 같은 빈틈은 PR에 후속 후보로 적는다
