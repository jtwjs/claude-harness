# Step 14: kotlin-log-field-level

`tdd: false` — 사유: 이 레포에는 테스트가 없다(ADR-072). 고칠 시험 파일도 없다. 새 맥락 글 리뷰 1회차의 지적 둘(🟡 하나 · 확인 필요 하나)을 고친다.

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/templates/stacks/be/kotlin-spring/rules/kotlin.md (고칠 파일)
- plugins/claude-harness/templates/stacks/be/rules/service.md 의 `log-levels` · `log-fixed-message` 줄 (맞대 본다. 고치지 않는다)

## 의도

- 지적 1(🟡): 실패를 남기는 예시가 INFO 레벨이라 `log-levels`(사용자에게 영향이 간 것 ERROR · 재시도로 넘긴 것 WARN · 흐름 INFO)와 다른 말을 한다. 예시를 베끼면 실패 로그가 INFO로 남는다
- 지적 2(확인 필요): 필드로 붙인 값이 로그에 찍히는 것을 본 곳은 구조화 형식을 켠 곳뿐이다. 그 전제가 줄에 없다

## 작업

고칠 파일은 `plugins/claude-harness/templates/stacks/be/kotlin-spring/rules/kotlin.md` 하나, `kotlin-logger` 줄의 끝 문장 하나다. 규칙 id와 줄의 나머지는 그대로 둔다.

- 지금: ``SLF4J 로거면 `log.atInfo().setMessage("stock sync failed").addKeyValue("status", status).log()`다``
- 새 글자: ``SLF4J 로거면 `log.atWarn().setMessage("stock sync failed").addKeyValue("status", status).log()`다. 필드는 구조화 로그 형식(`logging.structured.format.console`)을 켠 곳에서 따로 찍힌다``

레벨은 예시일 뿐이고 `log-levels`가 정한다. 줄에 레벨 설명을 더 쓰지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`는 비어 있다: 이 레포에는 테스트가 없다)
- `f=plugins/claude-harness/templates/stacks/be/kotlin-spring/rules/kotlin.md; grep -c 'atInfo' $f; grep -cF 'log.atWarn().setMessage("stock sync failed").addKeyValue("status", status).log()' $f; grep -cF 'logging.structured.format.console' $f; grep -c '^- \*\*\[' $f` 가 차례로 `0` `1` `1` `12`다
- `git diff --numstat`의 이 파일 줄이 `1	1`이다

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다.
2. 결과는 검증 세션이 `phases/ops-owner-questions/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 설치본의 글은 고치지 않는다.
- `service.md` · `kits/`는 고치지 않는다. 새 규칙 id를 만들지 않는다.
