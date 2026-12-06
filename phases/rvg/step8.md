# Step 8: resolved-wins

수정 step — 새 맥락 `code-reviewer` 2회차(리뷰한 커밋 cdcc7b8)의 🟡 [cdcc7b8-1]을 고친다. step 7에서 지적 줄을 느슨하게 읽게 바꾸면서, 리뷰어가 고친 앞 번호를 본문에서 대괄호로 다시 쓰면 그 번호가 다시 열린다. 그러면 정직하게 고친 리뷰도 성공에 닿지 못한다(실제 환경 실패).

## 읽어야 할 파일

- `plugins/claude-harness/hooks/lib/review_status.py` — `main()`의 `found = findings(body)` · `opened` 계산
- `plugins/claude-harness/agents/code-reviewer.md` — 절차 0 · 출력 형식의 결과 줄
- 테스트(검증 세션이 이미 커밋): 하네스 레포 `hooks/tests/review-status.sh`의 「resolved 에 적은 앞 번호를 본문에 다시 써도 지운다」

## 의도

- 채우는 수용 조건: AC-12 — 결과 줄이 앞 번호를 `resolved`에 적으면 본문 꼴과 상관없이 그 번호는 남지 않는다

## 작업

1. `review_status.py`: 이번 결과 줄의 `resolved`에 든 번호는 `found`에서 뺀다(resolved가 이긴다). 그 밖의 번호(새 번호 · 안 고친 앞 번호)는 지금처럼 센다. 리뷰한 커밋 접두로 거르지 않는다 — 리뷰어가 접두를 틀리면 새 지적이 빠져 성공으로 새기 때문이다
2. `code-reviewer.md` 결과 줄 설명에 한 줄: 앞 번호는 결과 줄 `resolved`에 적는다. 본문에서 앞 번호를 말할 때는 대괄호 없이 쓴다

## Acceptance Criteria

- `verify."$step".test` = `bash hooks/test.sh --since {since}` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음
  - 비정상 입력: 해당 없음
  - 실패 경로: 해당 없음
  - 상태 전이: `resolved 에 적은 앞 번호를 본문에 다시 써도 지운다`
  - 동시성: 해당 없음

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다. `py_compile`은 돌려도 된다.
2. 결과는 검증 세션이 `phases/rvg/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 끝 훅 파일을 셸 명령으로 실행하지 않는다. 커밋은 경로를 셸에 쓰지 않는 꼴(`git add -u` 등)로 한다.
