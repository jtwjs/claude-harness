# Step 3: kotlin-log-field

`tdd: false` — 사유: 이 레포에는 테스트가 없다(ADR-072). 고칠 시험 파일도 없다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/ops-log-2026-12-24/PRD.md: 「무엇을」 (제목을 grep으로 찾아 그 칸만 연다)
- plugins/claude-harness/templates/stacks/be/kotlin-spring/rules/kotlin.md (고칠 파일. 통째로 읽는다)
- plugins/claude-harness/templates/stacks/be/rules/service.md: 「로그」 절의 `log-fixed-message` 줄

## 의도

- 채우는 수용 조건: 없음. 지휘가 계획에 더하라고 승인한 줄이다(2026-12-24). 지난 PR의 규칙 `log-fixed-message`는 로거의 자리표시(`{}`)를 문장에 값을 끼우는 것으로 본다. 그러면 값을 필드로 붙이는 글자가 코틀린 스택 규칙에 있어야 한다

## 작업

고칠 파일은 `plugins/claude-harness/templates/stacks/be/kotlin-spring/rules/kotlin.md` 하나다. 줄 하나와 머리의 날짜만 바꾼다. 새 규칙 id는 만들지 않는다.

- 판정 대상의 뜻: 「바뀌는 값」은 호출마다 달라지는 값(상태 코드 · id · 걸린 시간 같은 것)이다. 「필드로 붙인다」는 그 값이 로그 한 줄의 `message` 칸 밖에 따로 된 칸으로 나오는 것이다. 지켰나는 로그 호출의 문장 인자에 `{}`나 문자열 끼우기(`$값`)가 없는지로 본다

1. `kotlin-logger` 줄을 바꾼다.

   - 지금: ``- **[kotlin-logger]** `println`을 쓰지 않고 로거로 남긴다(`log-no-stdout`). 로거는 클래스마다 하나, `LoggerFactory.getLogger(javaClass)`나 kotlin-logging으로 만든다. 요청 ID는 MDC로 붙인다``
   - 새 글자: ``- **[kotlin-logger]** `println`을 쓰지 않고 로거로 남긴다(`log-no-stdout`). 로거는 클래스마다 하나, `LoggerFactory.getLogger(javaClass)`나 kotlin-logging으로 만든다. 요청 ID는 MDC로 붙인다. 바뀌는 값은 문장에 끼우지 않고 필드로 붙인다(`log-fixed-message`). SLF4J 로거면 `log.atInfo().setMessage("stock sync failed").addKeyValue("status", status).log()`다``

2. 머리의 `checked: 2026-12-20`을 `checked: 2026-12-24`로 바꾼다.

근거(검증 세션이 지난 PR에서 돌려 본 것): 코틀린 틀의 운영 로그 형식(`logging.structured.format.console=logstash`)에서 `log.info("stock sync failed status={}", 503)`은 `"message":"stock sync failed status=503"`으로, 위 `addKeyValue` 꼴은 `"message":"stock sync failed"`와 `"status":503`으로 나왔다. kotlin-logging의 꼴은 돌려 보지 않아서 글에 넣지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`는 비어 있다: 이 레포에는 테스트가 없다)
- `grep -cF 'addKeyValue("status", status)' plugins/claude-harness/templates/stacks/be/kotlin-spring/rules/kotlin.md`가 1이다
- `grep -c '^- \*\*\[' plugins/claude-harness/templates/stacks/be/kotlin-spring/rules/kotlin.md`가 고치기 전과 같다(12)
- `git diff --numstat`의 이 파일 줄이 `2	2`다

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다.
2. 다른 규칙 줄이 그대로인지 diff로 본다.
3. 결과는 검증 세션이 `phases/ops-owner-questions/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- NestJS 스택 규칙(`templates/stacks/be/nestjs/`)은 고치지 않는다(이번 범위 밖).
- 코틀린 틀(`kits/`)의 코드는 고치지 않는다.
