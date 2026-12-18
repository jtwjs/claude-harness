# Step 2: data-only-allowlist

## 읽어야 할 파일

- docs/hfp-2026-12-18/ADR.md 결정 4(리뷰 뒤 고친 문장)
- docs/hfp-2026-12-18/DESIGN-DOC.md 8칸 heredoc 줄 · 9칸 4 · 10칸 차단 훅 「리뷰 뒤 더한 조건」
- plugins/claude-harness/hooks/block-dangerous-bash.sh 인라인 파이썬(`blank_heredoc_data` · `runs_something` · `misread_heredoc`)

## 의도

- 리뷰 76404f8-2: 셸 낱말 목록 밖 실행기(`sudo -s` · `sudo -i` · `at` · `parallel` · `fish` · `make` · 인터프리터)가 받거나 실행하는 heredoc 본문을 비워서, 고치기 전 훅이 막던 입력이 통과한다
- 결정(9칸 4): 사용자가 A(비울 쪽을 좁힌다)를 골랐고(AI 추천 수용), 지휘가 더 막는 쪽으로 조였다. 받는 명령만이 아니라 명령 안 모든 명령 자리를 보고, `python3 -` 같은 인터프리터는 목록에 넣지 않는다

## 작업

- 차단 훅이 heredoc 본문을 비우는 조건에 하나를 더한다(기존 `runs_something` · `misread_heredoc`은 그대로 겹쳐 둔다). 본문만 비운 글에서 명령 자리 낱말(`runs_something`의 경로 조건과 같은 자리)이 모두 아래 목록에 있거나 `NAME=값` 대입일 때만 비운다. 하나라도 밖이면 비우지 않는다
  - `cat` · `tee` · `echo` · `printf` · `mkdir` · `cd` · `true` · `ls` · `wc` · `head` · `tail` · `gh`
  - `git`: 다음 낱말(옵션 아닌 첫 낱말)이 `add` · `commit` · `push` · `status` · `diff` · `log` · `show` · `rev-parse`일 때만
  - 앞 낱말(`sudo` · `env` 등)은 목록 밖이다. 그 뒤 명령은 보지 않고 비우지 않는다
- 리다이렉트(`>` · `>>`) 대상 낱말이나 `tee` 인자에 `.git/` · `.husky/`가 들어 있으면 비우지 않는다
- 판단은 heredoc 본문만 비운 글에서 한다. `$(` · 따옴표 안 명령(`"$(cat <<EOF …)"`)의 `cat`도 명령 자리로 본다
- yaml 주석(`deny-patterns.yaml` 두 항목)의 heredoc 설명을 결정 4에 맞춘다. 패턴 글자는 그대로

## Acceptance Criteria

- `hd-allow-data-commands-pass` · `hd-unknown-runner-still-block` · `hd-hook-file-still-block` 통과, 기존 heredoc · deny · rm · identifier · worktree 케이스 그대로 통과

## 검증 절차

1. 검증 세션이 `tests_unchanged.py 72505ed61b772b55dd67df631892898d3b03671a` · `tests_pass.py`로 판정하고, 리뷰 재현 스크립트로 old/new를 다시 본다

## 금지사항

- 테스트 파일을 고치지 않는다
- 목록에 인터프리터(`python3` · `python` · `node` · `ruby` · `perl` 등)를 넣지 않는다
