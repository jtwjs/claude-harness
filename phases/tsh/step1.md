# Step 1: pick-changed-rows

## 읽어야 할 파일

- CLAUDE.md, docs/tsh-2026-12-18/{PRD,ARCHITECTURE,ADR}.md, docs/tsh-2026-12-18/DESIGN-DOC.md 「8. 상황별 동작」 · 「10. 상세 설계」
- `hooks/test_pick.py` — 고칠 파일. 지금 `added_lines()`(51-72줄)와 더한 줄 검사(147-167줄)를 바꾼다
- `hooks/test-map.tsv` 머리 설명(1-19줄) — 14-16줄의 「있던 줄을 고치면 전부」 규칙을 새 규칙으로 고친다
- `hooks/tests/test-pick.sh` — 이 step의 테스트(검증 세션이 커밋한다, 고치지 않는다)
- `docs/test-trim-2026-11-30/ADR.md` 「표에 줄만 더했을 때」 — 바뀌기 전 규칙

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 — 표의 있던 줄을 고친 단계도 그 줄의 묶음만 돌게 한다(ADR-070 결정 1 ~ 4)

## 작업

- `hooks/test_pick.py`
  - `added_lines(since, path, table)` → `changed_lines(since, path, table)`: `<since>`의 옛 표와 지금 표를 `difflib.SequenceMatcher(None, old, new, autojunk=False)`로 맞추고, `replace` · `insert` 구간의 새 표 쪽 줄 목록을 돌려준다. 옛 표를 못 읽거나 `\r`이 있으면 `None`(지금처럼 전부)
  - 바뀐 줄 검사: 주석 · 빈 줄은 건너뛴다. 다른 줄은 지금 더한 줄 검사(탭 · 묶음 없음, 아무 파일에도 안 맞음, 모르는 묶음, 빈 묶음 → `all`)를 그대로 쓴다
  - 바뀐 줄이 `@` 줄이면: 지금 표에 같은 `@` 이름 줄이 둘 이상이면 `all`. 묶음 토큰에 `{self}` · `{mentions}`가 있으면 `all`. 아니면 토큰을 펼쳐 고른다(오타 · 빈 묶음은 `all`)
  - 고른 묶음이 하나도 없으면 `all`(지금 그대로 — 「0개 돌고 통과」를 막는다)
  - 출력 꼴(`pick<TAB>이유` / `all<TAB>이유`)과 표 파일 자신이 낸 `all`을 빼는 자리는 그대로다
  - 모듈 docstring의 「표에 줄을 더하기만 했으면」 문장을 새 규칙으로 고친다
- `hooks/test-map.tsv` 머리 설명 14-16줄을 새 규칙으로 고친다(바뀐 줄 = 더함 · 고침 · 옮김의 묶음, 지운 줄은 안 고름, `@` 줄 고침은 그 묶음 · 같은 이름 둘이면 전부, 바뀐 줄 검사에 걸리면 전부, 주석만 바꿔 고른 묶음이 없으면 전부). 근거 표기는 `ADR-025 · ADR-030 · ADR-070`
- CRITICAL(레포 `.claude/rules/non-obvious-patterns.md` 인용): 「테스트 파일 변경은 `git diff --name-only` 기본값으로 세지 않는다. … `git -c core.quotePath=false diff --no-renames --name-only -z` 로 받아 `\0` 으로 나눈다.」 지금 `git()` 함수가 이미 이렇게 한다. 바꾸지 않는다

## Acceptance Criteria

- `verify."$step".test` 통과 — 검증 세션이 판정한다(`test_pick.py`가 바뀌어 표가 전부를 고른다)
- 엣지 5축:
  - 빈 값·경계: `줄을 지우기만 하면 전부 고른다`
  - 비정상 입력: `고친 줄에 오타가 있으면 전부 고른다`
  - 실패 경로: `같은 이름 @ 줄이 둘이면 전부 고른다`
  - 상태 전이: 해당 없음: 고르기는 한 번 부르고 끝나는 순수 계산이다
  - 동시성: 해당 없음: 파일을 쓰지 않는다
- 본 동작: `있던 줄을 고치면 고친 줄의 묶음만 고른다` · `@ 줄을 고치면 그 묶음을 고른다` · `줄을 더하기만 하면 더한 줄의 묶음만 고른다`(그대로) · `더한 줄에 오타가 있으면 전부 고른다`(그대로)

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돈다. 구현 세션은 테스트를 돌리지 않는다.
2. 아키텍처 대조 — 개발 쪽 파일만 바뀐다. 플러그인 파일은 안 바뀐다.
3. 결과는 검증 세션이 `phases/tsh/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
