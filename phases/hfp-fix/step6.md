# Step 6: revert-redirect

## 읽어야 할 파일

- docs/hfp-2026-12-18/ADR.md 결정 1 · 3

## 의도

- 고친 줄 리뷰(bc8df03-1): 리다이렉트 떼기가 `<(`(프로세스 치환)의 `<`를 지워 `gh … --body-file=<(cat 파일)`의 본문 검사가 빠진다(고치기 전 훅은 막음). 지휘가 둔 멈출 선(「고치기 전엔 막혔는데 지금 통과」가 또 나오면 리다이렉트 고침도 되돌린다)에 걸렸다. 리다이렉트 고침도 후속으로 미룬다

## 작업

- `plugins/claude-harness/hooks/lib/identifier_check.py`를 브랜치 시작점(`git merge-base HEAD origin/main`)의 내용으로 되돌린다
- 끝나면 `git diff <merge-base> -- plugins/claude-harness/hooks/`가 비어야 한다

## Acceptance Criteria

- `idc-redirect-not-stripped` · `idc-bodyvar-not-resolved` 통과, 기존 케이스 그대로 통과

## 검증 절차

1. 검증 세션이 `tests_unchanged.py 315d05681877c232a0875a9d988a3e88445edc76` · `tests_pass.py`로 판정한다

## 금지사항

- 테스트 파일을 고치지 않는다
- `catalog_card.py` · 문서는 건드리지 않는다
