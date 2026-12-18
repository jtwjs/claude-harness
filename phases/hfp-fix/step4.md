# Step 4: revert-loosening

## 읽어야 할 파일

- docs/hfp-2026-12-18/ADR.md 결정 2 · 결정 4(후속으로 미룸)
- docs/hfp-2026-12-18/DESIGN-DOC.md 「후속」 칸

## 의도

- 리뷰 3회차 뒤 결정(사용자, AI 추천 수용): 재현 1 · 3 · 5만 내보낸다. 재현 2(본문 변수 풀기) · 4(heredoc 본문 비우기)는 고치기 전 동작(늘 막음)으로 되돌린다. 후속 트랙이 「엄격한 틀」로 다시 한다

## 작업

- `plugins/claude-harness/hooks/block-dangerous-bash.sh` · `deny-patterns.yaml`: 브랜치 시작점(`git merge-base HEAD origin/main`)의 내용으로 되돌린다. 이 트랙이 이 두 파일에 바꾼 것은 heredoc 비우기뿐이다
- `plugins/claude-harness/hooks/lib/identifier_check.py`: step 1 구현 커밋 `2a5034a`의 내용으로 되돌린다. 남는 것은 `SEG_SPLIT` · `strip_redirects` · push 갈래의 리다이렉트 빼기뿐이다. `heredoc_spans` · `_mask`의 `spans` 인자 · 본문 변수 풀기(`unresolvable_names` · `assign_segment` · `expand_vars` · `SOURCE_LIKE` · `VALUE_RUNNERS` 등)와 gh 갈래의 변수 풀기를 모두 뺀다
- 끝나면 `git diff <merge-base> -- plugins/claude-harness/hooks/`가 `identifier_check.py`의 리다이렉트 hunk만 보여야 한다

## Acceptance Criteria

- `idc-bodyvar-not-resolved` · `rm-recursive-force.sh`의 heredoc 본문 줄 케이스 통과, 기존 케이스(리다이렉트 넷 · worktree-guard · deny · rm) 그대로 통과

## 검증 절차

1. 검증 세션이 `tests_unchanged.py 4c90360a209a9966460760bad3fb2b45626d2e3b` · `tests_pass.py`로 판정하고, 되돌린 diff만 새 맥락 리뷰에 넘긴다

## 금지사항

- 테스트 파일을 고치지 않는다
- 리다이렉트 고침(step 1)은 되돌리지 않는다
