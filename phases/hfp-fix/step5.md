# Step 5: redirect-all-branches

## 읽어야 할 파일

- plugins/claude-harness/hooks/lib/identifier_check.py `scan_segments` · `strip_redirects`

## 의도

- 되돌림 리뷰(3fa981f-1): 새 `SEG_SPLIT`이 `&>`에서 조각을 나누지 않는데, 리다이렉트 떼기를 push 갈래에만 걸었다. 그래서 `cd 폴더&>/dev/null && git push`에서 `cd` 갈래가 `폴더&>/dev/null`을 폴더 이름으로 읽고, 없는 폴더라 push 검사를 건너뛴다(고치기 전 훅은 막음). 막는 쪽으로만 고친다

## 작업

- `scan_segments`에서 `toks`를 처음부터 `strip_prefix(words_of(strip_redirects(orig, masked)))`로 만들어 `cd` · gh · push 갈래가 같이 쓴다. push 갈래의 따로 만든 `ptoks`는 없앤다
- 명령 고르기용 `mtoks`(가린 조각)는 그대로 둔다

## Acceptance Criteria

- `idc-redirect-cd-still-block` · `idc-redirect-gh-body-pass` 통과, 기존 케이스(리다이렉트 · worktree-guard) 그대로 통과

## 검증 절차

1. 검증 세션이 `tests_unchanged.py f02f548e3775c45be65d936797e93d1750f4d74f` · `tests_pass.py`로 판정하고 리뷰 재현으로 main/new를 다시 본다

## 금지사항

- 테스트 파일을 고치지 않는다
- `mask_quotes` · `_heredoc_delim` · `strip_prefix` · `git_sub`의 결과를 바꾸지 않는다
