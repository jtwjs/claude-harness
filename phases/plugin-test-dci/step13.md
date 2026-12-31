# Step 13: rule-index-alias-path

## 읽어야 할 파일

- CLAUDE.md
- `docs/hook-authoring.md`는 읽지 않아도 된다(훅이 아니다)
- `plugins/claude-harness/scripts/rule_index.py`: `MADE_LATER`와 `cmd_check`
- `plugins/claude-harness/templates/.claude/rules/testing.md`: 별명 파일의 경로 둘을 적은 줄

## 의도

- step 12의 실제 설치에서 찾은 결함을 고친다. 규칙 글은 별명 파일의 자리를 둘 적고 레포는 그 가운데 하나만 만든다. Kotlin · Java 레포는 하나도 만들지 않는다. 그런데 `rule_index.py check`는 없는 쪽을 「깨짐」으로 알린다. 새 규칙 글을 까는 레포가 모두 틀린 알림을 받는다

## 작업

- `rule_index.py check`가 `src/shared/test/bdd.ts`와 `src/test/bdd.ts`가 없다는 것을 「깨짐」으로 알리지 않게 한다. 다른 경로의 「깨짐」 알림은 그대로 둔다
- 파일이 있을 때의 「다시 볼 것」 알림은 그대로 둔다
- 규칙 글은 고치지 않는다
- 테스트 파일: 없음
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## Acceptance Criteria

- 별명이 `src/test/bdd.ts`에 있는 레포 · `src/shared/test/bdd.ts`에 있는 레포 · 별명이 없는 레포에서 `rule_index.py check`에 `bdd.ts`의 「깨짐」이 0줄이다
- 규칙 글이 가리킨 다른 없는 경로는 전처럼 「깨짐」으로 나온다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 테스트를 돌리지 않는다. 타입 검사 · 린트는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 견준다
3. 결과는 검증 세션이 `phases/plugin-test-dci/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지휘 자리의 내용을 쓰지 않는다
- 의존성 판을 올리지 않는다
