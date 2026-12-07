# Step 8: string-names

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/tutorial/references/page-map.md 「연관 페이지 찾기」 5번(고칠 파일)
- 이 동작을 단언하는 기존 자동 테스트: 없음

## 의도

- 채우는 수용 조건: AC-5(연관 페이지가 실제로 같은 데이터를 쓰는 페이지만 나온다)
- 왜: step 6 확인 중 검증 세션의 이름 단위 시제품이 마이 페이지를 11쪽과 연관으로 냈다. 원인(확인함): 훅 본문의 오류 메시지 문자열에 공급자 이름이 들어 있었고, 시제품이 그 글자를 이름으로 따라가 요금제 API가 10쪽으로 부풀었다. step 6 에이전트는 이 함정을 스스로 찾아 문자열 · 주석을 지우고 셌다(빈칸으로 보고함). 규칙 글에 없으면 다음 에이전트는 빠질 수 있다

## 작업

한 파일에 한 줄만 더한다: `plugins/claude-harness/skills/tutorial/references/page-map.md` 「연관 페이지 찾기」 5번 아래, `import * as X` 줄 다음에 들여쓴 줄 하나.

- 더할 뜻(평이한 문장, 한 문장에 사실 하나): 주석과 문자열 속 글자는 이름으로 치지 않는다. 예를 들어 오류 메시지에 든 컴포넌트 이름은 따라가지 않는다
- 다른 줄은 고치지 않는다

## Acceptance Criteria

- 타입 검사 · 빌드: 이 레포 `verify`에 없음
- `verify.$step.test` 통과(`bash hooks/test.sh --since {since}`) — 검증 세션이 판정한다
- page-map.md에서 `grep -c '문자열 속'` 가 1 · `grep -c '주석과 문자열'` 가 1
- 범위: `git diff --numstat <step 8 시작 sha>` 가 page-map.md 한 줄 더함(1 0)뿐
- tdd: false 이유: 규칙 글 한 줄이고 「필요한 테스트」에 드는 동작이 없다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/pgf/index.json`의 step 8에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 견본 대상 레포 이름 · 경로 · 그 안의 컴포넌트 이름을 쓰지 않는다(공개 레포).
