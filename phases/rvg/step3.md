# Step 3: guard-direct-post-block

## 읽어야 할 파일

- CLAUDE.md, docs/rvg-2026-12-06/{PRD,ARCHITECTURE,ADR}.md (ADR-044 결정 7)
- `plugins/claude-harness/hooks/block-dangerous-bash.sh` — 머지 부분(`# PR 머지 —` 주석부터 `fi`까지)과 그 위 다른 차단의 꼴(종료 2 + 표준 오류 「🚫 차단됨: …」 + `HOOK_RESULT=blocked HOOK_DETAIL=…`)
- 테스트(검증 세션이 이미 커밋): 하네스 레포 `hooks/test.sh` 머지 절 끝의 「리뷰 체크 직접 올리기」 케이스

## 의도

- 채우는 수용 조건: AC-9 — 메인 세션이 리뷰 체크를 손으로 올리는 길을 막는다

## 작업

- `block-dangerous-bash.sh` 머지 부분 바로 앞에 검사 하나를 넣는다
  - 명령 원문(`$cmd`, 따옴표를 지우기 전)에 `gh` 낱말 · `statuses` · `code-review`가 셋 다 있거나, `review_status.py`가 있으면 차단
  - 표준 오류 두 줄: `🚫 차단됨: 리뷰 체크는 리뷰가 끝날 때 훅이 올린다 — 직접 올리지 않는다 (ADR-044)` · `   리뷰 결과가 필요하면 새 맥락 code-reviewer를 PR 머리 커밋에서 부른다`
  - 종료 2, `HOOK_RESULT=blocked HOOK_DETAIL=review-status-direct`
  - 서브에이전트 안 호출도 같게 막는다(입력의 `agent_type`을 보지 않는다)
- 머지 판정 부분과 다른 검사는 고치지 않는다
- `$(...)` 안에서 `case`를 쓰지 않는다(macOS bash 3.2, 레포 `.claude/rules/non-obvious-patterns.md`). `grep -Eq`로 판별한다

## Acceptance Criteria

- `verify."$step".test` = `bash hooks/test.sh --since {since}` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `리뷰 체크 직접 올리기: local-test 상태 올리기는 막지 않는다`
  - 비정상 입력: `리뷰 체크 직접 올리기: 따옴표 안 context 값도 막는다`
  - 실패 경로: `리뷰 체크 직접 올리기: gh api statuses code-review 는 막는다` · `리뷰 체크 직접 올리기: 끝 훅 스크립트를 직접 부르면 막는다`
  - 상태 전이: 해당 없음: 상태가 없는 단일 판별이다
  - 동시성: 해당 없음

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다. `bash -n`은 돌려도 된다.
2. 아키텍처 체크리스트 대조.
3. 결과는 검증 세션이 `phases/rvg/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 커밋 메시지 · 셸 명령에 머지 명령 글자를 쓰지 않는다. 이 step의 차단 글자(`statuses` · `code-review`)도 셸 명령으로 시험하지 않는다.
