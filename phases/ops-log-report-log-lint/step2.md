# Step 2: service-log-rules

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/ops-log-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-6
- docs/plans/ops-log-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-7 · R-8 · 「코드 지도」의 `templates/stacks/be/rules/service.md` · 「ADR 문턱을 못 넘은 기술 결정」의 「로그 문장 규칙을 지키게 하는 법」
- plugins/claude-harness/templates/stacks/be/rules/service.md (통째로)
- plugins/claude-harness/templates/.claude/rules/rule-writing.md (규칙 한 줄의 꼴)

## 의도

- 채우는 수용 조건: AC-6 — 로그 규칙 둘과 `paths:`
- tdd: false — 이 레포에는 테스트가 없고 새 테스트를 쓰지 않는다(하네스 레포 ADR-072)

## 작업

`plugins/claude-harness/templates/stacks/be/rules/service.md` 한 파일만 고친다.

1. `paths:` 목록 끝에 넷을 더한다: `"**/client/**"`, `"**/*Client.kt"`, `"**/*Gateway.kt"`, `"**/*.client.ts"`. 있는 값은 그대로 둔다. `checked:` 날짜는 `2026-12-24`로 바꾼다
2. 「로그」 절 끝에 규칙 둘을 더한다. 새 글자:
   - - **[log-remote-failure]** 바깥 서비스 호출이 실패하면 상태 코드 · 처음 원인(`cause`) · 시간 초과였는지를 로그에 남긴다. 비밀번호 · 토큰 · 응답 내용 전체는 남기지 않는다. 겉 문장만 남으면 어디서 막혔는지 못 가린다
   - - **[log-fixed-message]** 로그 문장은 늘 같게 쓰고 바뀌는 값은 필드로 따로 붙인다. 문장에 값을 끼우면 같은 일을 세거나 묶을 수 없다
3. 스택 이름 · 프레임워크 API를 쓰지 않는다(공통 층 규칙이다). `(장치: …)`는 달지 않는다. 막는 장치가 없다
4. 고친 뒤 `grep -rn 'log-levels\|log-request-id' plugins/ scripts/ evals/`로 규칙 목록을 옮겨 적은 글을 찾는다. 있으면 같은 꼴로 두 id를 더한다. 없으면 「없음: 찾은 글자」를 끝 메시지에 적는다. `service.md` 밖의 파일을 고쳐야 하면 고치기 전에 파일 이름을 끝 메시지가 아니라 먼저 검증 세션에 보낸다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -c 'log-remote-failure\|log-fixed-message' plugins/claude-harness/templates/stacks/be/rules/service.md` 가 2
- `head -3 plugins/claude-harness/templates/stacks/be/rules/service.md` 의 `paths:` 줄에 `**/client/**` · `**/*Client.kt` · `**/*Gateway.kt` · `**/*.client.ts` 가 모두 있다
- `wc -c < plugins/claude-harness/templates/stacks/be/rules/service.md` 가 4096 이하
- `git diff --numstat <넘긴 sha>..HEAD` 의 이 파일 지운 줄(둘째 열)이 2 이하다(`paths:` 줄과 `checked:` 줄)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/ops-log-2026-12-24/ARCHITECTURE.md`의 경계 규칙.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ops-log-report-log-lint/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 사례가 누구 것인지를 쓰지 않는다(R-8).
- 이 레포에는 새 테스트를 쓰지 않는다(레포 `CLAUDE.md` 「검증」).
- 옛 코드의 로그 줄을 고치지 않는다. 틀(`kits/`)의 코드도 이 step에서 고치지 않는다.
