# Step 3: trim-tests

`tdd: false` — 테스트를 지우는 일이라 먼저 쓸 테스트가 없다. 나눔 모드에서 테스트는 검증 세션 몫이라 이 step은 구현 세션에 넘기지 않고 검증 세션이 한다(설계서 「4. 고른 안과 버린 안」 trim-by-verifier).

## 읽어야 할 파일

- CLAUDE.md, docs/tsh-2026-12-18/DESIGN-DOC.md 「테스트 거르기 결과」(지울 목록 71개 · 애매해서 남긴 4개) · ARCHITECTURE.md 「ADR 문턱을 넘지 않은 결정」
- `docs/test-trim-2026-11-30/ADR.md` 「필요한 테스트」 · 「코드를 망가뜨려 본 결과」(망가뜨리는 방법의 선례)
- 지울 테스트가 든 파일: `hooks/test.sh`(본문 [2-g] · [3-b]) · `hooks/tests/`의 catalog-card · explain-learn-check · explain-learn-path · explain-weekly · explain-learn-shot · tutorial-page-api · session-open · review-status · plugin-entry · stack-packs · plugin-local-verify · local-verify · ledger-intent · ledger-audit-path · harness-gaps-append · conductor-learn-line · test_seat_setup.py · test_mis_eval.py

## 의도

- 채우는 수용 조건: AC-7 — 승인한 목록대로 지우고, 지운 수 · 남긴 수 · 기준 항목별 이유가 설계서와 맞는다

## 작업

1. 목록의 71개를 지운다. 지운 뒤 부르는 곳이 없는 준비 코드(그 테스트만 쓰던 변수 · 임시 파일 · 함수)도 치운다. 다른 테스트가 쓰는 준비 코드는 남긴다
2. 테스트를 합치지 않는다. 남는 테스트의 입력 · 판정 조건 · 이름 · 순서는 바꾸지 않는다
3. 큰 피해 동작((가) ~ (마))을 보던 지운 테스트마다, 임시 복사본에서 그 테스트가 잡던 꼴로 대상 코드를 한 곳 망가뜨린다. 남는 대표 테스트가 그 이유로 실패하는지 본다(종료 코드만이 아니라 테스트 이름 · 실패 이유). 못 잡으면 그 테스트를 지우지 않고 설계서 목록에서 「남김(망가뜨려 봄)」으로 옮긴다. 실제 `gh` · `claude` · 사용자 설정에 닿지 않게 임시 `HOME`에서 한다
4. 전체 테스트를 한 번 돌려 출력 이름을 모은다. 「지우기 전 이름 − 목록 = 지운 뒤 이름」인지 스크립트로 맞춘다(같은 이름 테스트는 문구까지)
5. 설계서 「테스트 거르기 결과」 숫자를 실제 결과로 맞춘다

## Acceptance Criteria

- `verify.test` 전체 통과(테스트 파일 · `hooks/test.sh`가 바뀌어 표가 전부를 고른다) — 검증 세션이 판정한다
- 4의 이름 대조가 차이 0
- 3에서 못 잡은 것이 있으면 그 테스트는 지우지 않았다

## 검증 절차

1. 검증 세션이 전체 테스트와 이름 대조를 돈다.
2. 새 맥락 리뷰(③ REVIEW)가 diff와 목록을 다시 맞춘다.
3. 결과는 `phases/tsh/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 금지.
- 목록 밖 테스트 · 보안 훅 테스트(본문 [2] · [2-b] · [2-c] · [2-e] · [7-c] · [7-d] · [10], identifier-check · worktree-guard · secret-scan · rm-recursive-force) · 지난 트랙 「후속」 목록 12개를 지우지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
