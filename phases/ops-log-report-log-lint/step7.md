# Step 7: service-log-rules-wording

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/templates/stacks/be/rules/service.md 의 「로그」 절

## 의도

- 채우는 수용 조건: AC-6 — 규칙 감사가 새 로그 규칙 둘에서 뜻이 갈리는 곳 셋을 냈다. 같은 파일의 「값 덤프 DEBUG」와 부딪히는 것, 로거의 자리표시가 「문장에 값을 끼우는」 것인지, `cause`가 한 겹만 준다는 것이다
- tdd: false — 이 레포에는 테스트가 없고 새 테스트를 쓰지 않는다(하네스 레포 ADR-072)

## 작업

`plugins/claude-harness/templates/stacks/be/rules/service.md` 한 파일의 「로그」 절 두 줄만 고친다. 다른 줄과 머리(`paths:` · `checked:`)는 건드리지 않는다.

1. `log-remote-failure` 줄
   - 지금 글자: - **[log-remote-failure]** 바깥 서비스 호출이 실패하면 상태 코드 · 처음 원인(`cause`) · 시간 초과였는지를 로그에 남긴다. 비밀번호 · 토큰 · 응답 내용 전체는 남기지 않는다. 겉 문장만 남으면 어디서 막혔는지 못 가린다
   - 새 글자: - **[log-remote-failure]** 바깥 서비스 호출이 실패하면 상태 코드 · 처음 원인(`cause`를 끝까지 따라간 것) · 시간 초과였는지를 로그에 남긴다. 비밀번호 · 토큰 · 응답 내용 전체는 DEBUG로도 남기지 않는다. 겉 문장만 남으면 어디서 막혔는지 못 가린다
2. `log-fixed-message` 줄
   - 지금 글자: - **[log-fixed-message]** 로그 문장은 늘 같게 쓰고 바뀌는 값은 필드로 따로 붙인다. 문장에 값을 끼우면 같은 일을 세거나 묶을 수 없다
   - 새 글자: - **[log-fixed-message]** 로그 문장은 늘 같게 쓰고 바뀌는 값은 필드로 따로 붙인다. 로거의 자리표시(`{}`)로 넣는 것도 문장에 끼우는 것이다. 문장에 값을 끼우면 같은 일을 세거나 묶을 수 없다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -c 'DEBUG로도 남기지 않는다' plugins/claude-harness/templates/stacks/be/rules/service.md` 가 1
- `grep -c '끝까지 따라간 것' plugins/claude-harness/templates/stacks/be/rules/service.md` 가 1
- `grep -c '자리표시' plugins/claude-harness/templates/stacks/be/rules/service.md` 가 1
- `wc -c < plugins/claude-harness/templates/stacks/be/rules/service.md` 가 4096 이하
- `git diff --numstat <넘긴 sha>..HEAD` 에 이 파일 하나만 나오고 더한 줄 2 · 지운 줄 2다

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/ops-log-report-log-lint/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 스택 규칙(`kotlin.md` 등)과 장부는 이 step에서 고치지 않는다.
- 쌓기만 하는 기록(`docs/`의 지난 설계 · `phases/*/`)은 고치지 않는다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로를 쓰지 않는다.
