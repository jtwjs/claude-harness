# Step 1: review-tighten

## 읽어야 할 파일

- docs/hfp-2026-12-18/ADR.md 결정 2 · 결정 4
- plugins/claude-harness/hooks/block-dangerous-bash.sh 인라인 파이썬(`blank_heredoc_data` · `runs_something`)
- plugins/claude-harness/hooks/lib/identifier_check.py `heredoc_spans` · `unresolvable_names` · `assign_segment`

## 의도

- 새 맥락 리뷰(HEAD 76404f8)의 🟡 둘을 막는 쪽으로 고친다. 둘 다 고치기 전 훅은 막던 입력이 지금 통과한다
  - 76404f8-1: heredoc 읽기가 bash와 다르다. `true # <<EOF` 다음 줄 · 끝 표시 `EOF'X'`(bash는 `EOFX`) 뒤 실행 줄을 본문으로 보고 비운다
  - 76404f8-3: `B+=x` · `B[0]=…` · `eval B\=…` · `eval "B"=…` · `source f` · `. f`로 값이 바뀌어도 옛 글자 값으로 본문 파일을 검사한다

## 작업

- 차단 훅: heredoc을 여는 줄의 `<<` 앞, 따옴표 밖에 `#`(낱말 처음)이 있으면 비우지 않는다. 끝 표시 낱말 가운데(처음이 아닌 곳)에 따옴표 · `$`가 있으면 비우지 않는다. 덜 비우는 쪽으로 틀린다
- 식별자 훅: 대입 세기를 `NAME(\[...\])?\+?=` 꼴까지 넓힌다. 따옴표 밖에 `eval` · `source` · `.`(명령 자리) 명령이 있으면 표 전체를 풀지 않는다
- `mask_quotes` · `_heredoc_delim` · `strip_prefix` · `git_sub`의 결과는 바꾸지 않는다(worktree_session.py가 쓴다)

## Acceptance Criteria

- `hd-misparse-still-block` · `hd-data-quoted-delim-pass` · `idc-bodyvar-mutated-block` 통과, 기존 케이스 그대로 통과

## 검증 절차

1. 검증 세션이 `tests_unchanged.py bf143689068353ebc7b4a68a2f66c5e588a39a18` · `tests_pass.py`로 판정한다

## 금지사항

- 테스트 파일을 고치지 않는다
- 76404f8-2(셸 낱말 목록 밖 실행기)는 이 step에서 다루지 않는다. 지휘 답을 받고 다음 step으로 한다
